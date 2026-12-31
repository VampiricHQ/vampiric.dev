When someone shares an article, the preview should show its title, summary and cover. Vampiric SEO uses the same public address for the canonical link, social preview and sitemap. A static exporter and a server-rendered page can share that metadata.

## Set your public origin

`vamp add seo` finishes without a setup prompt. The starter leaves your public domain and the routes for the sitemap and robots file to the app.

Open `app/pages/vamp_seo.blood` and replace the example origin in `extension_seo_site` with your configured HTTPS origin. For example, use `https://journal.example` with a lowercase host, no port and no trailing slash. Keep that setting independent of incoming request headers.

Use local paths starting with one slash for the article and cover. Encode spaces and non-ASCII characters in paths. Drop tracking parameters and fragments. Pass the title, description and image description as plain text so the renderer can escape them once.

## Publish an article

In a page that can propagate `vamp_seo.SeoError`, build a `Page` and call the generated helper.

```blood
let story = vamp_seo.Page {
    path: "/stories/tides/", kind: .Article,
    title: "Tides & trails",
    description: "A morning walk along the tidal flats.",
    image: "/images/flats.jpg",
    image_alt: "A wooden footbridge across the flats",
}
let tags = extension_seo_head(story)?
```

Insert `tags` once in the layout's `<head>`, replacing any existing title, canonical link and social tags. The extension renders Open Graph metadata and a large-image summary card. Make the cover available at its public URL before sharing the page.

## Publish discovery files

Use the same article path in your list of public, indexable pages. Here the date records a meaningful edit to the story.

```blood
let entries: Vec<vamp_seo.Entry> = [
    .{ path: "/" },
    .{ path: story.path.clone(), modified: .Some(std.time.parse_date("2026-06-14")?) },
]
let xml = extension_sitemap(entries)?
let rules = extension_robots()?
```

Write `xml` to `sitemap.xml` and `rules` to `robots.txt` at the static output root. On a server, return those strings from the corresponding paths with `application/xml` and `text/plain` content types. The helpers return strings and leave publication to your app.

A sitemap requires at least one entry and rejects duplicate paths. Split collections above 50,000 entries or 50 MiB. For an unlisted public page, set `noindex: true` and omit its path from the sitemap. Keep drafts behind authorization.

## Inspect the output

Check that the HTML source contains exactly one canonical link and the title `Tides &amp; trails`. The canonical URL should match the article location in the XML. Confirm that the final line of the robots file points to the sitemap under your configured origin.
