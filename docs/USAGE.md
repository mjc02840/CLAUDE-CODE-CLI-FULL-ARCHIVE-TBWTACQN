# Usage Guide

## Command Line Interface

### Initialize Database

```bash
claude-archive init
```

Creates the database schema and initializes tables.

### Search Conversations

**Basic search:**
```bash
claude-archive search "Docker"
```

**Advanced search:**
```bash
claude-archive search "authentication" \
  --topic security \
  --since 2026-01-01 \
  --until 2026-02-28 \
  --limit 20
```

**Options:**
- `--topic TOPIC` - Filter by topic
- `--since DATE` - Start date (YYYY-MM-DD)
- `--until DATE` - End date (YYYY-MM-DD)
- `--limit N` - Maximum results (default: 50)

### View Conversation

```bash
# By date
claude-archive show --date 2026-02-20

# By UUID
claude-archive show --uuid 3e5541b9-b797-4cd2-871a-5b489471819e

# By ID
claude-archive show --id 42
```

### Browse Topics

```bash
claude-archive list-topics
```

Shows all topics with conversation counts.

### Browse Tags

```bash
claude-archive list-tags
```

Shows all tags with usage counts.

### View Statistics

```bash
claude-archive stats
```

Displays archive statistics:
- Total conversations
- Total messages
- Unique topics
- Unique tags

### Export Data

**Export as JSON:**
```bash
claude-archive export --format json --output backup.json
```

**Export as Markdown:**
```bash
claude-archive export --format markdown --output ./solutions/
```

Creates one file per conversation.

**Export as CSV:**
```bash
claude-archive export --format csv --table conversations
```

**Export database:**
```bash
claude-archive export --format sqlite --output backup.db
```

**Export single conversation:**
```bash
claude-archive export \
  --format markdown \
  --uuid 3e5541b9-b797-4cd2-871a-5b489471819e \
  --output solution.md
```

## Web Interface

### Access

Open http://localhost:5000 in your browser.

### Pages

#### Search (/
)
- Search conversations by keyword
- Filter by topic
- View search results
- Click to view full conversation

#### Conversation View
- Full message history
- Topics and tags
- Summary
- Message details (role, type, code)

#### Topics (/topics)
- Browse all topics
- View conversation count
- Click topic to see conversations

#### Dashboard (/dashboard)
- Overall statistics
- Topic distribution chart
- Top tags table
- Conversation timeline

#### Analytics (/analytics)
- Advanced insights
- Expertise scores
- Problem-solving metrics
- Conversation complexity ranking

## Python API

```python
from claude_archive import Database, Search, Analytics

# Initialize
db = Database('data/claude_archive.db')
db.connect()

# Search
search = Search(db)
results = search.search_conversations('Docker', topic='infrastructure')

# Get conversation
conv = search.get_conversation(42)
print(f"{conv['name']}: {conv['message_count']} messages")

# Analytics
analytics = Analytics(db)
trends = analytics.get_conversation_trends(days=30)
expertise = analytics.get_all_expertise_scores()

db.close()
```

## Scripts

### Import Anthropic Data

```bash
python scripts/import_anthropic.py \
  --input ~/Downloads/conversations.json \
  --output data/claude_archive.db
```

### Import Claude Code CLI

```bash
python scripts/import_claude_code.py \
  --source ~/.claude/projects/ \
  --output data/claude_archive.db
```

### Apply ML Tags

```bash
python scripts/apply_ml_tags.py
```

Analyzes all conversations and applies ML-generated tags.

### Export All Formats

```bash
python scripts/export_all.py \
  --output ~/backup/
```

## Tips & Tricks

### Fast Search
Use specific keywords for faster results:
```bash
claude-archive search "authentication OR oauth"
```

### Find Similar Solutions
```bash
claude-archive search "database" --topic database
```

### Bulk Export
```bash
claude-archive export --format markdown --output ~/my-archive/
```

### Schedule Sync
Create a cron job to sync new conversations:
```bash
# Add to crontab
0 2 * * * python /path/to/scripts/import_claude_code.py --auto
```

### Web Server on Network
```bash
cd web
python app.py --host 0.0.0.0 --port 5000
```

Then access from other machines at http://your-ip:5000

## Frequently Asked Questions

**Q: How much disk space do I need?**
A: ~100 MB per 1000 conversations. Most users use <1 GB.

**Q: Can I move my database?**
A: Yes, SQLite is portable. Just copy the database file.

**Q: How do I backup?**
A: Copy data/claude_archive.db or export to JSON/Markdown.

**Q: Can I share conversations?**
A: Yes, export to Markdown or JSON for sharing.

**Q: How do I clear the database?**
A: Delete data/claude_archive.db and run `claude-archive init`

**Q: Does it require internet?**
A: No, everything runs locally.

---

For more help, see the [README](../README.md) or open an issue on GitHub.
