Vampiric S3 stores binary objects behind an S3-compatible HTTPS endpoint. A journal can keep an attachment’s owner, filename and size in its database while the bytes live in a private bucket. The application decides who may see each file.

## Choose how to store a file

There is no local setup prompt. For a live integration, choose an existing private bucket and configure the endpoint and signing region on the server. The offline stub needs no bucket.

For framework attachments, `vamp add s3` adds the `S3Storage` provider in `app/services/vamp_s3.blood`. It implements `vamp_server.BlobStorage` so an upload, an image worker and a download can use the same storage interface.

For an independent object such as an exported report, call `vamp_s3.put_new`, `get` and `delete` directly. Use `put` when you intentionally want to replace an existing object. These operations buffer the whole object. The default limit is 8 MiB.

## Try a private attachment offline

Save the following in `test/object_tests.blood` and substitute your app namespace for `fieldnotes`. The example uses a fixed clock, a fictional account and stub responses. The key has the same shape as a framework storage key.

```blood
namespace fieldnotes

test "a private attachment preserves binary bytes" {
    let config = vamp_s3.Config {
        endpoint: "https://objects.example",
        bucket: "journal", signing_region: "us-east-1",
    }
    let keys = vamp_s3.Credentials {
        access_key: "EXAMPLE", secret_key: "fictional",
    }
    let key = "0123456789abcdef0123456789abcdef0123456789abcdef"
    let path = "/journal/$key"
    let bytes: Vec<u8> = [0, 255, 3]
    provide { std.sys.Clock.Fixed, http.Client.Stub(.{}), S3Storage(config, keys) } {
        http.ClientStubCtrl.on_put(path, 200, "")
        http.ClientStubCtrl.on_bytes(.Get, .Exact { path: path.clone() }, 200, bytes.clone())
        http.ClientStubCtrl.on_delete(path, 204, "")
        vamp_server.BlobStorage.put(key, bytes)?
        assert vamp_server.BlobStorage.read(key)? == bytes
        vamp_server.BlobStorage.remove(key)?
        let calls = http.ClientStubCtrl.requests()
        assert calls.len() == 3
        assert calls[0].headers.get("If-None-Match") == .Some("*")
    }
}
```

Run `blood test --engine native test/object_tests.blood`. The first request asks the store to create the object only if the key is free. As a second check, stub a 412 response for that write. The provider should report `vamp_web.StorageIssue.Key` and leave the previous object alone.

## Connect the worker

1. Preview `vamp generate storage --dry-run --json`. Review the migration, download route and purge job. Apply with `vamp generate storage` and `vamp db migrate`.
2. Configure the endpoint, addressing style, private bucket and signing region on the server. Supply credentials through your server’s secret provider. Use the same configuration for web requests and workers.
3. Authorize the parent record before staging the file. Let the framework allocate the object key. For photos, follow the [Vampiric Image upload guide](https://vampiric.dev/ecosystem/image/#guide).

The stub verifies the request shape. Check conditional writes and deletion behavior against a disposable bucket before relying on a particular provider. Measure how long uploads hold the database write transaction. This experimental client handles single-part objects.
