defmodule PhoenixBenchWeb.Router do
  use PhoenixBenchWeb, :router

  pipeline :json_api do
    plug :accepts, ["json"]
  end

  pipeline :html_page do
    plug :accepts, ["html"]
  end

  scope "/", PhoenixBenchWeb do
    pipe_through :json_api
    get "/json", BenchController, :json
  end

  scope "/", PhoenixBenchWeb do
    pipe_through :html_page
    get "/html", BenchController, :html
  end
end
