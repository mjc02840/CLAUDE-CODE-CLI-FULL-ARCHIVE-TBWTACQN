# Installation Guide

## System Requirements

- Python 3.9 or higher
- pip (Python package manager)
- 100 MB disk space minimum
- SQLite 3.35+ (usually included with Python)

## Installation Methods

### Method 1: PyPI (Recommended)

```bash
pip install claude-archive-tbwtacqn
```

### Method 2: From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/claude-archive-tbwtacqn.git
cd claude-archive-tbwtacqn

# Install in development mode
pip install -e .
```

### Method 3: Docker

```bash
# Build image
docker build -t claude-archive .

# Run container
docker run -it -v $(pwd)/data:/app/data claude-archive
```

## Quick Start

### 1. Initialize Database

```bash
claude-archive init
```

Or if installed from source:

```bash
python scripts/init_database.py
```

### 2. Download Your Data

Export your Claude conversations:

1. Go to https://claude.ai
2. Account settings → Data & Privacy
3. Download your data export
4. Extract conversations.json

### 3. Import Conversations

```bash
python scripts/import_anthropic.py \
  --input /path/to/conversations.json
```

### 4. Apply ML Tags (Optional)

```bash
python scripts/apply_ml_tags.py
```

### 5. Start Web Interface

```bash
cd web
python app.py
```

Open http://localhost:5000 in your browser.

### 6. Use CLI

```bash
# Search
claude-archive search "Docker"

# View topics
claude-archive list-topics

# View statistics
claude-archive stats

# Show conversation
claude-archive show --date 2026-02-26

# Export
claude-archive export --format markdown --output ~/solutions/
```

## Troubleshooting

### "Python not found"
- Ensure Python 3.9+ is installed
- On Windows, use `python3` or `py`
- Add Python to PATH if needed

### "Module not found"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### "Database locked"
- Ensure no other instances are running
- Check for stuck processes
- Delete data/claude_archive.db and reinitialize

### Port 5000 already in use
```bash
# Use different port
cd web
python app.py --port 5001
```

### Slow search
- Ensure database is indexed: `python scripts/init_database.py`
- Try narrowing search criteria
- Check available disk space

## Uninstall

```bash
pip uninstall claude-archive-tbwtacqn
```

## Upgrade

```bash
pip install --upgrade claude-archive-tbwtacqn
```

## Next Steps

- Read [USAGE.md](USAGE.md) for detailed usage guide
- Check [API.md](API.md) for Python API reference
- Explore the web UI at http://localhost:5000
