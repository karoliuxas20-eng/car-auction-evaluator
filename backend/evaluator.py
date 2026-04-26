from __future__ import annotations

from typing import Any

CURRENT_YEAR = 2026

BASE_REPAIR_MATRIX = {
    "Front End": {
        "Light": (700, 1900),
        "Moderate": (2400, 5600),
        "Heavy": (5800, 11200),
        "Severe": (9500, 19000),
    },
    "Rear End": {
        "Light": (600, 1700),
        "Moderate": (1900, 4700),
        "Heavy": (4800, 9500),
        "Severe": (8200, 16000),
    },
    "Side": {
        "Light": (500, 1700),
        "Moderate": (1800, 5200),
        "Heavy": (5200, 11500),
        "Severe": (9000, 18000),
    },
    "Minor Dents / Scratches": {
        "Light": (250, 900),
        "Moderate": (700, 1800),
        "Heavy": (1600, 3300),
        "Severe": (3000, 6000),
    },
    "Hail": {
        "Light": (600, 1800),
        "Moderate": (1600, 4200),
        "Heavy": (4000, 8500),
        "Severe": (7000, 13000),
    },
    "Mechanical": {
        "Light": (600, 1800),
        "Moderate": (1800, 4500),
        "Heavy": (4500, 9000),
        "Severe": (8500, 17000),
    },
    "Undercarriage": {
        "Light": (900, 2400),
        "Moderate": (2800, 6500),
        "Heavy": (6500, 13500),
        "Severe": (11000, 22000),
    },
    "Flood": {
        "Light": (2500, 6500),
        "Moderate": (6000, 12000),
        "Heavy": (11000, 22000),
        "Severe": (18000, 35000),
    },
    "Burn": {
        "Light": (2500, 7000),
        "Moderate": (6500, 14000),
        "Heavy": (12000, 26000),
        "Severe": (22000, 42000),
    },
    "Rollover": {
        "Light": (3500, 8500),
        "Moderate": (7500, 16000),
        "Heavy": (14000, 28000),
        "Severe": (24000, 45000),
    },
    "All Over": {
        "Light": (1800, 4300),
        "Moderate": (4200, 9200),
        "Heavy": (9000, 18000),
        "Severe": (16000, 32000),
    },
    "Vandalism": {
        "Light": (600, 1800),
        "Moderate": (1600, 4200),
        "Heavy": (4200, 9000),
        "Severe": (8000, 15000),
    },
}

PREMIUM_MAKES = {
    "audi",
    "bmw",
    "mercedes",
    "mercedes-benz",
    "lexus",
    "volvo",
    "jaguar",
    "land rover",
    "porsche",
    "tesla",
    "cadillac",
    "infiniti",
    "acura",
}

BRAND_BASELINE = {
    "audi": 23500,
    "bmw": 24500,
    "mercedes": 26000,
    "mercedes-benz": 26000,
    "volkswagen": 17000,
    "toyota": 18500,
    "honda": 16500,
    "mazda": 15500,
    "nissan": 13500,
    "ford": 13500,
    "kia": 14500,
    "hyundai": 14500,
    "volvo": 23000,
    "lexus": 25000,
    "tesla": 31000,
    "skoda": 15500,
    "peugeot": 12500,
    "renault": 11500,
}

DEFAULTS = {
    "platform": "Copart",
    "listingUrl": "",
    "make": "Unknown",
    "model": "",
    "year": None,
    "mileage": 0,
    "engine": "",
    "runCondition": "Unknown",
    "titleStatus": "Salvage",
    "sellerType": "Unknown",
    "damageType": "Front End",
    "impactLocation": "Unknown",
    "visibleSeverity": "Moderate",
    "airbags": "Unknown",
    "wheelSuspension": "Unknown",
    "coolingDamage": "Unknown",
    "structuralSigns": "Unknown",
    "electronicsState": "Unknown",
    "imageNotes": "",
    "previousAccidents": False,
    "mileageIssue": False,
    "commercialUse": False,
    "priorAirbags": False,
    "serviceGap": False,
    "historyNotes": "",
    "resaleValueEur": None,
    "targetProfitEur": 2500,
    "shippingEur": 1700,
    "auctionFeesEur": 900,
    "importEur": 0,
    "prepEur": 500,
    "eurUsdRate": 1.08,
    "partsMarket": "Normal",
}


