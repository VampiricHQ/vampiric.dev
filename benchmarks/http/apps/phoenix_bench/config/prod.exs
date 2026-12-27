import Config

# Plain HTTP loopback benchmark: no TLS redirect or HSTS.
config :phoenix_bench, PhoenixBenchWeb.Endpoint,
  force_ssl: false

# Do not print per-request debug messages in production.
config :logger, level: :warning
