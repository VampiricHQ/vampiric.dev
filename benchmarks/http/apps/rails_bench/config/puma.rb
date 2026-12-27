# Puma process/thread budget. Both values are set by the benchmark harness.
threads_count = Integer(ENV.fetch("RAILS_MAX_THREADS", 3))
threads threads_count, threads_count

workers Integer(ENV.fetch("WEB_CONCURRENCY", 1))
preload_app!

bind "tcp://127.0.0.1:#{Integer(ENV.fetch("PORT", 4004))}"
environment ENV.fetch("RAILS_ENV", "production")
pidfile ENV["PIDFILE"] if ENV["PIDFILE"]
