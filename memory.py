import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().with_name("ciel_memory.db")


def init_memory_database():
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS personal_facts (
                fact_name TEXT PRIMARY KEY,
                fact_value TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


def load_personal_facts():
    with sqlite3.connect(DATABASE_PATH) as connection:
        rows = connection.execute(
            "SELECT fact_name, fact_value FROM personal_facts"
        ).fetchall()
    return dict(rows)


def save_personal_facts(facts):
    with sqlite3.connect(DATABASE_PATH) as connection:
        for fact_name, fact_value in facts.items():
            connection.execute(
                """
                INSERT INTO personal_facts (fact_name, fact_value)
                VALUES (?, ?)
                ON CONFLICT(fact_name)
                DO UPDATE SET fact_value = excluded.fact_value,
                              updated_at = CURRENT_TIMESTAMP
                """,
                (fact_name, fact_value),
            )
        connection.commit()


def load_conversation_history(limit=20):
    with sqlite3.connect(DATABASE_PATH) as connection:
        rows = connection.execute(
            """
            SELECT role, content
            FROM (
                SELECT id, role, content
                FROM conversation_messages
                ORDER BY id DESC
                LIMIT ?
            )
            ORDER BY id ASC
            """,
            (limit,),
        ).fetchall()
    return [{"role": role, "content": content} for role, content in rows]


def save_conversation_message(role, content):
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            "INSERT INTO conversation_messages (role, content) VALUES (?, ?)",
            (role, content),
        )
        connection.commit()


def record_conversation_exchange(history, user_message, assistant_answer):
    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": assistant_answer})
    save_conversation_message("user", user_message)
    save_conversation_message("assistant", assistant_answer)


def save_fact(key, value):
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS personal_facts_kv (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO personal_facts_kv (key, value)
            VALUES (?, ?)
            ON CONFLICT(key)
            DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )
        connection.commit()


def get_fact(key):
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS personal_facts_kv (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        result = connection.execute(
            "SELECT value FROM personal_facts_kv WHERE key = ?",
            (key,),
        ).fetchone()
    return result[0] if result else None
