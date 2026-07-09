from flask import Flask
from backend.config import Config
from backend.extensions import db, jwt, cors
from backend.routes.auth import auth_bp
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app)

    app.register_blueprint(auth_bp)

    with app.app_context():
        db.create_all()

    @app.route('/')
    def index():
        return {"message": "Placement Portal API"}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
