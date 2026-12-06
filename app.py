"""Part 4 - Web Application & User Interface (Flask).
Run:  pip install flask  &&  python app.py   ->  http://127.0.0.1:5000
All data/matching calls go through services.py (the single integration point)."""
from datetime import date, datetime
from flask import Flask, render_template, request, redirect, url_for, flash, abort
import services

app = Flask(__name__)
app.secret_key = "change-me"

CATEGORIES = ["Bag", "Wallet", "Phone", "Keys", "Laptop", "Clothing", "ID / Card", "Books", "Electronics", "Other"]
COLORS = ["Black", "White", "Grey", "Blue", "Navy", "Red", "Green", "Yellow", "Brown", "Pink", "Purple", "Orange", "Multicolor"]
REQUIRED = {"item_name": "Item name", "category": "Category", "color": "Color",
            "description": "Description", "location": "Location", "date": "Date",
            "contact_name": "Your name", "contact_email": "Contact email"}


@app.context_processor
def inject_globals():
    return {"today": date.today().isoformat(), "notif_count": services.unread_notification_count()}


@app.route("/")
def home():
    return render_template("index.html", stats=services.get_stats(), recent=services.list_reports(limit=4))


def validate(form):
    errors = {k: f"{label} is required." for k, label in REQUIRED.items() if not form.get(k, "").strip()}
    if form.get("date") and "date" not in errors:
        try:
            if datetime.strptime(form["date"], "%Y-%m-%d").date() > date.today():
                errors["date"] = "Date can't be in the future."
        except ValueError:
            errors["date"] = "Enter a valid date."
    if form.get("contact_email") and "@" not in form["contact_email"]:
        errors["contact_email"] = "Enter a valid email address."
    return errors


@app.route("/report/<kind>", methods=["GET", "POST"])
def report(kind):
    if kind not in ("lost", "found"):
        abort(404)
    errors = {}
    if request.method == "POST":
        errors = validate(request.form)
        if not errors:
            new_id = services.add_report(kind, {k: request.form.get(k, "").strip() for k in
                                                list(REQUIRED) + ["verification_detail"]})
            flash(f"Your {kind} report was saved.", "ok")
            return redirect(url_for("matches", kind=kind, report_id=new_id))
        flash("Fix the highlighted fields and submit again.", "error")
    return render_template("report_form.html", kind=kind, errors=errors, form=request.form,
                           categories=CATEGORIES, colors=COLORS)


@app.route("/matches/<kind>/<int:report_id>")
def matches(kind, report_id):
    item = services.get_report(kind, report_id)
    if not item:
        abort(404)
    results = services.get_matches(kind, report_id)
    return render_template("matches.html", kind=kind, item=item, results=results)


@app.route("/dashboard")
def dashboard():
    status = request.args.get("status", "")
    kind = request.args.get("kind", "")
    q = request.args.get("q", "").strip()
    rows = services.list_reports(kind=kind or None, status=status or None, query=q or None)
    return render_template("dashboard.html", rows=rows, status=status, kind=kind, q=q,
                           notes=services.get_notifications())


@app.route("/verify/<int:lost_id>/<int:found_id>", methods=["GET", "POST"])
def verify(lost_id, found_id):
    lost, found = services.get_report("lost", lost_id), services.get_report("found", found_id)
    if not lost or not found:
        abort(404)
    if request.method == "POST":
        answers = {k: request.form.get(k, "").strip() for k in ("proof", "marks", "contents")}
        if not answers["proof"]:
            flash("Describe something only the owner would know.", "error")
        else:
            services.submit_claim(lost_id, found_id, answers)
            flash("Claim sent. Staff will review it and update the status.", "ok")
            return redirect(url_for("dashboard"))
    return render_template("verify.html", lost=lost, found=found)


if __name__ == "__main__":
    app.run(debug=True)
