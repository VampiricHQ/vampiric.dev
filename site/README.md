# Vampiric site

[Open the Cloudflare preview](https://vampiric-web.voxel-north-technologies-inc.workers.dev/) · [Docs](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/) · [Why Blood?](https://vampiric-web.voxel-north-technologies-inc.workers.dev/why-blood/) · [Benchmarks](https://vampiric-web.voxel-north-technologies-inc.workers.dev/benchmarks/)

This site is a [Vampiric Web](https://github.com/VampiricHQ/web) static application. Install Blood 0.0.24 and [Vamp CLI v0.0.4](https://github.com/VampiricHQ/cli/releases/tag/v0.0.4) separately. Verify the Linux x64 archive against `SHA256SUMS`, extract it into an empty directory and run `./bin/vamp install` there once, including when upgrading from 0.0.2. Put `~/.local/bin` on your `PATH`. To build the toolkit yourself, follow the [CLI source guide](https://github.com/VampiricHQ/cli#build-from-source).

The website builds offline with its included assets. Start in this repository’s root.

```sh
vamp version
cd site/ecosystem
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
vamp build --release
```

### Preview the local build

From `site/ecosystem/`, run

```sh
vamp preview
```

Open <http://127.0.0.1:8000/>. To use another port, run `vamp preview --port 8080`. Leave the preview running while you rebuild in another terminal, then refresh the page. Press Ctrl+C to stop.

If `vamp help preview` reports an unknown command, run `vamp version` and check that the v0.0.4 installation is first on your `PATH`.

### How the build works

The CLI compiles [the directory exporter](ecosystem/config/static.blood). The [Blood views](ecosystem/app/views/) share navigation, layout and metadata. Every HTML document, including the standalone demo, benchmark reports, extension guides and 404 page, has a named Vampiric Web GET route. [The page registry](ecosystem/app/views/pages.blood) calls `vamp_web.static_pages` to validate the complete route set and choose output paths. The CLI checks the staging directory and publishes `site/ecosystem/dist/`. Keep the ownership receipt in `tmp/` with the output. Move an edited or untracked `dist/` aside before rebuilding.

Use the same `register_page` helper for new pages and update [the route coverage test](ecosystem/static_pages_tests.blood). A directory URL like `/docs/` emits `docs/index.html`. A document such as `/404.html` keeps its filename. If two routes produce the same file, generation fails before writing any HTML. The separate `blood run` entry uses the same planner for an extension directory preview in `_site/`. See the [vendored code notes](ecosystem/vendor/) to refresh the framework.

## Edit a page

The [homepage](pages/home.html) compares the two modes. Keep the commands in sync with the [starter comparison](pages/modes.html), [server and API tutorial](pages/conventions.html), [static guide](pages/static.html) and [CLI reference](pages/cli.html). The [folder tour](pages/structure.html) and [Web walkthrough](pages/web.html) use the same SQLite Notebook scaffold as the server tutorial. Check the examples in disposable projects. Run the visibility test before and after changing the reader rule, then run `vamp ci` in Notebook.

For Coast, check both the native route `/walks` and the exported file `dist/walks/index.html`. The presence of `config/static.blood` selects the static build target. Move that file aside to try the server package and restore it before building static files again.

The [Studio walkthrough](pages/hemocortex.html) and the optional `vamp new field_notes --static --hemocortex --no-wasm` blog starter use the [installed CLI](https://github.com/VampiricHQ/cli#install-for-your-user). The blog exporter reads published posts, covers and gallery images from the local project database. With Studio open, pass its live address to `vamp build --release --database`. Blog routes exist at build time only. Use the fixed-page Coast starter for the server mode exercise. This website builds from local files and does not require Studio or a database.

Edit fragments in [pages](pages/) and route registrations in [site.blood](ecosystem/app/views/site.blood). The [doctrine](pages/doctrine.html) describes our defaults. Documentation navigation is defined in [guides.blood](ecosystem/app/views/guides.blood). The comparison reads [WHY-BLOOD.md](../WHY-BLOOD.md) and the effects example. The demo uses [demo/index.html](../demo/index.html). To add an extension, follow the [contribution guide](ecosystem/README.md). Directory entries and guides are rendered from [catalog.json](ecosystem/catalog.json).

The dated benchmark sections in [the report](../benchmarks/http/report/sections.html) preserve the published charts and tables. The build verifies the two data files by digest before publishing. Refresh the report, sections, homepage figures and digests together after a new measurement. The [icon release](../brand/library/releases/) includes the offline picker and npm tarball. The Blood exporter checks paths and CRCs and extracts the public subset. The historical Python renderer and asset preparation tools are outside the website build.

### Static build benchmarks

The [static guide](pages/static.html) shows the [built-in renderer](../benchmarks/static/BUILTIN.md) at 252 and 1,002 pages. These measurements use a development preview of the renderer shipped in v0.0.4. The [earlier comparisons](../benchmarks/static/README.md) compile a project exporter on the first build. The [chart code](ecosystem/app/views/static_comparison.blood) validates the rotation and calculates medians from the same CSV files it publishes in `/benchmarks/results/`.

### Database benchmarks

Open `/benchmarks/databases/` in a local build to compare Nightwire, Coven and Fangmates. Each action has a static page. The radio buttons select median, p95, p99 and, for full runs, peak memory. The recovery tab covers 18 smaller crash checks. No database or running demo is required to read the report.

The [Blood exporter](ecosystem/app/views/database_report.blood) checks the digests of the reports, raw attempts and generated CSV files. To update the site, first replay the [Nightwire](../benchmarks/database/results/writer-v1/) and [community](../benchmarks/database/results/communities-v1/) archives following their verification commands. Commit the evidence, then update the source revision and digests together. Run the site tests and rebuild. Retain exclusions in both downloads. A fixed load of ten actions per second cannot establish maximum throughput.

The recovery page uses the [current three app revisions](../benchmarks/database/results/qualification-v2/). The exporter checks all 18 attempt files against the digest from `--verify-profiles`, then checks the expected and observed inventories and their three shared JSONL exports. The timing pages retain the older builds that produced those measurements.

### Capacity study

The [publication selection](ecosystem/app/views/campaign_data.blood) is empty while the [isolated measurements](../benchmarks/database/host/CAMPAIGN.md) are pending. This keeps the site on the existing fixed-load report. Selecting a reviewed run adds 117 static pages under `/benchmarks/databases/capacity/`. They cover three apps, three budgets, three loads and every action, including a whole-app view. No database, script or hosted demo is needed to switch views.

1. Follow the [bundle procedure](../benchmarks/database/host/BUNDLE.md) with the recorded driver. Replay the received bundle against the independent journal digest. Review all failures, the raw observations and the build notes. Commit the public bundle under `benchmarks/database/results/<archive>/` before changing the site.
2. Record `sha256sum report/manifest.json report/results.json report/summary.csv` inside the verified bundle. In `study_source()`, return `.Some(StudySource { ... })` with `archive` set to that directory name, `revision` to the full evidence commit and `manifest`, `results` and `csv` to those three digests. The exporter checks all three files and the protocol, schedule and matrix. It depends on the prior bundle replay for verification of raw samples.
3. Run the [site checks](#vampiric-site) and inspect each app. Trace a P95 value through `cases[].loads[].metrics.p95_ns` and the six corresponding `windows[].receipt` entries. Find each raw file by sequence in `manifest.json`. Whole-app capacity uses successful actions in the lower-load windows divided by 60. For an action use `loads[].actions`. The table shows the median and range. Only equal-load pages show latency and memory ratios. Missing cases suppress comparisons.
4. In a disposable checkout, change a byte in one copy of the CSV. Require `vamp build --release` to fail and leave the previous `dist/` intact. Restore the input and rebuild. Check keyboard navigation and narrow screens before requesting deployment approval.

Keep the previous publication commit. To roll back, build that checkout again, verify the original download digests and use the [deployment procedure](#deploy) after approval. Keep earlier public evidence available. A passing export never changes the framework default.

## Code examples

For Blood examples, put HTML-escaped source inside `<code data-lang="blood">…</code>`. Use the same marker for an inline expression or wrap it in `<pre>` for a full listing. The final Blood build adds [Blood Highlight](https://github.com/VampiricHQ/blood_highlight) spans to the static HTML, so colours work with JavaScript disabled. Rebuild the site after changing the highlighter. The site ships a [vendored copy](ecosystem/vendor/) for offline builds.

Use `data-lang="shell"`, `html`, `js`, `css`, or `output` for the other examples. These use the browser highlighter, including the live icon picker. Set `data-lang="text"` for prose. Copy buttons read the original text.

## Live application links

The [examples](pages/examples.html) point to source and restart tutorials. The static Worker serves the instructions. Each interactive application needs a separate native process and persistent storage. The [local HTTPS rehearsal](https://github.com/VampiricHQ/hemocortex/blob/3f64ba44f7ec7ef4b5711fb78904fe44aa90a6a2/spec/integration.md#local-https-release-rehearsal) covers all six application and database modes and links to the deployment guides.

The demos are self-run. Link to each public repository's `#run-locally` section. Keep the site static and the apps, database files and browser sessions on the reader’s machine. The in-page walkthroughs still use the tested source revisions.

## Deploy

The preview uses the static-assets Worker named `vampiric-web`. The production domains are managed separately. Run the deployment from a staging directory named `vampiric-web` so the CLI targets the existing Worker. Check the signed-in account and the Worker name before uploading.

```sh
cf whoami
(cd site/ecosystem && blood test --frozen --engine native && vamp build --release)
stage=$(mktemp -d)/vampiric-web
mkdir "$stage"
cp -R site/ecosystem/dist "$stage/_site"
diff -qr site/ecosystem/dist "$stage/_site"
cp site/deploy/worker.config.json "$stage/"
cd "$stage"
cf deploy _site --dry-run
cp worker.config.json .cloudflare/output/v1/workers/default/worker.config.json
cf deploy --prebuilt --dry-run
cf deploy --prebuilt
```

The staged directory contains only public files. The existing optional checker can be run from a scratch checkout with that directory as `_site/` and `tools/check_site.py` alongside. This is a manual upload. A Git push by itself does not deploy the preview.

## Artwork

[The castle](art/castle.png) is drawn on a 520 × 320 grid. Regenerate it with `uv run site/art/castle.py`. The [headline](art/headline.svg) uses a local installation of Dank Mono. Run `rsvg-convert -w 2040 site/art/headline.svg -o site/art/headline.png` after editing. The site serves the rendered headline and wordmark. Other text uses Dank Mono where installed and falls back to a system monospace. Keep font binaries out of the repository.

## Refresh the Team page

Add core members as articles in [team.html](pages/team.html), each with a title and an SVG in `site/assets/`. On pushes to `main`, each repository runs the [shared workflow](../.github/workflows/team.yml) and writes only its own `leaderboard.json` to a separate `leaderboard` branch. Land the website workflow first, then the caller in `vampiric-web`. Both repositories need GitHub Actions enabled and the workflow must be able to write that branch. No cross-repository write token is needed. Use **Run workflow** on `main` in either repository to refresh its feed manually.

Once the Team page is deployed, it combines both public feeds on page load. GitHub can cache updates for several minutes. If either feed is unavailable, or JavaScript is disabled, the saved snapshot stays visible. To update that fallback, run `python tools/team.py` from the repository root with both full checkouts on the branches you want to credit. Commit [credits.html](pages/credits.html) and new GitHub avatar PNGs. Builds use these saved files offline. The script downloads missing avatars only. The workflow resolves unfamiliar emails via GitHub commit metadata. If GitHub cannot identify an author, confirm their username in `HANDLES` and rerun the affected workflow. For local refreshes, map unrecognized authors in `HANDLES` and save a PNG manually if GitHub serves another format.

The contributor list uses non-merge commit authors from both repositories, including documentation contributors. Rankings sum Git additions by author date for source files in the website’s `site/` and the framework’s `framework/`. This avoids counting the website twice after it moved. Daily bars share a scale across active days.

## Update Web

Run `vamp web update --dry-run` from `site/ecosystem/` to review the [pinned framework modules](ecosystem/vamp-web.lock.json), then `vamp web update`. Use `--offline` to select the installed runtime. Repeat the tests and static build before publication. The Worker config uses the generated 404 page for missing paths.
