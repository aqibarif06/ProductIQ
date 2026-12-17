
import os
import random
from pathlib import Path

import pandas as pd

from flask import (
    Flask, request, render_template,
    redirect, url_for, session
)

from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

from sqlalchemy import or_
from sqlalchemy.engine import URL
from sqlalchemy.exc import IntegrityError

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

secret_key = os.getenv("SECRET_KEY")

if not secret_key:
    raise RuntimeError("SECRET_KEY is missing from .env")

app.secret_key = secret_key

# TiDB Cloud database configuration

database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 4000)),
    database=os.getenv("DB_NAME")
)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "connect_args": {
        "ssl": {
            "ca": "/etc/ssl/certs/ca-certificates.crt"
        },
        "connect_timeout": 15
    },
    "pool_pre_ping": True
}

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)


# ============================================================
# DATABASE MODEL
# ============================================================

class Signup(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

@app.cli.command("init-db")
def init_db():

    db.create_all()

    print("Database tables created successfully!")


# ============================================================
# LOAD PRODUCT DATA
# ============================================================

trending_products = pd.read_csv(
    BASE_DIR / "models" / "trending_products.csv"
)

train_data = pd.read_csv(
    BASE_DIR / "models" / "clean_data.csv"
)


# ============================================================
# RECOMMENDATION FUNCTIONS
# ============================================================

def truncate(text, length):

    text = str(text)

    if len(text) > length:
        return text[:length] + "..."

    return text


def content_based_recommendations(
    train_data,
    item_name,
    top_n=10
):

    if item_name not in train_data["Name"].values:

        print(f"Item '{item_name}' not found.")

        return pd.DataFrame()

    tfidf_vectorizer = TfidfVectorizer(
        stop_words="english"
    )

    tfidf_matrix_content = tfidf_vectorizer.fit_transform(
        train_data["Tags"].fillna("")
    )

    cosine_similarities_content = cosine_similarity(
        tfidf_matrix_content,
        tfidf_matrix_content
    )

    item_index = train_data[
        train_data["Name"] == item_name
    ].index[0]

    similar_items = list(
        enumerate(cosine_similarities_content[item_index])
    )

    similar_items = sorted(
        similar_items,
        key=lambda x: x[1],
        reverse=True
    )

    top_similar_items = similar_items[1:top_n + 1]

    recommended_item_indices = [
        item[0] for item in top_similar_items
    ]

    recommended_items_details = train_data.iloc[
        recommended_item_indices
    ][
        [
            "Name",
            "ReviewCount",
            "Brand",
            "ImageURL",
            "Rating"
        ]
    ]

    return recommended_items_details


# ============================================================
# PRODUCT DISPLAY CONFIGURATION
# ============================================================

random_image_urls = [
    "static/img/img_1.png",
    "static/img/img_2.png",
    "static/img/img_3.png",
    "static/img/img_4.png",
    "static/img/img_5.png",
    "static/img/img_6.png",
    "static/img/img_7.png",
    "static/img/img_8.png"
]

price_list = [
    40, 50, 60, 70, 100,
    122, 106, 50, 30, 50
]


def get_product_images(count):

    return [
        random.choice(random_image_urls)
        for _ in range(count)
    ]


def render_home(**kwargs):

    return render_template(
        "index.html",
        trending_products=trending_products.head(8),
        truncate=truncate,
        random_product_image_urls=get_product_images(8),
        random_price=random.choice(price_list),
        **kwargs
    )


# ============================================================
# HOME ROUTES
# ============================================================

@app.route("/")
def index():

    return render_home()


@app.route("/index")
def indexredirect():

    return redirect(url_for("index"))


@app.route("/main")
def main():
    return render_template(
        "main.html",
        content_based_rec=pd.DataFrame(),
        message=None
    )


# ============================================================
# SIGNUP ROUTE
# ============================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        username = request.form.get("username", "").strip()

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        if not username or not email or not password:

            return render_home(
                signup_message="All fields are required."
            )

        existing_user = Signup.query.filter(
            or_(
                Signup.username == username,
                Signup.email == email
            )
        ).first()

        if existing_user:

            return render_home(
                signup_message="Username or email already exists."
            )

        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        new_user = Signup(
            username=username,
            email=email,
            password=hashed_password
        )

        try:

            db.session.add(new_user)

            db.session.commit()

            session["user_id"] = new_user.id
            session["username"] = new_user.username

            return render_home(
                signup_message="User registered successfully!"
            )

        except IntegrityError:

            db.session.rollback()

            return render_home(
                signup_message="Username or email already exists."
            )

    return render_home()


# ============================================================
# SIGNIN ROUTE
# ============================================================

@app.route("/signin", methods=["GET", "POST"])
def signin():

    if request.method == "POST":

        username = request.form.get(
            "signinUsername", ""
        ).strip()

        password = request.form.get(
            "signinPassword", ""
        )

        user = Signup.query.filter_by(
            username=username
        ).first()

        if user and bcrypt.check_password_hash(
            user.password, password
        ):

            session["user_id"] = user.id
            session["username"] = user.username

            return render_home(
                signup_message="Signed in successfully!"
            )

        return render_home(
            signup_message="Invalid username or password."
        )

    return render_home()


# ============================================================
# LOGOUT ROUTE
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("index"))


# ============================================================
# PRODUCT RECOMMENDATION ROUTE
# ============================================================


@app.route("/recommendations", methods=["GET", "POST"])
def recommendations():

    empty_recommendations = pd.DataFrame()

    if request.method == "POST":

        prod = request.form.get("prod", "").strip()

        try:
            nbr = int(request.form.get("nbr") or 10)

            if nbr < 1 or nbr > 50:
                raise ValueError

        except (ValueError, TypeError):

            return render_template(
                "main.html",
                content_based_rec=empty_recommendations,
                message="Please enter a valid recommendation count."
            )

        content_based_rec = content_based_recommendations(
            train_data,
            prod,
            top_n=nbr
        )

        if content_based_rec.empty:

            return render_template(
                "main.html",
                content_based_rec=empty_recommendations,
                message="No recommendations available for this product."
            )

        return render_template(
            "main.html",
            content_based_rec=content_based_rec,
            truncate=truncate,
            random_product_image_urls=get_product_images(
                len(content_based_rec)
            ),
            random_price=random.choice(price_list)
        )

    return render_template(
        "main.html",
        content_based_rec=empty_recommendations,
        message=None
    )

# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    app.run(debug=False)
