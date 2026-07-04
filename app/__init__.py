import os
import time
from flask import Flask
from .models import db, seed_data


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-insecure-flask-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "postgresql+psycopg2://notes:notes@localhost:5432/notesdb")
    app.config["JWT_SECRET"] = os.environ.get("JWT_SECRET", "dev-only-insecure-signing-key")

    # [OWASP A02] brak konfiguracji naglowkow bezpieczenstwa / CSP / HSTS - celowo w wariancie bazowym.
    # [OWASP A01/CSRF] brak jakiejkolwiek ochrony anty-CSRF - Flask nie ma jej domyslnie.

    db.init_app(app)

    from .auth import auth_bp
    from .notes import notes_bp
    from .main import main_bp
    from .api import api_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(notes_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    with app.app_context():
        # Baza w osobnym kontenerze moze jeszcze wstawac - kilka prob.
        for attempt in range(10):
            try:
                db.create_all()
                seed_data()
                break
            except Exception:
                if attempt == 9:
                    raise
                time.sleep(3)

    return app
