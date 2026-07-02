# StudyPack 🎓

> **AI-Powered Collaborative Study & Peer-Graded Exam Platform**

Transform how university students prepare for exams. StudyPack combines intelligent syllabus-aware scheduling, AI-generated mock exams, anonymous peer grading, and gamified leaderboards — all inside a social study group environment.

## 🚀 Quick Start

### Prerequisites
- Node.js 20+
- Python 3.11+
- Docker & Docker Compose
- Expo CLI (`npm install -g @expo/cli`)
- EAS CLI (`npm install -g eas-cli`)

### Local Development

```bash
# Clone the repository
git clone https://github.com/your-org/study-pack.git
cd study-pack

# Start infrastructure (PostgreSQL, Redis, Supabase local)
docker-compose up -d

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env with your keys

# Run database migrations
cd apps/api && alembic upgrade head && cd ../..

# Start development servers
npm run dev
```

This starts:
- **Mobile App**: `expo start` (scan QR with Expo Go)
- **API Server**: `http://localhost:8000` (FastAPI + Swagger at `/docs`)
- **Database**: PostgreSQL on `localhost:5432`
- **Redis**: `localhost:6379`

## 📱 Project Structure

```
study-pack/
├── apps/
│   ├── mobile/          # Expo React Native app (iOS/Android)
│   └── api/             # FastAPI backend
├── packages/
│   ├── shared/          # Shared types & utilities
│   └── ui/              # Shared UI components
├── docs/                # Documentation
└── .github/             # CI/CD workflows
```

## 🏗️ Architecture

| Layer | Technology |
|-------|------------|
| **Frontend** | React Native (Expo) + Expo Router |
| **Backend** | FastAPI (Python) + PostgreSQL |
| **Real-time** | Supabase Realtime (WebSockets) |
| **Auth** | Supabase Auth (Google, Apple, Email) |
| **AI** | Anthropic Claude API |
| **Storage** | Supabase Storage (S3-compatible) |
| **Notifications** | Expo Push + Firebase |

## 🎯 Core Features

- **📄 Syllabus Ingestion** — Upload PDF/text; AI extracts topics, weeks, weightings
- **📅 Smart Timetable** — Backward-planned schedule from exam dates
- **✅ Session Check-In** — Group quorum unlocks study sessions
- **🤖 Mock Exam Generator** — AI builds exams from notes + syllabus
- **⏱️ Timed Exam Sessions** — Live, simultaneous exam windows
- **🎭 Anonymous Peer Grading** — Randomized script shuffle, no names
- **🧠 Collaborative Brainstorm** — Group vote on disputed answers
- **⚖️ AI Adjudication** — Final answer reveal with explanations
- **🏆 Gamified Leaderboard** — Scores, streaks, badges, ranks

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Implementation Plan](IMPLEMENTATION_PLAN.md) | Complete technical specification |
| [Architecture Decisions](docs/architecture/) | ADRs for key technical choices |
| [API Documentation](docs/api/openapi.yaml) | OpenAPI 3.0 specification |
| [Design System](docs/design/design-system.md) | Colors, typography, components |
| [Contributing Guide](CONTRIBUTING.md) | How to contribute |
| [Development Setup](docs/development/getting-started.md) | Detailed local setup |

## 🧪 Testing

```bash
# Run all tests
npm run test

# Mobile tests (Maestro E2E)
npm run test:mobile

# API tests (pytest)
npm run test:api

# Type checking
npm run typecheck

# Linting
npm run lint
```

## 🚢 Deployment

### Staging (auto-deploy from `develop` branch)
```bash
# Configured via GitHub Actions
# Deploys to staging environment
```

### Production (manual trigger from `main` branch)
```bash
# Mobile: EAS Build → TestFlight / Play Console
# API: Docker → Railway/Render/Fly.io
# Database: Supabase managed PostgreSQL
```

## 🤝 Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md).

### Good First Issues
Look for issues labeled `good first issue` — these are perfect for new contributors.

### Development Workflow
1. Fork the repo
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit with conventional commits (`feat: add amazing feature`)
4. Push and open a PR
5. Get 2 reviews → merge

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

## 🔒 Security

Report security vulnerabilities to **security@studypack.io**. See [SECURITY.md](SECURITY.md) for our disclosure policy.

## 🙏 Acknowledgments

- Built with [Expo](https://expo.dev), [FastAPI](https://fastapi.tiangolo.com), [Supabase](https://supabase.com)
- AI powered by [Anthropic Claude](https://anthropic.com)
- Design inspired by [Linear](https://linear.app) and [Notion](https://notion.so)

---

**StudyPack** — Making exam prep social, effective, and actually fun. 🎓✨