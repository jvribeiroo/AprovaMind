"""Migração inicial, contas locais e sessões opacas."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time

from contextlib import closing, contextmanager
from pathlib import Path

from engine import fresh_state

DATABASE = Path(os.environ.get("APROVAMIND_DB", Path(__file__).with_name("aprovamind.sqlite3")))


@contextmanager
def database(write=False):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        if write:
            conn.execute("BEGIN IMMEDIATE")
        yield conn


def initialize():
    with database() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            state TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
            csrf TEXT NOT NULL,
            expires INTEGER NOT NULL
        );
        PRAGMA user_version = 1;
        """)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    derived = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1)
    return salt + ":" + derived.hex()


def register(conn, email, name, password):
    result = conn.execute("INSERT INTO accounts(email,name,password,state) VALUES (?,?,?,?)",
                          (email, name, password_hash(password), json.dumps(fresh_state())))
    return result.lastrowid


def login(conn, email, password):
    row = conn.execute("SELECT id,password FROM accounts WHERE email=?", (email,)).fetchone()
    expected = row["password"] if row else "0" * 32 + ":" + "0" * 128
    valid = hmac.compare_digest(expected, password_hash(password, expected.split(":")[0]))
    return row["id"] if row and valid else None


def session(conn, account):
    token = secrets.token_urlsafe(32)
    conn.execute("DELETE FROM sessions WHERE expires <= ?", (int(time.time()),))
    conn.execute("INSERT INTO sessions VALUES (?,?,?,?)",
                 (digest(token), account, secrets.token_urlsafe(24), int(time.time()) + 604800))
    return token


def authenticated(conn, token):
    return conn.execute("""
        SELECT accounts.*, sessions.csrf FROM sessions JOIN accounts ON account_id=accounts.id
        WHERE token_hash=? AND expires>?
    """, (digest(token), int(time.time()))).fetchone()


def save(conn, account, state):
    conn.execute("UPDATE accounts SET state=? WHERE id=?", (json.dumps(state, ensure_ascii=False), account))
