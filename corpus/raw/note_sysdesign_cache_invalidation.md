# Caching Patterns and Stampede Mitigation

**Document Code:** ERR-4017
**Tenant:** science
**Owner:** science-platform-eng

## Common Caching Strategies
Distributed systems place fast in-memory stores (such as Redis or Memcached) in front of slower databases to cut read latency and absorb traffic spikes.

- **Cache-Aside (Lazy Loading):** The application checks the cache first. On a cache miss, it queries the database, populates the cache with a TTL, and returns the result.
- **Write-Through:** Every write updates both the cache and the database synchronously, keeping data fresh at the cost of higher write latency.
- **Write-Back (Write-Behind):** Writes hit the cache first and flush asynchronously to the database—fast, but risks data loss if a cache node crashes before flushing.

## Cache Stampede (Thundering Herd) and ERR-4017
When a hot key expires, hundreds of concurrent requests miss the cache at the exact same millisecond and hammer the primary database simultaneously. In our internal gateway runbook, a database connection pool exhaustion caused by an uncoordinated hot-key expiry surfaces as error code `ERR-4017` (*Cache Stampede Upstream Timeout*).

## Standard Mitigations
1. **TTL Jitter:** Add random variance (e.g., ±10%) to expiration times so keys do not expire in lockstep.
2. **Request Coalescing (Singleflight):** Allow only one request per key to recompute from the database while others wait on its result.
3. **Stale-While-Revalidate:** Serve the slightly expired value immediately while refreshing asynchronously in the background.
