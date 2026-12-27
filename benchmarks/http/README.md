# HTTP framework benchmark: Vampiric, Express, Phoenix, Rails, Axum, Next.js and Go

The [December 27 results](../../BENCHMARKS.md#http11-loopback--december-27-2026)
cover 210 timed samples and 149,480,659 successful requests with zero errors.
Vampiric led throughput and had the lowest median p95 and p99 at all ten
points, beating Express, Phoenix, Go and Rust/Axum on 10 of 10 points each;
Next.js was the slowest server at every point. (This rerun supersedes an
earlier table that measured a stale Vampiric binary in offload mode; see
`BENCHMARKS.md` for the correction and the new ready-mode gate.) The
[CSV](results/summary.csv) includes every framework's p50, p95 and p99.

An exploratory loopback benchmark of **Vampiric Web**, **Node.js Express**, **Elixir Phoenix**, **Ruby on Rails**, **Rust/Axum**, **Next.js** and **Go (`net/http`)** handling two minimal requests:

| Endpoint | Response | Bytes |
| --- | --- | ---: |
| `GET /json` | `application/json` · `{"message":"Hello, World!"}` | 27 |
| `GET /html` | `text/html; charset=utf-8` · a small “Hello, World!” document rendered from a template | 128 |

The seven implementations return byte-identical bodies. Every server is timed with [`oha`](https://github.com/hatoo/oha) using HTTP/1.1 keep-alive, a concurrency sweep and repeated fresh-process rounds. Read the generated report at [report/index.html](report/index.html) (preview image: [report/overview.png](report/overview.png)).

> **Scope.** This measures the framework + HTTP stack with no database, no auth, no assets and no TLS. It is a baseline, not the Night Journal comparison described in [BENCHMARKS.md](../../BENCHMARKS.md). Runs on this checkout shared a host with other builds and tests; see the caveats recorded in the report and in [results/latest.json](results/latest.json).

## Layout

| Path | Purpose |
| --- | --- |
| [harness/](harness/) | Blood package: starts each server, verifies the response contract, runs `oha`, records raw output, aggregates medians and writes the report. |
| [apps/vampiric_bench/](apps/vampiric_bench/) | Ignored build-output directory for the Vampiric probe. Source: [framework/probes/http_bench/](https://github.com/maplepreneur/vampiric-web/blob/main/framework/probes/http_bench/main.blood). |
| [apps/express_bench/](apps/express_bench/) | Express 5.3.0 app. Node cluster: 1 primary + 8 workers. |
| [apps/phoenix_bench/](apps/phoenix_bench/) | Phoenix 1.8.19 app on Bandit 1.16.0, built as a production release. |
| [apps/rails_bench/](apps/rails_bench/) | Rails 8.1.4.1 app, production Puma cluster: 8 workers × 4 threads. |
| [apps/rust_bench/](apps/rust_bench/) | Rust/Axum 0.8.9 app on Tokio/Hyper, release binary. |
| [apps/next_bench/](apps/next_bench/) | Next.js 16.5.3 app; App Router route handlers, `force-dynamic`, production server. |
| [apps/go_bench/](apps/go_bench/) | Go 1.27.5 app using only the `net/http` standard library. |
| [results/latest.json](results/latest.json) | Host/configuration metadata and every measured run (with raw output path). |
| [results/summary.csv](results/summary.csv) | Aggregated medians for every framework, endpoint and concurrency. |
| [results/raw/](results/raw/) | Full `oha` JSON output for every measured run, grouped by round. |
| [report/index.html](report/index.html) | Self-contained static visual report (no scripts or network requests; CSS-only entrance animations with a `prefers-reduced-motion` fallback). |

## Build the seven apps

Clone [vampiric-web](https://github.com/maplepreneur/vampiric-web) alongside this checkout. For the measured probe use revision `2cc704e`. Run these from the `vampiric.dev` repository root with Blood 0.0.24, Node.js 26, Elixir/OTP 29, Ruby 4.0, Rust 1.100, Go 1.27.5 and `oha` 1.17 on `PATH`.

```sh
# Vampiric (from the framework workspace; adds no dependencies)
cd ../vampiric-web/framework
blood build --release http_bench.main -o ../../vampiric.dev/benchmarks/http/apps/vampiric_bench/vampiric_bench
cd ../../vampiric.dev

# Express
cd benchmarks/http/apps/express_bench
npm ci --omit=dev
cd ../../../..

# Phoenix
cd benchmarks/http/apps/phoenix_bench
MIX_ENV=prod mix deps.get
MIX_ENV=prod mix release --overwrite
cd ../../../..

# Rails
cd benchmarks/http/apps/rails_bench
bundle install
cd ../../../..

# Rust/Axum
cargo build --release --manifest-path benchmarks/http/apps/rust_bench/Cargo.toml

# Next.js
cd benchmarks/http/apps/next_bench
npm ci --omit=dev
npm run build
cd ../../../..

# Go
cd benchmarks/http/apps/go_bench
go build -trimpath -o go_bench .
cd ../../../..

# Load generator (if missing)
cargo install oha --locked
```

## Run

```sh
cd benchmarks/http/harness
blood check
blood lint
blood test
blood run
```

The full run takes about fifteen minutes on a quiet machine (longer on a busy shared host): 3 rounds × 7 frameworks × 2 endpoints × 5 concurrency levels × 4 s, plus warmup and server startup. It overwrites `results/latest.json`, `results/summary.csv`, `results/raw/round-{1,2,3}/`, `results/logs/` and `report/index.html`. The preview PNG is rendered separately (see below). A full dispatch run writes `results/dispatch/logs/` so the main comparison's server logs are not overwritten.

Useful variants:

```sh
# Quick end-to-end smoke run (1 round, 1 s per cell). Writes to tmp/smoke/comparison.
blood run -- --smoke

# Rebuild the report and CSV from results/latest.json without running servers.
blood run -- --report-only
```

### Verify saved results

Run these commands in `benchmarks/http/harness` with Blood 0.0.24. They read
the committed data without starting servers, load generators or language
runtimes for the other stacks. Each prints one line on success.

```sh
blood run -- --verify
blood run -- --dispatch --verify
```

Before timing, the harness also checks Vampiric's `stdout` ready event: the
`vampiric` row requires `"reactors":6` and rejects `"workers":`, so a stale
probe binary that ignores `--reactors` and starts the offload pool is refused
instead of being benchmarked under the wrong label. Rebuild the Vampiric probe
whenever its source changes; the harness launches the existing binary and
never compiles during a run.

The verifier requires the full three-round plan. It reconstructs the order
of frameworks, endpoints and client counts, checks the recorded framework
metadata against the harness descriptions and each Vampiric round's ready
log under `results/logs/` against reactor mode, then checks each recorded path and timing against
its raw oha file. Every response must be a 200. Counts, body byte totals,
rates, latency and regenerated CSV medians must agree. A smoke run, missing
cell, wrong server mode or inconsistent measurement results in a nonzero
exit status. The command leaves the report and observations untouched.
It checks internal consistency. Reproducing the host conditions and checking
the contents of response bodies still require running the servers.

### Isolate the cost of dispatch

Build the Vampiric release binary once. From `benchmarks/http/harness/`,
run `blood run -- --dispatch`. This needs only Vampiric, `taskset` and `oha`.
The runner rotates the order of three modes on port 4101 over three rounds.

| Mode | Command arguments | What changes |
| --- | --- | --- |
| `offload` | `--workers 8 --max-in-flight 256` | One listener hands each request to the worker pool. |
| `single` | `--reactors 1` | The listener runs the same handlers directly. |
| `vampiric` | `--reactors 6` | Six independent listeners run those handlers. |

All modes use the same CPU sets, warmups, clients, durations and response
checks as the main comparison. The output goes to `results/dispatch/` so the
seven-server data and report remain intact. `--dispatch --report-only`
rebuilds only the dispatch CSV. Adding `--smoke` uses a separate directory
under `tmp/smoke/`. The main comparison check writes to `comparison/`, including
its own `index.html`. The three-mode check writes to `dispatch/`. Add
`--report-only` to rebuild from those temporary files. Neither smoke check
changes the published data, logs or report.

To render the preview image from the generated report, with Chromium on `PATH`:

```sh
cd ..
chromium --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --virtual-time-budget=4000 \
  --user-data-dir=/tmp/chrome-httpbench --window-size=1440,4800 \
  --screenshot=report/overview.png \
  "file://$PWD/report/index.html"

# Or capture the full page after entrance animations settle (via ChromeDriver/CDP);
# use --virtual-time-budget so bar and line animations reach their final state.
```

### Shared-host isolation

The harness pins the server and load generator with `taskset`: servers on logical CPUs `0-3,12-15` (the four fast physical cores plus SMT) and `oha` on `4-11,16-23` (the remaining eight physical cores plus SMT). Each server gets the same 8 logical CPUs.

When other builds or agents share the machine, launch the full run in a sibling user scope with a higher CPU weight so it is not preempted unevenly. The harness records its cgroup `cpu.weight` in `results/latest.json` and the report. On the recorded run the invocation was:

```sh
systemd-run --user --scope \
  --slice=app-t3code-agents-<id>.slice \
  -p CPUWeight=5000 -- \
  bash -lc 'cd <checkout>/benchmarks/http/harness && blood run'
```

(The exact slice name is host-specific; discover it from `/proc/self/cgroup`. Default weight is 100.) Recorded load averages are still shown in the report because other work continues elsewhere on the host.

## Method

- **Contract gate.** Before timing, the harness sends real HTTP/1.1 requests over loopback and asserts status 200, exact body bytes and matching content type for both endpoints, plus 404 for `/missing`. Chunked transfer encoding is decoded before bodies are compared. A mismatch aborts the run before any cells are recorded.
- **Server lifecycle.** Every framework/round cell gets a fresh server process. Readiness is polled with the same HTTP check; boot time is measured separately from request handling.
- **Warmup.** Each server warms both endpoints for 1 s at 50 connections before measuring.
- **Sweep.** For each endpoint the harness measures 10, 25, 50, 100 and 200 concurrent keep-alive connections for 4 s each.
- **`oha` options.** `--no-tui --output-format json -w -z 4s -c <c> --worker-threads 16 -t 10s --connect-timeout 2s`. `-w` lets in-flight requests finish so deadline aborts are not counted as server failures. Every raw JSON file is kept under `results/raw/`.
- **Aggregation.** Each cell in the report is the median of the three rounds for throughput and p50/p95/p99 latency. Failure counts are summed. Order is rotated by round and endpoint order alternates, so host drift does not consistently favour one framework.
- **Isolation.** The same response contract, host, client, CPU budgets, warmup, run length and process-per-round procedure apply to all seven servers.

### What each implementation does

| | Vampiric | Express | Phoenix | Rails | Axum (Rust) | Next.js | Go |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Runtime | Blood 0.0.24 native release | Node.js 26.13.1 | Elixir 1.20.5 / OTP 29 JIT | Ruby 4.0.10 | Rust 1.100.0, Tokio 1.55.0 multi-thread | Node.js 26.13.1 | Go 1.27.5 |
| Framework / server | `vamp_server` + `vamp_web` 0.0.1 | Express 5.3.0 | Phoenix 1.8.19, Bandit 1.16.0 | Rails 8.1.4.1, Puma 8.2.1 | Axum 0.8.9, Hyper 1.13.1 | Next.js 16.5.3, React 19.3.1 | `net/http` standard library only |
| Parallelism | 6 listener tasks, 256 connections per listener | cluster: 8 workers | release node with `+S 8:8` | cluster: 8 workers × 4 threads | 1 server; Tokio worker threads | 1 production server process (`next start`) | 1 server; goroutines bounded by GOMAXPROCS threads |
| JSON handler | typed struct + `http.Response.json` | `res.json({ message })` | `Phoenix.Controller.json` (Jason) | `render json:` (ActiveSupport) | `Json(Greeting)` (serde) | `Response.json({ message })` route handler | writes constant JSON bytes |
| HTML handler | `html"..."` literal | constant string via `res.type("html").send` | HEEx template via `BenchHTML` | ERB template | `Html(HTML)` constant | `new Response(HTML)` route handler | writes constant HTML bytes |
| Production/logging | release binary, no per-request logs | `NODE_ENV=production`, ETag and `X-Powered-By` disabled | no per-request logs, loopback HTTP, force SSL disabled | `RAILS_ENV=production`, logger to null, force SSL disabled | `cargo build --release`, no per-request logs | `next build` + `next start`, `force-dynamic` handlers, `poweredByHeader` and compression disabled | `go build -trimpath`, no per-request logs |
| Pipeline/middleware | router + inline handlers | Express default stack | router accepts pipeline; endpoint request id, telemetry, parsers, method override, head | Rails default production stack | Axum router | Next.js production server and App Router routing | `http.ServeMux` patterns (`GET /json`, `GET /html`) |

The [Vampiric probe](https://github.com/maplepreneur/vampiric-web/blob/main/framework/probes/http_bench/README.md) runs short
handlers directly on six Blood reactors sharing one loopback port. Linux
distributes new sockets, so a keep-alive connection stays on one reactor.
The sweep peaks at 200 clients, below even one listener's connection limit.
The original `--workers 8 --max-in-flight 256` configuration remains available
as a control. Generated database apps still offload blocking actions.

Deliberate reductions: no sessions, CSRF, cookies, static file serving, asset pipeline or error-page rendering on the timed paths. Rails and Phoenix still serialize JSON and render a template per request, and Axum serializes JSON per request; Express and Go send constant bodies; Vampiric sends compile-time constant HTML and typed JSON; Next.js route handlers run per request (`force-dynamic`, so they are not prerendered or cached), its production server answers them with chunked transfer encoding (decoded by `oha` and by the harness contract probe before bodies are compared), and response compression is disabled in its config so the timed bodies are the same bytes as every other stack.

## Caveats

- **Shared host, exploratory tier.** Other builds/tests were running during the recorded run. CPU pinning and cgroup weight reduce but do not eliminate interference. Treat small gaps as noise and rerun on a quiet machine before publishing rankings.
- **No state or I/O.** No database, cache, network RTT or larger payloads. These numbers do not predict full-application throughput.
- **Saturation is not free.** Higher concurrency raises throughput for some stacks and only raises latency for others. Read requests/s together with p95/p99 latency and failure counts.
- **Framework defaults differ.** Each stack uses its normal production middleware and templating path with only the obvious benchmark reductions listed above. It is not a pure language shootout. Next.js runs as the single process its production server provides by default, so its handlers do not fan out across the server CPUs the way the Express and Puma clusters do; Go is measured through its standard library rather than a third-party framework such as Gin.
- **`oha` at low concurrency.** Small concurrency cells are sensitive to client scheduling and host noise; the 10-connection cell is the lightest load reported, not a single-connection micro-latency test.

## Reproduce from scratch

`framework/workspace.blood` includes `probes/http_bench`; the probe has no third-party package dependencies and reuses the pinned `http`, `vamp_web` and `vamp_server` packages. The external apps pin their versions in `package-lock.json` (Express and Next.js), `mix.lock`, `Gemfile.lock`, `Cargo.lock` (Rust/Axum; the Go app has no third-party dependencies). The harness itself is pure Blood plus `taskset` and `oha`.
