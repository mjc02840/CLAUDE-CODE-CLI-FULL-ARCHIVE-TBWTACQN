"""Test that all modules can be imported."""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_imports():
    """Test basic imports."""
    from claude_archive import Database, Parser, Search, Tagger, Exporter
    assert Database is not None
    assert Parser is not None
    assert Search is not None
    assert Tagger is not None
    assert Exporter is not None


def test_version():
    """Test version is defined."""
    import claude_archive
    assert hasattr(claude_archive, '__version__')
    assert claude_archive.__version__ == "1.0.0"


if __name__ == '__main__':
    test_imports()
    test_version()
    print("✅ All tests passed")
