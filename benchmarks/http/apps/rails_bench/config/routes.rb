Rails.application.routes.draw do
  get "/json", to: "hello#json"
  get "/html", to: "hello#html"
end
