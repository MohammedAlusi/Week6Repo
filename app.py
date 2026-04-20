from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import create_engine, select, insert, update, func
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

from config import Config
from models import users, analysis_history  # Core tables

# ------------------------
# APP + DB SETUP
# ------------------------
app = Flask(__name__)
app.config.from_object(Config)

engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)


# ------------------------
# HOME
# ------------------------
@app.route('/')
def home():
    return render_template('login.html')


# ------------------------
# REGISTER
# ------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'GET':
        return render_template('register.html')

    data = request.form
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    with engine.connect() as conn:
        try:
            # check if user exists
            check_stmt = select(users).where(
                (users.c.username == username) |
                (users.c.email == email)
            )
            existing_user = conn.execute(check_stmt).fetchone()

            if existing_user:
                return jsonify({"error": "User already exists"}), 400

            # insert user
            insert_stmt = insert(users).values(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                created_at=datetime.utcnow()
            )

            result = conn.execute(insert_stmt)
            conn.commit()

            return jsonify({
                "message": "User created",
                "user_id": result.inserted_primary_key[0],
                "redirect": "/analyze"
            }), 201

        except SQLAlchemyError:
            conn.rollback()
            raise


# ------------------------
# LOGIN
# ------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'GET':
        return render_template('login.html')

    data = request.form
    username_or_email = data.get('username')
    password = data.get('password')

    with engine.connect() as conn:
        try:
            stmt = select(users).where(
                (users.c.username == username_or_email) |
                (users.c.email == username_or_email)
            )

            user = conn.execute(stmt).fetchone()

            if not user:
                return jsonify({"error": "User not found"}), 404

            if not check_password_hash(user.password_hash, password):
                return jsonify({"error": "Wrong password"}), 401

            # update last login
            update_stmt = update(users).where(
                users.c.id == user.id
            ).values(last_login=datetime.utcnow())

            conn.execute(update_stmt)
            conn.commit()

            return redirect(url_for('analyze', user_id=user.id))


        except SQLAlchemyError:
            conn.rollback()
            raise


# ------------------------
# ANALYZE PAGE
# ------------------------
@app.route('/analyze')
def analyze():
    return render_template('analyze.html')


# ------------------------
# SAVE ANALYSIS (CORE VERSION)
# ------------------------
@app.route('/save-analysis', methods=['POST'])
def save_analysis():

    data = request.json

    user_id = data.get("user_id")
    text = data.get("input_text")
    label = data.get("sentiment_label")
    score = data.get("confidence_score")

    with engine.connect() as conn:
        try:
            stmt = insert(analysis_history).values(
                user_id=user_id,
                input_text=text,
                sentiment_label=label,
                confidence_score=score,
                analysis_timestamp=datetime.utcnow()
            )

            conn.execute(stmt)
            conn.commit()

            return jsonify({"message": "Analysis saved"}), 201

        except SQLAlchemyError:
            conn.rollback()
            raise


# ------------------------
# PROFILE
# ------------------------
@app.route('/profile')
def profile():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    try:
        with engine.connect() as conn:
            # get user
            user_stmt = select(users).where(users.c.id == user_id)
            user = conn.execute(user_stmt).fetchone()

            if not user:
                return jsonify({"error": "User not found"}), 404

            # count analysis
            count_stmt = select(func.count()).select_from(
                analysis_history
            ).where(analysis_history.c.user_id == user_id)

            analysis_count = conn.execute(count_stmt).scalar()

        return render_template(
            "profile.html",
            user=user,
            analysis_count=analysis_count
        )

    except SQLAlchemyError as e:
        return jsonify({"error": "Database error", "details": str(e)}), 500


# ------------------------
# RUN APP
# ------------------------
if __name__ == "__main__":
    app.run(debug=True)