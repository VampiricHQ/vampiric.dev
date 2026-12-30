# Checking the load generator on Nightwire

A slow request can keep a client busy past the next scheduled arrival. In a [simulation](../../harness/driver_tests.blood) of 4,800 actions per minute and a constant 260 ms response, the seventeenth dispatch fell at least 60 ms behind with 16 clients. That exceeds the 10 ms driver limit. The larger pool can reproduce this case without dispatch lag, so the 260 ms p95 can be evaluated against the 250 ms service threshold.

The [revised driver](https://github.com/VampiricHQ/vampiric.dev/tree/f8129fd88f048424864f809db0adeedfaadeeffc/benchmarks/database/host) prepares up to 64 clients and waits for all of them and the monitor before starting the clock. See the [pool sizing rule](../../host/README.md) and [history checks](../../host/VIEWS.md). An overloaded generator can still invalidate an attempt. Neither timing threshold changed.

## Two local controls

We used the [updated embedded Nightwire build](https://github.com/VampiricHQ/nightwire/tree/0f6441421736e5c10593b1f76027cc394ab82e62) and the small fixture. Both runs matched the complete page history, reopened every expected record and had zero retries. Lower dispatch lag is better.

| Raw report | Clients prepared | Peak simultaneous actions | Successful actions | Maximum dispatch lag | Recovered records |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Five seconds](gate-100.json) | 16 | 2 | 100/100 | 0.273 ms | 1,129 |
| [One minute](gate-2000.json) | 64 | 2 | 2,000/2,000 | 0.576 ms | 1,680 |

These runs exercise the smallest normal pool and the largest pool on one driver CPU. Neither required more than two actions in flight. The high-overlap case is simulated. These are generator checks on a shared machine. The [large fixture comparison](../appends-v1/) kept its original driver for every attempt.

## Replay without a database

Start here with Blood 0.0.24.

```sh
sha256sum -c SHA256SUMS
cd ../../host
blood test --frozen -k 'B04 client pool'
```

For a fresh run, use [campaign preparation](../../host/CAMPAIGN.md) to build the pinned driver and the app with the usual release flags. With a private, disk-backed `TMPDIR` and separate physical cores for CPUs 8 and 0, run the following from the host package. Use a new empty directory for output.

```sh
taskset -c 8 "$driver" --exercise micro 0 nightwire "$apps/nightwire" embedded quick 1 100 > "$run/gate-100.json"
taskset -c 8 "$driver" --trial micro 0 nightwire "$apps/nightwire" embedded quick 1 2000 > "$run/gate-2000.json"
```
