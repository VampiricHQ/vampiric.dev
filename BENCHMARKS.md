# Benchmarks

The [HTTP report](benchmarks/http/report/index.html) compares seven servers.
The [local search experiment](benchmarks/search/README.md) records tool timings
and response sizes. See the [framework evaluations](https://github.com/VampiricHQ/web/blob/main/BENCHMARKS.md) for browser and agent experiments.

## Static builds

The [Studio starter comparison](benchmarks/static/BUILTIN.md) measures first
builds and rebuilds for 252 and 1,002 pages, with both Hemocortex and JSON
inputs. The measured development preview includes the renderer that ships
with Vamp CLI v0.0.4. Blood compiled that renderer as part of the CLI.
The [earlier comparisons](benchmarks/static/README.md) include compiling the
project’s native exporter on the first build. Each report links to the raw
command timings.

## Databases in Vampiric applications

Try [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally), [Coven](https://github.com/VampiricHQ/coven#run-locally) and [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally) on your own machine. Hemocortex runs inside the app or as a separate server with the same models and SQL interface.

All [18 process recovery checks](benchmarks/database/results/qualification-v2/) returned the expected records after 1,800 scheduled actions and 174 extra probes. The earlier [fixed-load experiments](benchmarks/database/) compare response times on a shared machine. The [capacity study](benchmarks/database/host/CAMPAIGN.md) still needs an isolated host. Its [report exporter](site/README.md#capacity-study) keeps those datasets separate and only publishes a reviewed archive.

## Web frameworks

### HTTP/1.1 loopback · December 27, 2026

Vampiric handled the most requests per second at **all ten test points**
(JSON 148,158–673,119 req/s, HTML 151,964–549,049 req/s) and also had the
lowest median p95 and p99 latency at every point. Median of the ten per-point
throughput ratios (Vampiric ÷ rival): **1.65× over Express** (Vampiric led
10/10 points; ratios 1.43×–2.23×), **3.19× over Phoenix** (10/10; 1.88×–4.82×),
**1.72× over Go** (10/10; 1.08×–2.83×) and **1.74× over Rust/Axum** (10/10;
1.19×–2.30×). Vampiric also led all ten points over Rails (median 19.14×)
and Next.js (median 133.75×, running as the single production process its
server provides by default). Axum and Vampiric both encode typed JSON per
request; Express and Go send constant bodies.

Each throughput column gives requests per second and the leader is bold.
The last two columns give **Vampiric** latency in milliseconds. Each value
is the median of three fresh-process rounds, with one second of warmup per
endpoint and four seconds per timed sample.

| Path | Clients | Vampiric | Node / Express | Phoenix | Rails | Rust / Axum | Next.js | Go | p95 ms | p99 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| /json | 10 | **148,158** | 97,761 | 79,007 | 17,475 | 124,714 | 2,641 | 128,336 | 0.14 | 0.32 |
| /json | 25 | **305,702** | 189,440 | 118,605 | 24,181 | 166,752 | 2,901 | 240,667 | 0.18 | 0.48 |
| /json | 50 | **478,580** | 271,045 | 141,257 | 25,941 | 207,887 | 3,165 | 260,859 | 0.24 | 0.61 |
| /json | 100 | **605,360** | 296,906 | 142,736 | 26,802 | 281,536 | 3,123 | 221,320 | 0.44 | 1.24 |
| /json | 200 | **673,119** | 302,140 | 139,546 | 26,693 | 407,868 | 3,215 | 238,130 | 0.68 | 1.57 |
| /html | 10 | **151,964** | 102,716 | 73,722 | 14,807 | 122,979 | 3,029 | 140,971 | 0.13 | 0.29 |
| /html | 25 | **274,094** | 191,230 | 114,126 | 19,265 | 166,229 | 3,115 | 211,930 | 0.20 | 0.52 |
| /html | 50 | **397,767** | 264,915 | 133,253 | 20,058 | 205,087 | 3,421 | 248,518 | 0.27 | 0.72 |
| /html | 100 | **511,219** | 301,636 | 135,253 | 20,861 | 280,285 | 3,129 | 214,773 | 0.45 | 1.20 |
| /html | 200 | **549,049** | 291,995 | 136,094 | 20,311 | 395,710 | 3,338 | 238,421 | 0.86 | 1.79 |

All **149,480,659** timed requests returned 200 with zero reported errors,
including **49,819,516** handled by Vampiric. The runner checked the content
type, exact 27-byte JSON and 128-byte HTML responses and missing-route
behavior before timing each server. The raw byte totals agree with the
request counts.

From [the harness](benchmarks/http/harness), run `blood run -- --verify` and
`blood run -- --dispatch --verify` to check both saved comparisons without
starting servers. The [read-only checks](benchmarks/http/README.md#verify-saved-results)
cover 300 samples and **207,007,270** successful responses in total.

**Correction to the earlier December 27 seven-server table.** An earlier
version of this entry reported 88,119–110,859 req/s for Vampiric and put
Rust/Axum first on nine points. That sweep launched a stale
`apps/vampiric_bench/vampiric_bench` binary (built at 00:12, before the
`--reactors` probe update) whose startup log reported `"workers":8` worker
offload while the harness labelled it “6 reactors”. The harness only checked
HTTP bodies at readiness, so the wrong execution mode was timed. The harness
now verifies Vampiric's ready event before timing and in `--verify`
(`"reactors":6` required, `"workers":` refused), checks framework metadata and
keeps dispatch logs separate. In this rerun, all three recorded
`results/logs/vampiric-round-*.log` files report
`{"event":"ready","port":4101,"reactors":6,"connections_per_reactor":256}`.

The [parallel server](https://github.com/VampiricHQ/web/blob/2cc704e574ef4fed363810f694fb4123a9e110fb/framework/server/README.md#parallel-listeners-for-short-requests)
uses six Blood tasks to accept and handle connections on one port with
`SO_REUSEPORT` and `io_uring`. Short requests avoid a round trip through a
worker queue; the offload control is still available via `--dispatch`.
This run freshly built [the probe](https://github.com/VampiricHQ/web/blob/2cc704e574ef4fed363810f694fb4123a9e110fb/framework/probes/http_bench/main.blood)
with `blood build --release http_bench.main` and ran through
`systemd-run --user --scope -p CPUWeight=5000`.

Each server got the same eight logical CPUs (`0-3,12-15`, four fast physical
cores plus SMT) on an AMD Ryzen AI 9 HX 370. The `oha` client used 16 worker
threads on `4-11,16-23`. This was a busy shared Linux host (1-minute load
averaged **46.0** across the 210 measured samples and peaked at **62.12**).
CPU weight and pinning reduce interference, not eliminate it; absolute
numbers do not compare across runs on this shared host. Express and Go serve
constant bodies, Axum serializes typed JSON, Next.js runs a route handler per
request, Vampiric serves compile-time HTML and typed JSON, and Phoenix and
Rails render templates. The run excludes storage, authentication, TLS and
real network latency. It cannot establish an overall language ranking or
predict database throughput.

[Reproduce the run](benchmarks/http/README.md) · [All medians](benchmarks/http/results/summary.csv) · [Raw samples](benchmarks/http/results/raw/) · [Host and configuration](benchmarks/http/results/latest.json)

### What improved inside Vampiric

A [separate three-mode run](benchmarks/http/README.md#isolate-the-cost-of-dispatch)
rotated the **same release executable** through eight offload workers, one
inline listener and six inline listeners. It recorded 57,526,611 successful
requests and zero errors across 90 samples. At 200 keep-alive clients the
three-round medians were as follows.

| Path | Worker offload, req/s | One listener, req/s | Six listeners, req/s | Six vs offload | Six vs one |
| --- | ---: | ---: | ---: | ---: | ---: |
| /json | 64,356 | 120,835 | **464,762** | 7.22× | 3.85× |
| /html | 74,253 | 99,888 | **383,136** | 5.16× | 3.84× |

At this load, moving short handlers onto a single listener helped both
endpoints. Spreading connections across six listeners delivered the larger
gain. JSON p99 dropped from 9.87 to 4.80 ms and HTML p99 from 9.70 to 5.54 ms
between offload and six listeners. Across the whole sweep six listeners led
throughput at all ten points. Keep blocking work off the listener threads.

The host was shared throughout. This second run had different background
work and lower absolute throughput. Compare modes **within this run** only.
[Medians](benchmarks/http/results/dispatch/summary.csv) · [Metadata](benchmarks/http/results/dispatch/latest.json) · [Raw observations](benchmarks/http/results/dispatch/raw/)
