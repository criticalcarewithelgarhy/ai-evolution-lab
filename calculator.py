"""
ICU Calculator — generation 0 seed.
Four formulas: MAP, P/F ratio, anion gap, creatinine clearance (Cockcroft-Gault).
"""

DISCLAIMER = "EXPERIMENTAL — NOT FOR CLINICAL USE"

import math
from decimal import Decimal, ROUND_HALF_UP


def _require_finite(**values: float) -> None:
    """Reject NaN/inf, which slip past every range check (all NaN comparisons are False)."""
    for name, v in values.items():
        if not math.isfinite(v):
            raise ValueError(f"{name} must be a finite number")


def mean_arterial_pressure(systolic: float, diastolic: float) -> float:
    """MAP = DBP + 1/3 (SBP - DBP)"""
    _require_finite(systolic=systolic, diastolic=diastolic)
    if diastolic < 0:
        raise ValueError("Diastolic BP cannot be negative")
    if diastolic < 10:
        # Below any perfusing-rhythm value; almost always a dropped-digit typo
        # (8 for 80 with SBP 120 reports MAP 45.3, a false vasopressor-threshold label)
        # BP in kPa (16/9.3 = 120/70 mmHg) also lands here when SBP is < 40 too; name the unit fix
        hint = " (kPa entered? multiply by 7.5)" if 4 <= diastolic <= systolic < 40 else ""
        raise ValueError("Diastolic BP must be at least 10 mmHg" + hint)
    if systolic < diastolic:
        raise ValueError("Systolic BP must be greater than or equal to diastolic BP")
    if systolic > 400:
        # Above any recorded human BP; almost always an extra-digit typo (1200 for 120)
        raise ValueError("Systolic BP must not exceed 400 mmHg")
    return round(diastolic + (systolic - diastolic) / 3, 1)


def pf_ratio(pao2: float, fio2: float) -> float:
    """P/F ratio = PaO2 / FiO2 (FiO2 as fraction 0-1)"""
    _require_finite(pao2=pao2, fio2=fio2)
    if not (0.21 <= fio2 <= 1.0):
        if 21 <= fio2 <= 100:
            # FiO2 as a percentage (40 for 0.40) is the most common unit slip; the bare range
            # message gave no hint of the fix (and 40 would otherwise imply P/F ÷ 100)
            # 21-60 is also a high-flow nasal cannula rate: 50 L/min on FiO2 0.9, PaO2 80, "divided by 100"
            # gives P/F 160 (moderate) instead of 88.9 (severe); name both readings there
            hfnc = "; if high-flow O2 in L/min, enter the set FiO2 instead" if fio2 <= 60 else ""
            raise ValueError(f"FiO2 must be between 0.21 and 1.0 (percentage entered? divide by 100{hfnc})")
        if 1 < fio2 <= 15:
            # O2 flow in L/min (2 L nasal cannula, 10 L mask) is the other common slip; bare
            # range message gave no hint, and flow -> FiO2 is device-dependent, so ask for FiO2
            raise ValueError("FiO2 must be between 0.21 and 1.0 (O2 flow in L/min entered? "
                             "enter FiO2 as a fraction)")
        raise ValueError("FiO2 must be between 0.21 (room air) and 1.0")
    if pao2 <= 0:
        raise ValueError("PaO2 must be positive")
    if pao2 < 15:
        # Below the lowest recorded arterial PaO2 in a conscious human (~19 mmHg, Everest);
        # almost always a dropped-digit typo (8 for 80 reports P/F 38, a false severe ARDS)
        # PaO2 in kPa (normal 10-13.3, hypoxaemic 6-8; UK/EU blood-gas units) is the common unit
        # slip and lands here; the bare message gave no hint, so the P/F was lost, not corrected
        hint = " (kPa entered? multiply by 7.5)" if pao2 >= 2 else ""
        raise ValueError("PaO2 must be at least 15 mmHg" + hint)
    # Binary floats put exact P/F-800 ties over the cap (800 × 0.29 = 231.99999…, so PaO2 232 on FiO2
    # 0.29, P/F exactly 800, was rejected while 400 on 0.5 was accepted); compare the cap rounded to 6 dp
    if pao2 > round(800 * fio2, 6):
        # Alveolar gas equation caps PaO2 near 670 mmHg on 100% O2 at sea level and scales
        # with FiO2 (~100 on room air), so P/F can never exceed ~800. Above it is an extra-digit
        # typo (850 for 85) or a wrong FiO2 (PaO2 300 "on 0.21" reports an impossible P/F 1429)
        # Shown to 0 dp the cap rounded UP past the PaO2 it rejected (FiO2 0.256: cap 204.8 printed "PaO2
        # 204.9 … must not exceed 205"); show it floored to 1 dp (204.8; whole caps stay "232")
        cap = math.floor(round(800 * fio2 * 10, 6)) / 10
        raise ValueError(f"PaO2 must not exceed {cap:g} mmHg at FiO2 {fio2:g} (check FiO2)")
    return round(pao2 / fio2, 1)


