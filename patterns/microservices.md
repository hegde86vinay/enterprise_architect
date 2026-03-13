# Pattern Name

Microservices

## When to Use

- The system covers multiple business domains with clear bounded contexts.
- Teams need independent deployment and ownership of services.
- Different components require independent scaling characteristics.
- The organization can support distributed systems operations and governance.

## Pros

- Enables independent deployment and scaling of services.
- Aligns well with domain-oriented team ownership.
- Improves fault isolation when service boundaries are well designed.
- Allows technology choices to vary by service when justified.

## Cons

- Adds significant distributed systems complexity.
- Increases demands on observability, CI/CD, and operational maturity.
- Cross-service data consistency and transactions are harder to manage.
- Poor service boundaries can create more coupling, not less.

## Example Technologies

- Kubernetes
- Docker
- Spring Boot
- Istio
- gRPC
