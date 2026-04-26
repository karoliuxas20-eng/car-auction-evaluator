# Telegram MVP Setup Tutorial

This guide shows how to download the repo on another computer and run the Telegram bot as a working local MVP.

The loop you are testing is:

```text
Telegram message -> Python evaluator -> decision output in Telegram
```

No AI, database, hosting, or image processing is required for this MVP.

## 1. Requirements

Install these on the other computer:

- Git: https://git-scm.com/downloads
- Python 3.10 or newer: https://www.python.org/downloads/
- A Telegram account

Check Git and Python:

```powershell
git --version
python --version
```

If `python` does not work on Windows, try:

```powershell
py --version
```

## 2. Download the Repo

Open PowerShell and choose where you want the project:

```powershell
cd "$env:USERPROFILE\Desktop"
```

Clone the repo:

```powershell
git clone https://github.com/karoliuxas20-eng/car-auction-evaluator.git
cd car-auction-evaluator
```

If GitHub says `Repository not found`, make sure the repo exists on GitHub and is public, or that you are logged into an account with access.

## 3. Create a Python Virtual Environment

From inside the project folder:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
.\.venv\Scripts\Activate.ps1
```

You should now see `(.venv)` at the start of the terminal line.

## 4. Install Dependencies

Install the Telegram bot library:

```powershell
pip install -r requirements.txt
```

The only required dependency is `aiogram`.

## 5. Test the Evaluator Without Telegram

Before using Telegram, verify the decision engine works locally:

```powershell
python -m backend.cli examples\sample-listing.json
```

You should see output like:

```text
Car: Audi A6 Avant 2018

Damage:
...

Repair Estimate:
...

Max Bid:
...

Verdict:
...
```

Also test the same format you will paste into Telegram:

```powershell
python -m backend.cli examples\telegram-message.txt
```

If both commands work, the backend is fine.

## 6. Create a Telegram Bot

Open Telegram and search for:

```text
@BotFather
```

Start a chat with BotFather and send:

```text
/newbot
```

BotFather will ask for:

```text
Bot display name
Bot username
```

Example:

```text
Display name: Auction Decision Desk
Username: auction_decision_test_bot
```

The username must end with `bot`.

BotFather will return a token that looks like:

```text
1234567890:AAExampleTokenHere
```

Keep this token private. Do not commit it to GitHub.

## 7. Run the Telegram Bot Locally

In PowerShell, inside the project folder, with `.venv` activated:

```powershell
$env:TELEGRAM_BOT_TOKEN="paste-your-botfather-token-here"
python -m backend.telegram_bot
```

If it starts correctly, the terminal will keep running. Leave it open.

Your bot only works while this command is running.

## 8. Test in Telegram

Open your new bot in Telegram and send:

```text
/start
```

Then send this test message:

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
suspension: Wheel pushed back
cooling: Possible damage
structure: Panel gaps / apron movement
electronics: Looks normal
resale: 17800
profit: 2500
shipping: 1700
fees: 900
prep: 600
servicegap: true
history: One owner gap in service records after 2022.
```

The bot should reply with:

```text
Car: Audi A6 Avant 2018

Damage:
...

Repair Estimate:
...

Risks:
...

Max Bid:
...

Verdict:
...
```

## 9. JSON Input Option

You can also send JSON:

```text
/eval {"make":"Audi","model":"A6 Avant","year":2018,"mileage":148000,"damageType":"Front End","visibleSeverity":"Moderate","impactLocation":"Front left","runCondition":"Run and Drive","airbags":"Not Deployed","wheelSuspension":"Wheel pushed back","coolingDamage":"Possible damage","structuralSigns":"Panel gaps / apron movement","electronicsState":"Looks normal","resaleValueEur":17800,"targetProfitEur":2500,"shippingEur":1700,"auctionFeesEur":900,"prepEur":600,"serviceGap":true}
```

JSON is stricter, but it is useful if another tool generates the listing data.

## 10. Useful Input Fields

Common fields for fast testing:

```text
make
model
year
mileage
damage
severity
impact
run
airbags
suspension
cooling
structure
electronics
resale
profit
shipping
fees
prep
servicegap
previousaccidents
mileageissue
commercialuse
priorairbags
history
```

Accepted severity values:

```text
Light
Moderate
Heavy
Severe
```

Accepted damage values:

```text
Front End
Rear End
Side
Minor Dents / Scratches
Hail
Mechanical
Undercarriage
Flood
Burn
Rollover
All Over
Vandalism
```

## 11. Stop the Bot

Go back to the PowerShell window running the bot and press:

```text
Ctrl + C
```

## 12. Troubleshooting

### Bot does not answer

Make sure the bot command is still running:

```powershell
python -m backend.telegram_bot
```

If the terminal is closed, the bot is offline.

### `Set TELEGRAM_BOT_TOKEN before starting the bot`

You forgot to set the token:

```powershell
$env:TELEGRAM_BOT_TOKEN="paste-your-token"
python -m backend.telegram_bot
```

### `ModuleNotFoundError: No module named aiogram`

Activate the virtual environment and install dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### `python is not recognized`

Install Python, or try:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m backend.telegram_bot
```

### Telegram says the token is invalid

Create a new token in BotFather:

```text
/mybots
```

Select your bot, then choose API Token.

### Repo will not clone

Check the repo URL:

```text
https://github.com/karoliuxas20-eng/car-auction-evaluator.git
```

If the repo is private, log in with GitHub credentials or make the repo public.

## 13. Minimal Development Workflow

After changing code on the other computer:

```powershell
git status
git add .
git commit -m "Describe change"
git push
```

To get latest changes from GitHub:

```powershell
git pull
```

## 14. What This MVP Does Not Do Yet

This MVP does not:

- analyze uploaded images
- scrape Copart or IAAI
- store evaluations in a database
- run 24/7 in the cloud

It does:

- receive structured input in Telegram
- run deterministic repair, risk, and max bid logic
- return a decision-oriented output

That is the correct first working loop.
