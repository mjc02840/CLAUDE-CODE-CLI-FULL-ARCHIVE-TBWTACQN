"""
Database initialization and operations for CLAUDE-ARCHIVE-TBWTACQN.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """SQLite database handler with Level 3 schema."""

    SCHEMA = """
    -- Core conversation table
    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uuid TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        summary TEXT,
        created_at DATETIME NOT NULL,
        updated_at DATETIME NOT NULL,
        account TEXT,
        message_count INTEGER DEFAULT 0,
        first_message_preview TEXT,
        sentiment TEXT DEFAULT 'neutral',
        complexity_score INTEGER DEFAULT 5,
        has_code_snippets BOOLEAN DEFAULT 0,
        has_decisions BOOLEAN DEFAULT 0,
        source TEXT DEFAULT 'claude.ai',
        indexed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        archived_by TEXT
    );

    CREATE INDEX IF NOT EXISTS idx_conversations_created_at
        ON conversations(created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_conversations_source
        ON conversations(source);
    CREATE INDEX IF NOT EXISTS idx_conversations_has_decisions
        ON conversations(has_decisions);

    -- Messages table
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        timestamp DATETIME NOT NULL,
        sequence_order INTEGER,
        word_count INTEGER,
        has_code BOOLEAN DEFAULT 0,
        code_language TEXT,
        message_type TEXT,
        token_estimate INTEGER,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_messages_conversation
        ON messages(conversation_id);
    CREATE INDEX IF NOT EXISTS idx_messages_role ON messages(role);
    CREATE INDEX IF NOT EXISTS idx_messages_timestamp
        ON messages(timestamp DESC);
    CREATE INDEX IF NOT EXISTS idx_messages_has_code ON messages(has_code);

    -- Topics table
    CREATE TABLE IF NOT EXISTS conversation_topics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        topic TEXT NOT NULL,
        confidence REAL DEFAULT 0.8,
        source TEXT DEFAULT 'auto',
        extracted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
        UNIQUE(conversation_id, topic)
    );

    CREATE INDEX IF NOT EXISTS idx_topics_topic ON conversation_topics(topic);

    -- Tags table
    CREATE TABLE IF NOT EXISTS conversation_tags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        tag TEXT NOT NULL,
        category TEXT,
        user_assigned BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
        UNIQUE(conversation_id, tag)
    );

    CREATE INDEX IF NOT EXISTS idx_tags_tag ON conversation_tags(tag);
    CREATE INDEX IF NOT EXISTS idx_tags_category ON conversation_tags(category);

    -- Decisions table (Phase 2 feature, pre-created)
    CREATE TABLE IF NOT EXISTS decisions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        message_id INTEGER,
        decision_type TEXT,
        topic_area TEXT,
        question TEXT,
        options TEXT,
        chosen TEXT,
        rationale TEXT,
        confidence REAL DEFAULT 0.7,
        reversible BOOLEAN DEFAULT 1,
        tags TEXT,
        outcome TEXT,
        outcome_notes TEXT,
        outcome_timestamp DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_decisions_outcome ON decisions(outcome);
    CREATE INDEX IF NOT EXISTS idx_decisions_created_at ON decisions(created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_decisions_topic_area ON decisions(topic_area);

    -- Problems table (Phase 2 feature, pre-created)
    CREATE TABLE IF NOT EXISTS problems (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        problem_description TEXT NOT NULL,
        category TEXT,
        severity INTEGER DEFAULT 5,
        first_encountered_at DATETIME NOT NULL,
        is_recurring BOOLEAN DEFAULT 0,
        related_problem_ids TEXT,
        resolved_at DATETIME,
        resolution_time_hours REAL,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_problems_category ON problems(category);
    CREATE INDEX IF NOT EXISTS idx_problems_is_recurring ON problems(is_recurring);

    -- Solutions table (Phase 2 feature, pre-created)
    CREATE TABLE IF NOT EXISTS solutions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        problem_id INTEGER,
        conversation_id INTEGER NOT NULL,
        approach TEXT NOT NULL,
        effectiveness REAL DEFAULT 0.5,
        time_to_implement INTEGER,
        code_snippet TEXT,
        tags TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (problem_id) REFERENCES problems(id) ON DELETE SET NULL,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_solutions_effectiveness
        ON solutions(effectiveness DESC);

    -- Learnings table (Phase 2 feature, pre-created)
    CREATE TABLE IF NOT EXISTS learnings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        learning_type TEXT,
        title TEXT NOT NULL,
        description TEXT,
        category TEXT,
        date_learned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        applicable_to TEXT,
        confidence REAL DEFAULT 0.7,
        tags TEXT,
        related_decisions TEXT,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_learnings_category ON learnings(category);
    CREATE INDEX IF NOT EXISTS idx_learnings_learning_type
        ON learnings(learning_type);

    -- Conversation links table (Phase 2 feature, pre-created)
    CREATE TABLE IF NOT EXISTS conversation_links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_conversation_id INTEGER NOT NULL,
        to_conversation_id INTEGER NOT NULL,
        link_type TEXT,
        reason TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (from_conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
        FOREIGN KEY (to_conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    );

    CREATE INDEX IF NOT EXISTS idx_links_from
        ON conversation_links(from_conversation_id);
    CREATE INDEX IF NOT EXISTS idx_links_to
        ON conversation_links(to_conversation_id);

    -- Full-text search virtual tables
    CREATE VIRTUAL TABLE IF NOT EXISTS conversations_fts
        USING fts5(name, summary, content='conversations', content_rowid='id');

    CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts
        USING fts5(content, role, content='messages', content_rowid='id');

    CREATE VIRTUAL TABLE IF NOT EXISTS decisions_fts
        USING fts5(question, chosen, rationale, content='decisions', content_rowid='id');

    CREATE VIRTUAL TABLE IF NOT EXISTS learnings_fts
        USING fts5(title, description, content='learnings', content_rowid='id');
    """

    def __init__(self, db_path: str = "data/claude_archive.db"):
        """Initialize database connection."""
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self.cursor = None

    def connect(self):
        """Connect to database."""
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON")

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def init_schema(self):
        """Initialize database schema."""
        self.connect()
        try:
            for statement in self.SCHEMA.split(';'):
                statement = statement.strip()
                if statement:
                    self.cursor.execute(statement)
            self.conn.commit()
            print(f"✅ Database schema initialized: {self.db_path}")
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error initializing schema: {e}")
            raise

    def add_conversation(self, data: Dict[str, Any]) -> int:
        """Add conversation to database."""
        try:
            import json
            # Convert account dict to JSON string if needed
            account = data.get('account')
            if isinstance(account, dict):
                account = json.dumps(account)

            self.cursor.execute("""
                INSERT INTO conversations (
                    uuid, name, summary, created_at, updated_at,
                    account, message_count, first_message_preview,
                    source, indexed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('uuid'),
                data.get('name'),
                data.get('summary'),
                data.get('created_at'),
                data.get('updated_at'),
                account,
                data.get('message_count', 0),
                data.get('first_message_preview'),
                data.get('source', 'claude.ai'),
                datetime.utcnow().isoformat()
            ))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            # Conversation already exists
            return None
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error adding conversation: {e}")
            raise

    def add_message(self, conversation_id: int, data: Dict[str, Any]) -> int:
        """Add message to database."""
        try:
            self.cursor.execute("""
                INSERT INTO messages (
                    conversation_id, role, content, timestamp,
                    sequence_order, word_count, has_code, code_language,
                    message_type
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                conversation_id,
                data.get('role'),
                data.get('content'),
                data.get('timestamp'),
                data.get('sequence_order'),
                data.get('word_count', 0),
                data.get('has_code', 0),
                data.get('code_language'),
                data.get('message_type')
            ))
            self.conn.commit()
            return self.cursor.lastrowid
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error adding message: {e}")
            raise

    def add_topic(self, conversation_id: int, topic: str, confidence: float = 0.8):
        """Add topic to conversation."""
        try:
            self.cursor.execute("""
                INSERT INTO conversation_topics (
                    conversation_id, topic, confidence, source
                ) VALUES (?, ?, ?, 'auto')
            """, (conversation_id, topic, confidence))
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass  # Topic already exists
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error adding topic: {e}")

    def add_tag(self, conversation_id: int, tag: str, category: str = None):
        """Add tag to conversation."""
        try:
            self.cursor.execute("""
                INSERT INTO conversation_tags (
                    conversation_id, tag, category, user_assigned
                ) VALUES (?, ?, ?, 1)
            """, (conversation_id, tag, category))
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass  # Tag already exists
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error adding tag: {e}")

    def update_fts_index(self):
        """Update full-text search indexes."""
        try:
            self.cursor.execute("""
                INSERT INTO conversations_fts(rowid, name, summary)
                SELECT id, name, summary FROM conversations
                WHERE id NOT IN (SELECT rowid FROM conversations_fts)
            """)
            self.cursor.execute("""
                INSERT INTO messages_fts(rowid, content, role)
                SELECT id, content, role FROM messages
                WHERE id NOT IN (SELECT rowid FROM messages_fts)
            """)
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error updating FTS index: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        self.cursor.execute("SELECT COUNT(*) FROM conversations")
        conversations = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM messages")
        messages = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(DISTINCT topic) FROM conversation_topics")
        topics = self.cursor.fetchone()[0]

        return {
            'conversations': conversations,
            'messages': messages,
            'topics': topics,
            'database_path': str(self.db_path),
        }
