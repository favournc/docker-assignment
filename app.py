import os
import sqlite3
from functools import wraps
from datetime import datetime

from flask import (
    Flask,
    request,
    redirect,
    url_for,
    session,
    flash,
    render_template_string,
    g
)
from werkzeug.security import generate_password_hash, check_password_hash

# --------------------------------
# APPLICATION CONFIGURATION
# --------------------------------

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "change-this-secret-key-before-deployment"
)

DATABASE = os.environ.get(
    "DATABASE_PATH",
    "/data/familiarnnet.db"
)

os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row

    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    db.commit()


with app.app_context():
    init_db()


# --------------------------------
# AUTHENTICATION
# --------------------------------

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


def current_user():

    if "user_id" not in session:
        return None

    return get_db().execute(
        "SELECT id, fullname, email FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()


# --------------------------------
# PAGE DESIGN
# --------------------------------

BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>{{ title }} | Familiarnnet</title>

    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f4f6fb;
            color: #263238;
            line-height: 1.6;
        }

        header {
            background: #243b64;
            color: white;
            padding: 18px 7%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
        }

        .logo {
            font-size: 25px;
            font-weight: bold;
            color: white;
            text-decoration: none;
        }

        nav {
            display: flex;
            gap: 18px;
            flex-wrap: wrap;
        }

        nav a {
            color: white;
            text-decoration: none;
            font-size: 14px;
        }

        nav a:hover {
            color: #ffc857;
        }

        .container {
            width: 90%;
            max-width: 1000px;
            margin: 35px auto;
        }

        .hero {
            background: linear-gradient(135deg, #243b64, #4267a5);
            color: white;
            padding: 45px 30px;
            border-radius: 12px;
            margin-bottom: 25px;
        }

        .hero h1 {
            font-size: 32px;
            margin-bottom: 12px;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 3px 12px rgba(0,0,0,0.05);
        }

        h2 {
            margin-bottom: 15px;
            color: #243b64;
        }

        input, textarea {
            width: 100%;
            padding: 13px;
            border: 1px solid #ccd3df;
            border-radius: 6px;
            margin: 8px 0 16px;
            font-size: 15px;
            font-family: inherit;
        }

        textarea {
            min-height: 120px;
            resize: vertical;
        }

        label {
            font-weight: bold;
            font-size: 14px;
        }

        button, .btn {
            display: inline-block;
            background: #243b64;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 6px;
            cursor: pointer;
            text-decoration: none;
            font-size: 14px;
        }

        button:hover, .btn:hover {
            background: #4267a5;
        }

        .delete-btn {
            background: #b83232;
        }

        .delete-btn:hover {
            background: #8f2020;
        }

        .flash {
            padding: 12px;
            margin-bottom: 15px;
            border-radius: 6px;
            background: #e5edf9;
            color: #243b64;
        }

        .warning {
            background: #fff0d5;
            color: #805000;
        }

        .success {
            background: #e0f5e7;
            color: #176b35;
        }

        .error {
            background: #ffe1e1;
            color: #a02020;
        }

        .post {
            border-bottom: 1px solid #e5e8ee;
            padding: 18px 0;
        }

        .post:last-child {
            border-bottom: none;
        }

        .post h3 {
            color: #243b64;
            margin-bottom: 6px;
        }

        .post-meta {
            font-size: 12px;
            color: #777;
            margin-bottom: 10px;
        }

        .post-content {
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .small {
            font-size: 13px;
            color: #777;
        }

        .auth-box {
            max-width: 480px;
            margin: 40px auto;
        }

        .center {
            text-align: center;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #777;
            font-size: 13px;
        }

        @media(max-width: 600px) {
            header {
                padding: 16px 5%;
            }

            .hero h1 {
                font-size: 25px;
            }

            .container {
                width: 94%;
            }
        }
    </style>
</head>

<body>

<header>
    <a href="{{ url_for('home') }}" class="logo">
        Familiarnnet
    </a>

    <nav>
        <a href="{{ url_for('home') }}">Home</a>

        {% if user %}
            <a href="{{ url_for('dashboard') }}">Dashboard</a>
            <a href="{{ url_for('logout') }}">Logout</a>
        {% else %}
            <a href="{{ url_for('login') }}">Login</a>
            <a href="{{ url_for('register') }}">Register</a>
        {% endif %}
    </nav>
</header>

<div class="container">

    {% with messages = get_flashed_messages(with_categories=true) %}
        {% for category, message in messages %}
            <div class="flash {{ category }}">
                {{ message }}
            </div>
        {% endfor %}
    {% endwith %}

    {{ body|safe }}

</div>

<footer>
    &copy; 2026 Familiarnnet. Connecting families, strengthening bonds.
</footer>

</body>
</html>
"""


def render_page(title, content, **kwargs):

    body = render_template_string(content, **kwargs)

    return render_template_string(
        BASE_HTML,
        title=title,
        body=body,
        user=current_user()
    )


# --------------------------------
# HOMEPAGE
# --------------------------------

HOME_HTML = """
<div class="hero">
    <h1>Welcome to Familiarnnet</h1>

    <p>
        A place where families connect, communicate,
        share updates and stay together.
    </p>

    <br>

    {% if user %}
        <a href="{{ url_for('dashboard') }}" class="btn">
            Go to Dashboard
        </a>
    {% else %}
        <a href="{{ url_for('register') }}" class="btn">
            Join Familiarnnet
        </a>

        <a href="{{ url_for('login') }}" class="btn">
            Login
        </a>
    {% endif %}
</div>

<div class="card">
    <h2>Stay Connected</h2>

    <p>
        Share family announcements, celebrate special moments
        and keep everyone informed through one platform.
    </p>
</div>

<div class="card">
    <h2>Family Communication</h2>

    <p>
        Familiarnnet gives registered members a shared space
        to communicate and stay updated.
    </p>
</div>
"""


@app.route("/")
def home():

    return render_page(
        "Home",
        HOME_HTML
    )


# --------------------------------
# REGISTRATION
# --------------------------------

REGISTER_HTML = """
<div class="card auth-box">

    <h2>Create Your Account</h2>

    <p class="small">
        Join Familiarnnet and connect with your family.
    </p>

    <form method="POST">

        <label>Full Name</label>
        <input
            type="text"
            name="fullname"
            placeholder="Enter your full name"
            required
        >

        <label>Email Address</label>
        <input
            type="email"
            name="email"
            placeholder="Enter your email"
            required
        >

        <label>Password</label>
        <input
            type="password"
            name="password"
            placeholder="Create a password"
            minlength="8"
            required
        >

        <label>Confirm Password</label>
        <input
            type="password"
            name="confirm_password"
            placeholder="Confirm your password"
            minlength="8"
            required
        >

        <button type="submit">Create Account</button>

    </form>

    <br>

    <p class="small">
        Already registered?
        <a href="{{ url_for('login') }}">Login here</a>
    </p>

</div>
"""


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not fullname or not email or not password:
            flash("Please complete all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Your passwords do not match.", "error")
            return redirect(url_for("register"))

        db = get_db()

        existing_user = db.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_user:
            flash("An account with this email already exists.", "error")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        db.execute(
            """
            INSERT INTO users (fullname, email, password, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                fullname,
                email,
                hashed_password,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
        )

        db.commit()

        flash("Account created successfully. You can now log in.", "success")

        return redirect(url_for("login"))

    return render_page(
        "Register",
        REGISTER_HTML
    )


# --------------------------------
# LOGIN
# --------------------------------

LOGIN_HTML = """
<div class="card auth-box">

    <h2>Welcome Back</h2>

    <p class="small">
        Log in to your Familiarnnet account.
    </p>

    <form method="POST">

        <label>Email Address</label>
        <input
            type="email"
            name="email"
            placeholder="Your email address"
            required
        >

        <label>Password</label>
        <input
            type="password"
            name="password"
            placeholder="Your password"
            required
        >

        <button type="submit">Login</button>

    </form>

    <br>

    <p class="small">
        Don't have an account?
        <a href="{{ url_for('register') }}">Register here</a>
    </p>

</div>
"""


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()

        user = db.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["id"]

            flash("Welcome back!", "success")

            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.", "error")

        return redirect(url_for("login"))

    return render_page(
        "Login",
        LOGIN_HTML
    )


# --------------------------------
# DASHBOARD
# --------------------------------

DASHBOARD_HTML = """
<div class="hero">

    <h1>Hello, {{ user["fullname"] }}!</h1>

    <p>
        Welcome to your family communication dashboard.
    </p>

</div>

<div class="card">

    <h2>Share a Family Announcement</h2>

    <form method="POST" action="{{ url_for('create_post') }}">

        <label>Announcement Title</label>

        <input
            type="text"
            name="title"
            placeholder="Enter announcement title"
            maxlength="150"
            required
        >

        <label>Message</label>

        <textarea
            name="content"
            placeholder="Share your family update..."
            maxlength="10000"
            required
        ></textarea>

        <button type="submit">
            Publish Announcement
        </button>

    </form>

</div>

<div class="card">

    <h2>Family Announcements</h2>

    {% if posts %}

        {% for post in posts %}

            <div class="post">

                <h3>{{ post["title"] }}</h3>

                <div class="post-meta">
                    Posted by {{ post["fullname"] }}
                    on {{ post["created_at"] }}
                </div>

                <div class="post-content">{{ post["content"] }}</div>

                {% if post["user_id"] == user["id"] %}

                    <br>

                    <form
                        method="POST"
                        action="{{ url_for('delete_post', post_id=post['id']) }}"
                        onsubmit="return confirm('Delete this announcement?');"
                    >
                        <button type="submit" class="delete-btn">
                            Delete Announcement
                        </button>
                    </form>

                {% endif %}

            </div>

        {% endfor %}

    {% else %}

        <p>
            No announcements yet. Be the first to share something!
        </p>

    {% endif %}

</div>
"""


@app.route("/dashboard")
@login_required
def dashboard():

    db = get_db()

    posts = db.execute(
        """
        SELECT
            posts.id,
            posts.user_id,
            posts.title,
            posts.content,
            posts.created_at,
            users.fullname

        FROM posts

        JOIN users ON posts.user_id = users.id

        ORDER BY posts.id DESC
        """
    ).fetchall()

    return render_page(
        "Dashboard",
        DASHBOARD_HTML,
        user=current_user(),
        posts=posts
    )


# --------------------------------
# CREATE ANNOUNCEMENT
# --------------------------------

@app.route("/post", methods=["POST"])
@login_required
def create_post():

    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()

    if not title or not content:

        flash("Please enter both a title and message.", "error")

        return redirect(url_for("dashboard"))

    if len(title) > 150 or len(content) > 10000:
        flash("Your announcement is too long.", "error")
        return redirect(url_for("dashboard"))

    db = get_db()

    db.execute(
        """
        INSERT INTO posts (user_id, title, content, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (
            session["user_id"],
            title,
            content,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    db.commit()

    flash("Your family announcement has been published!", "success")

    return redirect(url_for("dashboard"))


# --------------------------------
# DELETE ANNOUNCEMENT
# --------------------------------

@app.route("/delete/<int:post_id>", methods=["POST"])
@login_required
def delete_post(post_id):

    db = get_db()

    result = db.execute(
        """
        DELETE FROM posts
        WHERE id = ? AND user_id = ?
        """,
        (post_id, session["user_id"])
    )

    db.commit()

    if result.rowcount:
        flash("Announcement deleted successfully.", "success")
    else:
        flash("Announcement not found or you cannot delete it.", "error")

    return redirect(url_for("dashboard"))


# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout")
def logout():

    session.clear()

    flash("You have successfully logged out.", "success")

    return redirect(url_for("home"))


# --------------------------------
# HEALTH CHECK
# --------------------------------

@app.route("/health")
def health():

    return {
        "status": "healthy",
        "application": "Familiarnnet"
    }, 200


# --------------------------------
# RUN APPLICATION
# --------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
