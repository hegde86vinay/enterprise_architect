# Pattern Name

Cache-Aside

## When to Use

- Read-heavy workloads repeatedly access the same data.
- Lower latency is needed for frequently requested content.
- The primary data store is expensive or slow for repeated reads.
- Occasional stale reads are acceptable within defined limits.

## Pros

- Reduces load on the primary database.
- Improves response times for hot data.
- Keeps the application in control of cache population and eviction behavior.
- Can be introduced incrementally around targeted read paths.

## Cons

- Cache invalidation is difficult and error-prone.
- Stale data can be served if eviction or refresh logic is weak.
- First-read cache misses still hit the backing store.
- Application logic becomes more complex because cache handling is explicit.

## Example Technologies

- Redis
- Memcached
- Amazon ElastiCache
- Hazelcast
- Caffeine
