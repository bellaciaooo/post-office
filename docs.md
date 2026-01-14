# Post Office — Documentation

## Overview

This repository implements a microservices-based "Post Office" system for sending mail, tracking packages and notifying users. The key services (as defined in `infra/docker-compose.yml`) are:

- `api-gateway` — REST gateway and router
- `user-service` — user management
- `mail-service` / `mail-worker` — creates and processes outgoing mail (uses RabbitMQ)
- `tracking-service` / `tracking-worker` — processes tracking events (uses Kafka)
- `notification-service` / `notification-worker` — sends notifications (uses Kafka + Redis)
- `generate-receipt-faas` — serverless receipt generator
- `frontend` / `nginx` — user-facing web UI and reverse proxy
- Infrastructure: `kafka`, `zookeeper`, `rabbitmq`, `redis`

The diagrams below include C4 models (Context, Container, Component) and UML diagrams (Sequence, Deployment, Class). Each diagram is provided as a PlantUML snippet so you can render them locally.

## How to render the diagrams

Install PlantUML and Graphviz, then save a snippet to a `.puml` file and run:

```bash
plantuml diagram.puml
```

Or use an online PlantUML renderer that supports external includes (for C4-PlantUML).

## C4 — Context

```puml
@startuml C4_Context
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Context.puml
Person(user, "End User", "Uses the web frontend")
System_Boundary(s1, "Post Office System") {
  System(api, "API Gateway", "Exposes REST APIs to frontend")
  System(mail, "Mail Service", "Handles creation and delivery of mails")
  System(notification, "Notification Service", "Delivers notifications to users")
  System(tracking, "Tracking Service", "Handles tracking events")
}
Rel(user, api, "Uses")
Rel(api, mail, "Create/send mail")
Rel(api, notification, "Request notifications")
Rel(api, tracking, "Publish/consume tracking events")
Rel_Back(api, user, "Auth / user info")
@enduml
```

## C4 — Container

```puml
@startuml C4_Containers
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml
Person(user, "End User")
System_Boundary(s1, "Post Office") {
  Container(frontend, "Frontend (SPA)", "JavaScript/NGINX", "User interface")
  Container(api, "API Gateway", "Python/FastAPI", "Routes requests, authentication")
  Container(mailSvc, "Mail Service", "Python", "Creates mail, enqueues to RabbitMQ")
  Container(mailWorker, "Mail Worker", "Python", "Consumes RabbitMQ, sends mail")
  Container(notificationSvc, "Notification Service", "Python", "Publishes/subscribes to Kafka + Redis cache")
  Container(kafka, "Kafka", "Event streaming")
  Container(rabbit, "RabbitMQ", "AMQP broker")
  Container(redis, "Redis", "Cache / pubsub")
  Container(faas, "Generate Receipt (FAAS)", "Python", "Generates receipts on events")
}
Rel(user, frontend, "Uses")
Rel(frontend, api, "REST")
Rel(api, mailSvc, "HTTP/REST")
Rel(mailSvc, rabbit, "Enqueue mail")
Rel(mailWorker, mailSvc, "Consume from RabbitMQ")
Rel(mailWorker, notificationSvc, "Publish events to Kafka")
Rel(notificationSvc, kafka, "Produce/Consume")
Rel(notificationSvc, redis, "Cache / ephemeral state")
@enduml
```

## C4 — Component (API Gateway)

```puml
@startuml C4_Component
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Component.puml
Container(api, "API Gateway")
Component(auth, "Auth", "JWT / OAuth checks")
Component(router, "Router", "Routes requests to internal services")
Component(client, "Service Client", "HTTP client to backend services")
Rel(api, auth, "Validates requests")
Rel(api, router, "Routes")
Rel(router, client, "Calls mail / tracking / notification services")
@enduml
```

## UML — Sequence (Send Mail flow)

```puml
@startuml Sequence_SendMail
actor User
participant Frontend
participant APIGateway as API
participant MailService as Mail
participant RabbitMQ as Rabbit
participant MailWorker as Worker
participant NotificationService as Notify

User -> Frontend: Fill & submit send-mail form
Frontend -> API: POST /mails
API -> Mail: POST /mails
Mail -> Rabbit: enqueue(mail)
Worker -> Rabbit: dequeue(mail)
Worker -> Mail: process/send
Worker -> Notify: publish("mail.sent")
Notify -> User: deliver notification (email/push)
@enduml
```

## UML — Deployment

```puml
@startuml Deployment
node DockerHost {
  container nginx
  container api-gateway
  container user-service
  container mail-service
  container mail-worker
  container notification-service
  container notification-worker
  container tracking-worker
  container frontend
  container kafka
  container zookeeper
  container rabbitmq
  container redis
}
@enduml
```

## UML — Class (Core domain)

```puml
@startuml ClassDiagram
class User {
  +id: UUID
  +email: string
  +name: string
}

class Mail {
  +id: UUID
  +senderId: UUID
  +recipient: string
  +status: MailStatus
  +createdAt: datetime
}

class Notification {
  +id: UUID
  +userId: UUID
  +type: string
  +payload: JSON
  +sentAt: datetime
}

User "1" -- "*" Mail : "sends/receives"
User "1" -- "*" Notification : "owns"
@enduml
```

## Textual Notes / Integration Points

- Mail sending is asynchronous: `mail-service` enqueues messages to `rabbitmq`; `mail-worker` processes them.
- Tracking and notification use Kafka for event-driven communication between producers and consumers.
- `redis` is used by `notification-service` for caching/fanout (pub/sub) where appropriate.
- `generate-receipt-faas` listens to Kafka events and produces receipts (serverless function container).

## Next steps / Tips

- To export images, render the `.puml` snippets with PlantUML. For C4 includes, you need internet access or vendor files locally.
- If you want, I can render diagrams to PNG/SVG and add them to `docs/`.

---
Generated on: 2026-01-14
