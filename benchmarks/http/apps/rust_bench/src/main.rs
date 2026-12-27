use axum::{response::Html, routing::get, Json, Router};
use serde::Serialize;

const HTML: &str = "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Hello</title></head><body><h1>Hello, World!</h1></body></html>";

#[derive(Serialize)]
struct Greeting {
    message: &'static str,
}

async fn json() -> Json<Greeting> {
    Json(Greeting {
        message: "Hello, World!",
    })
}

async fn html() -> Html<&'static str> {
    Html(HTML)
}

#[tokio::main(flavor = "multi_thread")]
async fn main() {
    let port: u16 = std::env::var("PORT")
        .ok()
        .and_then(|value| value.parse().ok())
        .unwrap_or(4105);
    let app = Router::new().route("/json", get(json)).route("/html", get(html));
    let listener = tokio::net::TcpListener::bind(("127.0.0.1", port))
        .await
        .expect("bind loopback port");
    axum::serve(listener, app).await.expect("serve");
}
