Use a bat beside a Night mode label or a magnifying glass on a search button. Vampiric Icons embeds the selected SVG in an HTML image, so the icon is available on the first page load and in static exports without a separate asset request.

## Choose a name

Run `vamp add icons` in an HTML app. The package embeds its catalog at build time, so installation finishes without a setup prompt or an asset copy.

Browse the [icon library](https://vampiric.dev/icons/) and copy the slug. Drop the `vi-` prefix if the catalog shows a CSS class. For example, use `bat` for `vi-bat`. Package v0.0.1 includes 15,303 still icons and 29 motion variants from the 1.5.8 artwork release.

The CLI adds `extension_icon` in `app/pages/vamp_icons.blood`. If you installed the Blood package directly, call `vamp_icons.icon` with the same arguments.

## Label the control

Inside a page, combine the icon and its label in a single control. Here the visible text describes the action. The default empty alternative text keeps the bat decorative.

```blood
priv fn night_mode_label() -> html.Html {
    let bat = extension_icon("bat", size: 18)
    html"""
        <label for="night-mode">$bat Night mode</label>
        """
}
```

Pair the label with a checkbox whose ID is `night-mode`. For an icon-only submit button inside a search form, put the accessible name on the button itself.

```blood
priv fn search_button() -> html.Html {
    let lens = extension_icon("night-search", size: 20)
    html"""
        <button type="submit" aria-label="Search">$lens</button>
        """
}
```

If an image carries meaning on its own, pass `alt`. The default size is 24 pixels square.

## Offer motion selectively

Use the reader's motion preference when deciding whether to request an animated version. This example opts in explicitly.

```blood
let mark = extension_icon("vampiric-web", alt: "Vampiric Web", motion: true)
```

The helper uses the still image when that slug has no motion variant. An unknown name returns empty HTML. If a control looks blank, check the spelling and confirm that the slug exists in the installed version.

## Check the exported page

Inspect the image for the expected dimensions, alternate text and a `data:image/svg+xml;base64,` source. If your site enforces a Content Security Policy, check that `img-src` allows `data:`. The catalog is compiled into the application. Each instance adds its selected image bytes to the HTML, so check page size when repeating icons across long lists. Include the [artwork notices](https://github.com/VampiricHQ/vamp_icons/blob/v0.0.1/NOTICES.txt) when redistributing the collection.
