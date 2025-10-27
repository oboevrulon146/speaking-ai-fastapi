import os
import sys
import platform
import subprocess
import time
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASS = os.getenv("POSTGRES_PASSWORD")


def run(cmd, admin=False):
    print(f"\n> {cmd}")
    if admin and platform.system() == "Windows":
        cmd = f'powershell Start-Process cmd -Verb runAs -ArgumentList "/c {cmd}"'
    elif admin:
        cmd = f"sudo {cmd}"
    subprocess.run(cmd, shell=True, check=False)


def install_python_reqs():
    print("\n📦 Установка зависимостей Python...")
    run(f"{sys.executable} -m pip install --upgrade pip")
    run(f"{sys.executable} -m pip install -r requirements.txt")


def install_postgres():
    print("\n🐘 Установка PostgreSQL...")
    if platform.system() == "Windows":
        run("choco install postgresql -y", admin=True)
    elif platform.system() == "Linux":
        run("apt update && apt install -y postgresql postgresql-contrib", admin=True)


def install_redis():
    print("\n🧠 Установка Redis...")
    if platform.system() == "Windows":
        run("choco install redis-64 -y", admin=True)
    elif platform.system() == "Linux":
        run("apt install -y redis-server", admin=True)


def start_services():
    print("\n🚀 Запуск PostgreSQL и Redis...")
    if platform.system() == "Windows":
        run('net start postgresql-x64-16', admin=True)
        run('redis-server --service-start', admin=True)
    else:
        run("service postgresql start", admin=True)
        run("service redis-server start", admin=True)
    time.sleep(5)


def create_database():
    print("\n🗄️  Настройка базы данных...")
    try:
        conn = psycopg2.connect(dbname="postgres", user="postgres", password="postgres", host="localhost")
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(f"CREATE USER {DB_USER} WITH PASSWORD '{DB_PASS}'")
        cur.execute(f"CREATE DATABASE {DB_NAME} OWNER {DB_USER}")
        cur.close()
        conn.close()
        print("✅ База данных и пользователь созданы.")
    except Exception as e:
        print("⚠️ Ошибка при создании БД:", e)


def run_app():
    print("\n🌐 Запуск FastAPI-сервера...")
    run("uvicorn main:app --reload")


def main():
    install_python_reqs()
    install_postgres()
    install_redis()
    start_services()
    create_database()
    run_app()


if __name__ == "__main__":
    main()
