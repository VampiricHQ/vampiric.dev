Vampiric Image gives the browser several sizes of the same photo. A phone can download a smaller file while a wide screen gets a sharper version. The generated markup includes the image dimensions so the page can reserve space before the photo arrives.

Use `app/images/` for public artwork you ship with the app. For photos people upload, attach the original to a database record and let a worker make private previews.

## Add a public image

Use Vamp CLI 0.0.14 with its matching Web runtime and Blood 0.0.24. Install ImageMagick 7 on the build machine. For still AVIF files, also install the libavif tools `avifdec` and `avifenc`.

From the root of an HTML app, run these commands. Press Enter at the setup prompt to create `app/images/`, `tmp/bin/` and private `storage/`. The `posts/` subfolder is specific to this example.

```sh
vamp add image
mkdir -p app/images/posts
```

To skip setup, answer `n` or use `vamp add image --no-setup`. Run `vamp add image --setup` to create missing directories later without changing existing files. If a file or link blocks a directory, the CLI reports the path and keeps the extension installed. Resolve the conflict and retry. See [CLI settings](https://vampiric.dev/docs/cli/#extension-setup) to turn on automatic setup.

Put a photo at `app/images/posts/coast.jpg` and run `vamp assets build`. Everything in this folder is public. The CLI scans subfolders automatically.

A 1,200-pixel-wide JPEG produces WebP files at 320, 640, 960 and 1,200 pixels. Larger sources can also produce 1,280 and 1,920 pixel versions. The build applies EXIF orientation, preserves animated WebP frames and keeps still AVIF in AVIF format.

## Render the right size

The CLI adds `extension_image` to `app/pages/vamp_image.blood`. Pass the active asset manifest and a path relative to `app/images/`.

```blood
let photo = extension_image(
    manifest, "posts/coast.jpg", "Cliffs above a sheltered bay",
    "(max-width: 720px) 100vw, 720px", true
) ?? html.Html.empty()
```

Insert `photo` in your typed HTML view. The `sizes` value describes a photo that fills the viewport up to 720 pixels wide. Match it to your layout so the browser can choose from the generated `srcset`. The final `true` prioritizes the main visible image. Omit it for lazy loading.

In a published server app, pass `config.assets.manifest`. A static exporter can read the staged manifest once before rendering pages. Give the exporter `std.sys.Fs` access.

```blood
let path = "tmp/vamp-static/site/assets/manifest.json"
let text = std.sys.Fs.read_text(path) ?? return 1
let manifest = vamp_web.read_asset_manifest(text) ?? return 1
```

Run `vamp build` and check the rendered page in `dist/` for `srcset`. If the photo is missing, check the relative path and manifest. The example renders an empty fragment when no matching sizes exist.

In a Hemocortex Studio publication, assign an asset to `posts.cover_id` or add gallery entries to `post_images`. The generated article includes responsive sizes on the next build. Review the original before publishing because it remains available as a public fallback.

## Attach uploads to records

For a new server app, run these commands after `vamp add image`. Replace `portraits` with your application namespace.

```sh
vamp generate storage
vamp generate variants
vamp db migrate
mkdir -p -m 700 tmp/bin storage  # Only if setup was skipped or unavailable
blood build portraits.worker.main -o tmp/bin/vamp-variants
vamp jobs work
```

Run the worker alongside the server on Linux with `/usr/bin/prlimit`. Private AVIF processing also needs `/usr/bin/avifdec` and `/usr/bin/avifenc`. Use the same private storage for uploads, workers and downloads. For S3, run `vamp add s3` and configure the generated `S3Storage` provider.

### Connect a form to an action

Declare a field in Blood. A cover replaces the previous photo on that post. A gallery appends files in upload order.

```blood
let cover = vamp_image.Field { slot: "cover" }
let gallery = vamp_image.Field { slot: "photos", many: true }
```

Use the helpers in `app/actions/vamp_images.blood` to connect the field to a record.

1. Set the HTML POST endpoint's `image_field` to `cover.slot`. Render `image_file(cover)?` in a `multipart/form-data` form with a hidden `token` containing the session's form token.
2. Call `image_request(req, STORAGE_HOST, cover)` with your configured host. Use the returned owner to authorize the post before calling `stage_images(cover, form, job_now())`.
3. Inside `sql.tx_write`, check ownership again and save the post. Use its database ID to link the images and queue both sizes in the same transaction.

```blood
let post = vamp_web.ImageRecord { owner, kind: "Post", id }
let _ = save_record_images(tx, post, cover, staged, mut changes)?
```

Dispatch the pending changes after commit. If the write rolls back, the previous cover stays in place. Configure shared sessions, identity and access policies before enabling private downloads.

### Show the saved cover

Read the authorized post's images with `vamp_server.record_images(image_binding(post, cover))?`. For each result, render the responsive image or a placeholder while the worker finishes.

```blood
let photo = record_image(item, "Cliffs above the bay", "100vw")?
    ?? vamp_web.variant_placeholder()?
```

The worker creates a thumbnail and preview with longest edges up to 128 and 512 pixels. Each upload request accepts up to 16 files sharing 4 MiB. Each image can contain up to 1,048,576 pixels.

See the [complete form, action and test](https://github.com/VampiricHQ/vamp_image/blob/main/examples/record_images.blood.in) for a runnable example. Apps with an existing variants migration should follow the [upgrade guide](https://github.com/VampiricHQ/vamp_image#upgrading-an-existing-variants-installation) to add record links and merge the route changes.
