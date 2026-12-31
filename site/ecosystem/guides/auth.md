Use Vampiric Auth to sign staff into a dashboard with an existing bcrypt password and an authenticator code. A staff member who loses their phone can use a single-use backup code after entering the correct password. Your app owns the account records, sessions and permissions.

## Connect the account store

There is no local setup prompt. The CLI leaves the account store and credentials untouched. For development, give `vamp_auth.Directory` a test implementation with fictional accounts.

Install Botan 3 with its development files on the native build host and the matching library on the server. Review the [native bindings](https://github.com/VampiricHQ/vamp_auth/blob/v0.0.2/package.blood) before enabling FFI. Run `vamp add auth` to generate `app/services/vamp_auth.blood`.

Supply an application layer for `vamp_auth.Directory`. The [offline fixture](https://github.com/VampiricHQ/vamp_auth/blob/v0.0.2/auth_tests.blood) shows the six methods.

- In `allow`, enforce shared limits for the password and second factor phases.
- In `lookup` and `current`, load an account by normalized subject or ID. Give it a positive ID and revision. Set `active`, `confirmed` and `enrolled` from the stored state. Return an unrelated bcrypt hash of the same cost from `dummy_digest` for unknown accounts.
- In `claim_step` and `claim_backup`, atomically consume the authenticator time step or backup digest for the current account revision. Only one worker can succeed.

The package accepts bcrypt costs 10 through 14 and passwords up to 72 bytes. For enrolled accounts, supply the decoded authenticator key from protected storage. Keep enrollment and password resets in your identity system.

## Sign in a staff member

The generated service supports a single form. Check the anonymous session, origin and CSRF token first. Use the session handle and Unix seconds from the server. Provide `vamp_auth.Botan`, your directory, `vamp_web.Sessions` and `vamp_web.Attempts`.

```blood
priv fn staff_sign_in(handle: str, subject: str, password: str,
                      code: str, now: u64) -> Option<ExtensionSession>
    needs { vamp_auth.Botan, vamp_auth.Directory,
            vamp_web.Sessions, vamp_web.Attempts } {
    extension_sign_in(handle, subject, password, .Totp(code.clone()), now)
}
```

Require MFA for every staff account. Pass the six-digit code as text to preserve leading zeros. For the recovery form, pass `.Backup(code.clone())` instead. On failure, show the same generic message for both forms.

## Keep access current

On success, store the returned session and grant on the server under the rotated `visit.handle`. Revoke the visit if saving fails. On each protected request, reload that session and call `extension_actor(handle, session)`. It requires MFA by default. Apply the staff and record policies to the resulting actor.

Advance the account revision on a reset or revocation. Test that the old grant then fails, and that two sign-ins using the same backup code can produce only one successful visit.
