"use strict";

const cluster = require("node:cluster");
const express = require("express");

const PORT = Number(process.env.PORT || 4002);
const WORKERS = Number(process.env.WEB_CONCURRENCY || 8);
const HTML =
  "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Hello</title></head><body><h1>Hello, World!</h1></body></html>";

if (cluster.isPrimary && WORKERS > 1) {
  for (let i = 0; i < WORKERS; i += 1) {
    cluster.fork();
  }
} else {
  const app = express();
  app.disable("x-powered-by");
  app.disable("etag");

  app.get("/json", (_req, res) => {
    res.json({ message: "Hello, World!" });
  });

  app.get("/html", (_req, res) => {
    res.type("html").send(HTML);
  });

  app.listen(PORT, "127.0.0.1");
}