def evaluate_listing(payload: dict[str, Any]) -> dict[str, Any]:
    data = normalize_listing(payload)
    repair = estimate_repair(data)
    risk = score_risk(data, repair["range"][1])
    bid = calculate_max_bid(data, repair, risk)
    verdict = decide(data, risk, bid)
    risks = build_risk_lines(data, risk)
    car_name = build_car_name(data)

    return {
        "car": car_name,
        "damage": {
            "summary": build_damage_summary(data, repair),
            "severity": str(data["visibleSeverity"]).lower(),
        },
        "repairEstimate": {
            "lowEur": repair["range"][0],
            "highEur": repair["range"][1],
            "mainCostDrivers": repair["drivers"]
            or ["body labor, paint materials and used parts availability"],
        },
        "risks": risks,
        "maxBid": {
            "amountUsd": bid["safeBidUsd"],
            "calculationBasis": (
                f"Adjusted resale EUR {fmt_number(bid['adjustedResale'])}, "
                f"repair high case EUR {fmt_number(repair['range'][1])}, "
                f"fixed costs EUR {fmt_number(bid['fixedCosts'])}, "
                f"risk reserve EUR {fmt_number(bid['riskReserve'])}, "
                f"target profit EUR {fmt_number(bid['targetProfit'])}."
            ),
        },
        "verdict": verdict,
        "risk": {
            "score": risk["score"],
            "level": risk["level"],
        },
        "debug": {
            "normalizedInput": data,
            "resaleBaseEur": bid["resaleBase"],
            "adjustedResaleEur": bid["adjustedResale"],
            "safeBidEur": bid["safeBidEur"],
        },
    }


def format_evaluation(result: dict[str, Any]) -> str:
    repair = result["repairEstimate"]
    drivers = ", ".join(repair["mainCostDrivers"])
    risks = "\n".join(f"- {risk}" for risk in result["risks"])
    verdict = result["verdict"]
    risk = result["risk"]

    return f"""Car: {result["car"]}

Damage:
{result["damage"]["summary"]}

Repair Estimate:
EUR {fmt_number(repair["lowEur"])}-{fmt_number(repair["highEur"])} in Lithuania/EU pricing. Main cost drivers: {drivers}.

Risks:
{risks}

Max Bid:
USD {fmt_number(result["maxBid"]["amountUsd"])}. {result["maxBid"]["calculationBasis"]}

Verdict:
{verdict["recommendation"]} - suitable for {verdict["suitableFor"]}. {verdict["reason"]}. Risk level: {risk["level"]} ({risk["score"]}/100)."""


def normalize_listing(payload: dict[str, Any]) -> dict[str, Any]:
    data = dict(DEFAULTS)
    data.update(
        {
            key: value
            for key, value in payload.items()
            if key in DEFAULTS and value is not None
        }
    )

    history = payload.get("history") or {}
    economics = payload.get("economics") or {}

    history_mapping = {
        "previousAccidents": "previousAccidents",
        "mileageIssue": "mileageIssue",
        "commercialUse": "commercialUse",
        "priorAirbags": "priorAirbags",
        "serviceGap": "serviceGap",
        "notes": "historyNotes",
    }
    for source_key, target_key in history_mapping.items():
        if source_key in history:
            data[target_key] = history[source_key]

    for key, value in economics.items():
        if key in data:
            data[key] = value

    for key in (
        "previousAccidents",
        "mileageIssue",
        "commercialUse",
        "priorAirbags",
        "serviceGap",
    ):
        data[key] = as_bool(data.get(key))

    for key in (
        "year",
        "mileage",
        "resaleValueEur",
        "targetProfitEur",
        "shippingEur",
        "auctionFeesEur",
        "importEur",
        "prepEur",
    ):
        data[key] = as_number(data.get(key))

    data["eurUsdRate"] = as_number(data.get("eurUsdRate")) or 1.08
    data["visibleSeverity"] = canonical_choice(
        data.get("visibleSeverity"),
        ["Light", "Moderate", "Heavy", "Severe"],
        "Moderate",
    )
    data["damageType"] = canonical_choice(
        data.get("damageType"),
        list(BASE_REPAIR_MATRIX.keys()),
        "Front End",
    )
    data["partsMarket"] = canonical_choice(
        data.get("partsMarket"),
        ["Common", "Normal", "Rare", "Premium / dealer only"],
        "Normal",
    )

    return data


