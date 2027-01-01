# Vampiric site

[Visit vampiric.dev](https://vampiric.dev/) · [Docs](https://vampiric.dev/docs/) · [Vamp CLI](https://vampiric.dev/cli/) · [Why Blood?](https://vampiric.dev/why-blood/) · [Benchmarks](https://vampiric.dev/benchmarks/)

This site is a [Vampiric Web](https://github.com/VampiricHQ/web) static application. Install Blood 0.0.24 and [Vamp CLI 0.0.19](https://github.com/VampiricHQ/cli/releases/tag/v0.0.19) separately to match the site's bundled Web runtime. To reproduce a deployment, use the archive and checksum pinned in the [deployment workflow](../.github/workflows/deploy.yml). The [manual installation guide](https://vampiric.dev/docs/#manual) covers the current CLI for new apps.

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

If `vamp help preview` reports an unknown command, run `vamp version` and check that your current installation is first on your `PATH`.

### How the build works

The CLI compiles [the directory exporter](ecosystem/config/static.blood). The [Blood pages](ecosystem/app/pages/) share navigation, layout and metadata. Every HTML document, including the standalone demo, benchmark reports, extension guides and 404 page, has a named Vampiric Web GET route. [The page registry](ecosystem/app/pages/pages.blood) calls `vamp_web.static_pages` to validate the complete route set and choose output paths. The CLI checks the staging directory and publishes `site/ecosystem/dist/`. Keep the ownership receipt in `tmp/` with the output. Move an edited or untracked `dist/` aside before rebuilding.

Use the same `register_page` helper for new pages and update [the route coverage test](ecosystem/static_pages_tests.blood). A directory URL like `/docs/` emits `docs/index.html`. A document such as `/404.html` keeps its filename. If two routes produce the same file, generation fails before writing any HTML. The separate `blood run` entry uses the same planner for an extension directory preview in `_site/`. The CLI keeps its [Vampiric Web copy](ecosystem/framework/vamp_web/) separate from the highlighter. See the [dependency notes](ecosystem/vendor/) for refresh instructions.

## Edit a page

The [roadmap](pages/roadmap.html) separates released tools, development work and installed platform tests. Keep its mobile section in sync with the [homepage](pages/home.html) and the [reader evidence](https://github.com/VampiricHQ/web/blob/main/framework/probes/connected/MOBILE.md). The [blog index](pages/blog.html) links to the [0.0.19 release notes](pages/web-0-0-19.html) and the [0.0.18 comparison with Blood Web](pages/web-0-0-18.html). Its examples are in the [delivery guide](pages/delivery.html). Add new posts to the index, register their URLs in the site pages and update the route coverage test.

The [Vamp CLI page](pages/cli-home.html) serves the [installer](install.sh) at `/cli/install.sh`. It reads the latest GitHub release’s `SHA256SUMS` and downloads the matching Linux x64 archive. Test with a temporary `HOME`. The [deployment workflow](../.github/workflows/deploy.yml) pins its own version and checksum.

The [homepage](pages/home.html) compares the two modes. Keep the commands in sync with the [starter comparison](pages/modes.html), [server and API tutorial](pages/conventions.html), [static guide](pages/static.html) and [CLI reference](pages/cli.html). The [folder tour](pages/structure.html) and [Web walkthrough](pages/web.html) use the same SQLite Notebook scaffold as the server tutorial. Check the examples in disposable projects. Run the visibility test before and after changing the reader rule, then run `vamp ci` in Notebook.

For Coast, check both the native route `/walks` and the exported file `dist/walks/index.html`. The presence of `config/static.blood` selects the static build target. Move that file aside to try the server package and restore it before building static files again.

The [Studio walkthrough](pages/hemocortex.html) and the `vamp new field_notes --yes` blog starter use the [installed CLI](https://vampiric.dev/cli/#install). The blog exporter reads published posts, covers and gallery images from the local project database. With Studio open, pass its live address to `vamp build --release --database`. Blog routes exist at build time only. Use the fixed-page Coast starter for the server mode exercise. This website builds from local files and does not require Studio or a database.

Edit fragments in [pages](pages/) and route registrations in [site.blood](ecosystem/app/pages/site.blood). The [doctrine](pages/doctrine.html) describes our defaults. Documentation navigation is defined in [guides.blood](ecosystem/app/pages/guides.blood). The comparison reads [WHY-BLOOD.md](../WHY-BLOOD.md) and the effects example. The demo uses [demo/index.html](../demo/index.html).

The [extension catalog](ecosystem/catalog.json) supplies the tagged releases, install instructions and optional Web trial results for [each guide](https://vampiric.dev/ecosystem/). To try [page transitions](https://vampiric.dev/ecosystem/transitions/) or [Vampiric Docs](https://vampiric.dev/ecosystem/docs/) in a fresh HTML app, use [Vamp CLI 0.0.24](https://github.com/VampiricHQ/cli/releases/tag/v0.0.24) with Blood 0.0.24. Follow the [contribution guide](ecosystem/README.md) to add or update a listing.

The dated benchmark sections in [the report](../benchmarks/http/report/sections.html) preserve the published charts and tables. The build verifies the two data files by digest before publishing. Refresh the report, sections, homepage figures and digests together after a new measurement. The [icon release](../brand/library/releases/) includes the offline picker and npm tarball. The Blood exporter checks paths and CRCs and extracts the public subset. The historical Python renderer and asset preparation tools are outside the website build.

### Static build benchmarks

The [static guide](pages/static.html) shows the [built-in renderer](../benchmarks/static/BUILTIN.md) at 252 and 1,002 pages. These measurements use a development preview of the renderer shipped in v0.0.5. The [earlier comparisons](../benchmarks/static/README.md) compile a project exporter on the first build. The [chart code](ecosystem/app/pages/static_comparison.blood) validates the rotation and calculates medians from the same CSV files it publishes in `/benchmarks/results/`.

### Database benchmarks

Open `/benchmarks/databases/` in a local build to compare Nightwire, Coven and Fangmates. Each action has a static page. The radio buttons select median, p95, p99 and, for full runs, peak memory. The recovery tab covers 18 smaller crash checks. No database or running demo is required to read the report.

The [Blood exporter](ecosystem/app/pages/database_report.blood) checks the digests of the reports, raw attempts and generated CSV files. To update the site, first replay the [Nightwire](../benchmarks/database/results/writer-v1/) and [community](../benchmarks/database/results/communities-v1/) archives following their verification commands. Commit the evidence, then update the source revision and digests together. Run the site tests and rebuild. Retain exclusions in both downloads. A fixed load of ten actions per second cannot establish maximum throughput.

The recovery page uses the [current three app revisions](../benchmarks/database/results/qualification-v2/). The exporter checks all 18 attempt files against the digest from `--verify-profiles`, then checks the expected and observed inventories and their three shared JSONL exports. The timing pages retain the older builds that produced those measurements.

### Capacity study

The [publication selection](ecosystem/app/pages/campaign_data.blood) is empty while the [isolated measurements](../benchmarks/database/host/CAMPAIGN.md) are pending. This keeps the site on the existing fixed-load report. Selecting a reviewed run adds 117 static pages under `/benchmarks/databases/capacity/`. They cover three apps, three budgets, three loads and every action, including a whole-app view. No database, script or hosted demo is needed to switch views.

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

Every push to `main`, including a merged pull request, runs [Deploy website](../.github/workflows/deploy.yml). GitHub Actions builds [vampiric.dev](https://vampiric.dev/), checks the deployment with a dry run, uploads a version to `vampiric-web` and switches traffic to it. It checks both the root and `www` addresses. Cloudflare manages the domain assignments separately.

To redeploy, run **Deploy website** on `main` in GitHub Actions. The workflow uses the repository variable `CLOUDFLARE_ACCOUNT_ID` and secret `CLOUDFLARE_API_TOKEN`. To roll back, restore the previous version in Cloudflare and revert the change on `main`.

## Artwork

The homepage features the Vampiric Web airship in [Nightliner](https://github.com/VampiricHQ/omarchy/blob/main/backgrounds/loops/16-nightliner.mp4). The CLI page uses [Terminal](https://github.com/VampiricHQ/omarchy/tree/158685b24824d7eea7316ee08d15f29b035326f2/backgrounds/loops). Both use 1440 × 810 versions of the Omarchy loops. The brand guide uses [The Archive from Hemocortex](https://github.com/VampiricHQ/hemocortex.com/tree/2a98af6ad9accf4b09eb0ac0b13eeeccea635fbf/public/brand/wallpaper). Each `@scene` pairs a silent MP4 with its WebP poster in `site/assets`. The player waits for a click when reduced motion or data saving is enabled.

[The castle](art/castle.png) is drawn on a 520 × 320 grid. Regenerate it with `uv run site/art/castle.py`. The [headline](art/headline.svg) uses a local installation of Dank Mono. Run `rsvg-convert -w 2040 site/art/headline.svg -o site/art/headline.png` after editing. The site uses an [animated SVG wordmark](../brand/logo/wordmark-on-dark-animated.svg) with outlined lettering. Run `blood run tools/art.blood` at the checkout root to refresh the Web exports and guides. Other text uses Dank Mono where installed and falls back to a system monospace. Keep font binaries out of the repository.

## Refresh the Team page

Add core members as articles in [team.html](pages/team.html), each with a title and an SVG in `site/assets/`. On pushes to `main`, each repository runs the [shared workflow](../.github/workflows/team.yml) and writes only its own `leaderboard.json` to a separate `leaderboard` branch. Land the website workflow first, then the caller in `vampiric-web`. Both repositories need GitHub Actions enabled and the workflow must be able to write that branch. No cross-repository write token is needed. Use **Run workflow** on `main` in either repository to refresh its feed manually.

Once the Team page is deployed, it combines both public feeds on page load. GitHub can cache updates for several minutes. If either feed is unavailable, or JavaScript is disabled, the saved snapshot stays visible. To update that fallback, run `python tools/team.py` from the repository root with both full checkouts on the branches you want to credit. Commit [credits.html](pages/credits.html) and new GitHub avatar PNGs. Builds use these saved files offline. The script downloads missing avatars only. The workflow resolves unfamiliar emails via GitHub commit metadata. If GitHub cannot identify an author, confirm their username in `HANDLES` and rerun the affected workflow. For local refreshes, map unrecognized authors in `HANDLES` and save a PNG manually if GitHub serves another format.

The contributor list uses non-merge commit authors from both repositories, including documentation contributors. Rankings sum Git additions by author date for source files in the website’s `site/` and the framework’s `framework/`. This avoids counting the website twice after it moved. Daily bars share a scale across active days.

## Update Web

Run `vamp web update --dry-run` from `site/ecosystem/` to review the [pinned framework modules](ecosystem/vamp-web.lock.json), then `vamp web update`. Use `--offline` to select the installed runtime. Repeat the tests and static build before publication. The Worker config uses the generated 404 page for missing paths.
