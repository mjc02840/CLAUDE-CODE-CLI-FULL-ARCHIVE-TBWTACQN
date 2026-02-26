"""
ML-based auto-tagging for CLAUDE-ARCHIVE-TBWTACQN (Layer 3).
"""

from typing import List, Tuple
import json


class MLTagger:
    """Machine learning based tagging using heuristics."""

    # Decision confidence indicators
    DECISION_INDICATORS = {
        'high_confidence': [
            'i chose', 'we decided', 'best approach', 'final decision',
            'will use', 'selected', 'going with', 'determined that'
        ],
        'medium_confidence': [
            'probably should', 'likely use', 'seems best', 'might use',
            'could work', 'consider using'
        ],
        'low_confidence': [
            'not sure', 'uncertain', 'maybe', 'could be', 'might'
        ]
    }

    # Problem detection patterns
    PROBLEM_PATTERNS = {
        'bug': ['error:', 'bug:', 'not working', 'broken', 'crash', 'exception'],
        'performance': ['slow', 'latency', 'timeout', 'performance', 'optimization'],
        'design': ['design issue', 'architecture', 'refactor', 'redesign'],
        'security': ['vulnerability', 'exploit', 'auth', 'permission', 'csrf', 'xss'],
        'infrastructure': ['deploy', 'server', 'database', 'scaling', 'load']
    }

    # Solution effectiveness keywords
    SOLUTION_KEYWORDS = {
        'high_effectiveness': [
            'works great', 'solved it', 'perfect', 'excellent', 'best solution',
            'definitely use', 'highly recommend'
        ],
        'medium_effectiveness': [
            'works well', 'pretty good', 'acceptable', 'okay solution',
            'should work', 'reasonable'
        ],
        'low_effectiveness': [
            'partially works', 'workaround', 'temporary', 'not ideal',
            'needs improvement', 'problematic'
        ]
    }

    @classmethod
    def analyze_conversation(cls, conv_data: dict, messages: List[dict]) -> dict:
        """Analyze conversation and extract ML-based insights."""
        full_text = ' '.join([m['content'].lower() for m in messages])

        analysis = {
            'decision_confidence': cls._estimate_decision_confidence(full_text),
            'has_decision': cls._has_decision(full_text),
            'problem_type': cls._detect_problem_type(full_text),
            'solution_effectiveness': cls._estimate_solution_effectiveness(full_text),
            'estimated_complexity': cls._estimate_complexity(messages),
            'has_code_solution': any(m.get('has_code') for m in messages),
            'conversation_quality': cls._estimate_quality(messages, full_text)
        }

        return analysis

    @classmethod
    def _estimate_decision_confidence(cls, text: str) -> float:
        """Estimate confidence level of decisions (0.0-1.0)."""
        score = 0.0
        count = 0

        for indicator_text in cls.DECISION_INDICATORS['high_confidence']:
            if indicator_text in text:
                score += 1.0
                count += 1

        for indicator_text in cls.DECISION_INDICATORS['medium_confidence']:
            if indicator_text in text:
                score += 0.6
                count += 1

        for indicator_text in cls.DECISION_INDICATORS['low_confidence']:
            if indicator_text in text:
                score += 0.3
                count += 1

        if count == 0:
            return 0.5  # Default confidence

        return min(1.0, score / count)

    @classmethod
    def _has_decision(cls, text: str) -> bool:
        """Check if conversation contains decisions."""
        all_indicators = (
            cls.DECISION_INDICATORS['high_confidence'] +
            cls.DECISION_INDICATORS['medium_confidence']
        )
        return any(indicator in text for indicator in all_indicators)

    @classmethod
    def _detect_problem_type(cls, text: str) -> str:
        """Detect the type of problem being discussed."""
        for problem_type, keywords in cls.PROBLEM_PATTERNS.items():
            if any(kw in text for kw in keywords):
                return problem_type

        return None

    @classmethod
    def _estimate_solution_effectiveness(cls, text: str) -> float:
        """Estimate how effective the solution is (0.0-1.0)."""
        score = 0.0
        count = 0

        for solution_text in cls.SOLUTION_KEYWORDS['high_effectiveness']:
            if solution_text in text:
                score += 1.0
                count += 1

        for solution_text in cls.SOLUTION_KEYWORDS['medium_effectiveness']:
            if solution_text in text:
                score += 0.6
                count += 1

        for solution_text in cls.SOLUTION_KEYWORDS['low_effectiveness']:
            if solution_text in text:
                score += 0.3
                count += 1

        if count == 0:
            return 0.5  # Default effectiveness

        return min(1.0, score / count)

    @classmethod
    def _estimate_complexity(cls, messages: List[dict]) -> int:
        """Estimate complexity 1-10 based on message count and code."""
        message_count = len(messages)
        code_count = sum(1 for m in messages if m.get('has_code'))

        # Base score on message count
        if message_count < 5:
            score = 2
        elif message_count < 10:
            score = 4
        elif message_count < 20:
            score = 6
        elif message_count < 50:
            score = 8
        else:
            score = 10

        # Boost if has code
        if code_count > 2:
            score = min(10, score + 2)

        return score

    @classmethod
    def _estimate_quality(cls, messages: List[dict], text: str) -> float:
        """Estimate conversation quality (0.0-1.0)."""
        score = 0.5  # Base score

        # More messages = more thorough
        if len(messages) > 10:
            score += 0.2

        # Code presence = higher quality
        if any(m.get('has_code') for m in messages):
            score += 0.1

        # Long messages = more detailed
        long_messages = sum(1 for m in messages if len(m['content']) > 500)
        if long_messages > 2:
            score += 0.1

        # Successful solutions = higher quality
        if any(kw in text for kw in cls.SOLUTION_KEYWORDS['high_effectiveness']):
            score += 0.1

        return min(1.0, score)

    @classmethod
    def generate_smart_tags(cls, analysis: dict) -> List[str]:
        """Generate tags based on analysis."""
        tags = []

        # Decision tags
        if analysis['has_decision']:
            confidence = analysis['decision_confidence']
            if confidence > 0.8:
                tags.append('high-confidence-decision')
            elif confidence > 0.5:
                tags.append('moderate-decision')
            else:
                tags.append('uncertain-decision')

        # Problem type tags
        if analysis['problem_type']:
            tags.append(f"problem-{analysis['problem_type']}")

        # Solution quality tags
        solution_eff = analysis['solution_effectiveness']
        if solution_eff > 0.7:
            tags.append('effective-solution')
        elif solution_eff > 0.4:
            tags.append('partial-solution')

        # Complexity tags
        complexity = analysis['estimated_complexity']
        if complexity >= 8:
            tags.append('complex')
        elif complexity >= 5:
            tags.append('moderate-complexity')
        else:
            tags.append('simple')

        # Code tags
        if analysis['has_code_solution']:
            tags.append('has-implementation')

        # Quality tags
        quality = analysis['conversation_quality']
        if quality > 0.8:
            tags.append('high-quality')
        elif quality > 0.5:
            tags.append('useful')

        return list(set(tags))  # Remove duplicates
