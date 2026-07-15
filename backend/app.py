from flask import Flask
from backend.config import Config
from backend.extensions import db, jwt, cors, cache, mail
import os


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app)
    cache.init_app(app)
    mail.init_app(app)

    # Register blueprints
    from backend.routes.auth import auth_bp
    from backend.routes.admin import admin_bp
    from backend.routes.company import company_bp
    from backend.routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(student_bp)

    with app.app_context():
        db.create_all()
        # Make sure exports folder exists
        os.makedirs(app.config.get('EXPORTS_FOLDER', 'exports'), exist_ok=True)

        # Create default admin if it doesn't exist
        from backend.models.user import User
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin_email = app.config.get('ADMIN_EMAIL', 'admin@portal.com')
            new_admin = User(
                name="Admin",
                email=admin_email,
                role="admin"
            )
            new_admin.set_password("admin123")
            db.session.add(new_admin)
            db.session.commit()
            print(f"Default admin created: {admin_email} / admin123")

    @app.route('/')
    def index():
        return {"message": "Placement Portal API"}

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
