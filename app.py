from flask import Flask, render_template
import requests, sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db():
    con = sqlite3.connect("quotes.db")
    con.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT UNIQUE, author TEXT, fetched_at TEXT)")
    return con

@app.route("/")
def home():
    message = None
    quote = None
    try:
        r = requests.get("https://dummyjson.com/quotes/random", timeout=5)
        r.raise_for_status()
        data = r.json()
        quote = {"text": data["quote"], "author": data["author"]}

        con = get_db()
        try:
            con.execute("INSERT INTO history (text, author, fetched_at) VALUES (?,?,?)",
                        (quote["text"], quote["author"], datetime.now().strftime("%d-%m-%Y %I:%M %p")))
            con.commit()
        except sqlite3.IntegrityError:
            pass # same quote twice save panna koodathu
        con.close()
    except Exception:
        message = "API la konjam problem ma, konja neram kazhichu try pannu. Pazhaya quotes keezha iruku!"

    con = get_db()
    history = con.execute("SELECT text, author, fetched_at FROM history ORDER BY id DESC LIMIT 10").fetchall()
    con.close()
    return render_template("index.html", quote=quote, history=history, message=message)

if __name__ == "__main__":
    app.run(debug=True)