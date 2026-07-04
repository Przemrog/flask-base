import os
from flask import Blueprint, request, render_template, redirect, send_from_directory
from .models import db, Note
from .auth_utils import login_required, current_user

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    return redirect("/notes")


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = current_user()
    if request.method == "POST":
        f = request.files.get("avatar")
        if f and f.filename:
            # [OWASP A02/A08] brak walidacji typu/rozszerzenia i uzycie oryginalnej nazwy pliku - celowo
            os.makedirs("uploads", exist_ok=True)
            f.save(os.path.join("uploads", f.filename))
            user.avatar_path = "/avatars/" + f.filename
            db.session.commit()
        return redirect("/profile")
    return render_template("profile.html", user=user)


@main_bp.route("/avatars/<path:filename>")
def avatars(filename):
    return send_from_directory("uploads", filename)


@main_bp.route("/admin")
@login_required
def admin():
    # [OWASP A01 - eskalacja pionowa] brak weryfikacji roli ADMIN - dostepny dla kazdego zalogowanego
    notes = Note.query.all()
    return render_template("admin.html", notes=notes)


@main_bp.route("/debug/error")
@login_required
def debug_error():
    # [OWASP A10] celowe wejscie w stan wyjatkowy; przy debug=True traceback wycieka do klienta
    value = int(request.args.get("input"))
    return f"Parsed: {value}"
