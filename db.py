"""SQLite schema and parameterized access helpers for PhishShield."""

import json
import sqlite3
from collections.abc import Sequence
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

DB_PATH = Path(__file__).resolve().with_name("phishshield.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    sources_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
    ON messages(conversation_id);

CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id INTEGER NOT NULL UNIQUE,
    risk_level TEXT NOT NULL
        CHECK (risk_level IN ('Low', 'Medium', 'High', 'Unknown')),
    summary TEXT NOT NULL,
    indicators_json TEXT NOT NULL DEFAULT '[]',
    recommendations_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
);
"""


def connect_database(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Open a database connection with row access and foreign keys enabled."""
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(db_path: str | Path = DB_PATH) -> None:
    """Create the tables and index if they do not already exist."""
    with closing(connect_database(db_path)) as connection:
        connection.executescript(SCHEMA_SQL)
        connection.commit()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _encode_string_list(values: Sequence[str], field_name: str) -> str:
    if isinstance(values, str) or not all(isinstance(value, str) for value in values):
        raise ValueError(f"{field_name} must be a sequence of strings.")
    return json.dumps(list(values), ensure_ascii=False)


def create_conversation(
    conversation_id: str | None = None,
    db_path: str | Path = DB_PATH,
) -> str:
    """Create a conversation and return its UUID string."""
    if conversation_id is None:
        conversation_id = str(uuid4())
    elif not isinstance(conversation_id, str) or not conversation_id.strip():
        raise ValueError("Conversation ID must be non-empty text.")

    with closing(connect_database(db_path)) as connection:
        connection.execute(
            "INSERT INTO conversations (id, created_at) VALUES (?, ?)",
            (conversation_id, _utc_now()),
        )
        connection.commit()

    return conversation_id


def list_conversations(
    limit: int = 50,
    db_path: str | Path = DB_PATH,
) -> list[dict[str, object]]:
    """Return recent conversations, newest first."""
    if limit < 1:
        raise ValueError("Limit must be greater than zero.")

    with closing(connect_database(db_path)) as connection:
        rows = connection.execute(
            """
            SELECT id, created_at
            FROM conversations
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def add_message(
    conversation_id: str,
    role: str,
    content: str,
    sources: Sequence[str] = (),
    db_path: str | Path = DB_PATH,
) -> int:
    """Save a chat message and return its database ID."""
    if role not in {"user", "assistant"}:
        raise ValueError("Role must be 'user' or 'assistant'.")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Message content cannot be blank.")

    sources_json = _encode_string_list(sources, "Sources")
    with closing(connect_database(db_path)) as connection:
        cursor = connection.execute(
            """
            INSERT INTO messages
                (conversation_id, role, content, sources_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (conversation_id, role, content, sources_json, _utc_now()),
        )
        connection.commit()

    if cursor.lastrowid is None:
        raise sqlite3.DatabaseError("SQLite did not return the new message ID.")
    return cursor.lastrowid


def get_messages(
    conversation_id: str,
    db_path: str | Path = DB_PATH,
) -> list[dict[str, object]]:
    """Read messages in chronological order for one conversation."""
    with closing(connect_database(db_path)) as connection:
        rows = connection.execute(
            """
            SELECT id, conversation_id, role, content, sources_json, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY created_at, id
            """,
            (conversation_id,),
        ).fetchall()

    messages = []
    for row in rows:
        message = dict(row)
        message["sources"] = json.loads(message.pop("sources_json"))
        messages.append(message)
    return messages


def save_analysis(
    message_id: int,
    risk_level: str,
    summary: str,
    indicators: Sequence[str] = (),
    recommendations: Sequence[str] = (),
    db_path: str | Path = DB_PATH,
) -> int:
    """Save an analysis for a submitted user message and return its ID."""
    if risk_level not in {"Low", "Medium", "High", "Unknown"}:
        raise ValueError("Risk level must be Low, Medium, High, or Unknown.")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Analysis summary cannot be blank.")

    indicators_json = _encode_string_list(indicators, "Indicators")
    recommendations_json = _encode_string_list(recommendations, "Recommendations")
    with closing(connect_database(db_path)) as connection:
        message = connection.execute(
            "SELECT role FROM messages WHERE id = ?",
            (message_id,),
        ).fetchone()
        if message is None or message["role"] != "user":
            raise ValueError("Analysis must reference an existing user message.")

        cursor = connection.execute(
            """
            INSERT INTO analyses
                (message_id, risk_level, summary, indicators_json,
                 recommendations_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                message_id,
                risk_level,
                summary,
                indicators_json,
                recommendations_json,
                _utc_now(),
            ),
        )
        connection.commit()

    if cursor.lastrowid is None:
        raise sqlite3.DatabaseError("SQLite did not return the new analysis ID.")
    return cursor.lastrowid


def get_analysis(
    message_id: int,
    db_path: str | Path = DB_PATH,
) -> dict[str, object] | None:
    """Read an analysis by its submitted message ID, if one exists."""
    with closing(connect_database(db_path)) as connection:
        row = connection.execute(
            """
            SELECT id, message_id, risk_level, summary, indicators_json,
                   recommendations_json, created_at
            FROM analyses
            WHERE message_id = ?
            """,
            (message_id,),
        ).fetchone()

    if row is None:
        return None

    analysis = dict(row)
    analysis["indicators"] = json.loads(analysis.pop("indicators_json"))
    analysis["recommendations"] = json.loads(
        analysis.pop("recommendations_json")
    )
    return analysis
