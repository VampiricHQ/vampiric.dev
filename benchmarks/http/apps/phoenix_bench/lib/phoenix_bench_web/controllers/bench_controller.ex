defmodule PhoenixBenchWeb.BenchController do
  use PhoenixBenchWeb, :controller

  def json(conn, _params) do
    Phoenix.Controller.json(conn, %{message: "Hello, World!"})
  end

  def html(conn, _params) do
    Phoenix.Controller.render(conn, :page)
  end
end
