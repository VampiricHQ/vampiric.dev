# Vampiric Web brand guide

![The winged V, its light and dark variants, six colours and eight developer icons](previews/identity.png)

[Download the two-page reference](guide.pdf) · [Edit the usage sheet](previews/usage.svg) · [CSS tokens](tokens.css)

Use **Vampiric Web** on first mention and *Vampiric* after that.

## Positioning

**The agentic-first web framework.**

We’re building Vampiric in [Blood](https://blood-lang.org/) to be great for coding agents, fast for clients and easy for builders to maintain.

Pair the headline with a real task. A coding agent fixes a draft that leaks through a direct link. A reader gets a complete HTML page. The next builder can find the one rule that controls both routes. Use [Night Journal](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/#agent) to show what people can try now. Describe the framework as an open-source experiment and treat speed and maintainability as goals until we have measurements.

Keep *The lifeblood of your next app* as a secondary tagline for a sign-off or a campaign.

## Logo

Two bat wings fold into a V. The gap between the fangs and the pink drop keeps the silhouette legible. Leave at least one drop’s width of space around the mark. Keep the wings, teeth and drop together. Use flat colour and the original proportions.

| Surface | Asset | Minimum width |
| --- | --- | --- |
| Dark header | [Wordmark SVG](logo/wordmark-on-dark.svg) · [PNG](logo/wordmark-on-dark.png) | 210 px |
| Light header | [Wordmark SVG](logo/wordmark-on-light.svg) · [PNG](logo/wordmark-on-light.png) | 210 px |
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

Use [Dank Mono](https://philpl.gumroad.com/l/dank-mono) for headings, prose, forms, code and labels. Use bold at 32/36 for the title, regular at 16/24 for a paragraph, and 13/20 for a short label. Italic marks the *Web* in the wordmark. Use sentence case for controls.

The SVG wordmarks reference a local installation. Use the PNG exports where the font cannot be guaranteed. The demo falls back to the system monospace font. No font files are distributed.

Name the action and show the result. A useful message reads “Draft at /posts/42 · expected 404, got 200.” A reader can see which request to fix. Keep bat imagery in the artwork and familiar words in the API.

## Developer icons

Use the [eight SVGs](icons/) at 24 px. Each has a 24-unit view box, rounded joins and a 1.75-unit stroke. Inline the SVG so `currentColor` follows the label. The [route](icons/route.svg) connects handlers, [scaffold](icons/scaffold.svg) generates a resource, [model](icons/model.svg) stores it and [view](icons/view.svg) renders it. [Controller](icons/controller.svg), [migration](icons/migration.svg), [terminal](icons/terminal.svg) and [test](icons/test.svg) complete the set. Give every icon-only control an accessible name.

## Rebuild

Run `python3 tools/art.py` from the repository root with Python 3, `rsvg-convert` and Dank Mono installed. Editable geometry, SVG files and PNG exports are included. This project’s vector artwork and code are available under the [MIT License](../LICENSE). The separate Maplepreneur pixel illustrations and the Dank Mono font are outside this kit.

## Icon library and motion

[Illustrated field guide](../site/assets/field-guide.pdf) · [Signature drawings](library/signatures.txt) · [Gallery source](../site/pages/brand.html)

The library adds 24 original Blood and Vampiric symbols to the eight developer icons. The other 2,212 shapes are adapted from lucide-static 1.96.0 with the project's 1.75-unit stroke, lilac linework and pink details. Keep the [Lucide and Feather notices](library/LUCIDE.txt) with those assets. The checked-in JSON pairs search tags with SVG nodes from that release. Names that overlap our own take a lucide- prefix.

Run `python3 site/build.py` to produce the gallery at `/brand/` and the portable kit at `/assets/vampiric.zip`. Search by name or keyword, choose an icon and download either version. Use a static icon for a list or toolbar. Preview motion on selection. The animated files lift or pulse over 2.4 seconds and stay still when reduced motion is requested.

```html
<a href="/docs/journal/"><img src="/assets/still/night-journal.svg" width="24" height="24" alt=""> Night Journal</a>
```

Twilight opens the homepage and Midnight opens the gallery. Both use silent 12-second loops derived from the [Omarchy theme](https://github.com/maplepreneur/omarchy-vampiric-theme/tree/main/backgrounds/loops) under its [MIT license](library/SCENES.txt). Keep the scene separate from the copy, offer a pause button, and show the first frame when reduced motion or data saving is on.

## Writing a first visit

Begin with what someone can build. Introduce Night Journal as a sample blog before naming its routes. Explain that a draft disappears from the list and its direct link returns “Not found”. Then show the shared function. Distinguish a simulated browser interaction from running a local server. Attach performance claims to the response sizes and test environment.
