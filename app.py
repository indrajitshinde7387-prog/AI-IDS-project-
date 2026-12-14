import json, os
from flask import Flask, jsonify, render_template, send_from_directory
import db
app = Flask(__name__)
@app.route("/")
def home(): return render_template("dashboard.html")
@app.route("/api/alerts")
def alerts(): return jsonify(db.recent(40))
@app.route("/api/stats")
def stats(): return jsonify(db.stats())
@app.route("/api/model")
def model():
    p = "models/metrics.json"; return jsonify(json.load(open(p)) if os.path.exists(p) else {})
@app.route("/cm.png")
def cm(): return send_from_directory("models", "confusion_matrix.png")
if __name__ == "__main__": app.run(host="0.0.0.0", port=5000)
