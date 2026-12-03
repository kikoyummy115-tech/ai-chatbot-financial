import uuid
import requests
from flask import Flask, render_template, request, jsonify, redirect, url_for
from db.db import get_db, init_db

app = Flask(__name__)

RASA_URL = "http://localhost:5005/webhooks/rest/webhook"


@app.route("/" , methods=["GET"])
def index():
    return redirect(url_for("ai_chat"))


@app.route("/chat", methods=["GET"])
def ai_chat():
    return render_template("index.html")


@app.route("/api/conversations", methods=["POST"])
def create_conversation():
    conversation_id = uuid.uuid4()

    try:
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO conversations (id)
                VALUES (%s)
                """,
                (conversation_id,)
            )

        return jsonify({
            "id": str(conversation_id),
            "title": "New conversation"
        }), 201

    except Exception:
        app.logger.exception("Could not create conversation")
        return jsonify({"error": "Could not create a new conversation."}), 500


@app.route("/api/conversations", methods=["GET"])
def list_conversations():
    try:
        with get_db() as conn:
            rows = conn.execute(
                """
                SELECT id, title, updated_at
                FROM conversations
                ORDER BY updated_at DESC
                """
            ).fetchall()

        return jsonify([
            {
                "id": str(row[0]),
                "title": row[1],
                "updated_at": row[2].isoformat()
            }
            for row in rows
        ])

    except Exception:
        app.logger.exception("Could not load conversations")
        return jsonify({"error": "Could not load conversations."}), 500


@app.route(
    "/api/conversations/<uuid:conversation_id>/messages",
    methods=["GET"]
)
def load_messages(conversation_id):
    try:
        with get_db() as conn:
            exists = conn.execute(
                "SELECT id FROM conversations WHERE id = %s",
                (conversation_id,)
            ).fetchone()

            if not exists:
                return jsonify({"error": "Conversation not found."}), 404

            rows = conn.execute(
                """
                SELECT role, content
                FROM messages
                WHERE conversation_id = %s
                ORDER BY id ASC
                """,
                (conversation_id,)
            ).fetchall()

        return jsonify([
            {"role": row[0], "content": row[1]}
            for row in rows
        ])

    except Exception:
        app.logger.exception("Could not load messages")
        return jsonify({"error": "Could not load messages."}), 500


@app.route("/api/chat", methods=["POST"])
def chat_api():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    conversation_id = data.get("conversation_id")

    if not message or not conversation_id:
        return jsonify({
            "error": "A message and conversation ID are required."
        }), 400

    try:
        conversation_id = uuid.UUID(conversation_id)
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid conversation ID."}), 400

    try:
        # Verify the conversation and save the user's message.
        with get_db() as conn:
            exists = conn.execute(
                "SELECT id FROM conversations WHERE id = %s",
                (conversation_id,)
            ).fetchone()

            if not exists:
                return jsonify({
                    "error": "Conversation not found."
                }), 404

            conn.execute(
                """
                INSERT INTO messages (conversation_id, role, content)
                VALUES (%s, 'user', %s)
                """,
                (conversation_id, message)
            )

            conn.execute(
                """
                UPDATE conversations
                SET title = CASE
                    WHEN title = 'New conversation'
                    THEN LEFT(%s, 60)
                    ELSE title
                END,
                updated_at = NOW()
                WHERE id = %s
                """,
                (message, conversation_id)
            )

    except Exception:
        app.logger.exception("Could not save user message")
        return jsonify({"error": "Could not save your message."}), 500

    # Use the conversation UUID as Rasa's sender ID.
    try:
        response = requests.post(
            RASA_URL,
            json={
                "sender": str(conversation_id),
                "message": message
            },
            timeout=60
        )
        response.raise_for_status()
        rasa_messages = response.json()

    except requests.RequestException:
        app.logger.exception("Rasa request failed")
        return jsonify({
            "error": "Cannot connect to Rasa. Please try again."
        }), 502

    replies = [
        item["text"]
        for item in rasa_messages
        if item.get("text")
    ]

    try:
        with get_db() as conn:
            for reply in replies:
                conn.execute(
                    """
                    INSERT INTO messages (conversation_id, role, content)
                    VALUES (%s, 'assistant', %s)
                    """,
                    (conversation_id, reply)
                )

            conn.execute(
                """
                UPDATE conversations
                SET updated_at = NOW()
                WHERE id = %s
                """,
                (conversation_id,)
            )

    except Exception:
        app.logger.exception("Could not save bot replies")
        return jsonify({
            "error": "Penny replied, but saving the reply failed."
        }), 500

    return jsonify({"replies": replies})


# Rename a saved conversation
@app.route("/api/conversations/<uuid:conversation_id>", methods=["PATCH"])
def rename_conversation(conversation_id):
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()

    if not title:
        return jsonify({"error": "Title cannot be empty."}), 400

    if len(title) > 100:
        return jsonify({
            "error": "Title must be 100 characters or fewer."
        }), 400

    try:
        with get_db() as conn:
            row = conn.execute(
                """
                UPDATE conversations
                SET title = %s, updated_at = NOW()
                WHERE id = %s
                RETURNING id, title, updated_at
                """,
                (title, conversation_id)
            ).fetchone()

        if row is None:
            return jsonify({
                "error": "Conversation not found."
            }), 404

        return jsonify({
            "id": str(row[0]),
            "title": row[1],
            "updated_at": row[2].isoformat()
        })

    except Exception:
        app.logger.exception("Could not rename conversation")
        return jsonify({
            "error": "Could not rename conversation."
        }), 500


# Delete a conversation and its messages
@app.route("/api/conversations/<uuid:conversation_id>", methods=["DELETE"])
def delete_conversation(conversation_id):
    try:
        with get_db() as conn:
            row = conn.execute(
                """
                DELETE FROM conversations
                WHERE id = %s
                RETURNING id
                """,
                (conversation_id,)
            ).fetchone()

        if row is None:
            return jsonify({
                "error": "Conversation not found."
            }), 404

        return jsonify({
            "success": True,
            "deleted_id": str(row[0])
        })

    except Exception:
        app.logger.exception("Could not delete conversation")
        return jsonify({
            "error": "Could not delete conversation."
        }), 500



if __name__ == "__main__":
    init_db()
    app.run(debug=True)