def estimate_repair(data: dict[str, Any]) -> dict[str, Any]:
    low, high = BASE_REPAIR_MATRIX.get(data["damageType"], {}).get(
        data["visibleSeverity"], (1500, 5000)
    )
    drivers: list[str] = []

    def add_range(add_low: int, add_high: int, driver: str | None = None) -> None:
        nonlocal low, high
        low += add_low
        high += add_high
        if driver:
            drivers.append(driver)

    if data["airbags"] == "Driver / Passenger Deployed":
        add_range(1200, 3500, "front airbags and dashboard parts")
    if data["airbags"] == "Curtain / Seat Deployed":
        add_range(1800, 5200, "curtain or seat airbags with trim and belt work")
    if data["airbags"] == "Multiple Deployed":
        add_range(3000, 7500, "multiple airbags, belts, module reset and sensors")
    if data["airbags"] == "Unknown":
        add_range(400, 1600, "airbag status not proven")

    if data["coolingDamage"] == "Possible damage":
        add_range(500, 1800, "possible radiator, condenser and fan pack")
    if data["coolingDamage"] == "Radiator / condenser damaged":
        add_range(900, 2800, "cooling pack and front carrier")

    if data["wheelSuspension"] == "Wheel pushed back":
        add_range(800, 2600, "suspension, knuckle, arm and alignment work")
    if data["wheelSuspension"] == "Wheel bent / broken":
        add_range(1500, 4800, "wheel corner damage and drivetrain checks")

    if data["structuralSigns"] == "Panel gaps / apron movement":
        add_range(1000, 4200, "apron, slam panel or quarter alignment")
    if data["structuralSigns"] == "Rail / quarter / pillar likely hit":
        add_range(2500, 8500, "frame rail, pillar or quarter-panel structural pull")

    if data["electronicsState"] == "Warning lights visible":
        add_range(400, 1800, "diagnostics, sensors and warning lights")
    if data["electronicsState"] == "Interior wet / electrical risk":
        add_range(2500, 9000, "electrical modules and water exposure")

    if data["runCondition"] == "Does Not Start":
        add_range(1400, 6000, "non-start diagnosis and engine risk")
    if data["runCondition"] == "Engine Start Program":
        add_range(700, 3000, "limited run proof")

    if data["damageType"] == "Mechanical":
        drivers.append("mechanical fault is the primary unknown")
    if data["damageType"] == "Flood":
        drivers.append("modules, wiring looms, corrosion and odor removal")
    if data["damageType"] == "Burn":
        drivers.append("heat damage to wiring, plastics and paint")
    if data["serviceGap"]:
        add_range(200, 900, "service history gap")

    multiplier = brand_multiplier(data["make"], data["partsMarket"])
    low = round_to_100(low * multiplier)
    high = round_to_100(high * multiplier)

    return {
        "range": (low, high),
        "drivers": unique(drivers)[:6],
    }


