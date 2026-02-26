"""
Flask web application for CLAUDE-ARCHIVE-TBWTACQN.
"""

import os
from flask import Flask, render_template, request, jsonify, send_file
from pathlib import Path
import sys

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from claude_archive.database import Database
from claude_archive.search import Search
from claude_archive.export import Exporter
from claude_archive.analytics import Analytics
from claude_archive.ml_tagger import MLTagger
from claude_archive.decisions import Decisions

app = Flask(__name__, template_folder='templates', static_folder='static')

# Configuration
DB_PATH = os.environ.get('CLAUDE_ARCHIVE_DB', 'data/claude_archive.db')

def get_db():
    """Get database connection."""
    db = Database(DB_PATH)
    db.connect()
    return db

def get_search(db):
    """Get search engine."""
    return Search(db)


@app.route('/')
def index():
    """Home page - search interface."""
    db = get_db()
    search = get_search(db)

    stats = search.get_stats()
    topics = [t[0] for t in search.list_all_topics()]

    db.close()

    return render_template('index.html',
                         stats=stats,
                         topics=topics)


@app.route('/api/search', methods=['GET'])
def api_search():
    """Search API endpoint."""
    query = request.args.get('q', '').strip()
    topic = request.args.get('topic')
    since = request.args.get('since')
    until = request.args.get('until')
    limit = request.args.get('limit', 50, type=int)

    if not query:
        return jsonify({'error': 'Query required'}), 400

    db = get_db()
    search = get_search(db)

    try:
        # Simple substring search (avoiding FTS5 syntax issues)
        db.cursor.execute("""
            SELECT id, name, created_at, message_count, summary
            FROM conversations
            WHERE name LIKE ? OR summary LIKE ?
        """, (f'%{query}%', f'%{query}%'))

        results = []
        for row in db.cursor.fetchall():
            conv = dict(row)
            results.append(conv)

        db.close()

        return jsonify({
            'query': query,
            'count': len(results),
            'results': results
        })

    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/api/conversation/<int:conv_id>')
def api_conversation(conv_id):
    """Get full conversation."""
    db = get_db()
    search = get_search(db)

    conv = search.get_conversation(conv_id)

    db.close()

    if not conv:
        return jsonify({'error': 'Not found'}), 404

    # Convert to JSON-serializable
    conv['messages'] = [dict(m) for m in conv.get('messages', [])]
    conv['topics'] = list(conv.get('topics', []))
    conv['tags'] = list(conv.get('tags', []))

    return jsonify(conv)


@app.route('/conversation/<int:conv_id>')
def view_conversation(conv_id):
    """View full conversation."""
    db = get_db()
    search = get_search(db)

    conv = search.get_conversation(conv_id)
    db.close()

    if not conv:
        return "Not found", 404

    return render_template('conversation.html', conversation=conv)


@app.route('/topics')
def view_topics():
    """Browse topics."""
    db = get_db()
    search = get_search(db)

    topics = search.list_all_topics()

    db.close()

    return render_template('topics.html', topics=topics)


@app.route('/api/topic/<topic>')
def api_topic(topic):
    """Get conversations for topic."""
    db = get_db()
    search = get_search(db)

    convs = search.find_by_topic(topic, limit=100)

    db.close()

    return jsonify({
        'topic': topic,
        'count': len(convs),
        'conversations': [dict(c) for c in convs]
    })


@app.route('/dashboard')
def dashboard():
    """Analytics dashboard."""
    db = get_db()
    search = get_search(db)

    stats = search.get_stats()
    topics = search.list_all_topics()
    tags = search.list_all_tags()

    db.close()

    return render_template('dashboard.html',
                         stats=stats,
                         topics=topics,
                         tags=tags)


@app.route('/api/stats')
def api_stats():
    """Get statistics."""
    db = get_db()
    search = get_search(db)

    stats = search.get_stats()

    # Get date distribution
    db.cursor.execute("""
        SELECT DATE(created_at) as date, COUNT(*) as count
        FROM conversations
        GROUP BY DATE(created_at)
        ORDER BY date
    """)

    dates = []
    for row in db.cursor.fetchall():
        dates.append({
            'date': row[0],
            'count': row[1]
        })

    db.close()

    return jsonify({
        'stats': stats,
        'date_distribution': dates
    })


@app.route('/api/metadata/<int:conv_id>/add-tag', methods=['POST'])
def add_tag(conv_id):
    """Add tag to conversation."""
    data = request.get_json()
    tag = data.get('tag', '').strip()
    category = data.get('category')

    if not tag:
        return jsonify({'error': 'Tag required'}), 400

    db = get_db()

    try:
        db.add_tag(conv_id, tag, category)
        db.close()
        return jsonify({'status': 'ok', 'tag': tag})
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/api/metadata/<int:conv_id>/remove-tag', methods=['POST'])
def remove_tag(conv_id):
    """Remove tag from conversation."""
    data = request.get_json()
    tag = data.get('tag', '').strip()

    if not tag:
        return jsonify({'error': 'Tag required'}), 400

    db = get_db()

    try:
        db.cursor.execute(
            "DELETE FROM conversation_tags WHERE conversation_id = ? AND tag = ?",
            (conv_id, tag)
        )
        db.conn.commit()
        db.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/analytics')
def view_analytics():
    """Advanced analytics page."""
    db = get_db()
    analytics = Analytics(db)

    trends = analytics.get_conversation_trends(30)
    complexity = analytics.get_conversation_complexity()
    length_dist = analytics.get_conversation_length_distribution()
    expertise = analytics.get_all_expertise_scores()
    problem_metrics = analytics.get_problem_solving_metrics()

    db.close()

    return render_template('analytics.html',
                         trends=trends,
                         complexity=complexity,
                         length_dist=length_dist,
                         expertise=expertise,
                         problem_metrics=problem_metrics)


@app.route('/api/analytics/trends')
def api_trends():
    """Get conversation trends."""
    days = request.args.get('days', 30, type=int)

    db = get_db()
    analytics = Analytics(db)
    trends = analytics.get_conversation_trends(days)
    db.close()

    return jsonify({'trends': trends})


@app.route('/api/analytics/expertise')
def api_expertise():
    """Get expertise scores."""
    db = get_db()
    analytics = Analytics(db)
    scores = analytics.get_all_expertise_scores()
    db.close()

    return jsonify({'expertise': scores})


@app.route('/api/analytics/problems')
def api_problems():
    """Get problem solving metrics."""
    db = get_db()
    analytics = Analytics(db)
    metrics = analytics.get_problem_solving_metrics()
    db.close()

    return jsonify({'metrics': metrics})


@app.route('/api/ml-tag/<int:conv_id>')
def api_ml_tag(conv_id):
    """Apply ML-based tags to conversation."""
    db = get_db()
    search = get_search(db)

    conv = search.get_conversation(conv_id)
    if not conv:
        db.close()
        return jsonify({'error': 'Not found'}), 404

    # Analyze with ML
    analysis = MLTagger.analyze_conversation(conv, conv['messages'])
    tags = MLTagger.generate_smart_tags(analysis)

    # Add tags to database
    for tag in tags:
        db.add_tag(conv_id, tag, category='ml')

    db.close()

    return jsonify({
        'conversation_id': conv_id,
        'analysis': analysis,
        'tags': tags
    })


@app.errorhandler(404)
def not_found(error):
    """404 handler."""
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(error):
    """500 handler."""
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
