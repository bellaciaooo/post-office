# Load Balancing in Microservices: A Step-by-Step Tutorial

## Introduction

This tutorial demonstrates how to implement load balancing in a microservices architecture. Load balancing is essential for distributing traffic across multiple service instances, ensuring high availability, improved performance and scalability. We'll use Nginx as a reverse proxy to implement load balancing in the Post Office System.

## Prerequisites

- Docker and Docker Compose
- Basic understanding of microservices architecture
- Familiarity with Nginx configuration
- Python and FastAPI knowledge

## Step 1: Understanding Load Balancing Concepts

### 1.1 What is Load Balancing?

Load balancing is a technique that distributes incoming client requests to one or more backend servers. In your current Post Office System, Nginx acts as a reverse proxy that sits in front of your API Gateway, forwarding all client requests to it.

**Benefits of load balancing include:**

- **Single Entry Point**: Clients connect to one address, regardless of backend changes
- **Reverse Proxy**: Nginx forwards requests to backend services transparently
- **Scalability Ready**: When you need to add more API Gateway instances, Nginx can distribute traffic between them
- **High Availability**: If you add multiple instances in the future, Nginx automatically handles failover
- **Abstraction**: Backend changes don't affect client code

### 1.2 Load Balancing Strategies

Different algorithms distribute traffic differently:

1. **Round Robin** (default): Routes requests sequentially to each server
   ```
   Request 1 → Server A
   Request 2 → Server B
   Request 3 → Server C
   Request 4 → Server A
   ```

2. **Least Connections**: Routes to the server with fewest active connections
   ```
   Useful for long-lived connections or unequal load per request
   ```

3. **IP Hash**: Routes based on client IP to maintain session persistence
   ```
   Same client always gets same server
   ```

4. **Weighted Round Robin**: Distributes based on server capacity
   ```
   Powerful server gets 3x more traffic than others
   ```

## Step 2: Setting up Nginx Configuration

### 2.1 Create the Nginx Configuration file

Create `infra/nginx/nginx.conf`:

```nginx
events {}

http {
    # Define upstream backend pool for API Gateway
    upstream api_gateway {
        # Round-robin load balancing (requests distributed sequentially)
        server api-gateway:8000;
        # later you can add more replicas:
        # server api-gateway-2:8000;
    }

    server {
        listen 80;

        location / {
            proxy_pass http://api_gateway;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

### 2.2 Understanding the Setup

The `upstream` block in your configuration:

```nginx
upstream api_gateway {
    server api-gateway:8000;
    # later you can add more replicas:
    # server api-gateway-2:8000;
}
```

- Defines a backend pool named `api_gateway`
- Currently contains one server: `api-gateway:8000` (your API Gateway container)
- Docker resolves `api-gateway` to the container's IP address automatically
- When you need to scale, you can uncomment and add `api-gateway-2:8000`, `api-gateway-3:8000`, etc.

The server block:

```nginx
server {
    listen 80;
    
    location / {
        proxy_pass http://api_gateway;  # Forward to upstream pool
        
        # Forward important headers to backend
        proxy_set_header Host $host;                    # Original host
        proxy_set_header X-Real-IP $remote_addr;       # Real client IP
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;  # Chain of IPs
        proxy_set_header X-Forwarded-Proto $scheme;    # Original protocol
    }
}
```

- Listens on port 80 for incoming HTTP requests
- Routes all requests (/) to the `api_gateway` upstream pool
- Forwards headers so your backend knows the real client information

### 2.3 Architecture Diagram

```
┌──────────────────────────────────────┐
│      Client Requests (Port 80)       │
└──────────────────────────────────────┘
                   ↓
┌──────────────────────────────────────┐
│  Nginx Reverse Proxy (Port 80)       │
│  (infra/nginx/nginx.conf)            │
└──────────────────────────────────────┘
                   ↓
┌──────────────────────────────────────┐
│  API Gateway (Port 8000)             │
│  (services/api-gateway)              │
└──────────────────────────────────────┘
                   ↓
        ┌─────────┴─────────┐
        ↓                   ↓
   ┌─────────┐         ┌──────────┐
   │  User   │         │   Mail   │
   │ Service │         │ Service  │
   └─────────┘         └──────────┘
```

## Step 3: Create Nginx Dockerfile

Create `infra/nginx/Dockerfile`:

```dockerfile
FROM nginx:alpine

# Copy the Nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf
```

This Dockerfile:
- Uses the lightweight `nginx:alpine` image
- Copies your `nginx.conf` configuration into the container
- When the container starts, Nginx uses this configuration to route traffic

## Step 4: Docker Compose Setup

Add the following to your `infra/docker-compose.yml`:

```yaml
version: "3.9"

