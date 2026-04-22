import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'super-secure-manager-key'

# --- FILE PATHS ---
USERS_FILE = 'users.json'
HISTORY_FILE = 'history.json'

# --- INITIALIZE JSON FILES ---
def init_files():
    for file in [USERS_FILE, HISTORY_FILE]:
        if not os.path.exists(file):
            with open(file, 'w') as f:
                json.dump([], f)

init_files()

def load_data(filename):
    with open(filename, 'r') as f:
        return json.load(f)

def save_data(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)

# --- ROUTES ---

@app.route('/')
def home():
    if "user_id" in session:
        return redirect(url_for('analyze'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        users = load_data(USERS_FILE)
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if any(u['username'] == username or u['email'] == email for u in users):
            flash("Username or Email already exists!", "danger")
            return redirect(url_for('register'))

        new_user = {
            "id": len(users) + 1,
            "username": username,
            "email": email,
            "password_hash": generate_password_hash(password),
            "created_at": datetime.now().strftime("%Y-%m-%d")
        }
        users.append(new_user)
        save_data(USERS_FILE, users)
        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = load_data(USERS_FILE)
        # Use 'username' to match the HTML input name
        identifier = request.form.get('username') 
        password = request.form.get('password')

        user = next((u for u in users if u['username'] == identifier or u['email'] == identifier), None)

        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session["user_id"] = user['id']
            session["username"] = user['username']
            return redirect(url_for('analyze'))
        
        flash("Invalid username/email or password.", "danger")
    return render_template('login.html')

@app.route('/analyze', methods=['GET', 'POST'])
def analyze():
    if "user_id" not in session:
        return redirect(url_for('login'))

    result = None
    if request.method == 'POST':
        text = request.form.get('text')
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        label = "Positive" if polarity > 0.1 else "Negative" if polarity < -0.1 else "Neutral"
        
        history = load_data(HISTORY_FILE)
        new_entry = {
            "user_id": session["user_id"],
            "input_text": text,
            "sentiment_label": label,
            "confidence_score": round(abs(polarity), 2),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        history.append(new_entry)
        save_data(HISTORY_FILE, history)
        result = {"label": label, "score": round(polarity, 2)}

    return render_template('analyze.html', result=result)

@app.route('/history')
def history():
    if "user_id" not in session:
        return redirect(url_for('login'))
    
    all_history = load_data(HISTORY_FILE)
    # Match the variable name 'logs' used in your template
    user_logs = [log for log in all_history if log['user_id'] == session["user_id"]]
    return render_template('history.html', logs=user_logs)

@app.route('/profile')
def profile():
    if "user_id" not in session:
        return redirect(url_for('login'))

    users = load_data(USERS_FILE)
    user = next((u for u in users if u['id'] == session["user_id"]), None)
    
    all_history = load_data(HISTORY_FILE)
    count = sum(1 for log in all_history if log['user_id'] == session["user_id"])

    return render_template("profile.html", user=user, analysis_count=count)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)