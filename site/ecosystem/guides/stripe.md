Vampiric Stripe creates hosted Checkout sessions for one-time purchases and subscriptions in Stripe’s sandbox. A membership app can offer a monthly plan, open a customer portal and track refunds while keeping the order and the member’s access in its own database.

## Start a membership checkout

There is no local setup prompt. Supply sandbox credentials through your server’s secret store when connecting to Stripe.

After `vamp add stripe`, open `app/services/vamp_stripe.blood`. The `extension_stripe` helper creates a platform client. The client accepts sandbox keys beginning with `sk_test_` or `rk_test_`. Use this release for evaluation.

Create an order for the signed-in member first. Resolve the plan’s Price ID and the return URLs on the server. Give this checkout attempt a stable key. Save the following as `test/membership_tests.blood` and replace `fieldnotes` with your app namespace. The stub supplies the provider response, so you can run this without an account.

```blood
namespace fieldnotes

test "a monthly plan opens a hosted checkout" {
    provide { http.Client.Stub(.{}) } {
        let response = r#"{
            "id":"cs_test_demo", "object":"checkout.session",
            "livemode":false, "status":"open",
            "client_reference_id":"order_42",
            "url":"https://checkout.stripe.com/c/pay/demo"
        }"#
        http.ClientStubCtrl.on_post("/v1/checkout/sessions", 200, response)
        let client = extension_stripe("sk_test_example")
        let session = client.create_checkout(.{
            mode: .Subscription,
            items: [.{ price: "price_monthly" }],
            reference: "order_42",
            success_url: "https://example.org/orders/42",
            cancel_url: "https://example.org/plans",
        }, "order_42:attempt_1")?
        assert session.id == "cs_test_demo"
        assert session.status == "open"
        let request = http.ClientStubCtrl.requests()[0]
        assert request.headers.get("Idempotency-Key") == .Some("order_42:attempt_1")
    }
}
```

Run `blood test --engine native test/membership_tests.blood`. Try changing the reference in the stub. The client should reject the mismatched session.

## Track the outcome

Keep the HTTP call outside the database transaction. Store the returned session ID with the order and account before sending the browser to the hosted URL. An open session means the member can start checkout. Keep the membership pending until your server confirms payment.

If a request times out, keep the same account, payload and attempt key for recovery. Use `retrieve_checkout` when you already have a session ID. With Connect, construct the client with `.Connected { id: account }` using the organization’s stored account and keep that scope for later operations.

## Handle a signed event

Pass the original request bytes, the single Stripe-Signature header, the endpoint secret, trusted Unix seconds and the endpoint type to `vamp_stripe.verify_event`. Choose `.Platform` or `.Connect` for the configured destination.

Match the event to the expected sandbox account and stored order. Check the payment state, amount and currency before granting access. Record the event ID and queue the update in the same transaction so a redelivery has no additional effect. The [webhook tests](https://github.com/VampiricHQ/vamp_stripe/blob/v0.0.1/webhook_tests.blood) include invalid signatures and timestamps.
