import datetime
import os
import time

import psycopg2
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, url_for

load_dotenv()

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_kintai'

def db_connect():
    conn = psycopg2.connect(
        host=os.environ.get('DB_HOST'),
        database=os.environ.get('DB_NAME'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=os.environ.get('DB_PORT')
    )
    return conn

def connect():
    return db_connect()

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
    start_time = time.time()

    action = request.args.get('action')
    name = "トランプ"
    
    action_map = {
        '出勤': '出勤',
        '退勤': '退勤',
        '休憩開始': '休憩開始',
        '休憩終了': '休憩終了'
    }
    db_action = action_map.get(action, action)

    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT action_type FROM attendance
        WHERE emp_name = %s
        ORDER BY id DESC
        LIMIT 1
    """, (name,))
    
    last_record = cur.fetchone()
    last_action = last_record[0] if last_record else None

    working = False
    breaking = False

    if last_action == '出勤' or last_action == '休憩終了':
        working = True
    elif last_action == '休憩開始':
        breaking = True

    error_msg = None

    if db_action == '出勤':
        if working:
            error_msg = "エラー：退勤の記録がされていません。"
        elif breaking:
            error_msg = "エラー：休憩終了の記録がありません"

    elif db_action == '退勤':
        if breaking:
            error_msg = "エラー：休憩終了の記録がありません"
        elif not working:
            error_msg = "エラー：出勤の記録がありません"

    elif db_action == '休憩開始':
        if breaking:
            error_msg = "エラー：休憩終了の記録がありません"
        elif not working:
            error_msg = "エラー：出勤の記録がありません"

    elif db_action == '休憩終了':
        if not breaking:
            error_msg = "エラー：休憩開始の記録がありません"

    if error_msg:
        cur.close()
        conn.close()
        return f"<script>alert('{error_msg}'); window.location.href='/';</script>"

    cur.execute("INSERT INTO attendance (emp_name, action_type, created_at) VALUES (%s, %s, NOW())", (name, db_action))
    conn.commit()
    cur.close()
    conn.close()

    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"アクション: {action}, 処理時間: {elapsed_time:.4f}秒")

    return render_template('complete.html', action=action)

@app.route('/member')
def member():
    conn = connect()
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
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM attendance ORDER BY created_at DESC;")
    history_data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('history.html', history=history_data)

if __name__ == '__main__':
    app.run(debug=True)