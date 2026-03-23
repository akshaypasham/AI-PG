# Tools

Python scripts for deterministic execution. Each script does one thing well.

## Conventions
- Scripts read config from `.env` via `python-dotenv`
- Accept inputs via CLI args or stdin
- Write outputs to `.tmp/` or directly to cloud services
- Exit with code 0 on success, non-zero on failure

## Adding a new tool
1. Create `tools/<name>.py`
2. Document its inputs/outputs at the top of the file
3. Reference it from the relevant workflow in `workflows/`
