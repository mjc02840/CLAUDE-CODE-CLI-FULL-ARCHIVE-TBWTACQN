"""
Auto-tagging for CLAUDE-ARCHIVE-TBWTACQN.
"""

from typing import List, Dict


class Tagger:
    """Auto-tag conversations using heuristics."""

    # Decision keywords for detection
    DECISION_KEYWORDS = [
        'i chose', 'we decided', 'best approach is', 'decided to use',
        'going with', 'selected', 'picked', 'will use', 'shall use'
    ]

    # Problem keywords
    PROBLEM_KEYWORDS = [
        'error:', 'issue:', 'problem:', 'bug:', 'broken:',
        'failed:', 'not working', 'doesn\'t work', 'stuck'
    ]

    # Solution keywords
    SOLUTION_KEYWORDS = [
        'solution:', 'fixed by', 'resolved with', 'try this',
        'use this approach', 'works like', 'successfully'
    ]

    @classmethod
    def auto_tag_conversation(cls, conv_data: Dict, messages: List[Dict]) -> List[str]:
        """Generate automatic tags for conversation."""
        tags = []

        # Check for decision mentions
        if cls._has_keywords([m['content'].lower() for m in messages], cls.DECISION_KEYWORDS):
            tags.append('decision')

        # Check for problem solving
        if cls._has_keywords([m['content'].lower() for m in messages], cls.PROBLEM_KEYWORDS):
            tags.append('problem')

        # Check for solution discussion
        if cls._has_keywords([m['content'].lower() for m in messages], cls.SOLUTION_KEYWORDS):
            tags.append('solution')

        # Check for code
        if any(m.get('has_code') for m in messages):
            tags.append('has-code')

        return tags

    @classmethod
    def _has_keywords(cls, text_list: List[str], keywords: List[str]) -> bool:
        """Check if any keyword appears in text list."""
        combined = ' '.join(text_list)
        return any(kw in combined for kw in keywords)
