# Vampiric Icons

Open index.html in the extracted ZIP to browse offline. Use an individual
SVG as an image, or put vampiric.css, still/ and NOTICES.txt together on
your site. Link the stylesheet once in the document head.

```html
<link rel="stylesheet" href="/icons/vampiric.css">
```

Add an icon beside a text label. Set its size with font-size.

```html
<span class="vi vi-bat" aria-hidden="true"></span> Night mode
<button aria-label="Search"><span class="vi vi-night-search" aria-hidden="true"></span></button>
```

Add vi-motion to animate. The CSS and animated SVGs respect reduced motion.
Use a text label or an accessible name on icon-only buttons. For a small
site, keep just the still/ files your pages use and the included notices.

## Using a bundler

With the tarball installed, import 'vampiric-icons/vampiric.css' once in
your entry file. If your bundler emits every image referenced by CSS,
import a single image instead, e.g. import bat from 'vampiric-icons/still/bat.svg'.
The package includes still SVGs, CSS and a searchable catalog. Separate
motion SVG files and the offline picker are available in the complete ZIP.

## Sources

Keep NOTICES.txt when redistributing. The gallery labels each family.
Vampiric drawings use the MIT license. Other drawings adapt Lucide,
Tabler Icons (tabler- prefix) and Material Design Icons (mdi- prefix).
The latter two datasets were imported from @tabler/icons 3.64.0 and
@mdi/svg 7.4.47 with tools/import_icons.py. Names referring to companies
and products identify the corresponding brands.
