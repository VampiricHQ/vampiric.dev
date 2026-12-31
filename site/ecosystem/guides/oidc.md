Vampiric OpenID Connect lets a member sign in through a separate identity provider. It verifies a signed ID token and returns an issuer and subject. Your app uses that pair to find a local account.

Version 0.0.2 is for offline evaluation. Blood 0.0.24 describes its TLS and cryptography as unaudited pre-alpha. Use the stub endpoints and signed fixtures below. No live identity provider has been certified.

## Configure a public client

Install Botan 3 with development files and review the [package grants](https://github.com/VampiricHQ/vamp_oidc/blob/v0.0.2/package.blood). Run `vamp add oidc` and open `app/services/vamp_oidc.blood`. There is no local setup prompt. Your app chooses the provider and callback.

Model a public client with the authorization code flow, S256 PKCE and token endpoint authentication method `none`. Use a separate HTTPS callback for each issuer. Take the URLs and client ID from trusted configuration.

## Discover the provider and signing keys

With the v0.0.2 starter, use the generated discovery helper to load metadata. Provide `http.Client.Stub` for the offline exercise. Keep one server-side client per registration and serialize access so logins can share its metadata and rotating key cache.

```blood
priv fn garden_client(now: u64) -> vamp_oidc.Client
    needs { http.Client } fails { vamp_oidc.LoginError } {
    extension_oidc_discover(.{
        issuer: "https://id.example/tenant",
        client_id: "garden",
        redirect_uri: "https://garden.example/login/callback"
    }, now)?
}
```

By default the endpoints must share the issuer’s exact origin. Check the [discovery and key rotation rules](https://github.com/VampiricHQ/vamp_oidc/blob/v0.0.2/README.md#how-rotation-works) before configuring additional trusted origins.

## Pin a key instead

```blood
priv fn garden_provider(public_key: str) -> vamp_oidc.Provider {
    vamp_oidc.Provider {
        issuer: "https://id.example",
        authorize: "https://id.example/authorize",
        token: "https://id.example/token",
        client_id: "garden",
        redirect_uri: "https://garden.example/login/callback",
        rsa_spki_base64: public_key.clone(),
    }
}
```

Supply the issuer's pinned RSA public key as standard base64 of the SubjectPublicKeyInfo DER, on one line. This option uses one configured key for RS256. Rotate it manually and discard pending logins when it changes.

## Bind the redirect to the browser

1. Call `extension_oidc_begin_discovered(mut client, now)?` for discovery or `extension_oidc_start(garden_provider(key), now)?` for a pinned key. Provide `std.sys.Random.Live` and server Unix seconds. Discovery also uses `http.Client`.
2. Store the complete `Login` server-side for the initiating browser. Redirect the browser to `login.url`. Keep the verifier and transaction details off the page and out of logs.
3. On the callback, atomically take and remove that browser’s transaction. Reject provider errors, duplicate parameters or a conflicting issuer. Pass one decoded state and code to `extension_oidc_finish_discovered(mut client, move login, state, code, now)?` for discovery or `extension_oidc_finish(move login, state, code, now)?` for a pinned key. Provide `http.Client` and `vamp_oidc.Botan`. Start over on failure. A transaction lasts five minutes.

## Match a local member

Look up both `identity.issuer` and `identity.subject` together. Two issuers can assign the same subject to different people. Check the account is active and rotate its local session before granting access.

From the extension checkout, run the [offline tests](https://github.com/VampiricHQ/vamp_oidc/blob/v0.0.2/oidc_tests.blood) and [key rotation fixtures](https://github.com/VampiricHQ/vamp_oidc/blob/v0.0.2/rotation_tests.blood).

```sh
blood test --engine native oidc_tests.blood discovery_tests.blood rotation_tests.blood
```

The valid fixture resolves to `reader-7` at `https://id.example`. A mismatched state fails before the stub receives a request.
