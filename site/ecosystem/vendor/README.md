# Offline dependencies

## Vampiric Web

The [vamp_web](../framework/vamp_web/) workspace member contains `locale.blood`, `metadata.blood`, `response.blood`, `routing.blood` and [static_site.blood](../framework/vamp_web/static_site.blood) from [Vampiric Web 0.0.8 at 97c4bcb](https://github.com/VampiricHQ/web/tree/97c4bcbab65f47b64fc49d7e38f083c2c1d92396/framework/web). The local package manifest omits unrelated dependencies and tests. The [lock file](../vamp-web.lock.json) records the SHA-256 of each managed file.

Make framework changes in the Web repository first. From `site/ecosystem/`, preview the changes with `vamp web update --dry-run` and apply them with `vamp web update`. Check the [license](../framework/vamp_web/LICENSE) against the upstream repository and record the new source revision here. Run the [site checks](../../README.md) and compare the new `dist/` with the previous release using `diff -qr` when the output should stay identical.

## Blood Highlight

The site uses [Blood Highlight v0.0.1](https://github.com/VampiricHQ/blood_highlight/tree/v0.0.1)
as a local workspace member. The package has no capabilities. This keeps a
fresh site checkout buildable offline with Blood 0.0.24.

To upgrade, copy `LICENSE`, `package.blood` and `highlight.blood` unchanged
from the new release into [blood_highlight](blood_highlight/). Update the
release link here and check the token colours in
[highlight.css](../../assets/highlight.css). The CLI and integrations are
separate from the library.

Run `blood pkg lock --offline`, `blood check --frozen`, `blood lint` and
`blood test --engine native` in [site/ecosystem](../). Then run both
[site build steps](../../README.md) to regenerate the highlighted pages.
