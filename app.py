from flask import Flask, redirect, render_template, request
from datetime import datetime
import os
import uuid
import psycopg
import requests
from tables import API, check

KEY = os.environ["AI_KEY"]
app = Flask(__name__)


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"])


def collect(db):
    rows = db.execute("SELECT name, answer FROM last").fetchall()
    before = dict(rows)
    for r in requests.get(API + "/latest").json()["readings"]:
        answer = check(r["temp"], r["vib"])
        if answer != "OK" and answer != before[r["name"]]:
            db.execute(
                "INSERT INTO alarms VALUES (%s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (r["name"], r["time"], answer))
        db.execute(
            "UPDATE last SET temp = %s, vib = %s, answer = %s "
            "WHERE name = %s",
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
            "INSERT INTO repairs VALUES (%s, %s, %s, %s) "
            "ON CONFLICT DO NOTHING",
            (request.form["number"], datetime.now().strftime("%H:%M"),
             request.form["machine"], request.form["work"]))
        db.commit()
        return redirect("/repairs")
    alarms = db.execute("SELECT * FROM alarms ORDER BY time").fetchall()
    done = db.execute("SELECT * FROM repairs ORDER BY time").fetchall()
    return render_template("repairs.html", alarms=alarms, repairs=done,
                           number=uuid.uuid4())



if __name__ == "__main__":
    app.run(port=5000)
