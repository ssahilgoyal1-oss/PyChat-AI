
import sqlite3
from pathlib import Path


# Keep the database in the same folder as this Python file
DATABASE_PATH = Path(__file__).resolve().parent / "pychat.db"


# Connect to SQLite
def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Create database tables
def create_tables():

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
            )
        """)


# Create a new conversation
def create_conversation(title):

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO conversations (title) VALUES (?)",
            (title,)
        )

        return cursor.lastrowid


# Save a message
def save_message(conversation_id, role, content):

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO messages (
                conversation_id,
                role,
                content
            )
            VALUES (?, ?, ?)
        """, (conversation_id, role, content))


# Get all conversations
def get_conversations():

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, title, created_at
            FROM conversations
            ORDER BY created_at DESC, id DESC
        """)

        return cursor.fetchall()


# Get messages from one conversation
def get_messages(conversation_id):

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
        """, (conversation_id,))

        return cursor.fetchall()


# Rename a conversation
def rename_conversation(conversation_id, new_title):

    new_title = new_title.strip()

    if not new_title:
        raise ValueError("Conversation title cannot be empty.")

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE conversations
            SET title = ?
            WHERE id = ?
        """, (new_title, conversation_id))

        if cursor.rowcount == 0:
            raise ValueError("Conversation was not found.")


# Delete a conversation and its messages
def delete_conversation(conversation_id):

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM conversations
            WHERE id = ?
        """, (conversation_id,))

        if cursor.rowcount == 0:
            raise ValueError("Conversation was not found.")


# Update the latest assistant response after regeneration
def update_last_assistant_message(conversation_id, content):

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE messages
            SET content = ?
            WHERE id = (
                SELECT id
                FROM messages
                WHERE conversation_id = ?
                AND role = 'assistant'
                ORDER BY id DESC
                LIMIT 1
            )
        """, (content, conversation_id))

        if cursor.rowcount == 0:
            raise ValueError("No assistant message was found to update.")
