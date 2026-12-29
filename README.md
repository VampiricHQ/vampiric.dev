# vampiric.dev

Website, offline demo and benchmark experiments for [Vampiric](https://github.com/maplepreneur/vampiric-web). The framework and the `vamp` CLI live in that repository.

- [Browse and install Vampiric Icons](https://vampiric-web.voxel-north-technologies-inc.workers.dev/icons/) or [review the roadmap](https://vampiric-web.voxel-north-technologies-inc.workers.dev/roadmap/).
- [Explore the benchmarks](https://vampiric-web.voxel-north-technologies-inc.workers.dev/benchmarks/) or [read the measured results](BENCHMARKS.md).
- [Reproduce the HTTP sweep](benchmarks/http/README.md) with the seven server implementations and the Blood harness.
- [Build and deploy the site](site/README.md) or [open the offline demo](demo/README.md).
- [Explore the extension catalog](site/ecosystem/catalog.json), [submit an extension](site/ecosystem/README.md) or [use the agent skill](skills/vampiric-extension/SKILL.md).
- [Review the search experiment](benchmarks/search/README.md).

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

The initial import includes the December 27 six-reactor rerun. Earlier history is in [vampiric-web at 2cc704e](https://github.com/maplepreneur/vampiric-web/tree/2cc704e). The site uses copies of the Blood example sources and language comparison so a standalone checkout builds offline. Refresh those inputs from the framework when they change.
