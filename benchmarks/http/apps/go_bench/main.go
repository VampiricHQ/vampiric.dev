package main

import (
	"log"
	"net/http"
	"os"
)

const jsonBody = `{"message":"Hello, World!"}`

const htmlBody = "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Hello</title></head><body><h1>Hello, World!</h1></body></html>"

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "4107"
	}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /json", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(jsonBody))
	})
	mux.HandleFunc("GET /html", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write([]byte(htmlBody))
	})
	server := &http.Server{Addr: "127.0.0.1:" + port, Handler: mux}
	log.Fatal(server.ListenAndServe())
}
