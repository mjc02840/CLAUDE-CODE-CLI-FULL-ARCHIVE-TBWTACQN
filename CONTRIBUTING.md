# Contributing to CLAUDE-ARCHIVE-TBWTACQN

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Code of Conduct

This project adheres to the [Contributor Covenant](CODE_OF_CONDUCT.md) code of conduct. By participating, you are expected to uphold this code.

## How to Contribute

### Reporting Bugs

1. **Check existing issues** first to avoid duplicates
2. **Use a clear, descriptive title**
3. **Provide a detailed description** including:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Your environment (OS, Python version, etc.)

### Suggesting Enhancements

1. **Check discussions** for similar suggestions
2. **Describe the enhancement** with use cases
3. **List any benefits** and potential drawbacks
4. **Suggest implementation** if possible

### Submitting Code

#### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/claude-archive-tbwtacqn.git
cd claude-archive-tbwtacqn

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
pip install -e ".[dev]"

# Run tests
pytest tests/
```

#### Development Workflow

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Follow existing code style
   - Add tests for new features
   - Update documentation as needed

3. **Run tests and checks**
   ```bash
   pytest tests/ --cov=claude_archive
   ```

4. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: description of what was added"
   ```

5. **Push and create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Pull Request Process

1. **Update documentation** for any new features
2. **Add tests** for code changes
3. **Ensure tests pass** with `pytest tests/`
4. **Keep commits clean** and well-organized
5. **Request review** when ready

## Code Style

- Follow PEP 8 style guide
- Use type hints for function parameters
- Add docstrings to functions and classes
- Keep lines under 100 characters
- Use meaningful variable names

### Example

```python
def analyze_conversation(
    conversation: Dict[str, Any],
    max_results: int = 10
) -> List[Dict[str, Any]]:
    """
    Analyze a conversation and extract insights.

    Args:
        conversation: Dictionary containing conversation data
        max_results: Maximum number of results to return

    Returns:
        List of insight dictionaries
    """
    # Implementation here
    pass
```

## Testing

- Write tests for all new features
- Maintain or improve code coverage
- Run `pytest` before submitting PR

```bash
# Run tests
pytest tests/

# Run with coverage
pytest tests/ --cov=claude_archive

# Run specific test
pytest tests/test_parser.py::test_parse_json
```

## Documentation

- Update README.md for user-facing changes
- Update relevant docs in docs/ folder
- Include code examples where helpful
- Keep documentation accurate and up-to-date

## Commit Messages

Use clear, descriptive commit messages:

```
Add feature: Brief description

Longer explanation of what was added and why.
Include any relevant context or decisions made.
```

## Areas for Contribution

### High Priority
- [ ] Decision outcome prediction ML model
- [ ] Semantic search with embeddings
- [ ] Web UI for decision tracking
- [ ] Learning extraction wizard
- [ ] Performance optimizations

### Medium Priority
- [ ] API authentication and rate limiting
- [ ] Docker containerization
- [ ] Extended analytics dashboards
- [ ] Custom theme support
- [ ] Database migration tools

### Good for Beginners
- [ ] Documentation improvements
- [ ] Bug fixes
- [ ] Test coverage improvements
- [ ] Code style improvements
- [ ] Example projects

## Getting Help

- **Questions?** Open a discussion or issue
- **Need guidance?** Ask in GitHub issues
- **Found a bug?** Report it with reproduction steps

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to making CLAUDE-ARCHIVE-TBWTACQN better! 🙏
