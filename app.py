from flask import Flask, redirect, render_template, request
from datetime import datetime
import os
import sqlite3
import uuid
import requests
from tables import API, check, make_tables

KEY = os.environ["AI_KEY"]
app = Flask(__name__)


def connect():
    return sqlite3.connect("factory.db")


def collect(db):
    rows = db.execute("SELECT name, answer FROM last").fetchall()
    before = dict(rows)
    for r in requests.get(API + "/latest").json()["readings"]:
        answer = check(r["temp"], r["vib"])
        if answer != "OK" and answer != before[r["name"]]:
            db.execute(
                "INSERT OR IGNORE INTO alarms VALUES (?, ?, ?)",
                (r["name"], r["time"], answer))
        db.execute(
            "UPDATE last SET temp = ?, vib = ?, answer = ? WHERE name = ?",
            (r["temp"], r["vib"], answer, r["name"]))
    db.commit()


@app.route("/")
def home():
    db = connect()
    collect(db)
    rows = db.execute("SELECT * FROM last").fetchall()
    order = ["stop", "watch", "OK"]
    rows.sort(key=lambda row: order.index(row[3]))
    return render_template("home.html", rows=rows)


@app.route("/repairs", methods=["GET", "POST"])
def repairs():
    db = connect()
    if request.method == "POST":
        db.execute(
            "INSERT OR IGNORE INTO repairs VALUES (?, ?, ?, ?)",
            (request.form["number"], datetime.now().strftime("%H:%M"),
             request.form["machine"], request.form["work"]))
        db.commit()
        return redirect("/repairs")
    alarms = db.execute("SELECT * FROM alarms ORDER BY time").fetchall()
    done = db.execute("SELECT * FROM repairs ORDER BY time").fetchall()
    return render_template("repairs.html", alarms=alarms, repairs=done,
                           number=uuid.uuid4())


if not os.path.exists("factory.db"):
    make_tables(connect())

if __name__ == "__main__":
    app.run(port=5000)