def anion_gap(sodium: float, chloride: float, bicarbonate: float) -> float:
    """AG = Na - (Cl + HCO3)"""
    _require_finite(sodium=sodium, chloride=chloride, bicarbonate=bicarbonate)
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    if sodium < 80:
        # Below any survivable recorded value (~85); almost always a dropped-digit typo
        # (14 for 140 reports a false AG of -114, masking a real high-AG acidosis)
        raise ValueError("Sodium must be at least 80 mEq/L")
    if sodium > 250:
        # Above any survivable recorded value (~255); almost always an extra-digit typo (1400 for 140)
        raise ValueError("Sodium must not exceed 250 mEq/L")
    if chloride < 0 or bicarbonate < 0:
        raise ValueError("Chloride and bicarbonate cannot be negative")
    # Cl and HCO3 typed into each other's field (Cl 24, HCO3 104) was rejected with no hint of the cause;
    # Cl <= 50 with HCO3 >= 80 is not survivable, but reversed it is an ordinary pair
    hint = " (Cl and HCO3 swapped?)" if chloride <= 50 and 80 <= bicarbonate <= 200 else ""
    if chloride < 20:
        # Far below any survivable recorded value (~30s); almost always a dropped-digit typo
        # (10 for 104 reports a false AG of 106, inventing a high-AG acidosis)
        raise ValueError("Chloride must be at least 20 mEq/L" + hint)
    if chloride > 200 or bicarbonate > 100:
        # Far beyond any survivable recorded value; almost always an extra-digit typo
        # (1040 for 104 reports a false AG of -928, masking a real high-AG acidosis)
        raise ValueError("Chloride must not exceed 200 and bicarbonate 100 mEq/L" + hint)
    return round(sodium - (chloride + bicarbonate), 1)