def score_risk(data: dict[str, Any], repair_high: int) -> dict[str, Any]:
    score = {
        "Light": 14,
        "Moderate": 34,
        "Heavy": 58,
        "Severe": 78,
    }.get(data["visibleSeverity"], 35)
    risks: list[str] = []

    def add(points: int, text: str) -> None:
        nonlocal score
        score += points
        risks.append(text)

    if data["runCondition"] == "Starts":
        add(7, "Only starts; road behavior is not proven.")
    if data["runCondition"] == "Engine Start Program":
        add(16, "Engine Start Program gives weak proof of engine and gearbox health.")
    if data["runCondition"] == "Unknown":
        add(18, "Run condition unknown.")
    if data["runCondition"] == "Does Not Start":
        add(28, "Does not start; engine, ECU, fuel or immobilizer risk.")

    if data["damageType"] in {"Front End", "Undercarriage"}:
        add(12, "Impact can hide cooling, subframe, engine mount or drivetrain damage.")
    if data["damageType"] == "Mechanical":
        add(30, "Mechanical damage can erase margin quickly.")
    if data["damageType"] == "Flood":
        add(60, "Flood history creates long-term electronics and corrosion risk.")
    if data["damageType"] == "Burn":
        add(65, "Burn cars are difficult to price and often uneconomical.")
    if data["damageType"] == "Rollover":
        add(58, "Rollover damage usually means structural and safety system risk.")
    if data["damageType"] == "All Over":
        add(20, "All-over bodywork increases labor and repaint mismatch risk.")

    if data["wheelSuspension"] == "Wheel pushed back":
        add(14, "Wheel pushed back suggests suspension geometry or subframe movement.")
    if data["wheelSuspension"] == "Wheel bent / broken":
        add(22, "Broken wheel corner can involve driveshaft, steering rack and subframe.")
    if data["coolingDamage"] == "Possible damage":
        add(9, "Cooling pack may be damaged.")
    if data["coolingDamage"] == "Radiator / condenser damaged":
        add(16, "Cooling damage can lead to overheating or AC cost.")
    if data["structuralSigns"] == "Panel gaps / apron movement":
        add(16, "Panel gaps suggest alignment work and hidden structure.")
    if data["structuralSigns"] == "Rail / quarter / pillar likely hit":
        add(34, "Likely structural hit: frame measuring is mandatory.")
    if data["airbags"] == "Unknown":
        add(8, "Airbag status is not confirmed.")
    if data["airbags"] != "Not Deployed" and "Deployed" in str(data["airbags"]):
        add(18, "Airbag deployment adds sensors, belts, modules and resale stigma.")
    if data["airbags"] == "Multiple Deployed":
        add(28, "Multiple airbags make the car unsuitable for beginners.")
    if data["electronicsState"] == "Warning lights visible":
        add(12, "Warning lights can mean sensor or module cost.")
    if data["electronicsState"] == "Interior wet / electrical risk":
        add(32, "Interior moisture is a major electronics risk.")

    if data["titleStatus"] == "Certificate of Destruction":
        add(45, "Certificate of Destruction may block registration.")
    if data["titleStatus"] == "Non Repairable":
        add(55, "Non-repairable title is not a normal flip candidate.")

    mileage = as_number(data.get("mileage")) or 0
    if mileage > 220000:
        add(14, "High mileage reduces resale and increases drivetrain risk.")
    elif mileage > 160000:
        add(7, "Mileage is high enough to affect resale.")

    if data["previousAccidents"]:
        add(12, "Previous accident history lowers resale and buyer trust.")
    if data["mileageIssue"]:
        add(24, "Mileage inconsistency is a resale killer in Europe.")
    if data["commercialUse"] or data["sellerType"] in {"Fleet", "Rental"}:
        add(15, "Taxi, rental or fleet use means harder life and lower resale.")
    if data["priorAirbags"]:
        add(14, "Previous airbag record creates safety-system doubt.")
    if data["serviceGap"]:
        add(7, "Service gap weakens confidence.")

    if repair_high > 12000:
        add(10, "Repair bill is large relative to typical Lithuania resale margin.")
    if repair_high > 20000:
        add(18, "Repair estimate is high enough to make parts surprises dangerous.")

    score = clamp(round(score), 0, 100)
    if score <= 35:
        level = "Low"
    elif score <= 60:
        level = "Medium"
    elif score <= 84:
        level = "High"
    else:
        level = "Critical"

    return {
        "score": score,
        "level": level,
        "risks": unique(risks)[:7],
    }


