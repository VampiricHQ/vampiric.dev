require "active_support/core_ext/integer/time"

Rails.application.configure do
  config.enable_reloading = false
  config.eager_load = true
  config.consider_all_requests_local = false
  config.action_controller.perform_caching = true

  # Plain HTTP loopback benchmark: no TLS assumptions, redirects or HSTS.
  config.assume_ssl = false
  config.force_ssl = false

  # No per-request logs, so stdout does not become the bottleneck.
  config.log_tags = []
  config.logger = Logger.new(IO::NULL)
  config.log_level = :fatal

  config.active_support.report_deprecations = false
  config.i18n.fallbacks = true
end
