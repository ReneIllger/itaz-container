import os

from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello_world():
    APP_ENV = os.environ.get("APP_ENV", "development") 
    return f"<h1>Willkommen ITAZ!</h1> Environemnt = {APP_ENV}"

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)
