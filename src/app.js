const CURRENT_YEAR = 2026;

const money = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 0
});

const FIELD_SELECTORS = "[data-field]";
const form = document.getElementById("evaluationForm");
const imageInput = document.getElementById("imageInput");
const imagePreview = document.getElementById("imagePreview");
const imageStatus = document.getElementById("imageStatus");
const decisionText = document.getElementById("decisionText");
const decisionTitle = document.getElementById("decisionTitle");
const riskPill = document.getElementById("riskPill");
const repairMetric = document.getElementById("repairMetric");
const bidMetric = document.getElementById("bidMetric");
const verdictMetric = document.getElementById("verdictMetric");
const promptOutput = document.getElementById("promptOutput");

let loadedImages = [];

const sampleListing = {
  platform: "Copart",
  listingUrl: "https://www.copart.com/lot/example",
  make: "Audi",
  model: "A6 Avant",
  year: 2018,
  mileage: 148000,
  engine: "2.0 TDI",
  runCondition: "Run and Drive",
  titleStatus: "Salvage",
  sellerType: "Insurance",
  damageType: "Front End",
  impactLocation: "Front left",
  visibleSeverity: "Moderate",
  airbags: "Not Deployed",
  wheelSuspension: "Wheel pushed back",
  coolingDamage: "Possible damage",
  structuralSigns: "Panel gaps / apron movement",
  electronicsState: "Looks normal",
  imageNotes: "Front bumper, left headlight, hood edge and left fender damaged. Wheel position looks slightly back. No interior airbag deployment visible.",
  previousAccidents: false,
  mileageIssue: false,
  commercialUse: false,
  priorAirbags: false,
  serviceGap: true,
  historyNotes: "One owner gap in service records after 2022.",
  resaleValueEur: 17800,
  targetProfitEur: 2500,
  shippingEur: 1700,
  auctionFeesEur: 900,
  importEur: 0,
  prepEur: 600,
  eurUsdRate: 1.08,
  partsMarket: "Normal"
};

const baseRepairMatrix = {
  "Front End": {
    Light: [700, 1900],
    Moderate: [2400, 5600],
    Heavy: [5800, 11200],
    Severe: [9500, 19000]
  },
  "Rear End": {
    Light: [600, 1700],
    Moderate: [1900, 4700],
    Heavy: [4800, 9500],
    Severe: [8200, 16000]
  },
  Side: {
    Light: [500, 1700],
    Moderate: [1800, 5200],
    Heavy: [5200, 11500],
    Severe: [9000, 18000]
  },
  "Minor Dents / Scratches": {
    Light: [250, 900],
    Moderate: [700, 1800],
    Heavy: [1600, 3300],
    Severe: [3000, 6000]
  },
  Hail: {
    Light: [600, 1800],
    Moderate: [1600, 4200],
    Heavy: [4000, 8500],
    Severe: [7000, 13000]
  },
  Mechanical: {
    Light: [600, 1800],
    Moderate: [1800, 4500],
    Heavy: [4500, 9000],
    Severe: [8500, 17000]
  },
  Undercarriage: {
    Light: [900, 2400],
    Moderate: [2800, 6500],
    Heavy: [6500, 13500],
    Severe: [11000, 22000]
  },
  Flood: {
    Light: [2500, 6500],
    Moderate: [6000, 12000],
    Heavy: [11000, 22000],
    Severe: [18000, 35000]
  },
  Burn: {
    Light: [2500, 7000],
    Moderate: [6500, 14000],
    Heavy: [12000, 26000],
    Severe: [22000, 42000]
  },
  Rollover: {
    Light: [3500, 8500],
    Moderate: [7500, 16000],
    Heavy: [14000, 28000],
    Severe: [24000, 45000]
  },
  "All Over": {
    Light: [1800, 4300],
    Moderate: [4200, 9200],
    Heavy: [9000, 18000],
    Severe: [16000, 32000]
  },
  Vandalism: {
    Light: [600, 1800],
    Moderate: [1600, 4200],
    Heavy: [4200, 9000],
    Severe: [8000, 15000]
  }
};

const premiumMakes = new Set([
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
  "acura"
]);

const brandBaseline = {
  audi: 23500,
  bmw: 24500,
  mercedes: 26000,
  "mercedes-benz": 26000,
  volkswagen: 17000,
  toyota: 18500,
  honda: 16500,
  mazda: 15500,
  nissan: 13500,
  ford: 13500,
  kia: 14500,
  hyundai: 14500,
  volvo: 23000,
  lexus: 25000,
  tesla: 31000,
  skoda: 15500,
  peugeot: 12500,
  renault: 11500
};

