# Contributing

Thanks for taking a look. Small, focused changes are easiest to review.

## Development Setup

```bash
python -m pip install -e ".[dev]"
pytest
ruff check src tests
```

## Guidelines

- Add a test for every new check or scoring change.
- Keep checks deterministic. Model-based judging belongs in a separate, clearly labelled layer.
- Use synthetic examples only. Do not add client data, private prompts, or API keys.
- Explain the reason for a change in the pull request description.
