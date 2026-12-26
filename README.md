# Placement ZTCG Internship - Security Lab

Secret scanning, a security policy and a deterministic synthetic
auth/API log generator (normal, brute force and IDOR events).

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
Writes 500 events to `sample_logs/auth_api.jsonl` using seed 42.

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
- A fake `.env`, fake bearer token and throwaway private key were each blocked.
- Two runs with the same seed gave identical file hashes.
- 4 tests passed.

## Security
See [SECURITY.md](SECURITY.md).
