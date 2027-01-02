# Vampiric Web brand guide

![The winged V, its light and dark variants, six colours and eight developer icons](previews/identity.png)

[Download the two-page reference](guide.pdf) · [Edit the usage sheet](previews/usage.svg) · [CSS tokens](tokens.css)

Use **Vampiric Web** for the framework, **Vampiric Tech** for the team, **Vampiric Cloud** for developer app hosting and managed Hemocortex databases, **Hemocortex** for the database, **Blood** for the language and `vamp` for the command-line tool. Link to `VampiricHQ/web` and use `vampiric-web` for the local checkout directory.

**Voxel Sites** uses Voxel North branding for the Canvas visual builder, Site and Site + CMS. Reserve the Cloud mark for Vampiric Cloud.

## Positioning

**The full-stack web framework for Blood.**

Vampiric turns a data model into forms, database migrations and tests. Its Rails-style layout helps people and coding agents find the files to change. Blood compiles the application to a native server.

Introduce a real task before implementation details. Use [Night Journal](https://vampiric.dev/demo/) to show a blog changing from draft to published. Describe the current release as experimental. Tie server numbers to their local HTTP test and leave claims about coding-agent productivity for matched trials.

Keep *The lifeblood of your next app* as a secondary tagline for a sign-off or a campaign.

## Logo

The folded lilac wings, cyan North Star and pink drop identify Vampiric Web. Leave at least one drop’s width of space around the mark. Keep the shapes together and preserve their proportions. The [animated mark](logo/mark-animated.svg), [app icon](logo/avatar-animated.svg) and [dark](logo/wordmark-on-dark-animated.svg) and [light](logo/wordmark-on-light-animated.svg) wordmarks respect reduced motion.

| Surface | Asset | Minimum width |
| --- | --- | --- |
| Dark header | [Wordmark SVG](logo/wordmark-on-dark.svg) · [PNG](logo/wordmark-on-dark.png) | 150 px |
| Light header | [Wordmark SVG](logo/wordmark-on-light.svg) · [PNG](logo/wordmark-on-light.png) | 150 px |
| Navigation or sticker | [Primary](logo/mark.svg) · [Ink](logo/ink.svg) · [Paper](logo/paper.svg) | 32 px |
| Repository or profile | [Avatar](logo/avatar.png) · [Editable SVG](logo/avatar.svg) | 48 px |
| Browser tab | [SVG](logo/favicon.svg) · [ICO](logo/favicon.ico) · [16 px](logo/icon-16.png) · [32 px](logo/icon-32.png) | 16 px |

Browser and touch icons use the transparent header mark. On a busy surface use the avatar with its own night background. For a README, use the [project banner](previews/project.png).

## Pair the logo with pixel art

The winged V identifies the project. The [castle](../site/art/castle.png) gives it a setting. Keep the mark, wordmark and developer icons smooth at every size. Reserve pixels for scenes, weather and reflected light. The lilac wings, pink drop and deep night sky make them feel related.

On a thumbnail, put the wordmark and headline against a quiet stretch of sky. Keep the moon and clock tower clear. For a stream, use one [wallpaper loop](https://github.com/VampiricHQ/omarchy/blob/main/motion/README.md) behind still type. For a link preview, use the matching still. At browser-tab size use the small cut of the V on its own.

## Colour

The colours come from the [Dracula palette](https://draculatheme.com/contribute). Use the [CSS variables](tokens.css) in a product surface. Put text and icons on Night. Use dark labels on bright buttons and underline links in prose.

| Token | Hex | Use |
| --- | --- | --- |
| Night | `#282A36` | Main canvas and button labels |
| Panel | `#44475A` | Dividers and raised controls |
| Paper | `#F8F8F2` | Reading text and one-colour marks |
| Lilac | `#BD93F9` | Wings, selected route and headings |
| Pink | `#FF79C6` | Drop and primary action |
| Cyan | `#8BE9FD` | Focus, links and request paths |
| Mint | `#50FA7B` | Passing checks, always paired with text |
| Yellow | `#F1FA8C` | Warnings and short callouts |

## Type and voice

Use [Dank Mono](https://philpl.gumroad.com/l/dank-mono) for headings, prose, forms, code and labels. Use bold at 32/36 for the title, regular at 16/24 for a paragraph, and 13/20 for a short label. Use sentence case for controls.

The SVG wordmarks use outlined letters. The demo falls back to the system monospace font. No font files are distributed.

Name the action and show the result. A useful message reads “Draft at /posts/42 · expected 404, got 200.” A reader can see which request to fix. Keep bat imagery in the artwork and familiar words in the API.

## Developer icons

Use the [eight SVGs](icons/) at 24 px. Each has a 24-unit view box, rounded joins and a 1.75-unit stroke. Inline the SVG so `currentColor` follows the label. The [route](icons/route.svg) connects handlers, [scaffold](icons/scaffold.svg) generates a resource, [model](icons/model.svg) stores it and [view](icons/view.svg) renders it. [Controller](icons/controller.svg), [migration](icons/migration.svg), [terminal](icons/terminal.svg) and [test](icons/test.svg) complete the set. Give every icon-only control an accessible name.

## Rebuild

Edit the SVGs in [logo](logo/) and [previews](previews/). Run `blood run tools/art.blood` from the repository root with Blood 0.0.24, `rsvg-convert`, ImageMagick and Dank Mono installed to refresh the exports. The original Vampiric artwork and code are available under the [MIT License](../LICENSE). The separate Maplepreneur pixel illustrations and the Dank Mono font are outside this kit.

## Icon library and motion

[Illustrated field guide](../site/assets/field-guide.pdf) · [Signature drawings](library/signatures.txt) · [Gallery source](../site/pages/icons.html)

The 212 originals include 60 Signature icons, 80 [Nocturne drawings](library/nocturne.txt), 64 [Workbench drawings](library/workbench.txt) and eight Framework icons.

The [Web mark](library/marks/vampiric-web.svg) and [Web tile](library/marks/vampiric-web-icon.svg) use `vampiric-web` and `vampiric-web-icon`. For historical use, see [original-vampiric](original-vampiric/) or choose `original-vampiric` and `original-vampiric-icon` in the picker.

The [Ship it! icon](https://vampiric.dev/icons/?icon=ship-it) brings Nightliner’s airship to deployment buttons and release notes. Use `vi-ship-it` for the still or add `vi-motion` to set the engines and cabin lights in motion.

The [code brackets](library/marks/vampiric-site.svg), [cloud with a pink cursor](library/marks/vampiriccloud-site.svg) and [browser window](library/marks/hemocortex-site.svg) identify website projects in the icon library. On vampiric.dev, the [browser tab](../site/assets/favicon.svg) and [touch icon](../site/assets/icon-180.png) use the winged V. The CLI landing page and reference use the terminal, and the Hemocortex page uses the Keep mark.

The [Vamp CLI mark](library/marks/vampiric-cli.svg) puts the agent’s eyes and fangs inside a lilac terminal below the North Star. Use `vampiric-cli` or the `vampiric-cli-icon` tile. In the four-second loop, the terminal lights up and types `>_`. The vampire winks and leaps for a bite. A pink drop falls as the star spins. The mark stays still when the viewer prefers reduced motion.

The [Vampiric Tech badge](library/marks/vampiric-tech.svg) frames the same mark with the team’s name and 20 and 26 on either side. Choose `vampiric-tech` for the badge or `vampiric-tech-icon` for the app tile. Download the [animated logo and wallpaper](https://vampiric.tech/brand/).

The [Vampiric Cloud Cutout mark](library/marks/vampiric-cloud.svg) pairs a lilac cloud with the cyan North Star and a single pink drop. In the four-second loop, the bat beats its wings three times and glides as the cloud rises. The opening stays transparent throughout. Reduced motion shows the resting silhouette. Use `vampiric-cloud` for the [platform](https://vampiric.cloud/) and `vampiric-cloud-icon` for the [Night tile](library/marks/vampiric-cloud-icon.svg).

For an individual service, pair the symbol with its name. Choose a still for a toolbar or print. The motion SVGs honor reduced motion.

| Vampiric Cloud service | Symbol | Still | Motion |
| --- | --- | --- | --- |
| Static site hosting | Page stack | [SVG](library/marks/still/vampiric-cloud-static.svg) | [SVG](library/marks/vampiric-cloud-static.svg) |
| Server hosting | Winged rocket | [SVG](library/marks/still/vampiric-cloud-hosting.svg) | [SVG](library/marks/vampiric-cloud-hosting.svg) |
| Embedded DB | Studio ledger and quill | [SVG](library/marks/still/vampiric-cloud-embedded.svg) | [SVG](library/marks/vampiric-cloud-embedded.svg) |
| Server backend | Database stack | [SVG](library/marks/still/vampiric-cloud-backend.svg) | [SVG](library/marks/vampiric-cloud-backend.svg) |
| Vampiric Storage | Asset vault | [SVG](library/marks/still/vampiric-cloud-storage.svg) | [SVG](library/marks/vampiric-cloud-storage.svg) |

Vampiric Storage can serve web assets independently or alongside a hosted app or database. Keep the [old window and pointer](library/marks/vampiric-cloud-site.svg) for compatibility. Voxel Sites owns visual site building.

The [Hemocortex Keep mark](library/marks/hemocortex.svg) pairs a pink gatehouse with two lilac towers. Keep the arch open around the blood drop and the cyan North Star visible in the upper window. In the four-second Beacon loop, the drop falls, the windows light up in turn and the star spins. Reduced motion shows the still castle. Choose `hemocortex` for the mark or `hemocortex-icon` for the [Night tile](library/marks/hemocortex-icon.svg). Get the full [Hemocortex brand kit](https://hemocortex.com/brand/) for wordmarks and wallpapers.

Search [the archive](https://vampiric.dev/icons/?q=original-&family=Signature) for earlier artwork. Append `-icon` to any of these names for its Night tile. All versions support still and animated SVGs.

| Earlier design | Picker name |
|---|---|
| Web wings and drop | [original-vampiric](library/marks/original-vampiric.svg) |
| Hemocortex database inside a pink drop | [original-hemocortex](library/marks/original-hemocortex.svg) |
| Hemocortex Tidepool and its [website icon](library/marks/original-hemocortex-tidepool-site.svg) | [original-hemocortex-tidepool](library/marks/original-hemocortex-tidepool.svg) |
| Hemocortex Skim and its [website icon](library/marks/original-hemocortex-skim-site.svg) | [original-hemocortex-skim](library/marks/original-hemocortex-skim.svg) |
| Cloud with the first lilac silhouette | [original-vampiric-cloud](library/marks/original-vampiric-cloud.svg) |
| Cloud with the cyan sky and lilac wings | [original-vampiric-cloud-sky](library/marks/original-vampiric-cloud-sky.svg) |
| Tech North Star before the badge | [original-vampiric-tech](library/marks/original-vampiric-tech.svg) |

Adapted designs include 2,212 Lucide, 5,708 Tabler and 7,178 Material Design Icons. Alternate names for identical imported drawings are kept as search terms. Keep the [Lucide and Feather](library/LUCIDE.txt), [Tabler](library/TABLER.txt), [Pictogrammers](library/MDI.txt) and [Apache](library/APACHE-2.0.txt) notices supplied in the downloads.

Run `python3 site/library.py` to generate the [release downloads](library/releases/) with the installable CSS, npm package and offline picker. The [site build](../site/README.md) publishes them with [the icon browser](https://vampiric.dev/icons/). See [installation instructions](library/README.md). Use still icons in lists and toolbars. The animated files respect reduced motion.

```html
<a href="/docs/journal/"><img src="/assets/still/night-journal.svg" width="24" height="24" alt=""> Night Journal</a>
```

[Nightliner](../site/assets/nightliner.mp4) opens the homepage, Terminal opens the CLI page and The Archive opens the brand guide. The [Omarchy theme](https://github.com/VampiricHQ/omarchy/tree/main/backgrounds/loops) includes the silent 12-second loops under its [MIT license](library/SCENES.txt). Keep the scene separate from the copy, offer a pause button, and show the [matching still](../site/assets/nightliner.webp) when reduced motion or data saving is on.

## Writing a first visit

Begin with what someone can build. Introduce Night Journal as a sample blog before naming its routes. Explain that a draft disappears from the list and its direct link returns “Not found”. Then show the shared function. Distinguish a simulated browser interaction from running a local server. Attach performance claims to the response sizes and test environment.
