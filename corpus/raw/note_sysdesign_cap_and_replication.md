# CAP Theorem, Replication Lag, and Quorum Reads

**Document Code:** ERR-8821
**Tenant:** money
**Owner:** money-infra-team

## CAP and PACELC in Practice
In any distributed datastore, network partitions (`P`) are inevitable. When a partition occurs, a system must choose between:
- **Consistency (`C`):** Every read receives the most recent write or an error.
- **Availability (`A`):** Every non-failing node returns a response, even if it may be stale.

The **PACELC** theorem extends this: even *without* a partition (`E`), systems trade off **Latency (`L`)** against **Consistency (`C`)** when replicating writes across regions.

## Leader-Follower Replication Lag
Asynchronous replication keeps write latency low, but followers can lag behind the leader by milliseconds to seconds. If a user writes an order and immediately reads from a lagging follower, they may experience a *read-after-write* anomaly.

## Quorum Configuration and ERR-8821
In leaderless systems (like Dynamo-style stores) with `N` replicas, choosing write quorum `W` and read quorum `R` such that `W + R > N` ensures overlapping nodes on reads and writes. In the `money` tenant ledger service, failing to reach write quorum `W` during a network split returns error code `ERR-8821` (*Quorum Write Rejected*) rather than risking divergent balances.
