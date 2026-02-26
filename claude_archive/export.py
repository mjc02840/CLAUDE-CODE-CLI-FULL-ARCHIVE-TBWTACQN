"""
Export functionality for CLAUDE-ARCHIVE-TBWTACQN.
"""

import json
import csv
import shutil
from pathlib import Path
from typing import Optional
from .database import Database
from .search import Search


class Exporter:
    """Export conversations in multiple formats."""

    def __init__(self, db: Database):
        """Initialize exporter with database."""
        self.db = db
        self.search = Search(db)

    def export_sqlite(self, output_path: str):
        """Export entire database as SQLite backup."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            shutil.copy2(str(self.db.db_path), str(output_path))
            print(f"✅ SQLite export complete: {output_path}")
        except Exception as e:
            print(f"❌ Error exporting SQLite: {e}")
            raise

    def export_json(self, output_path: str, conversation_id: Optional[int] = None):
        """Export conversations as JSON."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            if conversation_id:
                # Single conversation
                conv = self.search.get_conversation(conversation_id)
                data = [conv] if conv else []
            else:
                # All conversations
                self.db.cursor.execute("SELECT * FROM conversations ORDER BY created_at DESC")
                data = [dict(row) for row in self.db.cursor.fetchall()]

                # Add messages to each conversation
                for conv in data:
                    self.db.cursor.execute(
                        "SELECT * FROM messages WHERE conversation_id = ? ORDER BY sequence_order",
                        (conv['id'],)
                    )
                    conv['messages'] = [dict(row) for row in self.db.cursor.fetchall()]

            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)

            print(f"✅ JSON export complete: {output_path}")
        except Exception as e:
            print(f"❌ Error exporting JSON: {e}")
            raise

    def export_markdown(self, output_dir: str, conversation_id: Optional[int] = None):
        """Export conversations as Markdown files."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            if conversation_id:
                convs = [self.search.get_conversation(conversation_id)]
            else:
                self.db.cursor.execute("SELECT id FROM conversations ORDER BY created_at DESC")
                convs = [self.search.get_conversation(row[0]) for row in self.db.cursor.fetchall()]

            for conv in convs:
                if not conv:
                    continue

                # Create filename
                date = conv['created_at'][:10] if conv['created_at'] else '0000-00-00'
                filename = f"{date}_{conv['name'][:40]}.md"
                filename = "".join(c if c.isalnum() or c in '-_.' else '_' for c in filename)
                filepath = output_dir / filename

                # Write markdown
                with open(filepath, 'w') as f:
                    f.write(f"# {conv['name']}\n\n")
                    f.write(f"**Created:** {conv['created_at']}\n")
                    f.write(f"**Updated:** {conv['updated_at']}\n")
                    f.write(f"**Messages:** {len(conv.get('messages', []))}\n")

                    if conv.get('topics'):
                        f.write(f"**Topics:** {', '.join(conv['topics'])}\n")

                    if conv.get('tags'):
                        f.write(f"**Tags:** {', '.join(conv['tags'])}\n")

                    if conv.get('summary'):
                        f.write(f"\n## Summary\n\n{conv['summary']}\n")

                    f.write("\n## Conversation\n\n")

                    for msg in conv.get('messages', []):
                        role = msg['role'].upper()
                        content = msg['content']
                        f.write(f"**[{role}]**\n\n{content}\n\n")

                print(f"  → {filename}")

            print(f"✅ Markdown export complete: {output_dir}")
        except Exception as e:
            print(f"❌ Error exporting Markdown: {e}")
            raise

    def export_csv(self, output_path: str, table: str = 'conversations'):
        """Export table as CSV."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            if table == 'conversations':
                self.db.cursor.execute("SELECT * FROM conversations ORDER BY created_at DESC")
            elif table == 'messages':
                self.db.cursor.execute("SELECT * FROM messages ORDER BY timestamp DESC")
            elif table == 'topics':
                self.db.cursor.execute("""
                    SELECT c.name, ct.topic, COUNT(*) as count
                    FROM conversation_topics ct
                    JOIN conversations c ON ct.conversation_id = c.id
                    GROUP BY c.name, ct.topic
                """)
            else:
                print(f"❌ Unknown table: {table}")
                return

            rows = self.db.cursor.fetchall()
            if not rows:
                print(f"⚠️  No data in {table}")
                return

            with open(output_path, 'w', newline='') as f:
                writer = csv.writer(f)

                # Header
                if table in ('conversations', 'messages'):
                    writer.writerow([desc[0] for desc in self.db.cursor.description])

                    # Rows
                    for row in rows:
                        writer.writerow(row)
                else:
                    writer.writerow(['Name', 'Topic', 'Count'])
                    for row in rows:
                        writer.writerow(row)

            print(f"✅ CSV export complete: {output_path}")
        except Exception as e:
            print(f"❌ Error exporting CSV: {e}")
            raise
