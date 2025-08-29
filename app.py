from flask import Flask
from controllers.api import api_bp

app = Flask(__name__)
app.register_blueprint(api_bp)

if __name__ == "__main__":
    print("Starting Flask MVC App")
    app.run(debug=True, port=5000)