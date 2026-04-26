# Auction Decision Desk

Dependency-free prototype for evaluating damaged Copart / IAAI cars as a Lithuania-focused resale decision.

Open `index.html` in a browser. The app works without Node, Python, or package installation.

The project now also includes a minimal Python + Telegram MVP:

Telegram message -> Python evaluator -> decision text response.

## What it does

- Captures listing data, damage signals, history issues, expected resale value, transport, fees, and profit target.
- Accepts 3-6 vehicle photos for the local evaluation workflow and prompt payload.
- Estimates Lithuania/EU repair cost ranges instead of US retail repair pricing.
- Flags hidden risk areas: engine, cooling, drivetrain, frame, alignment, electronics, airbags, and resale trust.
- Calculates a safe maximum USD bid using high-side repair cost, logistics, auction fees, risk reserve, and target profit.
- Produces the requested concise output structure: Car, Damage, Repair Estimate, Risks, Max Bid, Verdict.

## Project structure

- `index.html` - browser app shell.
- `src/styles.css` - responsive interface styling.
- `src/app.js` - intake handling, repair/risk rules, max bid calculation, and prompt generation.
- `backend/evaluator.py` - Python port of the deterministic decision engine.
- `backend/input_parser.py` - parses pasted JSON or simple `key: value` Telegram input.
- `backend/telegram_bot.py` - aiogram polling bot that calls the evaluator.
- `backend/cli.py` - local command-line runner for quick checks.
- `prompts/evaluator-system-prompt.md` - production prompt for a vision-capable model.
- `schema/evaluation-result.schema.json` - structured result schema for backend/API use.
- `examples/sample-listing.json` - sample listing data.

## Run Locally

Create and activate a virtual environment, then install the only bot dependency:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Check the evaluator without Telegram:

```powershell
python -m backend.cli examples\sample-listing.json
```

Start the Telegram bot:

```powershell
$env:TELEGRAM_BOT_TOKEN="paste-token-from-botfather"
python -m backend.telegram_bot
```

Then send the bot:

```text
/eval
make: Audi
model: A6 Avant
year: 2018
mileage: 148000
damage: Front End
severity: Moderate
impact: Front left
run: Run and Drive
airbags: Not Deployed
resale: 17800
```

Or paste JSON after `/eval`.

For a full step-by-step guide to cloning this repo on another computer and testing the Telegram bot, see `TELEGRAM_MVP_TUTORIAL.md`.

## Notes

The browser version remains fully local. The Telegram MVP intentionally does not use image AI yet; it reuses deterministic repair, risk, and bid logic so the loop is fast and predictable. A later production version can add photo analysis and validate model output against `schema/evaluation-result.schema.json`.
