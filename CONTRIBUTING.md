# Contributing to StudyPack

Thanks for your interest in contributing!

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Getting Started

### 1. Setup

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/study-pack.git
cd study-pack

# Install dependencies
npm install
cd apps/api && pip install -e ".[dev]"

# Start infrastructure
docker-compose up -d

# Run database migrations
cd apps/api
alembic upgrade head

# Start dev servers (from root)
npm run dev
```

### 2. Pick an Issue

- Look for `good first issue` labels
- Comment on the issue to claim it
- Ask questions if anything is unclear

### 3. Development Workflow

```bash
git checkout -b feat/your-feature-name
# ... make changes ...
npm run typecheck
npm run lint
npm run test
git add .
git commit -m "feat: add your feature description"
git push origin feat/your-feature-name
```

### 4. Pull Request Process

1. Create a PR against `develop` branch
2. Fill out the PR template
3. Ensure CI passes (lint, typecheck, tests)
4. Get 2 reviews
5. Squash and merge

## Commit Convention

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[body]

[footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `ci`, `build`

Examples:
```
feat(exam): add short answer grading
fix(groups): resolve invite code collision
docs(api): update exam endpoints
test(grading): add peer grading integration tests
```

## Code Style

### TypeScript/React Native
- Use `tsx` extension for React Native components
- Functional components with hooks
- Tailwind classes for styling (v4)
- Zustand for global state
- TanStack Query for server state

### Python/FastAPI
- Type hints on ALL functions
- Pydantic v2 for schemas
- SQLAlchemy 2.0 style queries
- `async/await` for all I/O
- Ruff for linting, MyPy for type checking

## Project Structure

```
apps/
├── mobile/          # Expo React Native app
└── api/             # FastAPI backend
packages/
├── shared/          # Shared types & utilities
└── ui/              # Shared UI components
```

## Testing

### Mobile
```bash
cd apps/mobile
npm run test          # Jest unit tests
npm run test:maestro  # E2E tests
```

### API
```bash
cd apps/api
pytest tests/ -v                    # All tests
pytest tests/ -v -k "test_exam"     # Filter by name
pytest tests/ -v --cov=app          # Coverage
```

## Documentation

- Update `docs/` when adding features
- API changes require OpenAPI spec updates
- Add ADRs for architectural decisions

## Questions?

- Open a [Discussion](https://github.com/your-org/study-pack/discussions)
- Join our Discord (link in README)
- Tag maintainers on issues