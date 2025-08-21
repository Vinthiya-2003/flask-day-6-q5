from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Score

app = Flask(__name__)
app.config["SECRET_KEY"] = "secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quiz.db"

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- Auth Routes ----------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        if User.query.filter_by(username=username).first():
            flash("Username already exists", "danger")
        else:
            db.session.add(User(username=username, password=password))
            db.session.commit()
            flash("Registration successful, please login", "success")
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            login_user(user)
            flash(f"Welcome {user.username}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))

# ---------- Quiz + Dashboard ----------
@app.route("/dashboard")
@login_required
def dashboard():
    scores = Score.query.filter_by(user_id=current_user.id).all()
    return render_template("dashboard.html", scores=scores)

@app.route("/quiz", methods=["GET","POST"])
@login_required
def quiz():
    questions = {
        "What is 2+2?": "4",
        "Capital of France?": "Paris",
        "Python is a ___?": "Language"
    }
    if request.method == "POST":
        score = 0
        for q, ans in questions.items():
            if request.form.get(q) == ans:
                score += 1
        db.session.add(Score(score=score, user_id=current_user.id))
        db.session.commit()
        flash(f"Quiz completed! You scored {score}", "success")
        return redirect(url_for("dashboard"))
    return render_template("quiz.html", questions=questions)

# ---------- Create DB ----------
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