def resale_penalty_percent(data: dict[str, Any], risk_level: str) -> float:
    penalty = 0.0
    if data["previousAccidents"]:
        penalty += 0.05
    if data["mileageIssue"]:
        penalty += 0.18
    if data["commercialUse"] or data["sellerType"] in {"Fleet", "Rental"}:
        penalty += 0.09
    if data["priorAirbags"]:
        penalty += 0.05
    if data["structuralSigns"] == "Panel gaps / apron movement":
        penalty += 0.05
    if data["structuralSigns"] == "Rail / quarter / pillar likely hit":
        penalty += 0.13
    if data["damageType"] == "Flood":
        penalty += 0.18
    if data["damageType"] == "Burn":
        penalty += 0.20
    if risk_level == "High":
        penalty += 0.04
    if risk_level == "Critical":
        penalty += 0.10
    return clamp(penalty, 0, 0.45)


def calculate_max_bid(
    data: dict[str, Any], repair: dict[str, Any], risk: dict[str, Any]
) -> dict[str, Any]:
    resale_input = as_number(data.get("resaleValueEur"))
    resale_base = resale_input if resale_input and resale_input > 0 else estimate_fallback_resale(data)
    penalty = resale_penalty_percent(data, risk["level"])
    adjusted_resale = round(resale_base * (1 - penalty))
    risk_reserve = round(
        adjusted_resale
        * {
            "Low": 0.03,
            "Medium": 0.06,
            "High": 0.10,
            "Critical": 0.16,
        }[risk["level"]]
    )

    fixed_costs = sum(
        as_number(data.get(key)) or 0
        for key in ("shippingEur", "auctionFeesEur", "importEur", "prepEur")
    )
    target_profit = as_number(data.get("targetProfitEur")) or 0
    safe_bid_eur = adjusted_resale - repair["range"][1] - fixed_costs - risk_reserve - target_profit
    safe_bid_usd = max(0, round(safe_bid_eur * (as_number(data.get("eurUsdRate")) or 1.08)))

    return {
        "resaleBase": resale_base,
        "adjustedResale": adjusted_resale,
        "penalty": penalty,
        "riskReserve": risk_reserve,
        "fixedCosts": fixed_costs,
        "targetProfit": target_profit,
        "safeBidEur": safe_bid_eur,
        "safeBidUsd": safe_bid_usd,
    }


def decide(
    data: dict[str, Any], risk: dict[str, Any], bid: dict[str, Any]
) -> dict[str, str]:
    if data["titleStatus"] in {"Certificate of Destruction", "Non Repairable"}:
        return {
            "recommendation": "avoid",
            "suitableFor": "parts-only or exporter with title expertise",
            "reason": "title risk is too high for a normal Lithuania resale flip",
        }

    if data["damageType"] in {"Flood", "Burn", "Rollover"} and risk["level"] != "Low":
        return {
            "recommendation": "avoid",
            "suitableFor": "specialist only",
            "reason": "damage category carries hidden cost and resale stigma",
        }

    if bid["safeBidUsd"] <= 0:
        return {
            "recommendation": "avoid",
            "suitableFor": "nobody chasing profit",
            "reason": "safe bid is zero after repair, logistics, risk reserve and profit",
        }

    if risk["level"] == "Critical":
        return {
            "recommendation": "avoid",
            "suitableFor": "parts buyer or body-shop owner only",
            "reason": "risk score is too high",
        }

    if risk["level"] == "High":
        return {
            "recommendation": "risky",
            "suitableFor": "experienced buyer with repair partners",
            "reason": "buy only well below the calculated max bid",
        }

    if risk["level"] == "Medium":
        return {
            "recommendation": "risky",
            "suitableFor": "experienced beginner or small trader",
            "reason": "margin exists but inspection discipline matters",
        }

    return {
        "recommendation": "buy",
        "suitableFor": "beginner-friendly if bidding stays disciplined",
        "reason": "damage and cost profile leave a workable margin",
    }


