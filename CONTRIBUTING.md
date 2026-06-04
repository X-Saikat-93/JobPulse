# Contributing

Thanks for considering contributing! Here's how to help.

## Development Setup

```bash
git clone https://github.com/yourusername/jobpulse.git
cd jobpulse
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
```

## Code Style

- **No comments in code** — code should be self-documenting
- Follow existing patterns (type hints, dataclasses, etc.)
- Max line length: 100 characters
- Use `snake_case` for functions/variables, `PascalCase` for classes

## Pull Request Process

1. Open an issue describing the change first
2. Fork the repo and create a feature branch
3. Make your changes
4. Test with `--dry-run` before submitting
5. Submit a PR referencing the issue

## What Needs Help

- Additional AI provider integrations (Claude, Ollama, local LLMs)
- Email template improvements
- CSV source integrations (LinkedIn, Indeed exports)
- Response tracking (did the HR reply?)
- Multi-account Gmail rotation for higher volume

## Security

- Never commit `.env` or any file containing real API keys/credentials
- Never commit CSVs with real personal data
- All secrets must use environment variables
- `sent_log.csv` contains email addresses — keep it private
