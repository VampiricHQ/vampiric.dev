# [<img src="brand/logo/mark-animated.svg" width="44" alt=""> vampiric.dev](https://vampiric.dev/)

Website, offline demo and benchmark experiments for [Vampiric Web](https://github.com/VampiricHQ/web), the web framework for Blood.

[Server mode](site/pages/conventions.html) compiles a native application for full-stack pages and JSON APIs. [Static mode](site/pages/static.html) compiles a native exporter that renders public pages at build time. This site uses static mode. Run `vamp build --release` in `site/ecosystem/` to produce `dist/`. See the [build guide](site/README.md) for checks and deployment.

## Building with Vamp CLI

<img src="brand/library/marks/vampiric-cli.svg" width="56" alt="">

[Vamp CLI](https://vampiric.dev/cli/) is a separate toolkit for Blood and Vampiric projects. Its goal is to be the [Vite+](https://viteplus.dev/guide/) of the Blood ecosystem. Today it creates, tests and builds Web apps, including this site. Blood version management and Cloud deployment are [planned](https://github.com/VampiricHQ/cli/blob/main/ROADMAP.md).

Install the latest release on Linux x86-64 with one command.

```sh
curl -fsSL https://vampiric.dev/cli/install.sh | bash
```

[Installation guide](https://vampiric.dev/cli/#install) · [Download Vamp CLI v0.0.14](https://github.com/VampiricHQ/cli/releases/tag/v0.0.14) · [Build the CLI from source](https://github.com/VampiricHQ/cli#build-from-source)

## Learn Vampiric Web

The [getting started guide](site/pages/start.html) covers installation and the project wizard. The [site build](site/README.md) renders these guides in `site/ecosystem/dist/docs/`.

- [SSG or server?](site/pages/modes.html) Choose between static files, a full-stack server and a standalone API.
- [Project structure](site/pages/structure.html) Follow a post through Pages, Actions and Data, find your development database and [upgrade an older app](https://vampiric.dev/docs/structure/#upgrade).
- [Build a static site](site/pages/static.html) Add a page to Coast or publish a blog from Studio.
- [Build a server](site/pages/conventions.html) Create Notebook, then [follow a post through Web](site/pages/web.html) and test publication and withdrawal across HTML and JSON.
- [CLI command reference](https://vampiric.dev/docs/cli/) Look up generators, database commands, tests, asset builds, releases and updates.

## Explore the website

- [Browse and install Vampiric Icons](https://vampiric.dev/icons/) or [review the roadmap](https://vampiric.dev/roadmap/).
- [Explore the benchmarks](https://vampiric.dev/benchmarks/) or [read the measured results](BENCHMARKS.md).
- Run [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally), [Coven](https://github.com/VampiricHQ/coven#run-locally) or [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally) on your own machine. Try [Hemocortex](https://github.com/VampiricHQ/hemocortex) embedded or as a local server, then explore the [database comparison](benchmarks/database/).
- [Reproduce the HTTP sweep](benchmarks/http/README.md) with the seven server implementations and the Blood harness.
- [Build and deploy the site](site/README.md) or [open the offline demo](demo/README.md).
- [Explore the extension catalog](site/ecosystem/catalog.json), [submit an extension](site/ecosystem/README.md) or [use the agent skill](skills/vampiric-extension/SKILL.md).
- [Review the search experiment](benchmarks/search/README.md).

## Measure static builds

The [built-in Studio renderer](benchmarks/static/BUILTIN.md) first shipped with Vamp CLI v0.0.5.
The charts at `/docs/static/#builtin` use a development preview to publish
[252 pages](benchmarks/static/builtin.csv) and [1,002 pages](benchmarks/static/builtin-1000.csv)
from Hemocortex or JSON. The renderer was compiled when the CLI was built.

The [original comparison](benchmarks/static/README.md) at `/docs/static/#timings`
uses [75 measurements of CLI 0.0.3 and four other generators](benchmarks/static/generators.csv).
The [earlier exporter experiment](benchmarks/static/README.md#compare-json-and-studio)
at `/docs/static/#matched` uses [108 additional timings](benchmarks/static/matched.csv).
Both studies include native compilation on the first build. The site calculates
the medians from each CSV and publishes the raw timings.

## Verify the saved runs

Use Blood 0.0.24. These checks work without installing the comparison servers.

```sh
cd benchmarks/http/harness
blood check
blood lint
blood test
blood run -- --verify
blood run -- --dispatch --verify
```

## Source

The initial import includes the December 27 six-reactor rerun. Earlier history is in [vampiric-web at 2cc704e](https://github.com/VampiricHQ/web/tree/2cc704e). The site uses copies of the Blood example sources and language comparison so a standalone checkout builds offline. Refresh those inputs from the framework when they change.
