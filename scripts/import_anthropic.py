#!/usr/bin/env python3
"""
Import Anthropic conversations.json into CLAUDE-ARCHIVE-TBWTACQN.
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from claude_archive.database import Database
from claude_archive.parser import Parser
from claude_archive.tagger import Tagger


def main():
    """Import Anthropic export data."""
    parser = argparse.ArgumentParser(description='Import Anthropic conversations.json')
    parser.add_argument('--input', required=True, help='Path to conversations.json')
    parser.add_argument('--output', default='data/claude_archive.db', help='Output database path')

    args = parser.parse_args()

    print("CLAUDE-ARCHIVE-TBWTACQN Anthropic Importer")
    print("=" * 50)

    # Parse JSON
    print(f"\nReading {args.input}...")
    try:
        conversations = Parser.parse_anthropic_export(args.input)
    except Exception as e:
        print(f"❌ Failed to parse: {e}")
        sys.exit(1)

    # Connect to database
    print(f"\nConnecting to database: {args.output}")
    db = Database(args.output)
    db.connect()

    # Import conversations
    print(f"\nImporting {len(conversations)} conversations...")
    imported = 0
    skipped = 0

    for idx, conv in enumerate(conversations, 1):
        if idx % 50 == 0:
            print(f"  Progress: {idx}/{len(conversations)}...")

        try:
            # Extract conversation data
            conv_data = Parser.extract_conversation_data(conv)
            conv_id = db.add_conversation(conv_data)

            if not conv_id:
                skipped += 1
                continue

            # Extract and add messages
            messages = Parser.extract_messages(conv)
            for msg in messages:
                db.add_message(conv_id, msg)

            # Extract and add topics
            topics = Parser.extract_topics(conv)
            for topic in topics:
                db.add_topic(conv_id, topic)

            # Auto-tag
            tags = Tagger.auto_tag_conversation(conv_data, messages)
            for tag in tags:
                db.add_tag(conv_id, tag, category='auto')

            imported += 1

        except Exception as e:
            print(f"⚠️  Error importing conversation {idx}: {e}")
            skipped += 1
            continue

    # Update FTS indexes
    print("\nUpdating full-text search indexes...")
    db.update_fts_index()

    # Close database
    db.close()

    # Report
    print("\n" + "=" * 50)
    print(f"✅ Import complete!")
    print(f"  Imported: {imported}")
    print(f"  Skipped:  {skipped}")
    print(f"  Total:    {imported + skipped}")
    print(f"\nDatabase: {args.output}")


if __name__ == '__main__':
    main()
