# Vampiric site

[Open the Cloudflare preview](https://vampiric-web.voxel-north-technologies-inc.workers.dev/) · [Docs](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/) · [Why Blood?](https://vampiric-web.voxel-north-technologies-inc.workers.dev/why-blood/) · [Benchmarks](https://vampiric-web.voxel-north-technologies-inc.workers.dev/benchmarks/)

This site is a [Vampiric Web](https://github.com/VampiricHQ/web) static application. Install Blood 0.0.24 and [Vamp CLI](https://github.com/VampiricHQ/cli/releases/latest) separately. Keep the extracted CLI distribution together and add its `bin/` directory to your `PATH`. To build the toolkit yourself, follow the [CLI source guide](https://github.com/VampiricHQ/cli#build-from-source).

The website builds offline with its included assets. Start in this repository’s root.

```sh
vamp version
cd site/ecosystem
blood check --frozen
blood lint
blood test --engine native
vamp build --release
```

The CLI compiles [the export entry](ecosystem/config/static.blood). The [Blood views](ecosystem/app/views/) share navigation, layout and metadata across the site. The exporter writes into a staging directory, then Vampiric validates the tree and publishes `site/ecosystem/dist/`. Keep the ownership receipt in `tmp/` with the output. Move an edited or untracked `dist/` aside before rebuilding. The separate `blood run` entry is a quick preview of the directory in `_site/`, useful when contributing a single extension.

## Edit a page

Edit fragments in [pages](pages/) and route registrations in [site.blood](ecosystem/app/views/site.blood). The [doctrine](pages/doctrine.html) describes our defaults. Documentation navigation is defined in [guides.blood](ecosystem/app/views/guides.blood). The comparison reads [WHY-BLOOD.md](../WHY-BLOOD.md) and the effects example. The demo uses [demo/index.html](../demo/index.html). To add an extension, follow the [contribution guide](ecosystem/README.md). Directory entries and guides are rendered from [catalog.json](ecosystem/catalog.json).

The dated benchmark sections in [the report](../benchmarks/http/report/sections.html) preserve the published charts and tables. The build verifies the two data files by digest before publishing. Refresh the report, sections, homepage figures and digests together after a new measurement. The [icon release](../brand/library/releases/) includes the offline picker and npm tarball. The Blood exporter checks paths and CRCs and extracts the public subset. The historical Python renderer and asset preparation tools are outside the website build.

### Database benchmarks

Open `/benchmarks/databases/` in a local build to compare Nightwire, Coven and Fangmates. Each action has a static page. The radio buttons select median, p95, p99 and, for full runs, peak memory. The recovery tab covers 18 smaller crash checks. No database or running demo is required to read the report.

The [Blood exporter](ecosystem/app/views/database_report.blood) checks the digests of the reports, raw attempts and generated CSV files. To update the site, first replay the [Nightwire](../benchmarks/database/results/writer-v1/) and [community](../benchmarks/database/results/communities-v1/) archives following their verification commands. Commit the evidence, then update the source revision and digests together. Run the site tests and rebuild. Retain exclusions in both downloads. A fixed load of ten actions per second cannot establish maximum throughput.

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
(cd site/ecosystem && vamp build --release)
stage=$(mktemp -d)/vampiric-web
mkdir "$stage"
cp -R site/ecosystem/dist "$stage/_site"
cd "$stage"
cf deploy _site --dry-run
cat .cloudflare/output/v1/workers/default/worker.config.json
cf deploy _site
```

The staged directory contains only public files. The existing optional checker can be run from a scratch checkout with that directory as `_site/` and `tools/check_site.py` alongside. This is a manual upload. A Git push by itself does not deploy the preview.

## Artwork

[The castle](art/castle.png) is drawn on a 520 × 320 grid. Regenerate it with `uv run site/art/castle.py`. The [headline](art/headline.svg) uses a local installation of Dank Mono. Run `rsvg-convert -w 2040 site/art/headline.svg -o site/art/headline.png` after editing. The site serves the rendered headline and wordmark. Other text uses Dank Mono where installed and falls back to a system monospace. Keep font binaries out of the repository.

## Refresh the Team page

Add core members as articles in [team.html](pages/team.html), each with a title and an SVG in `site/assets/`. On pushes to `main`, each repository runs the [shared workflow](../.github/workflows/team.yml) and writes only its own `leaderboard.json` to a separate `leaderboard` branch. Land the website workflow first, then the caller in `vampiric-web`. Both repositories need GitHub Actions enabled and the workflow must be able to write that branch. No cross-repository write token is needed. Use **Run workflow** on `main` in either repository to refresh its feed manually.

Once the Team page is deployed, it combines both public feeds on page load. GitHub can cache updates for several minutes. If either feed is unavailable, or JavaScript is disabled, the saved snapshot stays visible. To update that fallback, run `python tools/team.py` from the repository root with both full checkouts on the branches you want to credit. Commit [credits.html](pages/credits.html) and new GitHub avatar PNGs. Builds use these saved files offline. The script downloads missing avatars only. The workflow resolves unfamiliar emails via GitHub commit metadata. If GitHub cannot identify an author, confirm their username in `HANDLES` and rerun the affected workflow. For local refreshes, map unrecognized authors in `HANDLES` and save a PNG manually if GitHub serves another format.

The contributor list uses non-merge commit authors from both repositories, including documentation contributors. Rankings sum Git additions by author date for source files in the website’s `site/` and the framework’s `framework/`. This avoids counting the website twice after it moved. Daily bars share a scale across active days.
