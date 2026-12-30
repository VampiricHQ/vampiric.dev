# Live database smoke checks

Run one private session through each of three Vampiric apps on SQLite, embedded Hemocortex and a separate Hemocortex server. The runner uses real loopback HTTP, reads form tokens and cookies, follows expected redirects and checks the visible state again after a clean restart. It uses only Blood 0.0.24 and the compiled examples.

These nine short journeys are exploratory. They use the apps’ built-in fictional data, sequential requests and ordinary host resources. They cannot establish comparative performance, power-loss durability or readiness for deployment. Keep them separate from the [scored protocol](../protocol.json).

## Prepare the applications

Use Linux x86-64 with Blood 0.0.24. Clone [Nightwire](https://github.com/maplepreneur/nightwire), [Coven](https://github.com/maplepreneur/coven) and [Fangmates](https://github.com/maplepreneur/fangmates) into separate directories. Run the matching commands from each checkout root. Use trusted local builds and leave their public asset directories in place.

**Nightwire**

```sh
mkdir -p tmp
blood build nightwire.main --release -o tmp/nightwire
blood build demo_db.main --release -o tmp/demo_db
```

**Coven**

```sh
mkdir -p tmp
blood build coven.main --release -o tmp/coven
blood build demo_db.main --release -o tmp/demo_db
```

**Fangmates**

```sh
mkdir -p tmp
blood build fangmates.main --release -o tmp/fangmates
blood build demo_db.main --release -o tmp/demo_db
```

## Run

From this directory, pass absolute checkout roots in the order Nightwire, Coven, Fangmates. Replace the three sample paths with your own.

```sh
blood check --frozen
blood lint
blood test --engine native
blood run -- /work/nightwire /work/coven /work/fangmates
```

Unit tests cover the parser, form selection, startup identity and percentile calculation. The last command performs the live checks. It starts and stops its own children, binds ephemeral loopback ports, prepares each database in a fresh temporary directory and removes that directory on exit. No existing application database is used. The app runs with two workers. The standalone database also stops and restarts on its original journal. Run this on a trusted local machine because other local clients may connect to that temporary listener.

| App | Checks before and after restart |
| --- | --- |
| Nightwire | The tie starts with story 7. Replaying Sol’s vote moves 42 to the front once. A comment and nested reply stay on the story. |
| Coven | Sol loses feed and direct access after Mira removes the friendship. The direct lookup returns 404. Ren retains access. |
| Fangmates | A single like never opens the chat. A reciprocal like opens it. Resending one note with the same nonce leaves a single copy. Ren cannot open the chat. |

The runner checks each child’s readiness announcement, HTTP `GET /ready` and the expected file signature. It checks the Hemocortex journal head exists. It relies on the example apps’ current HTML forms and HTTP/1.1 responses with no transfer encoding. It exercises private sessions without browser rendering, scripts or shared play.

## Read the output

Standard output contains CSV with one row per configuration in fixed order. Every successful row includes the HTTP request count and nearest-rank p50, p95 and p99 in nanoseconds. Each sample runs from before a new TCP connection to the completed response read. A form submission and the GET following its redirect are two requests. Expected 404 checks and after-restart reads count. Readiness probes, process startup, database preparation, parsing and shutdown are excluded. Small samples often put the upper percentiles at the maximum.

A failed case prints a diagnostic to standard error and a row with the number of validated requests so far and empty percentiles. Other cases still run. Exit status 0 means every selected case passed, 1 means a case failed and 2 indicates invalid arguments. The tool writes no result files.

## Add PostgreSQL

For a twelve-case run, supply an absolute directory containing `nightwire.json`, `coven.json` and `fangmates.json`. Each file must name a different disposable, empty database on PostgreSQL loopback. Use the format from each app’s `POSTGRES.md` and keep the directory private. The runner checks the pending migrations, prepares each database and restarts the app. It leaves the PostgreSQL data for inspection and does not restart the external PostgreSQL service. Use fresh databases for the next run.

```sh
blood run -- /work/nightwire /work/coven /work/fangmates --postgres /private/disposable-config
```

The additional cases rely on the apps’ explicit PostgreSQL boot path. Supplying a missing configuration or a database with applied migrations makes the corresponding case fail. The default nine cases remain self-contained.

The [twelve-case verification](https://github.com/maplepreneur/hemocortex/blob/main/spec/integration.md) records the exact app revisions and independent PostgreSQL counts. Finish rebuilding both executables in all three working directories before running these checks. A checkout update can leave the previous release binary in place.
