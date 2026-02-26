#!/usr/bin/env python3
"""
Import Claude Code CLI JSONL files into CLAUDE-ARCHIVE-TBWTACQN.
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from claude_archive.database import Database
from claude_archive.parser import Parser


def main():
    """Import Claude Code CLI JSONL files."""
    parser = argparse.ArgumentParser(description='Import Claude Code CLI JSONL files')
    parser.add_argument('--source', default='~/.claude/projects/', help='Source directory')
    parser.add_argument('--output', default='data/claude_archive.db', help='Output database path')
    parser.add_argument('--auto', action='store_true', help='Automated mode (less output)')

    args = parser.parse_args()

    if not args.auto:
        print("CLAUDE-ARCHIVE-TBWTACQN Claude Code Importer")
        print("=" * 50)

    # Expand path
    source_dir = Path(args.source).expanduser()

    if not source_dir.exists():
        print(f"❌ Source directory not found: {source_dir}")
        sys.exit(1)

    # Find JSONL files
    jsonl_files = list(source_dir.glob('**/*.jsonl'))

    if not jsonl_files:
        if not args.auto:
            print("⚠️  No JSONL files found")
        sys.exit(0)

    if not args.auto:
        print(f"\nFound {len(jsonl_files)} JSONL files")

    # Connect to database
    db = Database(args.output)
    db.connect()

    # Import files
    total_imported = 0
    total_skipped = 0

    for jsonl_file in jsonl_files:
        try:
            entries = Parser.parse_claude_code_jsonl(str(jsonl_file))

            # Process entries (stub - Phase 2 feature)
            # For now, just track that we processed them

            if not args.auto:
                print(f"  ✅ {jsonl_file.name}: {len(entries)} entries")

        except Exception as e:
            if not args.auto:
                print(f"  ⚠️  {jsonl_file.name}: {e}")
            continue

    # Close database
    db.close()

    if not args.auto:
        print(f"\n✅ Claude Code import complete")


if __name__ == '__main__':
    main()
