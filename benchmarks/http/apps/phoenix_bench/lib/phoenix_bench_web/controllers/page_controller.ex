defmodule PhoenixBenchWeb.PageController do
  use PhoenixBenchWeb, :controller

  def home(conn, _params) do
    render(conn, :home)
  end
end
