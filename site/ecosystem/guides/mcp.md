Give an assistant one way to check your service’s public status. Vampiric MCP exposes the tools you register through the Model Context Protocol. The starter replies `Ready` without giving the caller access to logs, database records or admin actions.

## Connect the status tool

There is no local setup prompt. Adding the package leaves the endpoint unmounted. Choose a route and decide who may call each tool before making it available.

Run `vamp add mcp` in a server app and open `app/services/vamp_mcp.blood`. The `tools` list describes `site_status` to clients. The matching branch in `SiteTools.call` produces its reply. Replace the fixed response with a public status summary once the route works.

1. In `config/routes.blood`, add a `.Post` route named `mcp` for `/mcp` to `app_routes`. See the [route example](https://github.com/VampiricHQ/vamp_mcp/blob/v0.0.1/README.md#connect-a-website).
2. In `app_response`, return `extension_mcp(req)` for that route after lookup. A POST should return 403.
3. Verify the caller and permission to use the service on every request. Pass the result as `extension_mcp(req, allowed)`. For browser clients, set an exact trusted `origin` in the service. The default empty value rejects requests carrying an Origin header. Cookie sessions also need CSRF checks.

## Exercise both access decisions

Add this test in your app’s namespace and run `vamp test` before changing the starter response. It calls the service in memory. The two fixed decisions stand in for the host’s permission check.

```blood
priv layer StatusFixture(allowed: bool): http.App {
    fn routes(mut router: http.RouterBuilder) fails { http.RouteConflict } {
        router.add(.Post, "/mcp", 1)?
    }

    fn handle(mut req: http.Request) -> http.Response {
        extension_mcp(req, allowed)
    }
}

test "only authorized clients can read status" {
    let headers = "Content-Type: application/json\r\nAccept: application/json, text/event-stream\r\nMCP-Protocol-Version: 2025-11-25\r\n"
    let call = r#"{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"site_status","arguments":{}}}"#
    provide { StatusFixture(false) } {
        assert http.call(.Post, "/mcp", headers, call).status == 403
    }
    provide { StatusFixture(true) } {
        let reply = http.call(.Post, "/mcp", headers, call)
        assert reply.status == 200
        let .Text(body) = reply.body else { fail std.NotFound {} }
        assert body.contains("Ready")
    }
}
```

## Add more tools

With a 2025-11-25 client, initialize the connection and use `tools/list` to check which tools the caller can discover. This release supports stateless JSON replies over POST, with a 64 KiB request limit and no event stream.

Register up to 32 tools with up to 16 scalar inputs each. Inputs are required by default. The extension rejects unknown or mistyped arguments. Check tenant and record access inside each handler. The `read_only` flag is a hint to clients. Both success and error text reach the caller, so keep internal diagnostics in the app.
