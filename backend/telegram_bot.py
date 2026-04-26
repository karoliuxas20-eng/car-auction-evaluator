from __future__ import annotations

import asyncio
import logging
import os
import sys

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import Message

from .evaluator import evaluate_listing, format_evaluation
from .input_parser import parse_user_input

dp = Dispatcher()

HELP_TEXT = """Send /eval followed by listing JSON:

/eval {"make":"Audi","model":"A6 Avant","year":2018,"damageType":"Front End","visibleSeverity":"Moderate","resaleValueEur":17800}

Or use simple key: value lines:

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
"""


@dp.message(CommandStart())
async def start_handler(message: Message) -> None:
    await message.answer(
        "Auction Decision Desk is ready.\n\n"
        "Paste a listing with /eval and I will return buy/risky/avoid, repair range, risks, and max bid.\n\n"
        + HELP_TEXT
    )


@dp.message(Command("help"))
async def help_handler(message: Message) -> None:
    await message.answer(HELP_TEXT)


@dp.message(Command("eval"))
async def eval_handler(message: Message, command: CommandObject) -> None:
    text = command.args or ""
    if not text:
        # Allows users to send multi-line messages where Telegram keeps the full text on message.text.
        text = message.text or ""

    await evaluate_and_reply(message, text)


@dp.message()
async def plain_text_handler(message: Message) -> None:
    text = message.text or ""
    if text.strip().startswith("{") or ":" in text:
        await evaluate_and_reply(message, text)
        return
    await message.answer("Send /eval with JSON or key: value lines.\n\n" + HELP_TEXT)


async def evaluate_and_reply(message: Message, text: str) -> None:
    try:
        payload = parse_user_input(text)
        result = evaluate_listing(payload)
        response = format_evaluation(result)
    except ValueError as exc:
        await message.answer(f"Input error: {exc}\n\n{HELP_TEXT}")
        return
    except Exception:
        logging.exception("Evaluation failed")
        await message.answer("Evaluation failed. Check the input fields and try again.")
        return

    for chunk in split_telegram_message(response):
        await message.answer(chunk)


def split_telegram_message(text: str, limit: int = 3900) -> list[str]:
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    current = ""
    for line in text.splitlines(keepends=True):
        if len(current) + len(line) > limit:
            chunks.append(current)
            current = line
        else:
            current += line
    if current:
        chunks.append(current)
    return chunks


async def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN before starting the bot.")

    bot = Bot(token=token)
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
