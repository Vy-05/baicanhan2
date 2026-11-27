import os
from functools import wraps
from urllib.parse import quote_plus

from dotenv import load_dotenv
from flask import (Flask, abort, flash, redirect, render_template, request,
                   session, url_for)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://{u}:{p}@{h}:{port}/{d}?charset=utf8mb4".format(
        u=os.environ["DB_USER"],
        p=quote_plus(os.environ["DB_PASSWORD"]),
        h=os.environ.get("DB_HOST", "127.0.0.1"),
        port=os.environ.get("DB_PORT", "3306"),
        d=os.environ["DB_NAME"],
    )
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


@app.context_processor
def inject_owner():
    return {"owner": os.environ.get("APP_OWNER", "")}


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  # chỉ lưu băm


class Book(db.Model):
    __tablename__ = "books"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(120), nullable=False)
    year = db.Column(db.Integer)
    note = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)


with app.app_context():
    db.create_all()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def parse_year(value):
    value = (value or "").strip()
    return int(value) if value.isdigit() else None


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 6:
            flash("Tên đăng nhập từ 3 ký tự, mật khẩu từ 6 ký tự.", "error")
        elif User.query.filter_by(username=username).first():
            flash("Tên đăng nhập đã tồn tại.", "error")
        else:
            db.session.add(User(username=username,
                                password=generate_password_hash(password)))
            db.session.commit()
            flash("Đăng ký thành công. Hãy đăng nhập.", "ok")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(
            username=request.form.get("username", "").strip()).first()
        if user and check_password_hash(user.password,
                                        request.form.get("password", "")):
            session.clear()
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("index"))
        flash("Sai tên đăng nhập hoặc mật khẩu.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    books = (Book.query.filter_by(user_id=session["user_id"])
             .order_by(Book.id.desc()).all())
    return render_template("index.html", books=books)


@app.route("/add", methods=["POST"])
@login_required
def add():
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    if not title or not author:
        flash("Cần nhập tên sách và tác giả.", "error")
    else:
        db.session.add(Book(title=title, author=author,
                            year=parse_year(request.form.get("year")),
                            note=request.form.get("note", "").strip(),
                            user_id=session["user_id"]))
        db.session.commit()
        flash("Đã thêm sách.", "ok")
    return redirect(url_for("index"))


def own_book_or_404(book_id):
    book = db.session.get(Book, book_id)
    if book is None or book.user_id != session["user_id"]:
        abort(404)
    return book


@app.route("/edit/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit(book_id):
    book = own_book_or_404(book_id)
    if request.method == "POST":
        book.title = request.form.get("title", "").strip() or book.title
        book.author = request.form.get("author", "").strip() or book.author
        book.year = parse_year(request.form.get("year"))
        book.note = request.form.get("note", "").strip()
        db.session.commit()
        flash("Đã lưu thay đổi.", "ok")
        return redirect(url_for("index"))
    return render_template("edit.html", book=book)


@app.route("/delete/<int:book_id>", methods=["POST"])
@login_required
def delete(book_id):
    db.session.delete(own_book_or_404(book_id))
    db.session.commit()
    flash("Đã xóa sách.", "ok")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
