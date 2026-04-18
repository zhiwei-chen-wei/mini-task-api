from flask import Flask, request, jsonify
import jwt
import requests as req
from datetime import datetime, timedelta
from functools import wraps
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

SECRET_KEY      = os.getenv("SECRET_KEY", "fallback_secret_for_dev_only")
APP_USERNAME    = os.getenv("APP_USERNAME", "student")
APP_PASSWORD    = os.getenv("APP_PASSWORD", "1234")
EXTERNAL_API_URL = os.getenv("EXTERNAL_API_URL", "https://suzu-api.onrender.com/tasks")

# ========== In-memory storage ==========
USERS = {APP_USERNAME: APP_PASSWORD}
tasks = [
    {"id": 1, "title": "Do homework", "status": "pending"},
    {"id": 2, "title": "Read Flask docs", "status": "done"},
]
next_id = 3


# ========== Helper ==========
def generate_token(username):
    payload = {
        "sub": username,
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def require_token(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": {"code": 401, "message": "Unauthorized"}}), 401
        token = auth.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.current_user = payload["sub"]
        except jwt.ExpiredSignatureError:
            return jsonify({"error": {"code": 401, "message": "Token expired"}}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": {"code": 401, "message": "Invalid token"}}), 401
        return f(*args, **kwargs)
    return decorated


# ========== Root ==========
@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "message": "Welcome to the Suzu API!",
        "status": "success"
    })



@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": {"code": 400, "message": "Request body required"}}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": {"code": 400, "message": "username and password required"}}), 400

    if USERS.get(username) != password:
        return jsonify({"error": {"code": 401, "message": "Invalid credentials"}}), 401

    token = generate_token(username)
    return jsonify({"token": token})


# ========== 3.2 GET /tasks ==========
@app.route("/tasks", methods=["GET"])
@require_token
def get_tasks():
    return jsonify({"tasks": tasks})


# ========== 3.3 POST /tasks ==========
@app.route("/tasks", methods=["POST"])
@require_token
def create_task():
    global next_id

    if not request.is_json:
        return jsonify({"error": {"code": 415, "message": "Content-Type must be application/json"}}), 415

    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": {"code": 400, "message": "Title is required"}}), 400

    title = data["title"].strip()
    if not title:
        return jsonify({"error": {"code": 400, "message": "Title must not be empty"}}), 400

    status = data.get("status", "pending")
    new_task = {"id": next_id, "title": title, "status": status}
    tasks.append(new_task)
    next_id += 1

    return jsonify({"message": "Task created", "task": new_task}), 201


# ========== 3.4 GET /external-tasks ==========
@app.route("/external-tasks", methods=["GET"])
@require_token
def external_tasks():
    try:
        response = req.get(EXTERNAL_API_URL, timeout=5)
        response.raise_for_status()
        external = response.json().get("tasks", [])
    except req.exceptions.Timeout:
        return jsonify({"error": {"code": 502, "message": "External API timeout"}}), 502
    except req.exceptions.RequestException:
        return jsonify({"error": {"code": 502, "message": "Failed to reach external API"}}), 502

    return jsonify({
        "my_tasks": tasks,
        "external_tasks": external
    })


# ========== Error handlers ==========
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": {"code": 404, "message": "Endpoint not found"}}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": {"code": 405, "message": "Method not allowed"}}), 405


if __name__ == "__main__":
    app.run(debug=True, port=5000)
