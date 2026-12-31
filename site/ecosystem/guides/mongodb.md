Vampiric MongoDB stores a JSON value under a string ID. A catalog can use this to serve a small, self-contained card for each published item. Version 0.0.1 supports fetching, replacing and deleting a card by its exact key.

## Set up a collection

There is no local setup prompt. Start a development database separately and give the app access to a dedicated collection. Keep the connection URI on the server.

Install the 64-bit MongoDB C Driver 2.x libraries and development files for `libmongoc2` and `libbson2`. Review the native binding grant. The driver makes network connections and reads host configuration.

After `vamp add mongodb`, open `app/services/vamp_mongodb.blood`. The generated `extension_mongodb(uri)` helper selects the `cards` collection in the `garden` database. Reserve a collection for this format. A stored card looks like this.

```text
{"_id":"catalog:42","value":{"title":"Night garden","published":true}}
```

Supply the URI from server configuration. Choose appropriate server selection and connection timeouts, TLS settings and acknowledged writes. Keep credentials out of page markup and logs.

## Publish a card

At the application's native entry point, provide `vamp_mongodb.Native`. Call `vamp_mongodb.initialize()` once before starting workers. Call `vamp_mongodb.shutdown()` once after they stop. The following helper runs inside that lifetime.

```blood
priv fn publish_card(uri: str) -> Option<str>
    needs { vamp_mongodb.Native }
    fails { vamp_mongodb.Error, std.json.Bad } {
    let cards = extension_mongodb(uri)
    let value = std.json.decode<std.json.Value>(
        r#"{"title":"Night garden","published":true}"#)?
    vamp_mongodb.put(cards, "catalog:42", value)?
    vamp_mongodb.get(cards, "catalog:42")?
}
```

A first write creates the document. A later write replaces the entire document, so include every field you intend to retain. Concurrent writes use the last saved value. Keep the encoded document, including the wrapper, within 1 MiB.

For real cards, authorize the item before deriving the key and build the value from validated fields. Each operation opens a client and blocks its caller. Limit the number of concurrent workers.

## Verify replacement and removal

Use a disposable collection. Publish the card, decode the returned JSON and check the title. Change the title, publish again with the same key and verify that only the replacement remains. The generated `extension_card(uri, "catalog:42")` helper reads the value without writing.

```blood
let cards = extension_mongodb(uri)
vamp_mongodb.delete(cards, "catalog:42")?
assert vamp_mongodb.get(cards, "catalog:42")? is .None
```

An absent key returns `.None`. A stored JSON null returns `.Some("null")`. A driver failure raises an error, so your action can distinguish an unavailable database from a missing card.
