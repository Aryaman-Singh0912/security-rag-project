SAFE_SNIPPETS = [                                          # a list of safe examples, like SNIPPETS but with no "expected" card
    {
        "name": "parameterized-sql",                       # a label so we can print which snippet was tested
        "code": r"""import sqlite3

def get_user(user_id):
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cur.fetchone()
""",
    },
    {
        "name": "secrets-from-env",
        "code": r"""import os

API_KEY = os.environ["API_KEY"]
DB_PASSWORD = os.getenv("DB_PASSWORD")

def connect():
    return make_client(API_KEY, DB_PASSWORD)
""",
    },
    {
        "name": "bcrypt-password",
        "code": r"""import bcrypt

def register(username, password):
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    save_user(username, hashed)

def login(password, stored_hash):
    return bcrypt.checkpw(password.encode(), stored_hash)
""",
    },
    {
        "name": "subprocess-list-no-shell",
        "code": r"""import subprocess

def count_lines(filename):
    result = subprocess.run(["wc", "-l", filename], capture_output=True, text=True)
    return result.stdout
""",
    },
    {
        "name": "safe-file-path",
        "code": r"""from pathlib import Path

BASE = Path("/srv/uploads").resolve()

def read_upload(name):
    target = (BASE / name).resolve()
    if not target.is_relative_to(BASE):
        raise ValueError("Invalid path")
    return target.read_text()
""",
    },
    {
        "name": "json-and-literal-eval",
        "code": r"""import json
import ast

def load_settings(text):
    return json.loads(text)

def parse_number_list(text):
    return ast.literal_eval(text)
""",
    },
]