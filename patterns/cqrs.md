# Pattern Name

Command Query Responsibility Segregation (CQRS)

## When to Use

- Read and write workloads have very different performance or scaling needs.
- The domain has complex write-side business rules.
- Separate read models can simplify query performance and reporting.
- The system benefits from clear separation between command processing and query access.

## Pros

- Optimizes read and write paths independently.
- Supports specialized data models for queries and reporting.
- Helps isolate complex domain logic on the write side.
- Can improve scalability for systems with heavy read traffic.

## Cons

- Increases architectural and operational complexity.
- Introduces synchronization and consistency challenges between models.
- Requires more effort in testing, monitoring, and debugging.
- Often unnecessary for simple CRUD-style systems.

## Example Technologies

- Axon Framework
- EventStoreDB
- Apache Kafka
- PostgreSQL read replicas
- Azure Cosmos DB
