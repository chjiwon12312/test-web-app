import os
import mysql.connector

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# 세션 암호화 키
app.secret_key = os.environ.get("SECRET_KEY", "test-secret-key")


# RDS 접속 정보
DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": int(os.environ.get("DB_PORT", 3306)),
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ["DB_NAME"]
}


# DB 연결 함수
def get_db_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        app.logger.error(f"DB_CONNECTION_FAILED: {e}")
        raise


# 회원 테이블 생성
def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id VARCHAR(50) PRIMARY KEY,
            password_hash VARCHAR(255) NOT NULL,
            name VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()

# 메인 페이지
@app.route("/")
def index():
    return render_template("index.html")


# 회원가입 페이지
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        user_id = request.form["user_id"].strip()
        password = request.form["password"]
        name = request.form["name"].strip()

        if not user_id or not password or not name:
            flash("모든 항목을 입력해주세요.")
            return redirect(url_for("register"))

        # 비밀번호 해시 처리
        password_hash = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (user_id, password_hash, name)
                VALUES (%s, %s, %s)
            """, (user_id, password_hash, name))

            conn.commit()

            flash("회원가입이 완료되었습니다. 로그인해주세요.")
            return redirect(url_for("login"))

        except mysql.connector.IntegrityError:
            flash("이미 사용 중인 아이디입니다.")
            return redirect(url_for("register"))

        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")


# 로그인 페이지
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user_id = request.form["user_id"].strip()
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE user_id = %s",
            (user_id,)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):

            session.clear()
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]

            return redirect(url_for("dashboard"))

        flash("아이디 또는 비밀번호가 올바르지 않습니다.")
        return redirect(url_for("login"))

    return render_template("login.html")


# 로그인 성공 후 마이페이지
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=session["name"],
        user_id=session["user_id"]
    )


# 로그아웃
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
