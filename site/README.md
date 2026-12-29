# Vampiric site

[Open the Cloudflare preview](https://vampiric-web.voxel-north-technologies-inc.workers.dev/) · [Docs](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/) · [Why Blood?](https://vampiric-web.voxel-north-technologies-inc.workers.dev/why-blood/) · [Benchmarks](https://vampiric-web.voxel-north-technologies-inc.workers.dev/benchmarks/)

The [Blood builder](ecosystem/main.blood) generates the Ecosystem directory and one guide per entry in [catalog.json](ecosystem/catalog.json). Follow the [extension contribution guide](ecosystem/README.md) to list a package.

From the repository root, build the directory offline with Blood 0.0.24.

```sh
(cd site/ecosystem && blood run)
```

Open `/ecosystem/` in the static output. A clean checkout uses the [standalone layout](ecosystem/layout.html). If the other site pages already exist in `_site/`, the Blood builder reuses their layout and adds Ecosystem to the main navigation.

## Other pages

Edit the other fragments in `site/pages/`. The original layout and page list are in [build.py](build.py). This separate legacy renderer uses Python 3.10+ and replaces `_site/`. For a combined build, run that renderer first and the Blood builder last. The language comparison is built from [WHY-BLOOD.md](../WHY-BLOOD.md). The example source, brand assets and journal demo come from snapshots of the framework repository in this checkout.

Serve the resulting `_site/` directory from the root of a local static web server (the site uses root-relative `/assets/...` URLs). Check the mobile menu, both post states, copy buttons, documentation links and demo. The benchmarks page renders its KPIs, interactive bar groups, SVG curves and tables from `benchmarks/http/results/summary.csv` and `latest.json` via `bench_data.py`, and copies the standalone report and CSV/JSON evidence under `_site/benchmarks/`. Its charts animate with CSS (radio-driven endpoint and concurrency switches need no scripts) and respect `prefers-reduced-motion`. The model leaderboard deliberately contains no results until matched live-model runs exist.

## Icon library and code examples

Run `python3 tools/check_site.py` after both build steps to check internal links, CSS references, archive contents and SVG structure.

The Python build reads the checked-in drawings in [brand/library](../brand/library/) without npm or a network connection. It builds the searchable picker on `/icons/` and `/brand/`, the stylesheet, the npm tarball and the ZIP including offline search. Keep the npm archive URL versioned and bump `VERSION` in [library.py](library.py) when changing published package contents. The standalone animated SVG downloads for Tabler and Material are generated on selection in the browser and prebuilt in the ZIP.

For a deliberate upstream refresh, unpack `@tabler/icons@3.64.0` and `@mdi/svg@7.4.47` into separate folders. Run `python3 tools/import_icons.py PATH_TO_TABLER_PACKAGE PATH_TO_MDI_PACKAGE` from the root. Keep both licenses alongside the datasets. The JSONL files contain the name, search terms and geometry of each glyph.

For new code blocks set `data-lang` on the code element. The shared Dracula highlighter supports `blood`, `shell`, `html`, `js`, `css`, and `output`. Use `text` for prose. Copy buttons read the original text.

## Deploy

The preview uses the static-assets Worker named `vampiric-web`. The production domains are managed separately. Run the deployment from a staging directory named `vampiric-web` so the CLI targets the existing Worker. Check the signed-in account and the Worker name before uploading.

```sh
cf whoami
python3 site/build.py
(cd site/ecosystem && blood run)
stage=$(mktemp -d)/vampiric-web
mkdir "$stage"
cp -R _site "$stage/"
cd "$stage"
cf deploy _site --dry-run
cat .cloudflare/output/v1/workers/default/worker.config.json
cf deploy _site
```

This is a manual upload. A Git push by itself does not deploy the preview.

## Artwork

[The castle](art/castle.png) is drawn on a 520 × 320 grid. Regenerate it with `uv run site/art/castle.py`. The [headline](art/headline.svg) uses a local installation of Dank Mono. Run `rsvg-convert -w 2040 site/art/headline.svg -o site/art/headline.png` after editing. The site serves the rendered headline and wordmark. Other text uses Dank Mono where installed and falls back to a system monospace. Keep font binaries out of the repository.
