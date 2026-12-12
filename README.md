# warp

A Python command-line tool.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Usage

```bash
warp --help
warp "Hello"
```

## Guildmas Naughty-or-Nice automation

The Guildmas workflow scans the repository's source code and TODO markers, generates a festive `guildmas-report.md`, posts it as a comment on Issue #1, and uploads the report as a workflow artifact. It runs daily at 09:00 UTC or on demand through the **Actions** tab using **Guildmas Naughty-or-Nice** → **Run workflow**. Local runs require `GH_TOKEN` with permission to comment on issues:

```bash
python scripts/run_guildmas_check.py
```
