"""
Decision tracking and management for CLAUDE-ARCHIVE-TBWTACQN.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import json


class Decisions:
    """Track and analyze decisions made in conversations."""

    def __init__(self, db):
        """Initialize decisions handler."""
        self.db = db

    def add_decision(self, conv_id: int, decision_data: Dict[str, Any]) -> int:
        """Record a decision in a conversation."""
        try:
            self.db.cursor.execute("""
                INSERT INTO decisions (
                    conversation_id, message_id, decision_type, topic_area,
                    question, options, chosen, rationale, confidence,
                    reversible, tags, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                conv_id,
                decision_data.get('message_id'),
                decision_data.get('decision_type'),
                decision_data.get('topic_area'),
                decision_data.get('question'),
                json.dumps(decision_data.get('options', [])),
                decision_data.get('chosen'),
                decision_data.get('rationale'),
                decision_data.get('confidence', 0.5),
                decision_data.get('reversible', True),
                json.dumps(decision_data.get('tags', [])),
                datetime.utcnow().isoformat()
            ))
            self.db.conn.commit()
            return self.db.cursor.lastrowid
        except Exception as e:
            self.db.conn.rollback()
            raise e

    def update_outcome(self, decision_id: int, outcome: str, notes: str = '') -> bool:
        """Record outcome of a decision."""
        try:
            self.db.cursor.execute("""
                UPDATE decisions
                SET outcome = ?, outcome_notes = ?, outcome_timestamp = ?
                WHERE id = ?
            """, (outcome, notes, datetime.utcnow().isoformat(), decision_id))

            self.db.conn.commit()
            return True
        except Exception as e:
            self.db.conn.rollback()
            raise e

    def get_decision(self, decision_id: int) -> Optional[Dict[str, Any]]:
        """Get decision details."""
        self.db.cursor.execute("""
            SELECT * FROM decisions WHERE id = ?
        """, (decision_id,))

        row = self.db.cursor.fetchone()
        if not row:
            return None

        decision = dict(row)
        # Parse JSON fields
        if decision.get('options'):
            decision['options'] = json.loads(decision['options'])
        if decision.get('tags'):
            decision['tags'] = json.loads(decision['tags'])

        return decision

    def get_decisions_by_topic(self, topic: str) -> List[Dict[str, Any]]:
        """Get decisions for a specific topic."""
        self.db.cursor.execute("""
            SELECT * FROM decisions
            WHERE topic_area = ?
            ORDER BY created_at DESC
        """, (topic,))

        decisions = []
        for row in self.db.cursor.fetchall():
            decision = dict(row)
            if decision.get('options'):
                decision['options'] = json.loads(decision['options'])
            if decision.get('tags'):
                decision['tags'] = json.loads(decision['tags'])
            decisions.append(decision)

        return decisions

    def get_pending_decisions(self) -> List[Dict[str, Any]]:
        """Get decisions awaiting outcome."""
        self.db.cursor.execute("""
            SELECT * FROM decisions
            WHERE outcome IS NULL
            ORDER BY created_at DESC
            LIMIT 20
        """)

        decisions = []
        for row in self.db.cursor.fetchall():
            decision = dict(row)
            if decision.get('options'):
                decision['options'] = json.loads(decision['options'])
            if decision.get('tags'):
                decision['tags'] = json.loads(decision['tags'])
            decisions.append(decision)

        return decisions

    def get_decision_outcomes(self) -> Dict[str, int]:
        """Get distribution of decision outcomes."""
        self.db.cursor.execute("""
            SELECT outcome, COUNT(*) as count
            FROM decisions
            WHERE outcome IS NOT NULL
            GROUP BY outcome
        """)

        outcomes = {}
        for row in self.db.cursor.fetchall():
            outcomes[row[0]] = row[1]

        return outcomes

    def get_best_decisions(self, topic: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get highest confidence decisions."""
        if topic:
            self.db.cursor.execute("""
                SELECT * FROM decisions
                WHERE topic_area = ? AND outcome = 'successful'
                ORDER BY confidence DESC
                LIMIT 10
            """, (topic,))
        else:
            self.db.cursor.execute("""
                SELECT * FROM decisions
                WHERE outcome = 'successful'
                ORDER BY confidence DESC
                LIMIT 10
            """)

        decisions = []
        for row in self.db.cursor.fetchall():
            decision = dict(row)
            if decision.get('options'):
                decision['options'] = json.loads(decision['options'])
            if decision.get('tags'):
                decision['tags'] = json.loads(decision['tags'])
            decisions.append(decision)

        return decisions

    def get_reversibility_analysis(self) -> Dict[str, int]:
        """Analyze which decisions are reversible."""
        self.db.cursor.execute("""
            SELECT reversible, COUNT(*) as count
            FROM decisions
            GROUP BY reversible
        """)

        analysis = {'reversible': 0, 'irreversible': 0}
        for row in self.db.cursor.fetchall():
            if row[0]:
                analysis['reversible'] = row[1]
            else:
                analysis['irreversible'] = row[1]

        return analysis
