Vampiric LLM turns a conversation into one text reply. A support app can put that reply in an editable draft, let the agent check it against the ticket and send it only after review. Your app chooses the provider, the messages to share and what to keep.

## Draft a support reply

There is no local setup prompt. Choose a provider and a model in your app. Start with a stub to test the draft workflow without a key or a running model server.

Run `vamp add llm` in a server app. Open `app/services/vamp_llm.blood` and add this function below the generated helpers.

```blood
priv fn draft_reply(ticket: str) -> str
    needs { http.Client, vamp_web.Secrets }
    fails { vamp_llm.ChatError } {
    let reply = extension_hosted_chat([
        .{ role: .System, content: "Draft one short follow-up question." },
        .{ role: .User, content: ticket.clone() },
    ])?
    reply.content
}
```

Call `draft_reply` from an authorized action or worker. Pass just the ticket text needed for the question. Place the returned string in an escaped text field. If the provider times out, keep the ticket and any existing draft intact.

## Check the draft without an account

The starter uses a fictional Chat Completions endpoint. Keep it unchanged for this test. In `test/draft_tests.blood`, replace `fieldnotes` with your app namespace.

```blood
namespace fieldnotes

test "the agent gets a follow-up question" {
    provide { vamp_web.Secrets.Memory([("VAMP_SECRET_LLM", "fictional")]),
              http.Client.Stub(.{}) } {
        let response = r#"{"choices":[{
            "message":{"role":"assistant","content":"Which browser did you use?"},
            "finish_reason":"stop"
        }]}"#
        http.ClientStubCtrl.on_post("/v1/chat/completions", 200, response)
        let draft = draft_reply("The sign-in page is blank.")?
        assert draft == "Which browser did you use?"
        assert http.ClientStubCtrl.request_count() == 1
    }
}
```

Run `blood test --engine native test/draft_tests.blood`. Try replacing `stop` with `length`. An incomplete reply should fail instead of appearing as a finished draft.

## Switch providers

- For hosted chat, set the protocol, full HTTPS endpoint and model together in the service. Choose `.OpenAI` for Chat Completions or a compatible gateway, or `.Anthropic` for Messages. Declare the name `VAMP_SECRET_LLM` in `config/credentials.json` and supply its value through server secrets. The configured host receives the credential and every supplied message.
- For local Ollama, test `extension_chat` with an injected HTTP client. Use `vamp_llm.loopback_chat` with a trusted daemon at `127.0.0.1:11434`. Disable cloud features and verify the daemon settings before sending prompts.
- For another JSON API, implement `vamp_llm.Adapter` and call `vamp_llm.chat_using`. The [custom adapter test](https://github.com/VampiricHQ/vamp_llm/blob/v0.0.2/adapter_tests.blood) shows the request and reply mapping.

For a longer conversation, put an optional system instruction first, alternate user and assistant messages, and end with a user turn. Limit the history to 32 messages. This release handles one complete text response per call. Use fictional data for evaluation.