services:
  # Nginx Load Balancer
  nginx:
    build: ./nginx
    ports:
      - "80:80"
    depends_on:
      - api-gateway

  # Primary API Gateway instance
  api-gateway:
    build: ../services/api-gateway
    env_file:
      - ../.env
    expose:
      - "8000"
    ports:
      - "8000:8000"
    depends_on:
      - user-service
      - mail-service

  user-service:
    build: ../services/user-service
    env_file:
      - ../.env
    expose:
      - "8000"

  mail-service:
    build: ../services/mail-service
    env_file:
      - ../.env
    expose:
      - "8000"

  # ... other services ...
```

Key points:
- **nginx**: Exposed on port 80 (public)
- **api-gateway**: Exposed on port 8000 (for both Nginx and debugging)
- **user-service** and **mail-service**: Only expose internally (no external ports)
- **depends_on**: Ensures proper startup order

## Step 5: Create your API Gateway Application

Create your `services/api-gateway/app/main.py`:

```python
from fastapi import FastAPI, Depends, Request
from app.core.security import get_current_user
import os, httpx

USER_SERVICE_URL = os.getenv(
    "USER_SERVICE_URL",
    "http://user-service:8000"
)

MAIL_SERVICE_URL = os.getenv(
    "MAIL_SERVICE_URL",
    "http://mail-service:8000"
)

app = FastAPI(title="Digital Post Office - API Gateway")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/secure")
def secure_endpoint(user=Depends(get_current_user)):
    return {
        "message": "You are authenticated",
        "user": user
    }

@app.post("/login")
async def login(request: Request):
    body = await request.json()

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{USER_SERVICE_URL}/login",
            json=body,
            headers={
                "Authorization": request.headers.get("Authorization", "")
            }
        )

    return response.json()

@app.post("/mail")
async def mail(request: Request):
    body = await request.json()

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{MAIL_SERVICE_URL}/mail",
            json=body
        )

    return response.json()
```

## Step 6: Now How Requests Flow Through Your System

### Request Flow Diagram

```
1. Client makes request to http://localhost/login

2. Nginx (port 80) receives request
   ├─ Checks nginx.conf
   ├─ Looks up "api_gateway" upstream
   └─ Finds server api-gateway:8000

3. Nginx forwards request to api-gateway:8000
   ├─ Adds headers: X-Real-IP, X-Forwarded-For, etc.
   └─ Passes request body

4. API Gateway receives request
   ├─ Processes /login endpoint
   ├─ Forwards to http://user-service:8000/login
   └─ Returns response

5. Nginx receives response from API Gateway
   └─ Sends response back to client

6. Client receives response from http://localhost/login
```


## Step 7: Testing Your Setup

### 7.1 Test Health Endpoint

```bash
# Test the health endpoint through Nginx
curl http://localhost/health

# Response:
# {"status":"ok"}
```

### 7.2 Test Login Endpoint

```bash
# Test login through the load balancer
curl -X POST http://localhost/login \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'
```

### 7.3 View Logs

```bash
# See what Nginx is doing
docker-compose -f infra/docker-compose.yml logs nginx -f

# See API Gateway logs
docker-compose -f infra/docker-compose.yml logs api-gateway -f
```

## Step 8: Scaling to Multiple Instances (Future)

When you're ready to add more API Gateway instances for load balancing, here's how:

### 8.1 Update nginx.conf

Uncomment and add more servers in `infra/nginx/nginx.conf`:

```nginx
upstream api_gateway {
    server api-gateway:8000;
    server api-gateway-2:8000;      # Add this
    server api-gateway-3:8000;      # Add this
}
```

### 8.2 Update docker-compose.yml

Add new API Gateway services to `infra/docker-compose.yml`:

```yaml
api-gateway-2:
    build: ../services/api-gateway
    env_file:
      - ../.env
    expose:
      - "8000"
    depends_on:
      - user-service
      - mail-service

api-gateway-3:
    build: ../services/api-gateway
    env_file:
      - ../.env
    expose:
      - "8000"
    depends_on:
      - user-service
      - mail-service
```

### 8.3 Update nginx depends_on

```yaml
nginx:
    build: ./nginx
    ports:
      - "80:80"
    depends_on:
      - api-gateway
      - api-gateway-2
      - api-gateway-3
```

## Conclusion

You now understand:

1. **Load Balancing Concepts**: How to distribute traffic for reliability and performance
2. **Nginx Configuration**: Configuring upstream servers and proxy settings
3. **Multiple Instances**: Running multiple service replicas