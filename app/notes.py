import urllib.request
from flask import Blueprint, request, render_template, redirect
from sqlalchemy import text
from .models import db, Note
from .auth_utils import login_required, current_user

notes_bp = Blueprint("notes", __name__)


@notes_bp.route("/notes")
@login_required
def index():
    notes = Note.query.filter_by(owner_id=current_user().id).all()
    return render_template("notes/index.html", notes=notes)


@notes_bp.route("/notes/<int:note_id>")
@login_required
def view(note_id):
    # [OWASP A01 - IDOR] pobranie po samym id, BEZ weryfikacji wlasciciela - celowo w wariancie bazowym
    note = db.get_or_404(Note, note_id)
    return render_template("notes/view.html", note=note)


@notes_bp.route("/notes/new")
@login_required
def create_form():
    return render_template("notes/create.html")


@notes_bp.route("/notes", methods=["POST"])
@login_required
def create():
    note = Note(owner_id=current_user().id, title=request.form["title"], body=request.form["body"])
    db.session.add(note)
    db.session.commit()
    return redirect("/notes")


@notes_bp.route("/notes/<int:note_id>/edit")
@login_required
def edit_form(note_id):
    note = db.get_or_404(Note, note_id)  # [OWASP A01] brak weryfikacji wlasciciela
    return render_template("notes/edit.html", note=note)


@notes_bp.route("/notes/<int:note_id>/edit", methods=["POST"])
@login_required
def edit(note_id):
    note = db.get_or_404(Note, note_id)  # [OWASP A01] brak weryfikacji wlasciciela
    note.title = request.form["title"]
    note.body = request.form["body"]
    db.session.commit()
    return redirect(f"/notes/{note_id}")


@notes_bp.route("/notes/<int:note_id>/delete", methods=["POST"])
@login_required
def delete(note_id):
    note = db.get_or_404(Note, note_id)  # [OWASP A01] brak weryfikacji wlasciciela
    db.session.delete(note)
    db.session.commit()
    return redirect("/notes")


@notes_bp.route("/notes/search")
@login_required
def search():
    q = request.args.get("q", "")
    # [OWASP A05 - SQL Injection] surowy SQL z interpolacja - celowo w wariancie bazowym.
    # Idiomatyczne zapytanie ORM byloby bezpieczne; tu odwzorowujemy typowy blad poczatkujacego.
    uid = current_user().id
    sql = f"SELECT * FROM notes WHERE owner_id = {uid} AND title ILIKE '%{q}%'"
    notes = Note.query.from_statement(text(sql)).all()
    return render_template("notes/index.html", notes=notes, query=q)


@notes_bp.route("/notes/import", methods=["POST"])
@login_required
def import_url():
    url = request.form["url"]
    # [OWASP A01 - SSRF] serwer pobiera dowolny URL bez walidacji - celowo w wariancie bazowym
    with urllib.request.urlopen(url) as resp:
        content = resp.read().decode("utf-8", errors="replace")
    note = Note(owner_id=current_user().id, title=f"Import z {url}", body=content)
    db.session.add(note)
    db.session.commit()
    return redirect("/notes")
