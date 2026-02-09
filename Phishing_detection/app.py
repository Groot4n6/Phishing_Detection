import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

# ---------- ADMIN LOGIN ----------
ADMIN_USER="admin"
ADMIN_PASS="admin123"

# ---------- DATABASE ----------
def init_db():
    conn=sqlite3.connect("scans.db")
    cur=conn.cursor()

    # scan logs
    cur.execute("""
    CREATE TABLE IF NOT EXISTS scans(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT,
        result TEXT,
        scan_date TEXT)
    """)

    # users table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT)
    """)

    conn.commit()
    conn.close()

# ---------- REGISTER ----------
@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        u=request.form["username"]
        p=request.form["password"]

        conn=sqlite3.connect("scans.db")
        cur=conn.cursor()
        try:
            cur.execute("INSERT INTO users(username,password) VALUES(?,?)",(u,p))
            conn.commit()
            return redirect("/")
        except:
            return "Username already exists!"
        finally:
            conn.close()

    return render_template("register.html")

# ---------- LOGIN ----------
@app.route("/",methods=["GET","POST"])
def login():
    if request.method=="POST":
        role=request.form["role"]
        u=request.form["username"]
        p=request.form["password"]

        # admin login
        if role=="admin" and u==ADMIN_USER and p==ADMIN_PASS:
            return redirect("/admin")

        # user login
        if role=="user":
            conn=sqlite3.connect("scans.db")
            cur=conn.cursor()
            cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p))
            user=cur.fetchone()
            conn.close()

            if user:
                return redirect("/user")

    return render_template("login.html")

# ---------- USER PANEL ----------
@app.route("/user", methods=["GET","POST"])
def user():
    result=""
    reasons=[]

    if request.method=="POST":
        url=request.form["url"]

        if "@" in url or not url.startswith("https"):
            result="Phishing"
            reasons.append("Suspicious URL pattern")
        else:
            result="Legitimate"
            reasons.append("Secure and safe")

        # SAVE TO DB
        conn=sqlite3.connect("scans.db")
        cur=conn.cursor()
        cur.execute(
            "INSERT INTO scans(url,result,scan_date) VALUES(?,?,?)",
            (url,result,datetime.now().strftime("%Y-%m-%d"))
        )
        conn.commit()
        conn.close()

    return render_template("user.html",
                           result=result,
                           reasons=reasons)

# ---------- ADMIN PANEL ----------
@app.route("/admin")
def admin():
    conn=sqlite3.connect("scans.db")
    cur=conn.cursor()

    # total scans
    cur.execute("SELECT COUNT(*) FROM scans")
    total=cur.fetchone()[0]

    # phishing count
    cur.execute("SELECT COUNT(*) FROM scans WHERE result LIKE '%Phishing%'")
    phishing=cur.fetchone()[0]

    # legitimate count
    cur.execute("SELECT COUNT(*) FROM scans WHERE result LIKE '%Legitimate%'")
    legit=cur.fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        total_scans=total,
        phishing_count=phishing,
        legit_count=legit
    )

if __name__=="__main__":
    init_db()
    app.run(debug=True)
