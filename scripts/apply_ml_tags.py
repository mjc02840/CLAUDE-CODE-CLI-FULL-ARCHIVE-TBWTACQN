#!/usr/bin/env python3
"""
Apply ML-based tagging to all conversations.
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from claude_archive.database import Database
from claude_archive.search import Search
from claude_archive.ml_tagger import MLTagger


def main():
    """Apply ML tags to all conversations."""
    db_path = "data/claude_archive.db"

    print("CLAUDE-ARCHIVE ML Auto-Tagger")
    print("=" * 50)

    db = Database(db_path)
    db.connect()

    search = Search(db)

    # Get all conversations
    db.cursor.execute("SELECT id FROM conversations")
    conv_ids = [row[0] for row in db.cursor.fetchall()]

    print(f"\nProcessing {len(conv_ids)} conversations...")
    print()

    tagged_count = 0
    total_tags = 0

    for idx, conv_id in enumerate(conv_ids, 1):
        if idx % 50 == 0:
            print(f"Progress: {idx}/{len(conv_ids)}...")

        try:
            conv = search.get_conversation(conv_id)
            if not conv:
                continue

            # Analyze with ML
            analysis = MLTagger.analyze_conversation(conv, conv['messages'])
            tags = MLTagger.generate_smart_tags(analysis)

            # Add tags to database
            for tag in tags:
                db.add_tag(conv_id, tag, category='ml')

            tagged_count += 1
            total_tags += len(tags)

        except Exception as e:
            print(f"⚠️  Error tagging conversation {conv_id}: {e}")
            continue

    db.close()

    print("\n" + "=" * 50)
    print(f"✅ ML Tagging Complete!")
    print(f"  Conversations tagged: {tagged_count}")
    print(f"  Total tags applied: {total_tags}")
    print(f"  Average tags per conversation: {total_tags / tagged_count if tagged_count > 0 else 0:.1f}")


if __name__ == '__main__':
    main()
