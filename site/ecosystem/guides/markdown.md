Give a club organizer a single Markdown document to maintain meeting times, links and reminders. Render that document inside your regular Blood layout for a server request or a static publication.

## Load the handbook

`vamp add markdown` finishes without a setup prompt. The renderer takes a string, so your app can load the handbook from a file or a database of your choice.

Keep the title and Markdown source in separate fields. A server action should check membership before reading a private handbook. For a static site, include only documents intended for everyone who can reach the published files.

The CLI adds `extension_markdown` in `app/pages/vamp_markdown.blood`. A standalone project can call `vamp_markdown.render(source)` directly. Both return a typed `html.Html` fragment and require no filesystem or network access.

## Give the page a title

Let the surrounding page supply the main heading. Start sections in the document at level two. Add the following helper to your page.

```blood
priv fn handbook(title: str, source: str) -> html.Html
    fails { vamp_markdown.RenderError } {
    let body = extension_markdown(source)?
    html"""
        <article><h1>$title</h1>$body</article>
        """
}
```

The template escapes the title as text and embeds the rendered fragment directly. Use the helper in a page or a test with a short schedule.

```blood
let source = """
    ## Meetings

    | Day | Activity |
    | --- | --- |
    | Friday | **Trail walk** |
    | Sunday | [Planning](/meetings/) |
    """
let page = handbook("Club handbook", source)?
assert page.as_str().contains("<strong>Trail walk</strong>")
assert page.as_str().contains("<table>")
```

The renderer also supports lists, quotes, fenced code and reference links. Style those elements in the surrounding layout. Task markers display as text. Supply your own heading anchors if readers need section links.

## Understand what readers see

Use a path such as `/meetings/`, an existing page fragment such as `#schedule` or an absolute HTTPS URL without credentials. Other link destinations retain their visible labels. Raw HTML appears as text, and image syntax displays the alternative text without loading an image.

Try rendering the following in a test.

```blood
let result = extension_markdown("![Map](/map.png) and <b>boots</b>")?
assert result.as_str() == "<p>Map and &lt;b&gt;boots&lt;/b&gt;</p>"
```

## Handle a rejected edit

Keep source documents within 128 KiB. The output limit is 1 MiB. On `.SourceSize` or `.OutputSize`, ask the editor to split the document. On `.Markup`, report that rendering failed. Preserve the editor's draft and leave the last successfully rendered page available.
