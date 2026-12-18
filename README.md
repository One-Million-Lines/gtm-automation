# GTM Automation

![MIT License](https://img.shields.io/badge/license-MIT-green.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![React 19](https://img.shields.io/badge/react-19-61dafb.svg) ![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

**GTM Automation — an open-source go-to-market sales platform for outreach, pipeline, and lead management**

## Table of Contents
- [Demo](#demo)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Usage Guide](#usage-guide)
- [Architecture Overview](#architecture-overview)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [Roadmap](#roadmap)
- [License](#license)
- [Author](#author)

## Demo
Try the built-in demo account:
- **Email:** `demo@gtm-demo.io`
- **Password:** `demo`

The demo workspace includes read-only sample ICPs, companies, contacts, leads, outreach sends, replies, and pipeline history.

## Features
- Multi-project GTM workspace management
- ICP definition and lifecycle management
- Company and contact ingestion plus enrichment flows
- Lead scoring, prioritization, and qualification views
- Outreach draft generation, approval, and send tracking
- Reply ingestion and intent classification
- Pipeline run orchestration and status monitoring
- Export workflows for downstream delivery
- Authentication, role-aware access, and demo mode restrictions
- Metrics, feedback, suppression, experiments, and operational dashboards

## Tech Stack
- 🐍 **Backend:** FastAPI, Pydantic, SQLite
- ⚛️ **Frontend:** React 19, Vite, TypeScript, TanStack Query
- 🎨 **UI:** Radix UI, Tailwind CSS, Sonner
- 🤖 **AI/Automation:** LiteLLM-based service integrations

## Screenshots
> Add product screenshots, workflow diagrams, and outreach dashboard previews here.

## Getting Started
### Prerequisites
- Python 3.11+
- Node.js 20+
- npm 10+

### Backend setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r pip_requirements.txt
cp .env.example .env
python setup_database.py --seed-demo
python main.py
```

### Frontend setup
```bash
cd frontend
npm ci --include=dev
npm run dev
```

## Configuration
| Variable | Default | Description |
| --- | --- | --- |
| `APP_PORT` | `5214` | Backend HTTP port |
| `APP_HOST` | `0.0.0.0` | Backend bind host |
| `APP_ENV` | `development` | Runtime environment |
| `SQLITE_DB` | `data/gtm.sqlite` | SQLite database path |
| `CORS_ORIGINS` | `http://localhost:5314,http://127.0.0.1:5314` | Allowed frontend origins |
| `JWT_SECRET` | `change_me_to_a_long_random_string` | JWT signing secret |
| `JWT_EXPIRES_HOURS` | `24` | Token lifetime |
| `ALLOW_REGISTRATION` | `true` | Enables self-serve signup |
| `DEMO_USER_ENABLED` | `true` | Seeds and enables the demo user |
| `RATE_LIMIT_PER_MINUTE` | `120` | API rate limit |
| `OPENAI_APIKEY` | `` | OpenAI key |
| `ANTHROPIC_API_KEY` | `` | Anthropic key |
| `GOOGLE_GENAI_APIKEY` | `` | Google GenAI key |
| `VERTEXAI_APIKEY` | `` | Vertex AI key |
| `USE_LLM_DRAFTER` | `true` | Toggle draft generation |
| `USE_LLM_CLASSIFIER` | `true` | Toggle reply classification |
| `LLM_REPLY_MODEL` | `gpt-4o-mini` | Reply model selection |
| `EMAIL_PROVIDER` | `fake` | Active email sender |
| `SMTP_HOST` | `` | SMTP host |
| `SMTP_PORT` | `587` | SMTP port |
| `SMTP_USER` | `` | SMTP username |
| `SMTP_PASS` | `` | SMTP password |
| `SMTP_FROM` | `` | SMTP sender address |
| `SMTP_USE_TLS` | `true` | SMTP TLS toggle |
| `SENDGRID_API_KEY` | `` | SendGrid key |
| `SENDGRID_FROM` | `` | SendGrid sender |
| `SENDGRID_FROM_NAME` | `` | SendGrid sender name |
| `POSTMARK_SERVER_TOKEN` | `` | Postmark token |
| `POSTMARK_FROM` | `` | Postmark sender |
| `POSTMARK_STREAM` | `outbound` | Postmark stream |
| `LINKEDIN_PROVIDER` | `fake` | LinkedIn provider |
| `LINKEDIN_UNIPILE_API_KEY` | `` | Unipile API key |
| `LINKEDIN_UNIPILE_ACCOUNT_ID` | `` | Unipile account |
| `LINKEDIN_UNIPILE_BASE_URL` | `https://api1.unipile.com:13111/api/v1` | Unipile base URL |
| `SENTRY_DSN` | `` | Sentry DSN |
| `SENTRY_TRACES_RATE` | `0.0` | Sentry trace sampling |

## Usage Guide
1. Start backend and frontend locally.
2. Sign in with your account or use the demo credentials.
3. Create or switch to a project.
4. Define ICPs and target segments.
5. Ingest companies and contacts for a project.
6. Review scored leads and prioritize outreach.
7. Generate, approve, and monitor outreach messages.
8. Track sends, replies, exports, and pipeline runs from the dashboard.

## Architecture Overview
The platform uses a React SPA backed by a FastAPI API and SQLite persistence layer. Backend modules are grouped by domain-oriented API routers, services, and repository abstractions. The frontend uses route-based authenticated screens with shared state providers for auth and project context.

## Deployment
A Docker deployment should package the FastAPI backend and Vite-built frontend behind a reverse proxy. For production, use a persistent volume for SQLite or replace it with a managed relational database before scaling beyond a single node.

## Contributing
Contributions are welcome. See [CONTRIBUTING.md](./CONTRIBUTING.md) for setup, coding standards, and pull request expectations.

## Roadmap
- Docker Compose and production deployment templates
- Expanded role-based permissions
- CRM sync integrations
- Better code-splitting and frontend performance optimization
- More seed datasets and self-serve onboarding flows

## License
MIT License.

## Author
Built by [Alex Rada](https://linkedin.com/in/alexrada).
