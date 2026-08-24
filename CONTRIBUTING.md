# Contributing to GTM Automation

Thanks for contributing.

## How to contribute
1. Fork the repository.
2. Create a feature branch from `main`.
3. Make focused changes with tests or verification.
4. Open a pull request with context, screenshots, and migration notes if needed.

## Development setup
- Backend: create `backend/.venv`, install `pip_requirements.txt`, copy `.env.example`, run `python setup_database.py --seed-demo`.
- Frontend: run `npm install` in `frontend/` and start with `npm run dev`.

## Coding standards
- Keep changes surgical and consistent with existing patterns.
- Prefer typed interfaces and small, composable functions.
- Avoid unrelated refactors in feature PRs.

## Testing expectations
- Run `python -c "import main"` from `backend/` after backend changes.
- Run `npm run build` from `frontend/` after frontend changes.
- Add or update targeted tests when the repository already contains coverage for the area you modify.

## Issues and pull requests
- Use the provided issue templates for bugs and feature requests.
- Describe user impact, reproduction steps, and expected behavior.
- PRs should summarize scope, verification, and any follow-up work.

## Code of conduct
By participating, you agree to follow the [Code of Conduct](./CODE_OF_CONDUCT.md).
