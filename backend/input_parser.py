from __future__ import annotations

import json
from typing import Any

TEXT_KEY_MAP = {
    "make": "make",
    "brand": "make",
    "model": "model",
    "year": "year",
    "mileage": "mileage",
    "km": "mileage",
    "engine": "engine",
    "run": "runCondition",
    "runcondition": "runCondition",
    "title": "titleStatus",
    "seller": "sellerType",
    "damage": "damageType",
    "damagetype": "damageType",
    "impact": "impactLocation",
    "impactlocation": "impactLocation",
    "severity": "visibleSeverity",
    "visibleseverity": "visibleSeverity",
    "airbags": "airbags",
    "suspension": "wheelSuspension",
    "wheelsuspension": "wheelSuspension",
    "cooling": "coolingDamage",
    "coolingdamage": "coolingDamage",
    "structure": "structuralSigns",
    "structuralsigns": "structuralSigns",
    "electronics": "electronicsState",
    "image notes": "imageNotes",
    "imagenotes": "imageNotes",
    "resale": "resaleValueEur",
    "resaleeuro": "resaleValueEur",
    "resalevalueeur": "resaleValueEur",
    "profit": "targetProfitEur",
    "targetprofit": "targetProfitEur",
    "targetprofiteur": "targetProfitEur",
    "shipping": "shippingEur",
    "shippingeur": "shippingEur",
    "fees": "auctionFeesEur",
    "auctionfees": "auctionFeesEur",
    "auctionfeeseur": "auctionFeesEur",
    "import": "importEur",
    "importeur": "importEur",
    "prep": "prepEur",
    "prepeur": "prepEur",
    "rate": "eurUsdRate",
    "eurusd": "eurUsdRate",
    "eurusdrate": "eurUsdRate",
    "parts": "partsMarket",
    "partsmarket": "partsMarket",
    "previousaccidents": "previousAccidents",
    "mileageissue": "mileageIssue",
    "commercialuse": "commercialUse",
    "priorairbags": "priorAirbags",
    "servicegap": "serviceGap",
    "history": "historyNotes",
    "historynotes": "historyNotes",
}

NUMERIC_FIELDS = {
    "year",
    "mileage",
    "resaleValueEur",
    "targetProfitEur",
    "shippingEur",
    "auctionFeesEur",
    "importEur",
    "prepEur",
    "eurUsdRate",
}

BOOLEAN_FIELDS = {
    "previousAccidents",
    "mileageIssue",
    "commercialUse",
    "priorAirbags",
    "serviceGap",
}


def parse_user_input(text: str) -> dict[str, Any]:
    cleaned = strip_eval_command(text).strip()
    if not cleaned:
        raise ValueError("Paste JSON after /eval, or send key: value lines.")

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        parsed = parse_key_value_text(cleaned)

    if not isinstance(parsed, dict):
        raise ValueError("Input must be a JSON object or key: value lines.")

    return parsed


def strip_eval_command(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("/eval"):
        return stripped.split(maxsplit=1)[1] if len(stripped.split(maxsplit=1)) > 1 else ""
    return stripped


def parse_key_value_text(text: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or ":" not in line:
            continue
        raw_key, raw_value = line.split(":", 1)
        mapped_key = map_text_key(raw_key)
        if not mapped_key:
            continue
        result[mapped_key] = coerce_value(mapped_key, raw_value.strip())

    if not result:
        raise ValueError("Could not parse any key: value fields.")
    return result


def map_text_key(key: str) -> str | None:
    normalized = key.strip().lower().replace("_", "").replace("-", "").replace(" ", "")
    if normalized in TEXT_KEY_MAP:
        return TEXT_KEY_MAP[normalized]
    return TEXT_KEY_MAP.get(key.strip().lower())


def coerce_value(key: str, value: str) -> Any:
    if key in NUMERIC_FIELDS:
        try:
            number = float(value.replace(",", ""))
        except ValueError:
            return value
        if key != "eurUsdRate" and number.is_integer():
            return int(number)
        return number
    if key in BOOLEAN_FIELDS:
        return value.strip().lower() in {"1", "true", "yes", "y", "on"}
    return value
