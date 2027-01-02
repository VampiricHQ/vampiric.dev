# Vampiric Icons

Open index.html in the extracted ZIP to browse offline. Use an individual
SVG as an image, or put vampiric.css, still/, motion/ and NOTICES.txt together on
your site. Link the stylesheet once in the document head.

```html
<link rel="stylesheet" href="/icons/vampiric.css">
```

Add an icon beside a text label. Set its size with font-size.

```html
<span class="vi vi-bat" aria-hidden="true"></span> Night mode
<span class="vi vi-ship-it" aria-hidden="true"></span> Ship it!
<button aria-label="Search"><span class="vi vi-night-search" aria-hidden="true"></span></button>
```

Add vi-motion to animate. The CSS and animated SVGs respect reduced motion.
Use a text label or an accessible name on icon-only buttons. For a small
site, keep just the still/ files your pages use and the included notices.

Use `vi-vampiric-web` for the framework’s winged V, `vi-vampiric-tech` for
the 2026 team badge, `vi-vampiric-cloud` for the platform’s lilac
cloud with a wing-shaped cutout and `vi-hemocortex` for the database’s
Keep mark, a Gothic castle with a cyan North Star above a pink blood drop.
Append `-icon` for each app tile. Keep the corresponding motion/ files for
their custom animations.

Use `vi-vampiric-cloud-static` for Static site hosting, `vi-vampiric-cloud-hosting`
for Server hosting, `vi-vampiric-cloud-embedded` for Embedded DB and
`vi-vampiric-cloud-backend` for Server backend. Use `vi-vampiric-cloud-storage`
for standalone web assets or a connected storage project. The former `vi-vampiric-cloud-site` remains for
compatibility. Pair each with a visible service name.
For example, animate the rocket beside Hosting with
`<span class="vi vi-vampiric-cloud-hosting vi-motion" aria-hidden="true"></span> Server hosting`.

Choose `vi-ship-it` for Nightliner, the pixel airship from the Vampiric Web
homepage. Use it beside a deployment button label or in a release note.

Use `vi-vampiric-site` for the code brackets on vampiric.dev,
`vi-vampiriccloud-site` for the cloud and cursor on vampiric.cloud and
`vi-hemocortex-site` for the browser window on hemocortex.com.

Add `vi-motion` to `vi-hemocortex`, `vi-hemocortex-icon` or
`vi-hemocortex-site` for the four-second Beacon loop. The blood drop falls,
the tower windows light up in turn and the North Star spins. Reduced
motion shows the still castle.

For Skim and its Scan animation, use `vi-original-hemocortex-skim`,
`vi-original-hemocortex-skim-icon` or `vi-original-hemocortex-skim-site`.

For Tidepool and its Pulse animation, use `vi-original-hemocortex-tidepool`,
`vi-original-hemocortex-tidepool-icon` or `vi-original-hemocortex-tidepool-site`.

Add `vi-motion` to `vi-vampiric-cloud` or `vi-vampiric-cloud-icon` to see
the bat beat its wings three times and glide. The opening stays transparent
as the cloud rises. Reduced motion shows the resting silhouette.

Search for `original-` in the picker to find earlier artwork. Use
`vi-original-vampiric` for the first Web mark, `vi-original-hemocortex` for
the database inside a pink drop, `vi-original-vampiric-cloud` for the
lilac cloud, `vi-original-vampiric-cloud-sky` for the cyan cloud and
`vi-original-vampiric-tech` for Tech before the badge. Each also has an
app tile, such as `vi-original-vampiric-icon` or `vi-original-hemocortex-icon`.

The [Vampiric Tech brand kit](https://vampiric.tech/brand/) also includes
the full-size animated logo and wallpaper.

## Using a bundler

With the tarball installed, import 'vampiric-icons/vampiric.css' once in
your entry file. If your bundler emits every image referenced by CSS,
import a single image instead, e.g. import bat from 'vampiric-icons/still/bat.svg'.
The package includes still SVGs, animated brand marks, CSS and
a searchable catalog. The complete ZIP includes all motion SVGs and the
offline picker.

## Sources

Keep NOTICES.txt when redistributing. The gallery labels each family.
Vampiric drawings use the MIT license. Other drawings adapt Lucide,
Tabler Icons (tabler- prefix) and Material Design Icons (mdi- prefix).
The latter two datasets were imported from @tabler/icons 3.64.0 and
@mdi/svg 7.4.47 with tools/import_icons.py. Names referring to companies
and products identify the corresponding brands.

Use `vi-vampiric-cli` for the Vamp CLI terminal vampire or
`vi-vampiric-cli-icon` for its app tile. Add `vi-motion` to see it type
`>_`, wink and leap for a bite as the North Star spins.
