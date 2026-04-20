from flask import Flask, request, jsonify, send_file
import sqlite3
app = Flask(__name__)
ADMIN_PASSWORD = "1234"
def db():
    return sqlite3.connect("pixels.db")
def init():
    con = db()
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS pixels (
        x INT,
        y INT,
        color TEXT
    )
    """)
    con.commit()
init()
@app.route("/")
def index():
    return send_file("index.html")
@app.route("/pixels")
def get_pixels():
    con = db()
    cur = con.cursor()
    cur.execute("SELECT * FROM pixels")
    return jsonify(cur.fetchall())
@app.route("/place", methods=["POST"])
def place():
    data = request.json
    x, y, color = data["x"], data["y"], data["color"]
    con = db()
    cur = con.cursor()
    # якщо є — оновити
    cur.execute("SELECT * FROM pixels WHERE x=? AND y=?", (x, y))
    if cur.fetchone():
        cur.execute("UPDATE pixels SET color=? WHERE x=? AND y=?", (color, x, y))
    else:
        cur.execute("INSERT INTO pixels VALUES (?, ?, ?)", (x, y, color))
    con.commit()
    return jsonify({"status": "ok"})
# 🔐 адмінка (тільки очистка)
@app.route("/admin")
def admin():
    password = request.args.get("password")
    if password != ADMIN_PASSWORD:
        return "Нема доступу"
    return f"""
    <h1>Адмін</h1>
    <form action="/clear?password={ADMIN_PASSWORD}" method="post">
        <button>Очистити все</button>
    </form>
    """
@app.route("/clear", methods=["POST"])
def clear():
    password = request.args.get("password")
    if password != ADMIN_PASSWORD:
        return "Нема доступу"
    con = db()
    cur = con.cursor()
    cur.execute("DELETE FROM pixels")
    con.commit()
    return "Очищено"
app.run()