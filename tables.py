import os
import psycopg
import requests

API = "https://trainings.boltiot.com/api/factory"


def check(temp, vib):
    if temp >= 85 or vib >= 7.1:
        return "stop"
    if temp >= 70 or vib >= 4.5:
        return "watch"
    return "OK"


def make_tables(db):
    db.execute("""CREATE TABLE last (
        name TEXT PRIMARY KEY, temp REAL, vib REAL, answer TEXT)""")
    db.execute("""CREATE TABLE alarms (
        name TEXT, time TEXT, answer TEXT, PRIMARY KEY (name, time))""")
    db.execute("""CREATE TABLE repairs (
        number TEXT PRIMARY KEY, time TEXT, machine TEXT, work TEXT)""")
    for r in requests.get(API + "/latest").json()["readings"]:
        row = (r["name"], r["temp"], r["vib"], check(r["temp"], r["vib"]))
        db.execute("INSERT INTO last VALUES (%s, %s, %s, %s)", row)
    db.commit()


if __name__ == "__main__":
    make_tables(psycopg.connect(os.environ["DATABASE_URL"]))
    print("The tables are ready")
