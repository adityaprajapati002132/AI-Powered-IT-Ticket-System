"""Bootstrap the loopback-only demo in an activated virtual environment."""

import os, subprocess, sys, socket, threading, time, webbrowser
from pathlib import Path


def run(*args):
    subprocess.run([sys.executable, *args], check=True)


def manage(*args):
    run("manage.py", *args)


def browse(port):
    for _ in range(60):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                webbrowser.open(f"http://127.0.0.1:{port}/")
                return
        except OSError:
            time.sleep(0.25)


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    if sys.prefix == sys.base_prefix:
        sys.exit("Start in a virtual environment. See README.md.")
    if sys.version_info < (3, 10):
        sys.exit("Please install Python 3.12.")
    extra = bool(os.getenv("MYSQL_DATABASE"))
    requirements = "requirements-mysql.txt" if extra else "requirements.txt"
    try:
        import django, rest_framework, rest_framework_simplejwt

        if extra:
            import pymysql, cryptography
    except ImportError:
        run("-m", "pip", "install", "-r", requirements)
    manage("migrate", "--noinput")
    if not extra or os.getenv("SEED_DEMO") == "1":
        manage("seed_demo")
    manage("check_sla")
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", 8000))
        except OSError:
            s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    print(f"AI-Powered IT Ticket Management System demo at http://127.0.0.1:{port}/   Stop with Ctrl+C", flush=True)
    if not os.getenv("NO_BROWSER"):
        threading.Thread(target=browse, args=(port,), daemon=True).start()
    try:
        manage("runserver", f"127.0.0.1:{port}", "--noreload", "--insecure")
    except KeyboardInterrupt:
        pass
