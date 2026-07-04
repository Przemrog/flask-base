import datetime
from functools import wraps
import jwt
from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash
from .models import db, Note, User

api_bp = Blueprint("api", __name__)


def make_token(user):
    # [OWASP A07/A08] token dlugozyjacy (24h), bez issuer/audience - celowo w wariancie bazowym
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24),
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")


def jwt_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify(error="unauthorized"), 401
        try:
            # [OWASP A08] walidacja tylko podpisu i czasu zycia; bez issuer/audience
            payload = jwt.decode(auth[7:], current_app.config["JWT_SECRET"], algorithms=["HS256"])
        except Exception:
            return jsonify(error="unauthorized"), 401
        request.user_id = int(payload["sub"])
        return f(*args, **kwargs)
    return wrapper


@api_bp.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True, silent=True) or {}
    u = User.query.filter_by(email=data.get("email")).first()
    if not u or not check_password_hash(u.password_hash, data.get("password", "")):
        return jsonify(error="unauthorized"), 401
    return jsonify(token=make_token(u))


@api_bp.route("/api/notes")
@jwt_required
def api_notes():
    notes = Note.query.filter_by(owner_id=request.user_id).all()
    return jsonify([{"id": n.id, "title": n.title, "body": n.body} for n in notes])


@api_bp.route("/api/notes/<int:note_id>")
@jwt_required
def api_note(note_id):
    # [OWASP A01 - IDOR] brak weryfikacji wlasciciela - celowo w wariancie bazowym
    n = db.get_or_404(Note, note_id)
    return jsonify({"id": n.id, "title": n.title, "body": n.body, "owner_id": n.owner_id})
