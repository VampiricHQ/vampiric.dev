Vampiric Pagination splits a long list into pages and builds navigation links for your Blood views. Choose numbered pages when readers need to jump to a particular page. Choose a forward cursor for a feed where new items arrive often.

## Add numbered pages

There is no local setup prompt. The helper works with the app’s existing queries. Use a stable sort order with a unique tie-breaker so rows with the same timestamp stay in order.

After `vamp add pagination`, look in `app/services/vamp_pagination.blood`. The generated `extension_page` reads the `page` parameter and shows 25 rows at a time. The underlying `offset` helper also accepts a custom key, useful when two lists share a screen.

Suppose a reader can see 41 upcoming events. This test exercises the second page and keeps a city filter in the navigation.

```blood
test "event links keep the selected city" {
    let pairs = [("events_page", "2"), ("city_eq", "Toronto")]
    let page = vamp_pagination.offset(pairs, 41,
        key: "events_page", limit: 20)?
    assert page.offset == 20 && page.pages == 3
    let nav = vamp_pagination.navigation(page.links, "/events",
        [("city_eq", "Toronto")], label: "Events")?
    assert nav.as_str().contains("events_page=3&amp;city_eq=Toronto")
}
```

In the action, pass decoded query pairs and count only the events that match the reader's permissions and filters. Use the same conditions for the page query. Order by start time and then by a unique ID to keep ties stable. Bind `page.limit` and `page.offset` to the query.

Insert the returned HTML in your view. Supply a local path without a query or fragment. Keep only approved parameters, such as the output of `filters.pairs()` from [Vampiric Filters](https://vampiric.dev/ecosystem/filters/).

## Load older posts with a cursor

For a newest-first feed, use a timestamp and a unique ID as the cursor. In this example both are strings. Store timestamps in one sortable UTC format.

```blood
priv struct PostKey { published: str, id: str }

priv fn position(row: PostKey) -> vamp_pagination.Cursor {
    vamp_pagination.Cursor {
        value: row.published.clone(), id: row.id.clone(),
    }
}
```

Call `vamp_pagination.keyset(pairs, limit: 20)?`. Order by both columns descending. When `window.after` has a value, bind the two cursor values and select rows with a strictly smaller pair. Fetch `window.fetch` rows, which includes one extra to detect another page.

```blood
let links = vamp_pagination.finish(window, mut rows, position)?
let nav = vamp_pagination.navigation(links, "/posts", [], next: "Older posts")?
```

Render the rows after `finish` removes the extra item. Treat cursors as editable public input and apply authorization on every request.

Test two posts with the same timestamp across the page boundary. Each should appear exactly once. The last page should have no next link.
