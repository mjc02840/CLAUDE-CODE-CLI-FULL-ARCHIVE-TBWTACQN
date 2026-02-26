"""
JSON and JSONL parsing for CLAUDE-ARCHIVE-TBWTACQN.
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


class Parser:
    """Parse Anthropic JSON exports and Claude Code CLI JSONL files."""

    # Auto-tagging heuristics (Layer 1-2)
    TOPIC_KEYWORDS = {
        'infrastructure': ['failover', 'dns', 'vps', 'loadbalancer', 'nginx', 'proxy', 'deployment', 'server', 'hosting'],
        'security': ['authentication', 'authorization', 'encryption', 'ssl', 'oauth', 'yubikey', 'security', 'password', 'token'],
        'database': ['sqlite', 'postgresql', 'mysql', 'redis', 'mongodb', 'database', 'sql', 'query', 'index'],
        'frontend': ['react', 'vue', 'javascript', 'css', 'html', 'dom', 'ui', 'component', 'typescript'],
        'devops': ['docker', 'kubernetes', 'terraform', 'ansible', 'ci/cd', 'github actions', 'gitlab', 'jenkins'],
        'testing': ['test', 'pytest', 'unit', 'integration', 'coverage', 'mock', 'fixture'],
        'api': ['api', 'rest', 'graphql', 'endpoint', 'http', 'request', 'response'],
        'performance': ['performance', 'optimization', 'speed', 'latency', 'cache', 'memory'],
    }

    @classmethod
    def parse_anthropic_export(cls, json_path: str) -> List[Dict[str, Any]]:
        """Parse Anthropic conversations.json export."""
        conversations = []

        try:
            with open(json_path, 'r') as f:
                data = json.load(f)

            if isinstance(data, list):
                conversations = data
            elif isinstance(data, dict) and 'conversations' in data:
                conversations = data['conversations']

            print(f"✅ Parsed {len(conversations)} conversations from {json_path}")
            return conversations

        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            raise
        except FileNotFoundError:
            print(f"❌ File not found: {json_path}")
            raise

    @classmethod
    def parse_claude_code_jsonl(cls, jsonl_path: str) -> List[Dict[str, Any]]:
        """Parse Claude Code CLI JSONL session file."""
        entries = []

        try:
            with open(jsonl_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                        entries.append(entry)
                    except json.JSONDecodeError:
                        print(f"⚠️  Skipping invalid JSON at line {line_num}")
                        continue

            print(f"✅ Parsed {len(entries)} entries from {jsonl_path}")
            return entries

        except FileNotFoundError:
            print(f"❌ File not found: {jsonl_path}")
            raise

    @classmethod
    def extract_conversation_data(cls, conv: Dict[str, Any]) -> Dict[str, Any]:
        """Extract conversation data from Anthropic format."""
        messages = conv.get('chat_messages', [])

        # Get first message preview
        first_preview = ""
        if messages:
            first_msg = messages[0].get('text', '')
            first_preview = first_msg[:200] if first_msg else ""

        return {
            'uuid': conv.get('uuid'),
            'name': conv.get('name', 'Untitled'),
            'summary': conv.get('summary', ''),
            'created_at': conv.get('created_at'),
            'updated_at': conv.get('updated_at'),
            'account': conv.get('account'),
            'message_count': len(messages),
            'first_message_preview': first_preview,
            'source': 'claude.ai',
        }

    @classmethod
    def extract_messages(cls, conv: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract messages from conversation."""
        messages = []
        chat_messages = conv.get('chat_messages', [])

        for idx, msg in enumerate(chat_messages, 1):
            # Determine role (user, assistant, or system)
            role = 'assistant'
            if msg.get('sender') == 'user':
                role = 'user'

            content = msg.get('text', '')

            # Basic heuristics
            has_code = '```' in content
            code_lang = cls._detect_code_language(content) if has_code else None
            message_type = cls._infer_message_type(content, role)
            word_count = len(content.split())

            messages.append({
                'role': role,
                'content': content,
                'timestamp': msg.get('created_at'),
                'sequence_order': idx,
                'word_count': word_count,
                'has_code': 1 if has_code else 0,
                'code_language': code_lang,
                'message_type': message_type,
            })

        return messages

    @classmethod
    def extract_topics(cls, conv: Dict[str, Any]) -> List[str]:
        """Extract topics from conversation using heuristics."""
        topics = []
        summary = (conv.get('summary', '') + ' ' + conv.get('name', '')).lower()

        for topic, keywords in cls.TOPIC_KEYWORDS.items():
            if any(kw in summary for kw in keywords):
                topics.append(topic)

        return list(set(topics))  # Remove duplicates

    @classmethod
    def _detect_code_language(cls, content: str) -> str:
        """Detect code language from content."""
        language_markers = {
            'python': ['def ', 'import ', 'class ', 'python'],
            'javascript': ['function ', 'const ', 'var ', 'javascript'],
            'sql': ['SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'CREATE TABLE'],
            'bash': ['#!/bin/bash', '$', 'echo ', 'bash'],
            'json': ['{', '[', '":', 'json'],
            'yaml': [':', '-', 'yaml', '.yaml'],
            'go': ['func ', 'package ', 'import ', 'golang'],
            'rust': ['fn ', 'let ', 'struct ', 'rust'],
        }

        for lang, markers in language_markers.items():
            if any(marker in content for marker in markers):
                return lang

        return 'unknown'

    @classmethod
    def _infer_message_type(cls, content: str, role: str) -> str:
        """Infer message type from content."""
        content_lower = content.lower()

        if role == 'user':
            if any(x in content_lower for x in ['?', 'how', 'why', 'what', 'can you', 'could you']):
                return 'question'
            elif any(x in content_lower for x in ['error:', 'issue:', 'problem:', 'bug']):
                return 'debug'
            elif any(x in content_lower for x in ['plan', 'design', 'architecture', 'approach']):
                return 'planning'
            else:
                return 'statement'
        else:  # assistant
            if '```' in content:
                return 'code'
            elif any(x in content_lower for x in ['solution:', 'approach:', 'try this']):
                return 'solution'
            else:
                return 'explanation'
