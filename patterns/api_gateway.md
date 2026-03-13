# Pattern Name

API Gateway

## When to Use

- Multiple clients need a single entry point to backend services.
- Cross-cutting concerns such as authentication, rate limiting, or routing should be centralized.
- Internal service topology should be hidden from external consumers.
- Backend APIs need aggregation, protocol translation, or request shaping.

## Pros

- Simplifies client access through a unified endpoint.
- Centralizes security, throttling, logging, and routing concerns.
- Reduces client-side coupling to backend service structure.
- Supports request aggregation and protocol mediation.

## Cons

- Can become a bottleneck or single point of failure if poorly designed.
- Adds another operational component to manage.
- Over-centralization can create excessive coupling in the gateway layer.
- Complex transformations in the gateway may hide domain ownership problems.

## Example Technologies

- Kong
- NGINX
- Apigee
- AWS API Gateway
- Azure API Management
