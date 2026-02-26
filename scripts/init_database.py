#!/usr/bin/env python3
"""
Initialize CLAUDE-ARCHIVE-TBWTACQN database.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from claude_archive.database import Database


def main():
    """Initialize database with schema."""
    print("CLAUDE-ARCHIVE-TBWTACQN Database Initializer")
    print("=" * 50)

    db_path = "data/claude_archive.db"

    print(f"\nInitializing database at: {db_path}")
    database = Database(db_path)

    try:
        database.init_schema()
        print("\n✅ Database initialized successfully!")

        # Show stats
        database.connect()
        stats = database.get_stats()
        database.close()

        print("\nDatabase Stats:")
        for key, value in stats.items():
            print(f"  {key}: {value}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
