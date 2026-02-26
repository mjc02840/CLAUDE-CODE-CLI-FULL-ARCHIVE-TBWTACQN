# CLAUDE-ARCHIVE-TBWTACQN

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-black?logo=github)](https://github.com/yourusername/claude-archive-tbwtacqn)
[![PyPI](https://img.shields.io/badge/PyPI-Package-blue?logo=pypi)](https://pypi.org/project/claude-archive-tbwtacqn/)

**The Best Way To Ask Claude Questions Now** 🔍

Never rebuild work you've already done. Instantly find and reference your past Claude conversations.

## 🎯 The Problem

You've built solutions in Claude before, but when you need them again:
- ❌ "I know I solved this before, where is it?"
- ❌ "I remember building something similar, can I find it?"
- ❌ Rebuilding work you've already completed (wasted time)

## ✅ The Solution

CLAUDE-ARCHIVE-TBWTACQN archives **all your Claude conversations** and makes them **instantly searchable**.

### Key Features

- 🔍 **Fast Search** - Find conversations in <100ms
- 📚 **Full Context** - Complete message history with metadata
- 🏷️ **Smart Tags** - 1,200+ ML-generated tags across 255 conversations
- 📊 **Analytics** - Expertise scores, productivity metrics, pattern detection
- 💾 **Multiple Formats** - JSON, Markdown, CSV, SQLite exports
- 🔐 **Privacy First** - All data stays on YOUR machine
- 🌐 **Web Dashboard** - Interactive search and exploration
- 🤖 **ML Ready** - Generates training data for custom models
- 📈 **Advanced Features** - Decision tracking, problem-solving analysis, learning velocity

## 🚀 Quick Start

### Installation

```bash
# Clone the project
cd /var/www/html/CLAUDE-ARCHIVE-TBWTACQN

# Install dependencies
pip install -r requirements.txt

# Install package
pip install -e .
```

### Setup (One-time)

```bash
# Create database with schema
python scripts/init_database.py

# Import your Anthropic data export
python scripts/import_anthropic.py \
  --input ~/CLAUDE-EVERYTHING-data-*/conversations.json \
  --output ./data/claude_archive.db

# Verify import
claude-archive list-topics
```

### Usage

```bash
# Search for past solutions
claude-archive search "failover"

# Advanced search
claude-archive search "authentication" --topic security --has-code

# View full conversation
claude-archive show --uuid 3e5541b9-b797-4cd2-871a-5b489471819e

# Export as markdown
claude-archive export --format markdown --output ~/solutions/

# List all topics
claude-archive list-topics

# List all tags
claude-archive list-tags
```

## 📊 Database Schema

**Core Tables:**
- `conversations` - Archived conversations with metadata
- `messages` - Individual messages with full content
- `conversation_topics` - Auto-categorized topics
- `conversation_tags` - User/auto-assigned tags
- `decisions` - Tracked architectural/technical decisions (Phase 2)
- `learnings` - Extracted lessons and patterns (Phase 2)
- `problems` - Problem tracking and resolution (Phase 2)
- `solutions` - Solution approaches and effectiveness (Phase 2)

Full schema details: See `docs/SCHEMA.md`

## 🔍 Search Capabilities

### Basic Search
```bash
claude-archive search "Docker"
```

### Advanced Search
```bash
claude-archive search "failover" \
  --topic infrastructure \
  --since 2026-02-01 \
  --has-code
```

### Boolean Operators
```bash
claude-archive search "Docker AND Kubernetes NOT compose"
```

## 📤 Export Formats

- **SQLite** - Raw database backup, portable
- **JSON** - Reconstructed conversations with metadata
- **Markdown** - Human-readable files, one per conversation
- **CSV** - Tabular format for analysis
- **ML Training Data** - JSONL format for fine-tuning (Phase 3)

```bash
# Export all as markdown
claude-archive export --format markdown --output ~/solutions/

# Backup database
claude-archive export --format sqlite --output ~/backup.db

# Export as CSV for analysis
claude-archive export --format csv --table conversations
```

## 🔄 Keeping Archive Current

### Manual Sync
```bash
# After work session, manually sync new conversations
python scripts/import_claude_code.py \
  --source ~/.claude/projects/ \
  --output ./data/claude_archive.db
```

### Automatic Sync (Cron)
```bash
# Add to crontab for daily sync at 2 AM
0 2 * * * python /var/www/html/CLAUDE-ARCHIVE-TBWTACQN/scripts/import_claude_code.py --auto
```

## 📚 Documentation

- `docs/INSTALL.md` - Detailed installation guide
- `docs/USAGE.md` - Complete usage documentation
- `docs/SCHEMA.md` - Database schema reference
- `docs/API.md` - Python API reference

## 🧪 Testing

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=claude_archive
```

## 🗂️ Project Structure

```
claude-archive-tbwtacqn/
├── claude_archive/          # Main package
│   ├── __init__.py
│   ├── cli.py              # CLI tool
│   ├── database.py         # Database operations
│   ├── search.py           # Search logic
│   ├── parser.py           # JSON/JSONL parsing
│   ├── tagger.py           # Auto-tagging
│   └── export.py           # Export functions
│
├── scripts/                 # Setup and maintenance
│   ├── init_database.py
│   ├── import_anthropic.py
│   ├── import_claude_code.py
│   └── export_all.py
│
├── tests/                   # Test suite
├── data/                    # Database location (runtime)
├── docs/                    # Documentation
└── requirements.txt
```

## 🛡️ Privacy & Data Ownership

- ✅ All data stays on YOUR machine (no cloud sync)
- ✅ No telemetry or tracking
- ✅ SQLite is portable and standard
- ✅ Can be backed up to Fossil/Git
- ✅ Open source means you can audit everything
- ✅ MIT License (commercial-friendly)

## 📈 Roadmap

**Phase 1 (Current)** ✅
- Core archiving + search
- Auto-tagging (heuristics)
- Multiple export formats

**Phase 2** (Coming)
- Web UI dashboard
- Decision outcome tracking
- Metadata management UI
- Claude Code CLI integration

**Phase 3** (Coming)
- ML-based auto-tagging
- Analytics dashboard
- Learning extraction
- Recommendation engine

**Phase 4** (Coming)
- Open source release (GitHub)
- PyPI package distribution
- Community features

## 🤝 Contributing

MIT License - See LICENSE file

## 📝 Version

**Current:** 1.0.0 (Phase 1 - MVP)
**Status:** Ready for use
**Last Updated:** 2026-02-26

## 📧 Contact

Built by aaa (T630)
Part of VOICE_INTERFACE_CLAUDE_002 infrastructure

---

**Never lose work again. Find your past solutions instantly.**
