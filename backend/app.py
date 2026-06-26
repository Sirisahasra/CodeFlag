from flask import Flask
from flask_cors import CORS
from api.routes import api_bp

app = Flask(__name__)
CORS(app)  # allows requests from React dev server (different port)
app.register_blueprint(api_bp)


@app.route("/")
def home():
    return "Plagiarism Detector API is running."


if __name__ == "__main__":
    app.run(debug=True)