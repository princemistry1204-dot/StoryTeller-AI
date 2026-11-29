from flask import Flask, request, jsonify, abort
from flask_cors import CORS
from datetime import datetime

from database import init_db, get_db_connection
from auth import login_user, register_user
from ai import generate_story, get_followup_answer
from schemas import User, UserCreate, Story, StoryCreate, ChatRequest, ChatResponse

app = Flask(__name__)
CORS(app)

# Initialize database on startup
with app.app_context():
    init_db()

# --- AUTH ROUTES ---

@app.route("/auth/register", methods=["POST"])
def register():
    try:
        data = request.get_json()
        user_create = UserCreate(**data)
        success, msg = register_user(user_create)
        if not success:
            return jsonify({"detail": msg}), 400
        return jsonify({"message": msg}), 200
    except Exception as e:
        return jsonify({"detail": str(e)}), 400

@app.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    user = login_user(email, password)
    if not user:
        return jsonify({"detail": "Invalid credentials"}), 401

    # Return user as dict (matching the User schema)
    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "language": user.language
    }), 200

# --- STORY ROUTES ---

@app.route("/stories/generate", methods=["POST"])
def create_story():
    try:
        data = request.get_json()
        req = StoryCreate(**data)
        res = generate_story(req.prompt, req.language)
        title = req.prompt[:30] + "..." if len(req.prompt) > 30 else req.prompt

        with get_db_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO chats (user_id, title, story, moral) VALUES (?, ?, ?, ?)",
                (req.user_id, title, res.story, res.moral)
            )
            conn.commit()
            chat_id = cursor.lastrowid

        return jsonify({
            "id": chat_id,
            "title": title,
            "story": res.story,
            "moral": res.moral,
            "questions": res.follow_up_questions
        }), 200
    except Exception as e:
        return jsonify({"detail": str(e)}), 500

@app.route("/stories", methods=["GET"])
def list_stories():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"detail": "user_id is required"}), 400

    with get_db_connection() as conn:
        chats = conn.execute(
            "SELECT id, title, story FROM chats WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        ).fetchall()

    return jsonify([
        {
            "id": c['id'],
            "title": c['title'],
            "preview": c['story'][:100] + "..."
        } for c in chats
    ]), 200

@app.route("/stories/<int:story_id>", methods=["GET"])
def get_story(story_id):
    with get_db_connection() as conn:
        chat = conn.execute("SELECT * FROM chats WHERE id = ?", (story_id,)).fetchone()
        if not chat:
            return jsonify({"detail": "Story not found"}), 404

        created_at = chat['created_at']
        if isinstance(created_at, str):
            created_at = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')

    return jsonify({
        "id": chat['id'],
        "title": chat['title'],
        "story": chat['story'],
        "moral": chat['moral'],
        "created_at": created_at.isoformat()
    }), 200

@app.route("/stories/<int:story_id>/chat", methods=["POST"])
def chat_with_story(story_id):
    try:
        data = request.get_json()
        req = ChatRequest(**data)
        answer = get_followup_answer(story_id, req.question)

        with get_db_connection() as conn:
            conn.execute("INSERT INTO messages (chat_id, role, content) VALUES (?, 'user', ?)", (story_id, req.question))
            conn.execute("INSERT INTO messages (chat_id, role, content) VALUES (?, 'assistant', ?)", (story_id, answer))
            conn.commit()

        return jsonify({"answer": answer}), 200
    except Exception as e:
        return jsonify({"detail": str(e)}), 500

# --- ADMIN ROUTES ---

@app.route("/admin/users", methods=["GET"])
def get_users():
    with get_db_connection() as conn:
        users = conn.execute("SELECT id, name, email FROM users WHERE role = 'user'").fetchall()
    return jsonify([dict(u) for u in users]), 200

@app.route("/admin/users/<int:user_id>/history", methods=["GET"])
def get_user_history(user_id):
    with get_db_connection() as conn:
        chats = conn.execute(
            "SELECT id, title, story, moral, created_at FROM chats WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        ).fetchall()

        history = []
        for c in chats:
            msgs = conn.execute("SELECT role, content FROM messages WHERE chat_id = ? ORDER BY created_at ASC", (c['id'],)).fetchall()
            history.append({
                **dict(c),
                "messages": [dict(m) for m in msgs]
            })
    return jsonify(history), 200

if __name__ == "__main__":
    # Run on port 8000 to match Frontend configuration
    app.run(host="0.0.0.0", port=8000, debug=True)