def build_damage_summary(data: dict[str, Any], repair: dict[str, Any]) -> str:
    severity = str(data.get("visibleSeverity") or "Unknown").lower()
    damage_type = str(data.get("damageType") or "damage").lower()
    location = str(data.get("impactLocation") or "unknown location").lower()
    notes = f" Notes: {data['imageNotes']}" if data.get("imageNotes") else ""
    driver_line = (
        f"Main visible cost drivers: {', '.join(repair['drivers'])}."
        if repair["drivers"]
        else "No major extra cost drivers selected."
    )
    return f"{severity} {damage_type} at {location}. {driver_line}{notes}"


def build_risk_lines(data: dict[str, Any], risk: dict[str, Any]) -> list[str]:
    lines = list(risk["risks"])
    lower_lines = [line.lower() for line in lines]

    if not any("engine" in line for line in lower_lines):
        if data["runCondition"] == "Run and Drive":
            lines.insert(
                0,
                "Engine risk is acceptable but still verify cooling pressure, smoke and scan codes.",
            )
        else:
            lines.insert(0, "Engine risk is meaningful because run proof is weak.")

    lower_lines = [line.lower() for line in lines]
    if not any("frame" in line or "structural" in line for line in lower_lines):
        if data["structuralSigns"] == "No obvious signs":
            lines.append("Frame risk looks limited from selected observations, but measure before paint.")
        else:
            lines.append("Frame and alignment risk must be priced before bidding.")

    lower_lines = [line.lower() for line in lines]
    if not any("airbag" in line or "safety" in line for line in lower_lines):
        lines.append("Safety systems need a full scan even if airbags are not visibly deployed.")

    lower_lines = [line.lower() for line in lines]
    if not any("elect" in line for line in lower_lines):
        lines.append("Electronics risk is normal for this damage profile unless scan codes show otherwise.")

    return lines[:7]


def estimate_fallback_resale(data: dict[str, Any]) -> int:
    make = normalize_make(data.get("make"))
    baseline = BRAND_BASELINE.get(make, 14500)
    year = as_number(data.get("year")) or 2015
    age = clamp(CURRENT_YEAR - year, 0, 25)
    mileage = as_number(data.get("mileage")) or 160000
    age_penalty = age * (1250 if make in PREMIUM_MAKES else 850)
    mileage_penalty = max(0, (mileage - 90000) / 1000) * 38
    value = baseline + max(0, 2020 - age * 80) - age_penalty - mileage_penalty
    return round_to_100(clamp(value, 2500, 42000))


def brand_multiplier(make: Any, parts_market: str) -> float:
    normalized = normalize_make(make)
    multiplier = 1.18 if normalized in PREMIUM_MAKES else 1.0
    if parts_market == "Common":
        multiplier *= 0.92
    if parts_market == "Rare":
        multiplier *= 1.22
    if parts_market == "Premium / dealer only":
        multiplier *= 1.38
    return multiplier


def build_car_name(data: dict[str, Any]) -> str:
    parts = [data.get("make"), data.get("model"), clean_display_value(data.get("year"))]
    return " ".join(str(part).strip() for part in parts if part not in (None, ""))


def normalize_make(make: Any) -> str:
    return str(make or "").strip().lower()


def canonical_choice(value: Any, choices: list[str], default: str) -> str:
    if value is None:
        return default
    normalized = str(value).strip().lower()
    for choice in choices:
        if normalized == choice.lower():
            return choice
    return default


def as_number(value: Any) -> float | None:
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return value
    try:
        cleaned = str(value).replace(",", "").strip()
        return float(cleaned)
    except ValueError:
        return None


def clean_display_value(value: Any) -> Any:
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def clamp(value: float, minimum: float, maximum: float) -> float:
    return min(maximum, max(minimum, value))


def round_to_100(value: float) -> int:
    return int(round(value / 100) * 100)


def fmt_number(value: Any) -> str:
    number = as_number(value) or 0
    return f"{round(number):,}"


def unique(items: list[str]) -> list[str]:
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            result.append(item)
            seen.add(item)
    return result
