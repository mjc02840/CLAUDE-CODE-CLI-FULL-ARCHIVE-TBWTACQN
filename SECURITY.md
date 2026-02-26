# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | ✅ Yes             |
| < 1.0   | ❌ No              |

## Reporting a Vulnerability

**Do not** open a public issue for security vulnerabilities. Instead:

1. Email security concerns to the project maintainers
2. Include details about the vulnerability
3. Allow time for a fix before public disclosure

## Security Considerations

### Data Privacy

- All conversation data remains on your machine
- No cloud synchronization occurs
- No telemetry is sent
- Database is SQLite (portable, no external dependencies)

### Best Practices

- Keep your database backed up
- Restrict access to your database file
- Use environment variables for sensitive configuration
- Run in secure environment
- Keep Python and dependencies updated

### Dependencies

All dependencies are carefully chosen for reliability:
- Click, Typer: CLI frameworks
- SQLAlchemy, SQLite: Database
- Flask: Web framework
- Werkzeug: WSGI utilities

Regular security audits are recommended.

## Vulnerability Disclosure

If you discover a security vulnerability, please:

1. Report it immediately
2. Provide clear reproduction steps
3. Allow reasonable time for patching
4. Refrain from public disclosure until patched

## Security Updates

Security updates are released as soon as possible after discovery and verification.
