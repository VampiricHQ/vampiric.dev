# Why Blood?

We want the first ten minutes of Rails in a language that compiles to a native executable. Generate a form, save a post and run a test. Then rename a field. Could the compiler point to the exact view that still uses the old name?

[Blood](https://blood-lang.org/) gives us an unusual combination. It can generate a router and a typed client from one service declaration. It also checks which services a function needs, right down to the clock. A framework could use the same information to make an app easy to start and safer to change. The language is young enough that we can help shape how people build web apps in it.

**We’d keep production apps on Rails today.** Vampiric Web is an open-source experiment. [Blood 0.0.24](https://github.com/anomalyco/blood/releases/tag/v0.0.24) is early pre-alpha, and upgrades can break existing code before 1.0. The [security policy](https://github.com/anomalyco/blood/blob/v0.0.24/.github/SECURITY.md) documents gaps in the ownership checker and warns against production use of Blood’s unaudited cryptography and TLS.

## A clock in a request test

Imagine a post scheduled for noon. A request at 11:59 should return 404. At noon the same URL should show the post. With [typed effects](https://github.com/anomalyco/blood/blob/v0.0.24/docs/guide/effects.md), a handler can declare that it needs a clock and a database. A test can supply a fixed time and a fresh in-memory database. If a helper later starts sending email, the compiler asks its callers to supply that service or pass the requirement along.

[Run our small example](examples/effects/main.blood) with Blood 0.0.24. It demonstrates the same idea with files. The function declares its dependency with `needs`. The test uses `provide` to give it an empty file system, then checks a draft and a published post without touching a real file.

```sh
cd examples/effects
blood test
```

The compiler checks that a service is available. [Our visibility tests](examples/visibility/main.blood) check the part only the author knows. A reader must never see a draft, even with a direct link.

## What Blood already ships

- **Requests.** The [HTTP package](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/http/README.md) includes HTTP/1.1 and HTTP/2 servers, routing, forms, cookies, server-sent events and WebSockets. Even a WebSocket handshake without TLS uses Blood’s unaudited cryptography.
- **Data.** [SQL](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/sql/README.md) supports SQLite and PostgreSQL, typed rows, transactions and forward-only migrations. Blood also has a [Redis client](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/redis/README.md).
- **Pages and APIs.** The [HTML package](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/html/README.md) provides templates with context-aware escaping. Blood’s [package guide](https://github.com/anomalyco/blood/blob/v0.0.24/pkg/README.md) marks both HTML and Redis as early. [Compile-time code generation](https://blood-lang.org/#meta) handles JSON serialization and can derive a router and a typed Blood client from the same API.
- **Concurrent work and tests.** [Scoped tasks](https://github.com/anomalyco/blood/blob/v0.0.24/docs/guide/concurrency.md) can run in parallel and finish before their scope exits. The [toolchain](https://github.com/anomalyco/blood/tree/v0.0.24) supports incremental checks and can reuse test results when inputs haven’t changed.

## What each language brings

| Language | Why you might choose it | What we want to try in Blood |
| --- | --- | --- |
| [Go](https://go.dev/doc/tutorial/add-a-test) | Small interfaces, explicit parameters, straightforward tests and a mature HTTP stack. | Keep deployment simple and supply a test clock for the whole request, even through several helper calls. |
| [Rust](https://doc.rust-lang.org/book/ch10-02-traits.html) | Ownership, traits and mature tooling give precise control over a native service. | Keep the native target and express dependencies with effects. See whether handlers need fewer generic parameters. |
| [Elixir](https://hexdocs.pm/elixir/Supervisor.html) | Phoenix and the BEAM excel at live connections, supervision and recovery from process failures. | Use scoped tasks for work within a request. Blood does not give us OTP supervision. |
| [JavaScript](https://nodejs.org/api/test.html) | One language across browser and server, a large package ecosystem and flexible test doubles. | Check server dependencies at compile time and share selected logic with the browser through WebAssembly. |
| [Python](https://docs.python.org/3/library/unittest.mock.html) | Django provides an admin, forms and an ORM. Patching a collaborator in a test can be quick. | Replace a declared service for a test without knowing which module imported it. |
| [Ruby](https://guides.rubyonrails.org/testing.html) | Rails has polished conventions, generators and helpers for testing time. | Keep that workflow and catch a missing service or a stale field in a typed view during the build. |
| [Java](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html) | Spring Boot offers constructor injection, extensive integrations and operational tools. | Try declaring dependencies on individual functions before introducing an application-wide container. |
| [PHP](https://laravel.com/docs/container) | Laravel combines a service container with productive application conventions and extensive hosting options. | Generate readable application files and have the compiler check that each service has a provider. |

## Why a framework?

Blood can tell us that `published` is a Boolean. Vampiric should make it obvious where to put the rule that decides who can read a post. Our first goal is to make the list and detail pages use that rule and generate a test that fails if either page ignores it.

We’re borrowing [Active Record’s naming conventions](https://guides.rubyonrails.org/active_record_basics.html) and [Rails scaffolding](https://guides.rubyonrails.org/command_line.html) for the files a developer edits. [Laravel’s Artisan](https://laravel.com/docs/artisan) is a model for the command line. We like [Go’s deployment model](https://go.dev/doc/tutorial/compile-install) and [Rust’s compile-time ownership checks](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html). The tradeoff for a Ruby developer is learning when to move or borrow a value. We’ll also have fewer ready-made integrations and browser tools.

We’ll render HTML on the server first. After a form submission, a [Hotwire-style update](https://turbo.hotwired.dev/handbook/streams) could replace just the affected row. [Phoenix LiveView](https://hexdocs.pm/phoenix_live_view/Phoenix.LiveView.html) is the inspiration for live changes across tabs. We’d only use [WebAssembly](https://github.com/anomalyco/blood/tree/v0.0.24) where sharing a piece of Blood code, such as a complex validation rule, justifies the browser download.

## What we still need to measure

Blood [compiles to native code without a garbage collector](https://github.com/anomalyco/blood/blob/v0.0.24/README.md). That could reduce memory use or latency, but a slow database query can still dominate a request. [Blood’s benchmarks](https://blood-lang.org/) measure individual workloads. We need to test a whole app before we can say it needs fewer servers.

Faster checks and clearer compiler errors might also save an AI agent time and retries. Explicit types may cost more tokens to write. We’ll measure accuracy, token use and time to a passing change on the same tasks.

[Parallel HTTP and realtime experiments](https://github.com/maplepreneur/vampiric-web/blob/main/roadmap/04-server.md) · [Metaprogramming plan](https://github.com/maplepreneur/vampiric-web/blob/main/roadmap/03-generation.md#g08-make-compile-time-generation-inspectable) · [Benchmark plan](BENCHMARKS.md) · [Proposed workflow](DESIGN.md)
