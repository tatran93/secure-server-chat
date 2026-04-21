from flask import Flask, request, jsonify
import sqlite3
import time

app = Flask(__name__)

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect("messages.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  receiver TEXT,
                  message BLOB,
                  timestamp INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# ---------------- SEND MESSAGE ----------------

@app.route("/send", methods=["POST"])
def send():
    data = request.json
    receiver = data["receiver"]
    message = data["message"]

    conn = sqlite3.connect("messages.db")
    c = conn.cursor()
    c.execute("INSERT INTO messages (receiver, message, timestamp) VALUES (?, ?, ?)",
              (receiver, message, int(time.time())))
    conn.commit()
    conn.close()

    return jsonify({"status": "Message Stored"})

# ---------------- RECEIVE MESSAGE ----------------

@app.route("/receive/<user>", methods=["GET"])
def receive(user):
    conn = sqlite3.connect("messages.db")
    c = conn.cursor()

    c.execute("SELECT id, message FROM messages WHERE receiver=?", (user,))
    data = c.fetchall()

    # DELETE after fetching (self-destruct)
    c.execute("DELETE FROM messages WHERE receiver=?", (user,))
    conn.commit()
    conn.close()

    return jsonify({"messages": data})

# ---------------- AUTO DELETE OLD ----------------

@app.route("/cleanup", methods=["GET"])
def cleanup():
    current = int(time.time())
    expiry = 60  # 60 sec expiry

    conn = sqlite3.connect("messages.db")
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE ? - timestamp > ?", (current, expiry))
    conn.commit()
    conn.close()

    return jsonify({"status": "Cleaned"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)