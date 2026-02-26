"""
Advanced analytics for CLAUDE-ARCHIVE-TBWTACQN.
"""

from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import json


class Analytics:
    """Analyze conversation patterns and trends."""

    def __init__(self, db):
        """Initialize analytics with database."""
        self.db = db

    def get_conversation_trends(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get conversation trends over time period."""
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        self.db.cursor.execute("""
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM conversations
            WHERE created_at >= ?
            GROUP BY DATE(created_at)
            ORDER BY date
        """, (start_date,))

        return [
            {'date': row[0], 'count': row[1]}
            for row in self.db.cursor.fetchall()
        ]

    def get_topic_trends(self, days: int = 30) -> Dict[str, List[Dict[str, Any]]]:
        """Get topic trends over time."""
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        self.db.cursor.execute("""
            SELECT
                ct.topic,
                DATE(c.created_at) as date,
                COUNT(*) as count
            FROM conversation_topics ct
            JOIN conversations c ON ct.conversation_id = c.id
            WHERE c.created_at >= ?
            GROUP BY ct.topic, DATE(c.created_at)
            ORDER BY ct.topic, date
        """, (start_date,))

        trends = defaultdict(list)
        for row in self.db.cursor.fetchall():
            trends[row[0]].append({
                'date': row[1],
                'count': row[2]
            })

        return dict(trends)

    def get_conversation_complexity(self) -> List[Tuple[str, int]]:
        """Get conversations ranked by complexity (message count)."""
        self.db.cursor.execute("""
            SELECT name, message_count
            FROM conversations
            ORDER BY message_count DESC
            LIMIT 20
        """)

        return self.db.cursor.fetchall()

    def get_most_discussed_topics(self) -> List[Tuple[str, int]]:
        """Get topics by discussion frequency."""
        self.db.cursor.execute("""
            SELECT topic, COUNT(*) as count
            FROM conversation_topics
            GROUP BY topic
            ORDER BY count DESC
        """)

        return self.db.cursor.fetchall()

    def get_conversation_length_distribution(self) -> Dict[str, int]:
        """Distribute conversations by length."""
        self.db.cursor.execute("""
            SELECT
                CASE
                    WHEN message_count < 5 THEN 'tiny'
                    WHEN message_count < 10 THEN 'small'
                    WHEN message_count < 20 THEN 'medium'
                    WHEN message_count < 50 THEN 'large'
                    ELSE 'epic'
                END as size,
                COUNT(*) as count
            FROM conversations
            GROUP BY size
        """)

        distribution = {
            'tiny': 0,
            'small': 0,
            'medium': 0,
            'large': 0,
            'epic': 0
        }

        for row in self.db.cursor.fetchall():
            distribution[row[0]] = row[1]

        return distribution

    def get_productivity_by_date(self) -> List[Dict[str, Any]]:
        """Get productivity metrics by date."""
        self.db.cursor.execute("""
            SELECT
                DATE(created_at) as date,
                COUNT(*) as conversations,
                SUM(message_count) as total_messages,
                AVG(message_count) as avg_messages
            FROM conversations
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 30
        """)

        return [
            {
                'date': row[0],
                'conversations': row[1],
                'total_messages': row[2],
                'avg_messages': round(row[3], 1)
            }
            for row in self.db.cursor.fetchall()
        ]

    def get_similar_conversations(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Find conversations similar to query (by topic matching)."""
        # Extract keywords from query
        keywords = query.lower().split()

        self.db.cursor.execute("""
            SELECT DISTINCT c.id, c.name, c.created_at, c.message_count
            FROM conversations c
            JOIN conversation_topics ct ON c.id = ct.conversation_id
            WHERE LOWER(ct.topic) LIKE ?
               OR LOWER(c.name) LIKE ?
               OR LOWER(c.summary) LIKE ?
            LIMIT ?
        """, (
            f"%{keywords[0]}%",
            f"%{keywords[0]}%",
            f"%{keywords[0]}%",
            limit
        ))

        return [
            {
                'id': row[0],
                'name': row[1],
                'created_at': row[2],
                'message_count': row[3]
            }
            for row in self.db.cursor.fetchall()
        ]

    def get_recurring_problems(self) -> List[Dict[str, Any]]:
        """Get problems that appear multiple times."""
        self.db.cursor.execute("""
            SELECT
                category,
                COUNT(*) as count,
                AVG(severity) as avg_severity
            FROM problems
            WHERE is_recurring = 1
            GROUP BY category
            ORDER BY count DESC
        """)

        return [
            {
                'category': row[0],
                'count': row[1],
                'avg_severity': round(row[2], 1)
            }
            for row in self.db.cursor.fetchall()
        ]

    def get_decision_statistics(self) -> Dict[str, Any]:
        """Get decision analysis statistics."""
        self.db.cursor.execute("SELECT COUNT(*) FROM decisions WHERE outcome IS NOT NULL")
        completed = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM decisions WHERE outcome = 'successful'")
        successful = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM decisions WHERE outcome = 'failed'")
        failed = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM decisions WHERE outcome = 'revised'")
        revised = self.db.cursor.fetchone()[0]

        success_rate = (successful / completed * 100) if completed > 0 else 0

        return {
            'total': completed,
            'successful': successful,
            'failed': failed,
            'revised': revised,
            'success_rate': round(success_rate, 1)
        }

    def get_learning_velocity(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get learning rate over time."""
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        self.db.cursor.execute("""
            SELECT
                DATE(date_learned_at) as date,
                COUNT(*) as learnings,
                COUNT(DISTINCT category) as categories
            FROM learnings
            WHERE date_learned_at >= ?
            GROUP BY DATE(date_learned_at)
            ORDER BY date
        """, (start_date,))

        return [
            {
                'date': row[0],
                'learnings': row[1],
                'categories': row[2]
            }
            for row in self.db.cursor.fetchall()
        ]

    def get_expertise_score(self, topic: str) -> Dict[str, Any]:
        """Calculate expertise score for a topic."""
        # Measure: conversations, decision count, success rate
        self.db.cursor.execute("""
            SELECT COUNT(*) FROM conversation_topics
            WHERE topic = ?
        """, (topic,))
        conversations = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("""
            SELECT COUNT(*) FROM decisions
            WHERE topic_area = ? AND outcome = 'successful'
        """, (topic,))
        successful_decisions = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("""
            SELECT AVG(confidence) FROM decisions
            WHERE topic_area = ?
        """, (topic,))
        avg_confidence = self.db.cursor.fetchone()[0] or 0

        # Calculate score (0-100)
        score = min(100, (conversations / 5) + (successful_decisions * 10) + (avg_confidence * 20))

        return {
            'topic': topic,
            'score': round(score, 1),
            'conversations': conversations,
            'successful_decisions': successful_decisions,
            'confidence': round(avg_confidence, 2)
        }

    def get_all_expertise_scores(self) -> List[Dict[str, Any]]:
        """Get expertise scores for all topics."""
        self.db.cursor.execute("""
            SELECT DISTINCT topic FROM conversation_topics
            ORDER BY topic
        """)

        topics = [row[0] for row in self.db.cursor.fetchall()]
        scores = [self.get_expertise_score(topic) for topic in topics]

        return sorted(scores, key=lambda x: x['score'], reverse=True)

    def get_problem_solving_metrics(self) -> Dict[str, Any]:
        """Analyze problem-solving patterns."""
        # Average time to solve
        self.db.cursor.execute("""
            SELECT AVG(resolution_time_hours) as avg_time
            FROM problems
            WHERE resolved_at IS NOT NULL
        """)
        avg_time = self.db.cursor.fetchone()[0]

        # Success rate (problems solved vs created)
        self.db.cursor.execute("SELECT COUNT(*) FROM problems WHERE resolved_at IS NOT NULL")
        solved = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM problems")
        total = self.db.cursor.fetchone()[0]

        solve_rate = (solved / total * 100) if total > 0 else 0

        return {
            'avg_resolution_hours': round(avg_time, 1) if avg_time else 0,
            'problems_solved': solved,
            'total_problems': total,
            'solve_rate': round(solve_rate, 1)
        }
