# Placement ZTCG Internship - Security Lab

A small security lab with secret scanning, a disclosure policy and a
deterministic generator of synthetic auth/API logs. All data is fake.

## Features
- gitleaks pre-commit hook that blocks `.env` files, private keys and bearer tokens
- GitHub Actions secret scan on pull requests and pushes to `main`
- Seeded log generator (500 events) and 4 pytest tests

## Project structure
```
.github/workflows/    secret scan workflow
generator/            log generator
sample_logs/          generated JSONL logs
tests/                pytest tests
docs/screenshots/     verification proof
SECURITY.md           disclosure policy
```

## Setup (Windows PowerShell)
```
git clone https://github.com/javeriazia26/Placement-ztcg-Internship.git
cd Placement-ztcg-Internship
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install pre-commit pytest
python -m pre_commit install
```

## Generate logs
```
python generator\generate_logs.py
```
Output: `sample_logs/auth_api.jsonl`. Seed 42 gives the same events every run.

| Label | What it simulates |
|---|---|
| `normal` | A user reading their own orders (200) |
| `brute_force` | Repeated login failures (401), then rate limiting (429) |
| `idor_probe` | A user requesting other users' orders (mostly 403) |

## Run tests
```
python -m pytest -v
```

## Test secret blocking
Use this only if you have no real `.env` file.
```
Set-Content .env "PASSWORD=not-a-real-password"
git add -f .env
git commit -m "test env"    # should FAIL
git restore --staged .env
Remove-Item .env
```

## Verification
![Blocked .env file](docs/screenshots/env-blocked.png)
![Blocked bearer token](docs/screenshots/token-blocked.png)
![Blocked private key](docs/screenshots/key-blocked.png)
![Tests passing](docs/screenshots/tests-passed.png)

## Security
See [SECURITY.md](SECURITY.md) for reporting and branch protection.