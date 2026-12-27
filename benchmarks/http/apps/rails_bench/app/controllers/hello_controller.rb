class HelloController < ActionController::Base
  def json
    render json: { message: "Hello, World!" }
  end

  def html
    render :page, layout: false
  end
end
