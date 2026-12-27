# Vampiric Web site

[Open the Cloudflare preview](https://vampiric-web.voxel-north-technologies-inc.workers.dev/) · [Docs](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/) · [Why Blood?](https://vampiric-web.voxel-north-technologies-inc.workers.dev/why-blood/) · [Benchmarks](https://vampiric-web.voxel-north-technologies-inc.workers.dev/benchmarks/)

Edit the fragments in `site/pages/`. The shared navigation, layout and page list are in [build.py](build.py). The language comparison is built from [WHY-BLOOD.md](../WHY-BLOOD.md). The example source, brand assets and journal demo come from snapshots of the framework repository in this checkout.

From the repository root with Python 3.10 or newer, build the static files.

```sh
python3 site/build.py
```

Serve the resulting `_site/` directory from the root of a local static web server (the site uses root-relative `/assets/...` URLs). Check the mobile menu, both post states, copy buttons, documentation links and demo. The benchmarks page renders its KPIs, interactive bar groups, SVG curves and tables from `benchmarks/http/results/summary.csv` and `latest.json` via `bench_data.py`, and copies the standalone report and CSV/JSON evidence under `_site/benchmarks/`. Its charts animate with CSS (radio-driven endpoint and concurrency switches need no scripts) and respect `prefers-reduced-motion`. The model leaderboard deliberately contains no results until matched live-model runs exist.

## Deploy

The preview uses the static-assets Worker named `vampiric-web`. The production domains are managed separately. Run the deployment from a staging directory named `vampiric-web` so the CLI targets the existing Worker. Check the signed-in account and the Worker name before uploading.

```sh
cf whoami
python3 site/build.py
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
