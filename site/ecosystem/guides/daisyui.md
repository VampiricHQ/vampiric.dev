Build a signup form that keeps a member's entry visible when validation fails. Vampiric's daisyUI extension renders native controls, visible labels, linked feedback and a submit button as typed Blood HTML. The same package can render the member list after a successful signup.

## Prepare your stylesheet

Use `vamp add daisyui --dry-run` to review the CSS edits before installation. There is no separate setup prompt or automatic stylesheet build.

In a generated HTML app, check the changes from `vamp add daisyui`. The CLI updates the standard Tailwind recipe in `app/assets/vamp.css` so the build includes classes used inside the extension. It also creates `app/pages/vamp_daisyui.blood` with an `extension_form_error` helper.

Compile the recipe with your project's Tailwind 4 and daisyUI 5 workflow into `public/assets/vamp.css`. Then run `vamp assets build` to fingerprint the compiled file. If your app uses a custom recipe, follow the [manual style instructions](https://github.com/VampiricHQ/vamp_daisyui/blob/v0.0.1/README.md#include-the-styles) to include the components and utilities.

## Connect a field to a server error

Add this helper to a Blood page in your app's namespace. Insert its result inside your existing signup form.

```blood
priv fn signup_fields(email: str, problem: Option<str>) -> html.Html
    fails { vamp_daisyui.ComponentError } {
    let address = vamp_daisyui.field(.{
        id: "member-email", name: "email", label: "Email",
        kind: .Email, value: email.clone(), required: true,
        hint: "We will send your invitation here.",
        error: problem.clone(),
    })?
    let join = vamp_daisyui.submit("Request invitation", .Primary)
    vamp_daisyui.group("Membership", [address, join])
}
```

Pass `.None` on the first visit. If the action rejects the address, pass the submitted email and `.Some("Use your club email address.")`. The field links both the hint and error with `aria-describedby` and sets `aria-invalid`. Reserve the ID suffixes `-hint` and `-error` for those messages.

The surrounding form supplies the POST target and CSRF token. Keep authorization and validation in the action. Password and one-time code controls omit submitted values automatically. Keep those values out of feedback too.

## Show the result

Use `extension_form_error("Invitations are paused.")` for a problem affecting the entire form. On the members page, pass already authorized rows to a table.

```blood
let members = vamp_daisyui.table(
    "Club members", ["Member", "Status"],
    [["Ari", "Invited"], ["Lee", "Active"]], zebra: true
)?
```

Try adding a row with one missing cell. The renderer returns `.Table` for mismatched columns. For the signup form, submit a rejected address and confirm that clicking the visible label focuses the email input even with CSS disabled.
