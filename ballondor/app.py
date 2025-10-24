from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
import os
from bson import ObjectId

app = Flask(__name__)

# ---- MongoDB Connection ----
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://nypratyush_db_user:pratyushisdagoat@recog-db.0zda7et.mongodb.net/?retryWrites=true&w=majority&appName=recog-db")
client = MongoClient(MONGO_URI)
db = client["recog_db"]
players_collection = db["players"]

# ---- Roles ----
ROLES = ["Forward", "Midfielder", "Defender", "Goalkeeper"]

# helper
def parse_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default

def serialize_player(doc):
    doc = dict(doc)
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

# ---- Routes ----
@app.route("/")
def index():
    players = list(players_collection.find())
    return render_template("index.html", players=players, roles=ROLES)

@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if q:
        query = {"name": {"$regex": q, "$options": "i"}}
    else:
        query = {}
    players = list(players_collection.find(query))

    if request.args.get("format") == "json":
        return jsonify([serialize_player(p) for p in players])

    return render_template("leaderboard.html", players=players, roles=ROLES)

@app.route("/admin")
def admin_dashboard():
    players = list(players_collection.find())
    return render_template("admin_dashboard.html", players=players)

@app.route("/daily-admin")
def daily_admin():
    return render_template("daily_admin.html")

@app.route("/add_player", methods=["POST"])
def add_player():
    name = request.form.get("name")
    role = request.form.get("role")
    points = parse_int(request.form.get("points"), 0)
    if name and role:
        players_collection.insert_one({"name": name, "role": role, "points": points})
    return redirect(url_for("admin_dashboard"))

@app.route("/update_points", methods=["POST"])
def update_points():
    name = request.form.get("name")
    change = parse_int(request.form.get("change"), 0)
    player = players_collection.find_one({"name": name})
    if player:
        new_points = player.get("points", 0) + change
        players_collection.update_one({"name": name}, {"$set": {"points": new_points}})
    return redirect(url_for("daily_admin"))

@app.route("/reset_points")
def reset_points():
    players_collection.update_many({}, {"$set": {"points": 0}})
    return redirect(url_for("daily_admin"))

# ---- Run ----
if __name__ == "__main__":
    app.run(debug=True)
