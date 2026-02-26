"""
Search functionality for CLAUDE-ARCHIVE-TBWTACQN.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from .database import Database


class Search:
    """Search conversations and messages."""

    def __init__(self, db: Database):
        """Initialize search with database."""
        self.db = db

    def search_conversations(
        self,
        query: str,
        topic: Optional[str] = None,
        since: Optional[str] = None,
        until: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Search conversations using FTS5."""
        sql = """
            SELECT c.* FROM conversations c
            LEFT JOIN conversations_fts cf ON c.id = cf.rowid
            WHERE cf.name MATCH ? OR cf.summary MATCH ?
        """
        params = [query, query]

        if topic:
            sql += """ AND EXISTS (
                SELECT 1 FROM conversation_topics ct
                WHERE ct.conversation_id = c.id
                AND ct.topic = ?
            )"""
            params.append(topic)

        if since:
            sql += " AND c.created_at >= ?"
            params.append(since)

        if until:
            sql += " AND c.created_at <= ?"
            params.append(until)

        sql += " ORDER BY c.created_at DESC LIMIT ?"
        params.append(limit)

        self.db.cursor.execute(sql, params)
        rows = self.db.cursor.fetchall()

        return [dict(row) for row in rows]

    def search_messages(
        self,
        query: str,
        conversation_id: Optional[int] = None,
        role: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search messages using FTS5."""
        sql = """
            SELECT m.* FROM messages m
            LEFT JOIN messages_fts mf ON m.id = mf.rowid
            WHERE mf.content MATCH ?
        """
        params = [query]

        if conversation_id:
            sql += " AND m.conversation_id = ?"
            params.append(conversation_id)

        if role:
            sql += " AND m.role = ?"
            params.append(role)

        sql += " ORDER BY m.timestamp DESC LIMIT ?"
        params.append(limit)

        self.db.cursor.execute(sql, params)
        rows = self.db.cursor.fetchall()

        return [dict(row) for row in rows]

    def find_by_topic(self, topic: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Find conversations by topic."""
        self.db.cursor.execute("""
            SELECT DISTINCT c.* FROM conversations c
            JOIN conversation_topics ct ON c.id = ct.conversation_id
            WHERE ct.topic = ?
            ORDER BY c.created_at DESC
            LIMIT ?
        """, (topic, limit))

        rows = self.db.cursor.fetchall()
        return [dict(row) for row in rows]

    def find_by_date_range(self, start: str, end: str) -> List[Dict[str, Any]]:
        """Find conversations within date range."""
        self.db.cursor.execute("""
            SELECT * FROM conversations
            WHERE created_at BETWEEN ? AND ?
            ORDER BY created_at DESC
        """, (start, end))

        rows = self.db.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_conversation(self, conversation_id: int) -> Optional[Dict[str, Any]]:
        """Get full conversation details."""
        self.db.cursor.execute(
            "SELECT * FROM conversations WHERE id = ?",
            (conversation_id,)
        )
        conv = self.db.cursor.fetchone()

        if not conv:
            return None

        conv_dict = dict(conv)

        # Get messages
        self.db.cursor.execute(
            "SELECT * FROM messages WHERE conversation_id = ? ORDER BY sequence_order",
            (conversation_id,)
        )
        conv_dict['messages'] = [dict(row) for row in self.db.cursor.fetchall()]

        # Get topics
        self.db.cursor.execute(
            "SELECT topic FROM conversation_topics WHERE conversation_id = ?",
            (conversation_id,)
        )
        conv_dict['topics'] = [row[0] for row in self.db.cursor.fetchall()]

        # Get tags
        self.db.cursor.execute(
            "SELECT tag FROM conversation_tags WHERE conversation_id = ?",
            (conversation_id,)
        )
        conv_dict['tags'] = [row[0] for row in self.db.cursor.fetchall()]

        return conv_dict

    def list_all_topics(self) -> List[tuple]:
        """List all topics and their conversation counts."""
        self.db.cursor.execute("""
            SELECT topic, COUNT(DISTINCT conversation_id) as count
            FROM conversation_topics
            GROUP BY topic
            ORDER BY count DESC
        """)
        return self.db.cursor.fetchall()

    def list_all_tags(self) -> List[tuple]:
        """List all tags and their conversation counts."""
        self.db.cursor.execute("""
            SELECT tag, COUNT(DISTINCT conversation_id) as count
            FROM conversation_tags
            GROUP BY tag
            ORDER BY count DESC
        """)
        return self.db.cursor.fetchall()

    def get_stats(self) -> Dict[str, Any]:
        """Get search statistics."""
        self.db.cursor.execute("SELECT COUNT(*) FROM conversations")
        total_convs = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM messages")
        total_msgs = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(DISTINCT topic) FROM conversation_topics")
        unique_topics = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(DISTINCT tag) FROM conversation_tags")
        unique_tags = self.db.cursor.fetchone()[0]

        return {
            'total_conversations': total_convs,
            'total_messages': total_msgs,
            'unique_topics': unique_topics,
            'unique_tags': unique_tags,
        }