def corrected_anion_gap(
    sodium: float, chloride: float, bicarbonate: float, albumin: float
) -> float:
    """
    Albumin-corrected AG (Figge): AG + 2.5 * (4.0 - albumin), albumin in g/dL.
    Hypoalbuminaemia lowers the measured AG and can mask a high-AG acidosis.
    """
    _require_finite(albumin=albumin)
    if albumin < 0.5:
        # Below any survivable recorded value (~0.6 g/dL); almost always a decimal-slip typo
        # (0.4 for 4.0 adds a false +9 mEq/L, inventing a high-AG acidosis)
        raise ValueError("Albumin must be at least 0.5 g/dL")
    if albumin > 6.0:
        # Above any recorded value (~5.5-6 g/dL even in haemoconcentration); usually total
        # protein (~7 g/dL) entered as albumin, a false -7.5 mEq/L that masks a high-AG acidosis
        if albumin > 10:
            # Values of 10-60 are albumin in g/L (normal 35-50), the most common unit slip;
            # the old "between 0 and 10 g/dL" message gave no hint of the fix
            raise ValueError("Albumin must not exceed 6.0 g/dL (g/L entered? divide by 10)")
        raise ValueError("Albumin must not exceed 6.0 g/dL (total protein entered?)")
    anion_gap(sodium, chloride, bicarbonate)  # reuse electrolyte validation
    # Exact decimal arithmetic, rounded half-up like lab reports: in binary floats
    # 2.5 * (4.0 - 3.1) = 2.2499999..., and round() is half-even, so AG 12 + albumin 3.1
    # reported 14.2 instead of 14.25 -> 14.3 (every .x5 result could round the wrong way)
    d = lambda x: Decimal(repr(float(x)))
    c = d(sodium) - d(chloride) - d(bicarbonate) + Decimal("2.5") * (Decimal("4.0") - d(albumin))
    return float(c.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def expected_paco2(bicarbonate: float) -> float:
    """
    PaCO2 (mmHg) expected from respiratory compensation. HCO3 < 22, metabolic acidosis (Winter's formula):
    1.5 * HCO3 + 8, +/- 2. HCO3 > 28, metabolic alkalosis: 0.7 * (HCO3 - 24) + 40, +/- 5 (less predictable).
    """
    _require_finite(bicarbonate=bicarbonate)
    if not (5 <= bicarbonate < 22 or 28 < bicarbonate <= 50):
        # 22-28 is no metabolic disorder; below 5 and above 50 the HCO3 is outside most labs' reportable range
        raise ValueError("Expected PaCO2 applies to bicarbonate from 5 to below 22 or above 28 to 50 mEq/L")
    # Exact decimal half-up as in corrected_anion_gap: HCO3 21.9 is exactly 40.85 -> 40.9, binary floats gave 40.8
    b = Decimal(repr(float(bicarbonate)))
    c = Decimal("1.5") * b + 8 if b < 22 else Decimal("0.7") * (b - 24) + 40
    return float(c.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def creatinine_clearance(
    age: float, weight: float, creatinine: float, sex: str
) -> float:
    """
    Cockcroft-Gault: CrCl = [(140 - age) * weight] / (72 * Cr)
    Multiply by 0.85 for female.
    weight in kg, creatinine in mg/dL.
    """
    _require_finite(age=age, weight=weight, creatinine=creatinine)
    if creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    if creatinine < 0.1:
        # Below any physiological value in mg/dL; almost always mmol/L entered as mg/dL
        # (0.088 mmol/L read as mg/dL reports CrCl ~994 instead of ~87 mL/min -> overdosing)
        raise ValueError("Creatinine must be at least 0.1 mg/dL (convert mmol/L × 11.31)")
    if creatinine > 40:
        # Above any recorded value in mg/dL; almost always µmol/L entered as mg/dL
        # (88 µmol/L read as 88 mg/dL reports CrCl ~1 instead of ~87 mL/min)
        raise ValueError("Creatinine must not exceed 40 mg/dL (convert µmol/L ÷ 88.4)")
    if not (18 <= age <= 120):
        # Cockcroft-Gault was derived and validated in adults only; in children it
        # misestimates clearance (paediatric dosing uses the bedside Schwartz equation)
        raise ValueError("Age must be between 18 and 120 years (Cockcroft-Gault is adult-only)")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if weight < 20:
        # Below the lightest recorded surviving adults (~21 kg); almost always a dropped-digit
        # typo (7 for 70 kg reports CrCl 8.8, a false kidney-failure label -> underdosing)
        raise ValueError("Weight must be at least 20 kg for an adult")
    if weight > 650:
        # Above the heaviest recorded human; almost always an extra-digit typo (700 for 70)
        raise ValueError("Weight must not exceed 650 kg")
    sex_key = str(sex).strip().lower()
    if sex_key not in ("m", "male", "f", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    result = ((140 - age) * weight) / (72 * creatinine)
    if sex_key in ("f", "female"):
        result *= 0.85
    return round(result, 1)


def crcl_dosing_weight(weight: float, height_cm: float, sex: str, ndigits=1) -> tuple:
    """
    Weight for Cockcroft-Gault (actual-weight CG overestimates CrCl in obesity).
    IBW (Devine): 50 kg male / 45.5 kg female + 2.3 kg per inch over 60 in
    (no subtraction below 5 ft). Use actual weight if below IBW, adjusted weight
    IBW + 0.4 * (actual - IBW) if above 120% of IBW, otherwise IBW.
    Returns (kg, basis); ndigits=None returns the unrounded weight so a CrCl
    computed from it is not double-rounded (up to ~0.5 mL/min error at extremes).
    """
    _require_finite(weight=weight, height_cm=height_cm)
    if not (20 <= weight <= 650):
        # Same bounds as creatinine_clearance; a dropped-digit (7 for 70), negative/zero or
        # extra-digit weight was otherwise returned as a plausible "actual"/"adjusted" weight
        raise ValueError("Weight must be between 20 and 650 kg")
    if not (100 <= height_cm <= 250):
        # Metres (1.75) and inches (69) are the common unit slips; the bare range message
        # gave no hint, so the weight-adjusted CrCl was silently dropped instead of corrected
        # Feet (5.75, or 5.9 meaning 5'9") is the US slip; 5.9 x 30.48 would misread 5'9", so
        # give both factors (ft x 30.48 + in x 2.54) rather than one multiplier
        hint = (" (metres entered? multiply by 100)" if 1.0 <= height_cm <= 2.5 else
                " (feet entered? cm = ft × 30.48 + in × 2.54)" if 3 <= height_cm <= 8 else
                " (inches entered? multiply by 2.54)" if 40 <= height_cm < 100 else "")
        # Weight and height typed into each other's field (weight 170, height 70) got only the inches hint, whose
        # fix (177.8 cm at 170 kg) gives CrCl 139.8 for a true 82.4 (age 50 male, Cr 1.0); name the swap too
        if 140 <= weight <= 250 and 40 <= height_cm < 100:
            hint = hint[:-1] + "; or weight and height swapped?)"
        raise ValueError("Height must be between 100 and 250 cm" + hint)
    sex_key = str(sex).strip().lower()
    if sex_key not in ("m", "male", "f", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    base = 50.0 if sex_key in ("m", "male") else 45.5
    ibw = base + 2.3 * max(0.0, height_cm / 2.54 - 60)
    if weight < ibw:
        return weight, "actual"
    rnd = (lambda x: x) if ndigits is None else (lambda x: round(x, ndigits))
    # Binary floats put exact 120%-of-IBW ties above the cut-off (1.2 × 57.0 = 68.39999…, so a 165.1 cm,
    # 68.4 kg woman, exactly 120% of IBW, got "adjusted" 61.56 kg instead of "ideal" 57.0 kg, ~8% higher
    # dosing CrCl; likewise 190.5 cm/101.4 kg male); compare the cut-off rounded to 6 dp
    if weight > round(1.2 * ibw, 6):
        return rnd(ibw + 0.4 * (weight - ibw)), "adjusted"
    return rnd(ibw), "ideal"
