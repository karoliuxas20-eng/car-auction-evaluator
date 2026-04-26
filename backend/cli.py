from __future__ import annotations

import json
import sys
from pathlib import Path

from .evaluator import evaluate_listing, format_evaluation
from .input_parser import parse_user_input


def main() -> int:
    if len(sys.argv) > 1:
        input_text = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        input_text = sys.stdin.read()

    try:
        payload = parse_user_input(input_text)
        result = evaluate_listing(payload)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 1

    print(format_evaluation(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
