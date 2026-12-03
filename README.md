# Split Smart

**A group expense-splitting backend that solves the part most tutorials skip: minimizing settlement transactions with a real graph algorithm, and modeling money the way production fintech code actually has to.**

![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-teal)
![Status](https://img.shields.io/badge/status-in%20development-yellow)
[![tests](https://github.com/aminishereai/split-smart/actions/workflows/tests.yml/badge.svg)](https://github.com/aminishereai/split-smart/actions/workflows/tests.yml)

---

## Overview

Split Smart lets a group of people track shared expenses and settle up with the minimum number of payments — not naive pairwise "everyone pays everyone" splitting, but an actual debt-simplification algorithm that collapses a group's tangled IOUs into the smallest possible set of transactions.

It's built as a portfolio-grade backend: the kind of service that's expected to run correctly under real usage, not just pass a demo.

## Why this exists

Most expense-splitter builds stop at CRUD: create an expense, divide it evenly, done. Two decisions here are deliberately not that:

- **Debt simplification, not naive splitting.** If A owes B, B owes C, and C owes A, a naive splitter creates three payments. This project nets every member down to a single balance, then resolves creditors against debtors with a greedy deque-based matching algorithm, so a group of *n* people settles in at most *n − 1* real transactions.
- **Money as `Decimal`, not `float`.** Floating-point rounding errors in financial calculations are a well-known, entirely avoidable bug class. Every monetary value in this schema is `Decimal` from the ground up.

## Key Features

- Group and multi-user expense tracking with role-based membership
- Debt-simplification engine (net balances + greedy largest-creditor/largest-debtor matching) that cuts settlement to at most *n − 1* transfers
- JWT authentication with Argon2 password hashing
- Invite-code flow for joining groups
- Equal and percentage splits, with rounding remainders assigned so splits always sum to the exact total
- Financially correct money handling via `Decimal` throughout — no float-rounding bugs
- Standardized, spec-compliant error responses ([RFC 7807](https://www.rfc-editor.org/rfc/rfc7807) problem details) instead of ad hoc error shapes
- Domain-driven folder structure, not a flat everything-in-one-place layout

## Tech Stack

| Layer | Technology |
|---|---|
| API framework | FastAPI |
| ORM / models | SQLModel (SQLAlchemy 2) |
| Database | PostgreSQL |
| Auth | JWT (PyJWT) + Argon2 |
| Caching | Redis (connection set up, caching layer in progress) |
| Testing | pytest |
| CI | GitHub Actions |

## Architecture

The codebase follows a domain-driven structure rather than the typical flat `models/`, `routes/`, `schemas/` split — code is grouped by business domain (users, groups, expenses, payments) so each domain owns its models, schemas, and logic together.

```
split-smart/
├── app/
│   ├── main.py                 # FastAPI app, middleware, routers
│   ├── core/                   # settings, database, redis, logging, lifespan
│   ├── src/
│   │   ├── auth/               # each domain: models, router, services,
│   │   ├── groups/             #   dependencies, exceptions
│   │   ├── expenses/
│   │   └── payments/           # balances + debt simplification
│   └── utils/exceptions/       # RFC 7807 problem-details handlers
├── tests/test_settlement.py    # unit tests for the settlement algorithm
├── .github/workflows/tests.yml # CI
├── schemas.md                  # data model notes
└── features.md                 # feature list
```

## Data Model

Six core tables:

| Table | Purpose |
|---|---|
| `Users` | Account records |
| `Groups` | A collection of users sharing expenses |
| `User_Group` | Membership join table, carries per-user role within a group |
| `Expenses` | A recorded expense, amount stored as `Decimal` |
| `Expense_Splits` | How a given expense is divided across group members |
| `Payments` | Settlement transactions between users |

## Error Handling

All errors are returned as [RFC 7807](https://www.rfc-editor.org/rfc/rfc7807) `application/problem+json` responses — a consistent, standardized shape (`type`, `title`, `status`, `detail`) instead of one-off error formats per endpoint.

## API Overview

Interactive docs are served at `/docs` once the app is running.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/create` | Register a user, returns a JWT |
| `POST` | `/auth/login` | Log in, returns a JWT |
| `GET` | `/auth/me` | Current user |
| `POST` | `/groups/` | Create a group |
| `GET` | `/groups/` | Groups you belong to |
| `GET` | `/groups/{group_id}/invite` | Get the group's invite code |
| `POST` | `/groups/{group_id}/invite/{invitation_code}` | Join a group with an invite code |
| `GET` | `/groups/{group_id}/members` | List members |
| `DELETE` | `/groups/{group_id}` | Delete a group |
| `POST` | `/expense/{group_id}` | Log an expense and its splits |
| `GET` | `/expense/{group_id}` | Expenses in a group |
| `GET` | `/expense/` | All your expenses |
| `POST` | `/payments/` | Record a settlement payment |
| `GET` | `/payments/view` | Your current net balance |
| `GET` | `/payments/simplify` | Minimal settlement plan: who you pay and who pays you |

## How debt simplification works

1. For every member, compute one net balance: `lent − owed + paid − received` (all `Decimal`).
2. Split members into creditors (balance > 0) and debtors (balance < 0), each sorted largest first.
3. Repeatedly match the front creditor with the front debtor, transfer `min(credit, debt)`, and push whoever still has a balance back to the front.

Each step zeroes out at least one person, so *n* people never need more than *n − 1* transfers. The core lives in [`app/src/payments/services.py`](app/src/payments/services.py) and is unit-tested in [`tests/test_settlement.py`](tests/test_settlement.py).

## Getting Started

```bash
git clone https://github.com/aminishereai/split-smart.git
cd split-smart

python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Create a .env file with:
# DATABASE_URL=postgresql://user:password@localhost:5432/splitsmart
# SECRET_KEY=change-me
# REDIS_HOST=localhost


uvicorn app.main:app --reload
```

Run the tests (no database needed):

```bash
pytest -q
```



## Project Status

This is an active build, not a finished product — shown here honestly rather than dressed up:

**Done:**
- Full schema and domain-driven architecture
- Debt-simplification algorithm, with unit tests and CI
- RFC 7807 error handling
- Self-review pass that caught and fixed real bugs (bad queries, unawaited coroutines, misused HTTP exceptions, incorrect status codes)

**In progress:**
- Async conversion
- Redis caching layer
- Per-group settlement (balances are currently netted across all of a user's groups)
- API-level tests against a test database
- Celery background jobs
- Docker / production deployment setup

## License

MIT