function getFormData() {
  const data = {};
  document.querySelectorAll(FIELD_SELECTORS).forEach((field) => {
    const key = field.dataset.field;
    if (field.type === "checkbox") {
      data[key] = field.checked;
      return;
    }
    if (field.type === "number") {
      data[key] = field.value === "" ? null : Number(field.value);
      return;
    }
    data[key] = field.value.trim();
  });
  data.images = loadedImages.map((image) => ({
    name: image.name,
    size: image.size,
    type: image.type
  }));
  return data;
}

function setFormData(data) {
  document.querySelectorAll(FIELD_SELECTORS).forEach((field) => {
    const key = field.dataset.field;
    if (!(key in data)) {
      return;
    }
    if (field.type === "checkbox") {
      field.checked = Boolean(data[key]);
      return;
    }
    field.value = data[key] ?? "";
  });
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

function addRange(range, addition) {
  return [range[0] + addition[0], range[1] + addition[1]];
}

function multiplyRange(range, multiplier) {
  return [Math.round(range[0] * multiplier), Math.round(range[1] * multiplier)];
}

function formatEurRange(range) {
  return `EUR ${money.format(range[0])}-${money.format(range[1])}`;
}

function formatUsd(value) {
  return `USD ${money.format(Math.max(0, Math.round(value)))}`;
}

function normalizeMake(make) {
  return String(make || "").trim().toLowerCase();
}

function getBrandMultiplier(make, partsMarket) {
  const normalized = normalizeMake(make);
  let multiplier = premiumMakes.has(normalized) ? 1.18 : 1;

  if (partsMarket === "Common") multiplier *= 0.92;
  if (partsMarket === "Rare") multiplier *= 1.22;
  if (partsMarket === "Premium / dealer only") multiplier *= 1.38;

  return multiplier;
}

function estimateFallbackResale(data) {
  const make = normalizeMake(data.make);
  const baseline = brandBaseline[make] || 14500;
  const year = Number(data.year) || 2015;
  const age = clamp(CURRENT_YEAR - year, 0, 25);
  const mileage = Number(data.mileage) || 160000;
  const agePenalty = age * (premiumMakes.has(make) ? 1250 : 850);
  const mileagePenalty = Math.max(0, (mileage - 90000) / 1000) * 38;
  const value = baseline + Math.max(0, 2020 - age * 80) - agePenalty - mileagePenalty;
  return Math.round(clamp(value, 2500, 42000) / 100) * 100;
}

function estimateRepair(data) {
  let range = [...(baseRepairMatrix[data.damageType]?.[data.visibleSeverity] || [1500, 5000])];
  const drivers = [];

  if (data.airbags === "Driver / Passenger Deployed") {
    range = addRange(range, [1200, 3500]);
    drivers.push("front airbags and dashboard parts");
  }

  if (data.airbags === "Curtain / Seat Deployed") {
    range = addRange(range, [1800, 5200]);
    drivers.push("curtain or seat airbags with trim and belt work");
  }

  if (data.airbags === "Multiple Deployed") {
    range = addRange(range, [3000, 7500]);
    drivers.push("multiple airbags, belts, module reset and sensors");
  }

  if (data.airbags === "Unknown") {
    range = addRange(range, [400, 1600]);
    drivers.push("airbag status not proven");
  }

  if (data.coolingDamage === "Possible damage") {
    range = addRange(range, [500, 1800]);
    drivers.push("possible radiator, condenser and fan pack");
  }

  if (data.coolingDamage === "Radiator / condenser damaged") {
    range = addRange(range, [900, 2800]);
    drivers.push("cooling pack and front carrier");
  }

  if (data.wheelSuspension === "Wheel pushed back") {
    range = addRange(range, [800, 2600]);
    drivers.push("suspension, knuckle, arm and alignment work");
  }

  if (data.wheelSuspension === "Wheel bent / broken") {
    range = addRange(range, [1500, 4800]);
    drivers.push("wheel corner damage and drivetrain checks");
  }

  if (data.structuralSigns === "Panel gaps / apron movement") {
    range = addRange(range, [1000, 4200]);
    drivers.push("apron, slam panel or quarter alignment");
  }

  if (data.structuralSigns === "Rail / quarter / pillar likely hit") {
    range = addRange(range, [2500, 8500]);
    drivers.push("frame rail, pillar or quarter-panel structural pull");
  }

  if (data.electronicsState === "Warning lights visible") {
    range = addRange(range, [400, 1800]);
    drivers.push("diagnostics, sensors and warning lights");
  }

  if (data.electronicsState === "Interior wet / electrical risk") {
    range = addRange(range, [2500, 9000]);
    drivers.push("electrical modules and water exposure");
  }

  if (data.runCondition === "Does Not Start") {
    range = addRange(range, [1400, 6000]);
    drivers.push("non-start diagnosis and engine risk");
  }

  if (data.runCondition === "Engine Start Program") {
    range = addRange(range, [700, 3000]);
    drivers.push("limited run proof");
  }

  if (data.damageType === "Mechanical") {
    drivers.push("mechanical fault is the primary unknown");
  }

  if (data.damageType === "Flood") {
    drivers.push("modules, wiring looms, corrosion and odor removal");
  }

  if (data.damageType === "Burn") {
    drivers.push("heat damage to wiring, plastics and paint");
  }

  if (data.serviceGap) {
    range = addRange(range, [200, 900]);
    drivers.push("service history gap");
  }

  const multiplier = getBrandMultiplier(data.make, data.partsMarket);
  range = multiplyRange(range, multiplier);

  range[0] = Math.round(range[0] / 100) * 100;
  range[1] = Math.round(range[1] / 100) * 100;

  return {
    range,
    drivers: [...new Set(drivers)].slice(0, 6)
  };
}

function riskScore(data, repairHigh) {
  let score = {
    Light: 14,
    Moderate: 34,
    Heavy: 58,
    Severe: 78
  }[data.visibleSeverity] || 35;
  const risks = [];

  const addRisk = (points, text) => {
    score += points;
    risks.push(text);
  };

  if (data.runCondition === "Starts") addRisk(7, "Only starts; road behavior is not proven.");
  if (data.runCondition === "Engine Start Program") addRisk(16, "Engine Start Program gives weak proof of engine and gearbox health.");
  if (data.runCondition === "Unknown") addRisk(18, "Run condition unknown.");
  if (data.runCondition === "Does Not Start") addRisk(28, "Does not start; engine, ECU, fuel or immobilizer risk.");

  if (["Front End", "Undercarriage"].includes(data.damageType)) addRisk(12, "Impact can hide cooling, subframe, engine mount or drivetrain damage.");
  if (data.damageType === "Mechanical") addRisk(30, "Mechanical damage can erase margin quickly.");
  if (data.damageType === "Flood") addRisk(60, "Flood history creates long-term electronics and corrosion risk.");
  if (data.damageType === "Burn") addRisk(65, "Burn cars are difficult to price and often uneconomical.");
  if (data.damageType === "Rollover") addRisk(58, "Rollover damage usually means structural and safety system risk.");
  if (data.damageType === "All Over") addRisk(20, "All-over bodywork increases labor and repaint mismatch risk.");

  if (data.wheelSuspension === "Wheel pushed back") addRisk(14, "Wheel pushed back suggests suspension geometry or subframe movement.");
  if (data.wheelSuspension === "Wheel bent / broken") addRisk(22, "Broken wheel corner can involve driveshaft, steering rack and subframe.");
  if (data.coolingDamage === "Possible damage") addRisk(9, "Cooling pack may be damaged.");
  if (data.coolingDamage === "Radiator / condenser damaged") addRisk(16, "Cooling damage can lead to overheating or AC cost.");
  if (data.structuralSigns === "Panel gaps / apron movement") addRisk(16, "Panel gaps suggest alignment work and hidden structure.");
  if (data.structuralSigns === "Rail / quarter / pillar likely hit") addRisk(34, "Likely structural hit: frame measuring is mandatory.");
  if (data.airbags === "Unknown") addRisk(8, "Airbag status is not confirmed.");
  if (data.airbags !== "Not Deployed" && data.airbags.includes("Deployed")) addRisk(18, "Airbag deployment adds sensors, belts, modules and resale stigma.");
  if (data.airbags === "Multiple Deployed") addRisk(28, "Multiple airbags make the car unsuitable for beginners.");
  if (data.electronicsState === "Warning lights visible") addRisk(12, "Warning lights can mean sensor or module cost.");
  if (data.electronicsState === "Interior wet / electrical risk") addRisk(32, "Interior moisture is a major electronics risk.");

  if (data.titleStatus === "Certificate of Destruction") addRisk(45, "Certificate of Destruction may block registration.");
  if (data.titleStatus === "Non Repairable") addRisk(55, "Non-repairable title is not a normal flip candidate.");

  const mileage = Number(data.mileage) || 0;
  if (mileage > 220000) addRisk(14, "High mileage reduces resale and increases drivetrain risk.");
  else if (mileage > 160000) addRisk(7, "Mileage is high enough to affect resale.");

  if (data.previousAccidents) addRisk(12, "Previous accident history lowers resale and buyer trust.");
  if (data.mileageIssue) addRisk(24, "Mileage inconsistency is a resale killer in Europe.");
  if (data.commercialUse || data.sellerType === "Fleet" || data.sellerType === "Rental") {
    addRisk(15, "Taxi, rental or fleet use means harder life and lower resale.");
  }
  if (data.priorAirbags) addRisk(14, "Previous airbag record creates safety-system doubt.");
  if (data.serviceGap) addRisk(7, "Service gap weakens confidence.");
  if (loadedImages.length > 0 && loadedImages.length < 3) addRisk(7, "Too few images for confident damage review.");

  if (repairHigh > 12000) addRisk(10, "Repair bill is large relative to typical Lithuania resale margin.");
  if (repairHigh > 20000) addRisk(18, "Repair estimate is high enough to make parts surprises dangerous.");

  score = clamp(Math.round(score), 0, 100);
  const level = score <= 35 ? "Low" : score <= 60 ? "Medium" : score <= 84 ? "High" : "Critical";

  return {
    score,
    level,
    risks: [...new Set(risks)].slice(0, 7)
  };
}

function resalePenaltyPercent(data, riskLevel) {
  let penalty = 0;
  if (data.previousAccidents) penalty += 0.05;
  if (data.mileageIssue) penalty += 0.18;
  if (data.commercialUse || data.sellerType === "Fleet" || data.sellerType === "Rental") penalty += 0.09;
  if (data.priorAirbags) penalty += 0.05;
  if (data.structuralSigns === "Panel gaps / apron movement") penalty += 0.05;
  if (data.structuralSigns === "Rail / quarter / pillar likely hit") penalty += 0.13;
  if (data.damageType === "Flood") penalty += 0.18;
  if (data.damageType === "Burn") penalty += 0.2;
  if (riskLevel === "High") penalty += 0.04;
  if (riskLevel === "Critical") penalty += 0.1;
  return clamp(penalty, 0, 0.45);
}

function maxBid(data, repair, risk) {
  const resaleInput = Number(data.resaleValueEur);
  const resaleBase = resaleInput > 0 ? resaleInput : estimateFallbackResale(data);
  const penalty = resalePenaltyPercent(data, risk.level);
  const adjustedResale = Math.round(resaleBase * (1 - penalty));
  const riskReserve = Math.round(adjustedResale * {
    Low: 0.03,
    Medium: 0.06,
    High: 0.1,
    Critical: 0.16
  }[risk.level]);

  const fixedCosts =
    Number(data.shippingEur || 0) +
    Number(data.auctionFeesEur || 0) +
    Number(data.importEur || 0) +
    Number(data.prepEur || 0);

  const targetProfit = Number(data.targetProfitEur || 0);
  const safeBidEur = adjustedResale - repair.range[1] - fixedCosts - riskReserve - targetProfit;
  const eurUsdRate = Number(data.eurUsdRate || 1.08);

  return {
    resaleBase,
    adjustedResale,
    penalty,
    riskReserve,
    fixedCosts,
    targetProfit,
    safeBidEur,
    safeBidUsd: Math.max(0, Math.round(safeBidEur * eurUsdRate))
  };
}

function decide(data, risk, bid) {
  if (data.titleStatus === "Certificate of Destruction" || data.titleStatus === "Non Repairable") {
    return {
      verdict: "avoid",
      buyer: "parts-only or exporter with title expertise",
      reason: "title risk is too high for a normal Lithuania resale flip"
    };
  }

  if (["Flood", "Burn", "Rollover"].includes(data.damageType) && risk.level !== "Low") {
    return {
      verdict: "avoid",
      buyer: "specialist only",
      reason: "damage category carries hidden cost and resale stigma"
    };
  }

  if (bid.safeBidUsd <= 0) {
    return {
      verdict: "avoid",
      buyer: "nobody chasing profit",
      reason: "safe bid is zero after repair, logistics, risk reserve and profit"
    };
  }

  if (risk.level === "Critical") {
    return {
      verdict: "avoid",
      buyer: "parts buyer or body-shop owner only",
      reason: "risk score is too high"
    };
  }

  if (risk.level === "High") {
    return {
      verdict: "risky",
      buyer: "experienced buyer with repair partners",
      reason: "buy only well below the calculated max bid"
    };
  }

  if (risk.level === "Medium") {
    return {
      verdict: "risky",
      buyer: "experienced beginner or small trader",
      reason: "margin exists but inspection discipline matters"
    };
  }

  return {
    verdict: "buy",
    buyer: "beginner-friendly if bidding stays disciplined",
    reason: "damage and cost profile leave a workable margin"
  };
}

function buildDamageSummary(data, repair) {
  const severity = String(data.visibleSeverity || "Unknown").toLowerCase();
  const damage = `${severity} ${String(data.damageType || "damage").toLowerCase()} at ${String(data.impactLocation || "unknown location").toLowerCase()}`;
  const notes = data.imageNotes ? ` Notes: ${data.imageNotes}` : "";
  const imageLine = loadedImages.length
    ? `${loadedImages.length} image(s) attached for review.`
    : "No photos attached in this local run.";

  const driverLine = repair.drivers.length
    ? `Main visible cost drivers: ${repair.drivers.join(", ")}.`
    : "No major extra cost drivers selected.";

  return `${damage}. ${imageLine} ${driverLine}${notes}`;
}

function riskLines(data, risk) {
  const required = [...risk.risks];

  if (!required.some((line) => line.toLowerCase().includes("engine"))) {
    required.unshift(
      data.runCondition === "Run and Drive"
        ? "Engine risk is acceptable but still verify cooling pressure, smoke and scan codes."
        : "Engine risk is meaningful because run proof is weak."
    );
  }

  if (!required.some((line) => line.toLowerCase().includes("frame") || line.toLowerCase().includes("structural"))) {
    required.push(
      data.structuralSigns === "No obvious signs"
        ? "Frame risk looks limited from selected observations, but measure before paint."
        : "Frame and alignment risk must be priced before bidding."
    );
  }

  if (!required.some((line) => line.toLowerCase().includes("airbag") || line.toLowerCase().includes("safety"))) {
    required.push("Safety systems need a full scan even if airbags are not visibly deployed.");
  }

  if (!required.some((line) => line.toLowerCase().includes("elect"))) {
    required.push("Electronics risk is normal for this damage profile unless scan codes show otherwise.");
  }

  return required.slice(0, 7);
}

function renderEvaluation(data) {
  const repair = estimateRepair(data);
  const risk = riskScore(data, repair.range[1]);
  const bid = maxBid(data, repair, risk);
  const verdict = decide(data, risk, bid);
  const carName = `${data.make || "Unknown"} ${data.model || ""} ${data.year || ""}`.replace(/\s+/g, " ").trim();
  const repairDrivers = repair.drivers.length ? repair.drivers.join(", ") : "body labor, paint materials and used parts availability";
  const risks = riskLines(data, risk).map((line) => `- ${line}`).join("\n");
  const resaleSource = data.resaleValueEur
    ? `resale input EUR ${money.format(data.resaleValueEur)}`
    : `estimated resale EUR ${money.format(bid.resaleBase)}`;

  const output = `Car: ${carName}

Damage:
${buildDamageSummary(data, repair)}

Repair Estimate:
${formatEurRange(repair.range)} in Lithuania/EU pricing. Main cost drivers: ${repairDrivers}.

Risks:
${risks}

Max Bid:
${formatUsd(bid.safeBidUsd)}. Based on ${resaleSource}, adjusted resale EUR ${money.format(bid.adjustedResale)}, repair high case EUR ${money.format(repair.range[1])}, fixed costs EUR ${money.format(bid.fixedCosts)}, risk reserve EUR ${money.format(bid.riskReserve)}, and target profit EUR ${money.format(bid.targetProfit)}.

Verdict:
${verdict.verdict} - suitable for ${verdict.buyer}. ${verdict.reason}. Risk level: ${risk.level} (${risk.score}/100).`;

  decisionText.textContent = output;
  decisionTitle.textContent = carName || "Evaluated listing";
  repairMetric.textContent = formatEurRange(repair.range);
  bidMetric.textContent = formatUsd(bid.safeBidUsd);
  verdictMetric.textContent = verdict.verdict;
  riskPill.className = `risk-pill ${risk.level.toLowerCase()}`;
  riskPill.textContent = `${risk.level} risk`;
  promptOutput.value = buildVisionPrompt(data);
}

function buildVisionPrompt(data) {
  const payload = {
    listing: {
      platform: data.platform,
      url: data.listingUrl,
      make: data.make,
      model: data.model,
      year: data.year,
      mileage: data.mileage,
      engine: data.engine,
      runCondition: data.runCondition,
      titleStatus: data.titleStatus,
      sellerType: data.sellerType
    },
    damage: {
      type: data.damageType,
      impactLocation: data.impactLocation,
      visibleSeverity: data.visibleSeverity,
      airbags: data.airbags,
      wheelSuspension: data.wheelSuspension,
      coolingDamage: data.coolingDamage,
      structuralSigns: data.structuralSigns,
      electronicsState: data.electronicsState,
      imageNotes: data.imageNotes
    },
    history: {
      previousAccidents: data.previousAccidents,
      mileageIssue: data.mileageIssue,
      commercialUse: data.commercialUse,
      priorAirbags: data.priorAirbags,
      serviceGap: data.serviceGap,
      notes: data.historyNotes
    },
    economics: {
      resaleValueEur: data.resaleValueEur,
      targetProfitEur: data.targetProfitEur,
      shippingEur: data.shippingEur,
      auctionFeesEur: data.auctionFeesEur,
      importEur: data.importEur,
      prepEur: data.prepEur,
      eurUsdRate: data.eurUsdRate,
      partsMarket: data.partsMarket
    },
    images: data.images
  };

  return `You are an experienced damaged-car buyer from Lithuania. Evaluate whether this Copart/IAAI car is worth buying. Use the attached 3-6 vehicle images and the listing data below.

Do not describe the car generically. Be decisive. Think in money, hidden risk, repair difficulty, and EU resale outcomes. Use Lithuania/EU repair costs, not US retail repair pricing.

Return exactly this structure:

Car: [make model year]

Damage:
Short summary of visible damage and severity

Repair Estimate:
Realistic repair cost range in euros, with main cost drivers

Risks:
List the most important risks (engine, frame, electronics, airbags)

Max Bid:
Maximum safe bid in USD based on expected profit margin

Verdict:
Clear recommendation (buy / risky / avoid) and who this car is suitable for (experienced buyer vs beginner)

Listing data:
${JSON.stringify(payload, null, 2)}`;
}

function renderImages(files) {
  loadedImages.forEach((image) => URL.revokeObjectURL(image.url));
  loadedImages = Array.from(files).slice(0, 6).map((file) => ({
    name: file.name,
    size: file.size,
    type: file.type,
    url: URL.createObjectURL(file)
  }));

  imagePreview.textContent = "";
  loadedImages.forEach((image) => {
    const figure = document.createElement("figure");
    const img = document.createElement("img");
    const caption = document.createElement("figcaption");
    img.src = image.url;
    img.alt = image.name;
    caption.textContent = image.name;
    figure.append(img, caption);
    imagePreview.append(figure);
  });

  if (loadedImages.length === 0) {
    imageStatus.textContent = "No images loaded";
  } else if (loadedImages.length < 3) {
    imageStatus.textContent = `${loadedImages.length} image(s) loaded. Add more for a safer decision.`;
  } else {
    imageStatus.textContent = `${loadedImages.length} image(s) loaded`;
  }
}

function resetForm() {
  form.reset();
  renderImages([]);
  decisionTitle.textContent = "Waiting for listing";
  decisionText.textContent = "Fill the listing details, upload photos, and run the evaluation.";
  repairMetric.textContent = "EUR 0-0";
  bidMetric.textContent = "USD 0";
  verdictMetric.textContent = "-";
  riskPill.className = "risk-pill neutral";
  riskPill.textContent = "No score";
  promptOutput.value = "";
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  renderEvaluation(getFormData());
});

imageInput.addEventListener("change", (event) => {
  renderImages(event.target.files || []);
});

document.getElementById("sampleButton").addEventListener("click", () => {
  setFormData(sampleListing);
  renderEvaluation(getFormData());
});

document.getElementById("resetButton").addEventListener("click", resetForm);

document.getElementById("copyPromptButton").addEventListener("click", async () => {
  const text = promptOutput.value || buildVisionPrompt(getFormData());
  promptOutput.value = text;
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    promptOutput.select();
    document.execCommand("copy");
  }
});

promptOutput.value = buildVisionPrompt(getFormData());
