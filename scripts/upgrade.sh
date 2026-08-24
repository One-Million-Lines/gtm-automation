#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
REQ_FILE="$BACKEND_DIR/pip_requirements.txt"
FREEZE_FILE="$BACKEND_DIR/.upgrade-freeze.txt"

printf '\n==> Upgrading backend Python packages\n'
cd "$BACKEND_DIR"
source .venv/bin/activate
pip install --upgrade fastapi uvicorn python-dotenv "pydantic[email]" python-multipart PyJWT bcrypt httpx beautifulsoup4 lxml litellm aiosmtplib "sentry-sdk[fastapi]"
pip freeze | grep -E '^(fastapi|uvicorn|python-dotenv|pydantic|python-multipart|PyJWT|bcrypt|httpx|beautifulsoup4|lxml|litellm|aiosmtplib|sentry-sdk)' > "$FREEZE_FILE"
python3 - <<'PY'
from pathlib import Path
freeze = Path('.upgrade-freeze.txt').read_text().splitlines()
out = []
for line in freeze:
    if line.startswith('uvicorn=='):
        out.append(line.replace('uvicorn==', 'uvicorn[standard]=='))
    elif line.startswith('pydantic=='):
        out.append(line.replace('pydantic==', 'pydantic[email]=='))
    elif line.startswith('sentry-sdk=='):
        out.append(line.replace('sentry-sdk==', 'sentry-sdk[fastapi]=='))
    elif line.startswith('pydantic-settings') or line.startswith('pydantic_core'):
        continue
    else:
        out.append(line)
Path('pip_requirements.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
PY
python -c "import main"
rm -f "$FREEZE_FILE"

printf '\n==> Upgrading frontend npm packages\n'
cd "$FRONTEND_DIR"
npm update
npx npm-check-updates -u
npm install
npm run build

printf '\nUpgrade summary\n'
printf ' - Backend packages upgraded and %s refreshed\n' "$REQ_FILE"
printf ' - Backend import check passed\n'
printf ' - Frontend dependencies upgraded and production build passed\n'
printf ' - Run completed from %s\n' "$ROOT_DIR"
