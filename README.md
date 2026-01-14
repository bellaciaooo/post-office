# Post Office — Architecture Documentation

## 1. Overview

The **Post Office System** is a microservices-based platform responsible for sending mail, tracking packages and notifying users.  
It follows an **event-driven architecture** using **RabbitMQ**, **Kafka** and **Redis**, and it's exposed through an API Gateway to a web frontend.

The key services are: 
- api-gateway — REST gateway and router 
- user-service — user management 
- mail-service / mail-worker — creates and processes outgoing mail (uses RabbitMQ) 
- tracking-service / tracking-worker — processes tracking events (uses Kafka) 
- notification-service / notification-worker — sends notifications (uses Kafka + Redis) 
- generate-receipt-faas — serverless receipt generator 
- frontend / nginx — user-facing web UI and reverse proxy 
- loadbalancer: nginx
- Infrastructure: kafka, zookeeper, rabbitmq, redis

---

## 2. C4 Model: System Context

This diagram illustrates the high-level interactions between the **End User** and the **Post Office System**.

```mermaid
C4Context
    title System Context Diagram for Post Office

    Person(user, "End User", "Uses the web frontend to send mail and track packages")
    System(postoffice, "Post Office System", "Handles mail sending, tracking and notifications")

    Rel(user, postoffice, "Uses", "HTTPS")

    UpdateLayoutConfig($c4ShapeInRow="1")
```

## 3. C4 Model: Container Diagram

This diagram breaks down the Post Office System into containers and shows how they communicate.

```mermaid
C4Container
    title Container Diagram for Post Office

    Person(user, "End User")

    System_Boundary(po, "Post Office System") {
        Container(frontend, "Frontend (SPA)", "JavaScript / NGINX", "User-facing web application")
        Container(api, "API Gateway", "FastAPI (Python)", "Authentication and request routing")

        Container(mailSvc, "Mail Service", "Python", "Creates mail and enqueues jobs")
        Container(mailWorker, "Mail Worker", "Python", "Processes outgoing mail")

        Container(notificationSvc, "Notification Service", "Python", "Manages notifications")
        Container(notificationWorker, "Notification Worker", "Python", "Consumes notification events")

        Container(trackingSvc, "Tracking Service", "Python", "Processes tracking events")
        Container(trackingWorker, "Tracking Worker", "Python", "Consumes tracking events")

        ContainerDb(rabbitmq, "RabbitMQ", "AMQP Broker")
        ContainerDb(kafka, "Kafka", "Event Streaming Platform")
        ContainerDb(redis, "Redis", "Cache / PubSub")

        Container(faas, "Generate Receipt (FaaS)", "Python", "Generates receipts from events")
    }

    Rel(user, frontend, "Uses", "HTTPS")
    Rel(frontend, api, "Calls", "REST")
    Rel(api, mailSvc, "Calls", "HTTP")
    Rel(mailSvc, rabbitmq, "Enqueues", "AMQP")
    Rel(mailWorker, rabbitmq, "Consumes", "AMQP")
    Rel(mailWorker, kafka, "Publishes events", "Kafka")
    Rel(notificationSvc, kafka, "Consumes / Produces", "Kafka")
    Rel(notificationSvc, redis, "Caches / PubSub", "")
    Rel(kafka, faas, "Triggers", "Events")

    UpdateLayoutConfig($c4ShapeInRow="3")

```

## 4. C4 Model: Component Diagram (API Gateway)

This diagram focuses into the API Gateway component.

```mermaid
C4Component
    title Component Diagram for API Gateway

    Container(api, "API Gateway", "FastAPI", "Entry point for all client requests")

    Component(auth, "Auth Component", "JWT / OAuth2", "Validates authentication tokens")
    Component(router, "Router", "FastAPI Router", "Dispatches requests")
    Component(client, "Service Client", "HTTP Client", "Calls backend services")

    Rel(api, auth, "Validates requests")
    Rel(api, router, "Routes requests")
    Rel(router, client, "Invokes services")

    UpdateLayoutConfig($c4ShapeInRow="3")

```

## 5. UML Sequence Diagram: Send Mail Flow

This sequence diagram illustrates the asynchronous mail sending flow.

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant API as API Gateway
    participant Mail as Mail Service
    participant Rabbit as RabbitMQ
    participant Worker as Mail Worker
    participant Notify as Notification Service

    User->>Frontend: Fill & submit send-mail form
    Frontend->>API: POST /mails
    API->>Mail: POST /mails
    Mail->>Rabbit: Enqueue mail job
    Worker->>Rabbit: Dequeue mail job
    Worker->>Mail: Process & send mail
    Worker->>Notify: Publish "mail.sent" event
    Notify->>User: Send notification

```

## 6. UML Deployment Diagram

This diagram shows how services are deployed within Docker-based environment.

```mermaid
deploymentDiagram
    node "Docker Host" {
        component "nginx"
        component "frontend"
        component "api-gateway"
        component "user-service"
        component "mail-service"
        component "mail-worker"
        component "notification-service"
        component "notification-worker"
        component "tracking-worker"
        component "kafka"
        component "zookeeper"
        component "rabbitmq"
        component "redis"
    }

```


