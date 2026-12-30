# Vampiric brand guide

![The winged V, its light and dark variants, six colours and eight developer icons](previews/identity.png)

[Download the two-page reference](guide.pdf) · [Edit the usage sheet](previews/usage.svg) · [CSS tokens](tokens.css)

Use **Vampiric** for the framework, **Blood** for its language and `vamp` for its command-line tool. Link to `VampiricHQ/web` and use `vampiric-web` for the local checkout directory.

## Positioning

**The full-stack web framework for Blood.**

Vampiric turns a data model into forms, database migrations and tests. Its Rails-style layout helps people and coding agents find the files to change. Blood compiles the application to a native server.

Introduce a real task before implementation details. Use [Night Journal](https://vampiric-web.voxel-north-technologies-inc.workers.dev/demo/) to show a blog changing from draft to published. Describe the current release as experimental. Tie server numbers to their local HTTP test and leave claims about coding-agent productivity for matched trials.

Keep *The lifeblood of your next app* as a secondary tagline for a sign-off or a campaign.

## Logo

Two bat wings fold into a V. The gap between the fangs and the pink drop keeps the silhouette legible. Leave at least one drop’s width of space around the mark. Keep the wings, teeth and drop together. Use flat colour and the original proportions.

| Surface | Asset | Minimum width |
| --- | --- | --- |
| Dark header | [Wordmark SVG](logo/wordmark-on-dark.svg) · [PNG](logo/wordmark-on-dark.png) | 150 px |
| Light header | [Wordmark SVG](logo/wordmark-on-light.svg) · [PNG](logo/wordmark-on-light.png) | 150 px |
| Navigation or sticker | [Primary](logo/mark.svg) · [Ink](logo/ink.svg) · [Paper](logo/paper.svg) | 32 px |
| Repository or profile | [Avatar](logo/avatar.png) · [Editable SVG](logo/avatar.svg) | 48 px |
| Browser tab | [Small cut](logo/favicon.svg) · [16 px](logo/icon-16.png) · [32 px](logo/icon-32.png) | 16 px |

The small version simplifies the inner teeth and rounds the drop. On a busy surface use the avatar with its own night background. For a README, use the [project banner](previews/project.png).

## Pair the logo with pixel art

The winged V identifies the project. The [castle](../site/art/castle.png) gives it a setting. Keep the mark, wordmark and developer icons smooth at every size. Reserve pixels for scenes, weather and reflected light. The lilac wings, pink drop and deep night sky make them feel related.

On a thumbnail, put the wordmark and headline against a quiet stretch of sky. Keep the moon and clock tower clear. For a stream, use one [castle loop](https://github.com/maplepreneur/omarchy-vampiric-theme/blob/main/motion/README.md) behind still type. For a link preview, use the matching still. At browser-tab size use the small cut of the V on its own.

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

The SVG wordmarks reference a local installation. Use the PNG exports where the font cannot be guaranteed. The demo falls back to the system monospace font. No font files are distributed.

Name the action and show the result. A useful message reads “Draft at /posts/42 · expected 404, got 200.” A reader can see which request to fix. Keep bat imagery in the artwork and familiar words in the API.

## Developer icons

Use the [eight SVGs](icons/) at 24 px. Each has a 24-unit view box, rounded joins and a 1.75-unit stroke. Inline the SVG so `currentColor` follows the label. The [route](icons/route.svg) connects handlers, [scaffold](icons/scaffold.svg) generates a resource, [model](icons/model.svg) stores it and [view](icons/view.svg) renders it. [Controller](icons/controller.svg), [migration](icons/migration.svg), [terminal](icons/terminal.svg) and [test](icons/test.svg) complete the set. Give every icon-only control an accessible name.

## Rebuild

Run `python3 tools/art.py` from the repository root with Python 3, `rsvg-convert` and Dank Mono installed. Editable geometry, SVG files and PNG exports are included. The original Vampiric artwork and code are available under the [MIT License](../LICENSE). The separate Maplepreneur pixel illustrations and the Dank Mono font are outside this kit.

## Icon library and motion

[Illustrated field guide](../site/assets/field-guide.pdf) · [Signature drawings](library/signatures.txt) · [Gallery source](../site/pages/icons.html)

The 180 originals include 28 Signature icons, 80 [Nocturne drawings](library/nocturne.txt), 64 [Workbench drawings](library/workbench.txt) and eight Framework icons.

The [Vamp CLI mark](library/marks/vampiric-cli.svg) puts the agent’s eyes and fangs inside a lilac terminal below the North Star. Use `vampiric-cli` or the `vampiric-cli-icon` tile. The star glints in the motion versions.

The [Vampiric Tech mark](library/marks/vampiric-tech.svg) pairs the wings with a North Star. Choose `vampiric-tech` for a transparent background or `vampiric-tech-icon` for the Night tile. Download the [animated logo and wallpaper](https://vampiric.tech/brand/).

The [Hemocortex mark](library/marks/hemocortex.svg) uses a pink drop around a lilac database. Choose `hemocortex` for a transparent background or `hemocortex-icon` for the Night tile. Get the full [Hemocortex brand kit](https://hemocortex.com/brand/) for wordmarks and wallpapers.

Adapted designs include 2,212 Lucide, 5,708 Tabler and 7,178 Material Design Icons. Alternate names for identical imported drawings are kept as search terms. Keep the [Lucide and Feather](library/LUCIDE.txt), [Tabler](library/TABLER.txt), [Pictogrammers](library/MDI.txt) and [Apache](library/APACHE-2.0.txt) notices supplied in the downloads.

Run `python3 site/library.py` to generate the [release downloads](library/releases/) with the installable CSS, npm package and offline picker. The [site build](../site/README.md) publishes them with [the icon browser](https://vampiric-web.voxel-north-technologies-inc.workers.dev/icons/). See [installation instructions](library/README.md). Use still icons in lists and toolbars. The animated files respect reduced motion.

```html
<a href="/docs/journal/"><img src="/assets/still/night-journal.svg" width="24" height="24" alt=""> Night Journal</a>
```

Twilight opens the homepage and Midnight opens the brand guide. Both use silent 12-second loops derived from the [Omarchy theme](https://github.com/maplepreneur/omarchy-vampiric-theme/tree/main/backgrounds/loops) under its [MIT license](library/SCENES.txt). Keep the scene separate from the copy, offer a pause button, and show the first frame when reduced motion or data saving is on.

## Writing a first visit

Begin with what someone can build. Introduce Night Journal as a sample blog before naming its routes. Explain that a draft disappears from the list and its direct link returns “Not found”. Then show the shared function. Distinguish a simulated browser interaction from running a local server. Attach performance claims to the response sizes and test environment.
