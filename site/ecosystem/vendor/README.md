# Blood Highlight

The site uses [Blood Highlight v0.0.1](https://github.com/maplepreneur/blood_highlight/tree/v0.0.1)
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
