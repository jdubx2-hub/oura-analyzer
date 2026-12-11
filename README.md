# oura-analyzer

A local-first Python toolkit for accessing and exploring your personal Oura data.

> **Status:** OAuth2 and ingestion modules for workouts, sleep, readiness, activity, resilience, stress, VO₂ max, cardiovascular age, SpO₂, and heart rate are implemented. This is an independent personal project, not affiliated with Oura.

## Quick start

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/jdubx2-hub/oura-analyzer.git
cd oura-analyzer
uv sync --all-extras
uv run oura --help
```

## OAuth setup

In your Oura developer application, register this exact redirect URI:

`http://localhost:8765/callback`

Then run:

```bash
uv run oura auth login
```

The CLI prompts for your Client ID and Client Secret (the secret is hidden while typing), opens the Oura consent page, and receives the authorization callback locally. Tokens and client credentials are stored in your operating-system keychain using Python Keyring. The app requests the `daily`, `workout`, `heartrate`, `spo2`, and `heart_health` scopes.

If you previously authorized the app with fewer scopes, run `uv run oura auth login` again and approve the additional permissions.

Check the saved authorization without revealing credentials:

```bash
uv run oura auth status
```

## Fetch daily sleep

For example:

```bash
uv run oura sleep --start-date 2026-10-01 --end-date 2026-10-31
```

To print the full response documents to your terminal:

```bash
uv run oura sleep --start-date 2026-10-01 --end-date 2026-10-31 --show-json
```

## Sync workouts into Workout Logger\n\nStart the Workout Logger backend locally, then from the `oura-analyzer` repository run:\n\n```bash\nuv run oura sync-workout-logger \\\n  --start-date 2026-01-01 \\\n  --end-date 2026-12-10\n```\n\nThe command uses the saved Oura OAuth authorization, converts timestamps to `America/Los_Angeles` for the local workout date, and posts only normalized essentials to `http://localhost:8000`. Re-running the same date range updates matching Oura records instead of creating duplicates. User-entered pack weight, RPE, notes, max elevation, and physical-response fields are not overwritten. The import endpoint is intended for local use; do not expose it on a public server until authentication is added.\n\n## Fetch workouts

For example:

```bash
uv run oura workouts --start-date 2026-10-01 --end-date 2026-10-31
```

The default output shows the workout date, activity, intensity (when available), and calories (when available). Add `--show-json` to print the full workout documents.

Collection commands handle pagination and keep API response data in memory only; they do not save or cache it. The explicit `export` command writes a user-requested JSON package.

## Collect JMT-relevant Oura data

Fetch the date-scoped datasets used by the JMT training workflow:

```bash
uv run oura collect --start-date 2026-10-01 --end-date 2026-10-31
```

This retrieves workouts, daily sleep summaries, individual sleep periods, readiness, activity, resilience, stress, VO₂ max, cardiovascular age, and SpO₂. Each dataset is fetched independently; if an endpoint is unavailable because of permissions or device support, the command reports that dataset's error while retaining the other successful results in memory.

Add `--show-json` to print the combined response:

```bash
uv run oura collect --start-date 2026-10-01 --end-date 2026-10-31 --show-json
```

## Create a JMT export package

Create one versioned JSON file containing all date-scoped datasets:

```bash
uv run oura export \
  --start-date 2026-10-01 \
  --end-date 2026-10-31 \
  --output exports/oura-jmt-export.json
```

The package includes a manifest (schema version, source, generation timestamp, date range, timezone, included datasets, and endpoint errors) plus the original Oura API records grouped by dataset. Raw source fields are preserved so the downstream JMT Planner importer can evolve without losing information.

Heart-rate samples are higher-volume and excluded by default. Include them explicitly when needed:

```bash
uv run oura export \
  --start-date 2026-10-01 \
  --end-date 2026-10-31 \
  --include-heart-rate \
  --timezone America/Los_Angeles \
  --output exports/oura-jmt-export.json
```

The timezone is an IANA timezone name. Local midnight boundaries are converted separately for the start and end dates, so daylight-saving transitions are handled correctly.


## Fetch detailed heart-rate samples

Heart rate is a timestamped time series, so it uses timezone-aware datetime bounds rather than calendar dates:

```bash
uv run oura heart-rate \
  --start-datetime "2026-10-01T00:00:00-07:00" \
  --end-datetime "2026-10-02T00:00:00-07:00"
```

Use `--show-json` to print the individual samples. The API returns heart-rate samples at approximately five-minute intervals.

## Data handling and Oura terms

Oura's API agreement includes restrictions on retaining API data and onward sharing. The `export` command is an explicit user-triggered file write; review the current [Oura API and MCP Agreement](https://cloud.ouraring.com/legal/api-agreement) and determine your intended handling before using it with real account data. Other collection commands keep responses in memory.

Never paste personal health records, tokens, or client secrets into public issues or commit them to Git.

## Development

```bash
uv sync --all-extras
uv run pytest
uv run ruff check .
uv run ruff format --check .
```
