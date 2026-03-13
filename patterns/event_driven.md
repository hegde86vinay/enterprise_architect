# Pattern Name

Event-Driven Architecture

## When to Use

- Systems need asynchronous communication between components.
- Workloads are bursty or uneven and benefit from decoupled processing.
- Multiple downstream consumers need to react to the same business event.
- Loose coupling and independent evolution of producers and consumers are important.

## Pros

- Improves decoupling between services and components.
- Scales well for asynchronous and high-throughput workloads.
- Enables real-time reactions to business events.
- Supports extensibility by adding new consumers with minimal producer changes.

## Cons

- End-to-end flow can be harder to trace and debug.
- Event ordering, idempotency, and duplicate handling require careful design.
- Eventual consistency may complicate business workflows.
- Governance can degrade if event contracts are not managed well.

## Example Technologies

- Apache Kafka
- AWS EventBridge
- RabbitMQ
- Google Pub/Sub
- Azure Event Grid
