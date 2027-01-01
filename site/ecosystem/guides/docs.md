Build Field Notes, a two-page guide to a fictional walking trail. Readers can switch between JSON and CSV examples and follow a card directly to the blue trail markers. The same page list supplies live routes and static files.

## Start with a new Web app

Use Blood 0.0.24 and [Vamp CLI 0.0.23](https://github.com/VampiricHQ/cli/releases/tag/v0.0.23). Start in an empty directory. If you already have a matching HTML app, run the last four commands from its root and keep your existing routes.

```sh
vamp new guide --static --no-seo --no-wasm
cd guide
vamp docs docs
vamp add docs --dry-run --json
vamp add docs
blood pkg why vamp_docs
```

The dry run previews the files offline. Installation pins `vamp_docs` v0.0.1 and adds an editable starter in `app/pages/vamp_docs.blood`. There is no setup prompt. Running `vamp add vamp_docs` selects the same package and preserves edits to an installed starter.

## Connect the pages

The installer leaves your routes and existing pages alone. In the fresh `guide` app, replace the sample in `app/pages/pages.blood` with these functions. In an existing app, adapt the calls to your namespace and page list.

```blood
namespace guide

pub fn site_pages() -> Vec<vamp_docs.Page> {
    extension_docs_pages()
}

pub fn render_site_page(page: vamp_docs.Page, stylesheet: str) -> html.Html
    fails { vamp_docs.Error } {
    extension_docs(page.path, stylesheet)?
}
```

Edit the titles, Markdown and sections in `extension_docs_pages()` in the starter. The generated router and exporter both use that list. Passing the supplied stylesheet keeps the app's fingerprinted asset in the document. The extension adds light and dark styles. For a project with a strict style policy, use `vamp_docs.render(site, page.path)` inside your layout and serve `vamp_docs.CSS` as a local stylesheet.

### Install manually on an older CLI

For an HTML app on an earlier CLI, run `blood pkg add github:VampiricHQ/vamp_docs@v0.0.1`. This installs only the package. For a fresh app named `guide`, use the [complete Field Notes example](https://github.com/VampiricHQ/vamp_docs/blob/v0.0.1/examples/pages.blood.in) as `app/pages/pages.blood`. It includes both pages and their renderer, so you can skip the starter calls above.

## Check the reader journey

Copy the [two app tests](https://github.com/VampiricHQ/vamp_docs/blob/v0.0.1/examples/docs_tests.blood.in) into `test/docs_tests.blood`. Then run

```sh
vamp check
vamp lint
vamp test
vamp build --release
vamp preview
```

Open the printed address. Follow **Pack a bag** from the outline. Tab to the JSON sample and press the right arrow to show CSV. Follow the **Blue markers** card to `/signs#blue` and check that the browser lands on the matching heading. Use **Previous** to return. At phone width, open **Browse documentation** to reach either page or a section of the current one.

The export includes `dist/index.html` and `dist/signs/index.html`. Serve the directory at the site root so the card and stylesheet resolve. Changing the second path without updating its card should return `.MissingTarget`. The second app test exercises that failure without changing your files.

## Best practices for documentation

- Start each page with a task and an observable outcome. Keep related pages together. Their order also sets the previous and next links.
- Give a section a short, durable ID. Editing its heading then leaves incoming links intact. Keep old paths working with app redirects when moving content.
- Let the page supply the main heading and typed sections supply level two. Put deeper Markdown headings in the body. Only typed sections appear in the outline.
- Use cards for routes that must exist in this edition. Check ordinary Markdown links separately. Use steps for a sequence, tabs for alternatives, and warnings for consequences a reader could miss.
- Keep essential instructions outside collapsed answers. Include the result of a command so readers know when they can continue. Test commands in a fresh project before publishing.
- Build each edition from pages the reader may see. Even an unopened page can expose its title in navigation or search. Only export public content to a public directory.
- Render every page before switching releases. If validation or Markdown rendering fails, keep the previous export available. Check keyboard use, narrow screens, both color schemes and printed examples.

## Add search to a server app

Leave `search_path` empty on a static host. In a Web app, set it to a dedicated route such as `/find` when constructing the site for every page. Register a GET handler there and pass its decoded `q` value to the same authorized edition.

```blood
priv fn find_in_guide(site: vamp_docs.Site, query: str) -> html.Html
    fails { vamp_docs.Error } {
    vamp_docs.search_document(site, query)?
}
```

Search ignores case and matches all words against a page's group, title, description and one section heading. Each matching page appears once, in reading order. A heading match links to that section. Search does not index body text, code or hidden answers. Check that a query for `pack` links to `/#pack`, that blank input offers guidance and that an unknown term shows no matches. Handle `.Query` for control characters or input longer than 96 bytes.

See the [component and limits reference](https://github.com/VampiricHQ/vamp_docs/blob/v0.0.1/README.md) for callouts, steps, code blocks, custom colors and validation errors.
