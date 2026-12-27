# Machine Health Monitor

It shows an engineer which of twenty machines needs help first.

![The dashboard with twenty machines](dashboard.png)

**See it running:** https://machine-health-monitor-dl7a.onrender.com

## How to start it

First set two settings in the terminal: AI_KEY, and DATABASE_URL, the address of your own PostgreSQL database.

    pip install -r requirements.txt
    python tables.py
    python app.py

Run tables.py only once. It makes the tables.

## What I would improve next

- Send a message to the engineer when a machine changes to stop
- Show a chart for each machine

The readings are practice data.
