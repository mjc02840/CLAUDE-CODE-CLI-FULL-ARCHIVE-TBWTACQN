"""
Command-line interface for CLAUDE-ARCHIVE-TBWTACQN.
"""

import click
from typing import Optional
from pathlib import Path
from .database import Database
from .search import Search
from .export import Exporter


# Default database path
DEFAULT_DB_PATH = "data/claude_archive.db"


@click.group()
@click.option('--db', default=DEFAULT_DB_PATH, help='Path to database')
@click.pass_context
def main(ctx, db):
    """CLAUDE-ARCHIVE-TBWTACQN: The Best Way To Ask Claude Questions Now"""
    ctx.ensure_object(dict)
    ctx.obj['db_path'] = db


@main.command()
@click.option('--db', default=DEFAULT_DB_PATH, help='Path to database')
def init(db):
    """Initialize database schema."""
    click.echo("Initializing database...")
    database = Database(db)
    database.init_schema()


@main.command()
@click.argument('query')
@click.option('--topic', default=None, help='Filter by topic')
@click.option('--since', default=None, help='Start date (YYYY-MM-DD)')
@click.option('--until', default=None, help='End date (YYYY-MM-DD)')
@click.option('--limit', default=50, help='Limit results')
@click.pass_context
def search(ctx, query, topic, since, until, limit):
    """Search conversations."""
    db = Database(ctx.obj['db_path'])
    db.connect()

    search_engine = Search(db)
    results = search_engine.search_conversations(
        query,
        topic=topic,
        since=since,
        until=until,
        limit=limit
    )

    if not results:
        click.echo(f"❌ No results found for: {query}")
        db.close()
        return

    click.echo(f"\n✅ Found {len(results)} conversations:\n")

    for i, conv in enumerate(results, 1):
        click.echo(f"{i}. [{conv['created_at'][:10]}] {conv['name']}")
        if conv['summary']:
            summary = conv['summary'][:100] + "..." if len(conv['summary']) > 100 else conv['summary']
            click.echo(f"   {summary}")
        click.echo(f"   UUID: {conv['uuid']}")
        click.echo()

    db.close()


@main.command()
@click.option('--uuid', default=None, help='Conversation UUID')
@click.option('--date', default=None, help='Conversation date (YYYY-MM-DD)')
@click.option('--id', type=int, default=None, help='Conversation ID')
@click.pass_context
def show(ctx, uuid, date, id):
    """Show full conversation."""
    db = Database(ctx.obj['db_path'])
    db.connect()

    # Find conversation
    conv = None
    if uuid:
        db.cursor.execute("SELECT id FROM conversations WHERE uuid = ?", (uuid,))
        row = db.cursor.fetchone()
        if row:
            conv_id = row[0]
    elif date:
        db.cursor.execute(
            "SELECT id FROM conversations WHERE created_at LIKE ? LIMIT 1",
            (f"{date}%",)
        )
        row = db.cursor.fetchone()
        if row:
            conv_id = row[0]
    elif id:
        conv_id = id
    else:
        click.echo("❌ Must provide --uuid, --date, or --id")
        db.close()
        return

    search_engine = Search(db)
    conv = search_engine.get_conversation(conv_id)

    if not conv:
        click.echo("❌ Conversation not found")
        db.close()
        return

    # Display conversation
    click.echo(f"\n{'='*70}")
    click.echo(f"  {conv['name']}")
    click.echo(f"{'='*70}\n")
    click.echo(f"Created: {conv['created_at']}")
    click.echo(f"Updated: {conv['updated_at']}")
    click.echo(f"Messages: {conv['message_count']}")

    if conv.get('topics'):
        click.echo(f"Topics: {', '.join(conv['topics'])}")

    if conv.get('tags'):
        click.echo(f"Tags: {', '.join(conv['tags'])}")

    click.echo(f"\n{'-'*70}\n")

    # Show messages
    for msg in conv.get('messages', []):
        role = "YOU" if msg['role'] == 'user' else "CLAUDE"
        click.echo(f"[{role}]\n")
        click.echo(msg['content'][:500] + "..." if len(msg['content']) > 500 else msg['content'])
        click.echo()

    db.close()


@main.command()
@click.option('--format', type=click.Choice(['sqlite', 'json', 'markdown', 'csv']), default='json', help='Export format')
@click.option('--output', required=True, help='Output path')
@click.option('--table', default='conversations', help='Table to export (CSV only)')
@click.option('--uuid', default=None, help='Single conversation UUID to export')
@click.pass_context
def export(ctx, format, output, table, uuid):
    """Export conversations."""
    db = Database(ctx.obj['db_path'])
    db.connect()

    exporter = Exporter(db)

    # Find conversation ID if UUID provided
    conv_id = None
    if uuid:
        db.cursor.execute("SELECT id FROM conversations WHERE uuid = ?", (uuid,))
        row = db.cursor.fetchone()
        if row:
            conv_id = row[0]
        else:
            click.echo(f"❌ Conversation not found: {uuid}")
            db.close()
            return

    click.echo(f"Exporting as {format}...")

    try:
        if format == 'sqlite':
            exporter.export_sqlite(output)
        elif format == 'json':
            exporter.export_json(output, conv_id)
        elif format == 'markdown':
            exporter.export_markdown(output, conv_id)
        elif format == 'csv':
            exporter.export_csv(output, table)
    except Exception as e:
        click.echo(f"❌ Export failed: {e}")
    finally:
        db.close()


@main.command()
@click.pass_context
def list_topics(ctx):
    """List all topics."""
    db = Database(ctx.obj['db_path'])
    db.connect()

    search_engine = Search(db)
    topics = search_engine.list_all_topics()

    if not topics:
        click.echo("❌ No topics found")
        db.close()
        return

    click.echo("\n✅ Topics:\n")
    for topic, count in topics:
        click.echo(f"  {topic:30} ({count} conversations)")

    db.close()


@main.command()
@click.pass_context
def list_tags(ctx):
    """List all tags."""
    db = Database(ctx.obj['db_path'])
    db.connect()

    search_engine = Search(db)
    tags = search_engine.list_all_tags()

    if not tags:
        click.echo("❌ No tags found")
        db.close()
        return

    click.echo("\n✅ Tags:\n")
    for tag, count in tags:
        click.echo(f"  {tag:30} ({count} conversations)")

    db.close()


@main.command()
@click.pass_context
def stats(ctx):
    """Show database statistics."""
    db = Database(ctx.obj['db_path'])
    db.connect()

    search_engine = Search(db)
    stats = search_engine.get_stats()

    click.echo("\n📊 Database Statistics:\n")
    click.echo(f"  Total Conversations: {stats['total_conversations']}")
    click.echo(f"  Total Messages:      {stats['total_messages']}")
    click.echo(f"  Unique Topics:       {stats['unique_topics']}")
    click.echo(f"  Unique Tags:         {stats['unique_tags']}")

    db.close()


if __name__ == '__main__':
    main(obj={})
