# Working on vampiric.dev

Website, offline demo and benchmark experiments for Vampiric Web. The framework pins the separate VampiricHQ/cli submodule in the sibling checkout at `../vampiric-web` — make framework changes there, not here. This repo uses copies of the Blood example sources so a standalone checkout builds offline; refresh those inputs from `../vampiric-web` when they change.

- Use the pinned Blood 0.0.24 toolchain and the Vampiric CLI from the sibling framework checkout. The static app in `site/ecosystem/` renders fragments in `site/pages/`.
- Build the whole site from the repository root. See `site/README.md` for setup and deployment.

  ```sh
  (cd site/ecosystem && blood check --frozen && blood lint && blood test --engine native && vamp build --release)
  ```

- Verify the saved benchmark runs without installing the comparison servers:

  ```sh
  cd benchmarks/http/harness
  blood check
  blood lint
  blood test
  blood run -- --verify
  blood run -- --dispatch --verify
  ```

- Treat `site/ecosystem/dist/` and the directory preview in `_site/` as generated output. Edit `site/` sources and rebuild.
- A git push does not deploy. The preview is a manual `cf deploy` upload from a staging directory named `vampiric-web`; see `site/README.md`. Do not deploy unless asked.
- The offline demo is `demo/index.html` (see `demo/README.md`); the extension catalog and submission flow are in `site/ecosystem/`.
