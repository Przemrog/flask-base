from flask import Blueprint, request, render_template, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from .models import db, User

auth_bp = Blueprint("auth", __name__)


# [OWASP A01/CSRF] formularze POST bez tokenu anty-CSRF - Flask nie ma ochrony domyslnie.

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        if User.query.filter_by(email=email).first():
            return render_template("register.html", error="Konto o tym adresie juz istnieje.")
        # [OWASP A07] brak polityki zlozonosci hasla - akceptowane dowolne haslo (wariant bazowy)
        u = User(email=email, password_hash=generate_password_hash(password), role="USER")
        db.session.add(u)
        db.session.commit()
        session["user_id"] = u.id
        return redirect("/notes")
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        u = User.query.filter_by(email=email).first()
        # [OWASP A07] brak limitu prob i blokady konta; [A09] brak audytu nieudanego logowania
        if u and check_password_hash(u.password_hash, password):
            session["user_id"] = u.id
            return redirect("/notes")
        return render_template("login.html", error="Nieprawidlowy email lub haslo.")
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")
