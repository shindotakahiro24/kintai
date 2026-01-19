import datetime
import os

import psycopg2
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

load_dotenv()

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

@app.route('/')
def index():
    now = datetime.datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')
    return render_template('index.html', current_time=now)


@app.route('/auth')
def auth():
    action_name = request.args.get('action')
    return render_template('auth.html', action_name=action_name)


@app.route('/record')
def record():
    action = request.args.get('action')
    name = "トランプ"
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO attendance (emp_name, action_type, created_at) VALUES (%s, %s, NOW())", (name, action))
    conn.commit()
    cur.close()
    conn.close()
    return render_template('complete.html', action=action)

@app.route('/member')
def member():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM employees ORDER BY id ASC;')
    employees_data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('member.html', employees=employees_data)

@app.route('/detail')
def detail():
    return render_template('detail.html')

@app.route('/history')
def history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM attendance ORDER BY created_at DESC;")
    history_data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('history.html', history=history_data)

if __name__ == '__main__':
    app.run(debug=True)