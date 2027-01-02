"""
ICU Calculator — generation 0 seed.
Four formulas: MAP, P/F ratio, anion gap, creatinine clearance (Cockcroft-Gault).
"""

import math

DISCLAIMER = "EXPERIMENTAL — NOT FOR CLINICAL USE"


def _require_finite(*values: float) -> None:
    """Reject non-numeric types (str, None, bool) and NaN/infinity."""
    bad = [type(v).__name__ for v in values if not isinstance(v, (int, float)) or isinstance(v, bool)]
    if bad:  # Decimal("120") or True got only "must be numbers"; name the type so the caller can convert
        raise ValueError(f"Inputs must be int or float numbers, not {bad[0]}")
    try:  # math.isfinite raises OverflowError for ints too large for a float
        finite = all(math.isfinite(v) for v in values)
    except OverflowError:
        raise ValueError("Inputs are too large to be valid measurements") from None
    if not finite:
        raise ValueError("Inputs must be finite numbers")


def _require_positive(unit: str, **values: float) -> None:
    """Reject 0 / negative as missing or mistyped, before the range, unit and swap hints."""
    for name, v in values.items():
        if v <= 0:
            raise ValueError(f"{name} must be above 0 {unit} — check for a missing or mistyped value")


def mean_arterial_pressure(systolic: float, diastolic: float) -> float:
    """MAP = DBP + 1/3 (SBP - DBP)"""
    _require_finite(systolic, diastolic)
    _require_positive("mmHg", Systolic=systolic, Diastolic=diastolic)
    if 4 <= systolic < 30 and 1.4 <= diastolic < systolic:  # e.g. 16/10.7 kPa (= 120/80 mmHg)
        dropped = f", or was a digit dropped from both (e.g. {systolic:g}/{diastolic:g} for {systolic * 10:g}/{diastolic * 10:g})" if diastolic * 10 <= 200 and 5 <= (systolic - diastolic) * 10 <= 200 else ""  # 12/8 (typo for 120/80) was told only about kPa
        raise ValueError(f"Systolic below 30 mmHg — were the values entered in kPa{dropped}? Enter mmHg (1 kPa ≈ 7.5 mmHg)")
    if 4 <= systolic < 30 and 30 <= diastolic <= 200:  # e.g. 16/80: SBP typed in kPa (= 120 mmHg) got only "Systolic outside 30–300"
        dropped = f", or was a digit dropped (e.g. {systolic:g} for {systolic * 10:g})" if diastolic < systolic * 10 <= 300 else ""  # 12/80 (typo for 120/80) was told only about kPa
        raise ValueError(f"Systolic below 30 mmHg with diastolic ≥ 30 — was the systolic entered in kPa{dropped}? Enter mmHg (1 kPa ≈ 7.5 mmHg)")
    if 300 < systolic <= 3000 and max(30, diastolic) < systolic / 10 and diastolic <= 200:  # e.g. 1200/80 (extra digit) got only "outside 30–300"
        raise ValueError(f"Systolic above 300 mmHg is implausible — was an extra digit typed (e.g. {systolic:g} for {systolic / 10:g})?")
    if 300 < systolic <= 3000 and 200 < diastolic <= 2000 and 50 <= systolic - diastolic <= 2000:  # e.g. 1200/800 (extra digit in both) got only "outside 30–300"
        raise ValueError(f"Systolic above 300 mmHg is implausible — was an extra digit typed in both (e.g. {systolic:g}/{diastolic:g} for {systolic / 10:g}/{diastolic / 10:g})?")
    if systolic <= 3 and 10 <= diastolic <= 200 and 5 <= systolic * 100 - diastolic <= 200:  # e.g. 1.2/80 (misplaced decimal for 120/80) got only "Systolic outside 30–300"
        raise ValueError(f"Systolic below 30 mmHg is implausible — check for a misplaced decimal point (e.g. {systolic:g} for {systolic * 100:g})")
    if not (30 <= systolic <= 300):
        raise ValueError("Systolic outside 30–300 mmHg is implausible — check for a typo")
    if 200 < diastolic <= 2000 and 10 <= diastolic / 10 < systolic < diastolic:  # e.g. 120/800 (extra digit) got only "Diastolic outside 10–200"
        raise ValueError(f"Diastolic above 200 mmHg is implausible — was an extra digit typed (e.g. {diastolic:g} for {diastolic / 10:g})?")
    if 3 <= diastolic < 10 and diastolic * 10 < systolic:  # e.g. 120/8 (dropped digit for 80, or 8 kPa = 60 mmHg) got only "Diastolic outside 10–200"
        raise ValueError(f"Diastolic below 10 mmHg is implausible — was a digit dropped (e.g. {diastolic:g} for {diastolic * 10:g}), or was it entered in kPa?")
    if not (10 <= diastolic <= 200):
        point = f"misplaced decimal point (e.g. {diastolic:g} for {diastolic * 100:g})" if 10 <= diastolic * 100 <= 200 and 5 <= systolic - diastolic * 100 <= 200 else "typo"  # 120/0.8 (for 120/80) got only "check for a typo"
        raise ValueError(f"Diastolic outside 10–200 mmHg is implausible — check for a {point}")
    if diastolic < 15 and systolic >= 90:  # e.g. 120/10.7: DBP typed in kPa (= 80 mmHg) gave MAP 46.8
        dropped = f", or was a digit dropped (e.g. {diastolic:g} for {diastolic * 10:g})" if systolic - diastolic * 10 >= 5 else ""  # 180/10 (typo for 180/100) was told only about kPa
        raise ValueError(f"Diastolic below 15 mmHg with systolic ≥ 90 — was the diastolic entered in kPa{dropped}? Enter mmHg (1 kPa ≈ 7.5 mmHg)")
    if systolic < diastolic:  # e.g. 80/120; after range checks so SBP 0 / -0 is not called a swap
        missed = f", or was the leading 1 left out of the systolic (e.g. {systolic:g} for {systolic + 100:g})" if systolic < 100 and systolic + 100 - diastolic >= 20 else ""  # 40/80 (typo for 140/80) was told only about a swap
        raise ValueError(f"Diastolic exceeds systolic — were the SBP and DBP fields swapped{missed}?")
    if systolic - diastolic < 5:
        raise ValueError("Systolic and diastolic are identical — was the same value entered in both fields?" if systolic == diastolic else "Pulse pressure below 5 mmHg is implausible — check for a typo")  # 120/120 got only "below 5"
    if systolic - diastolic > 200:  # e.g. 280/20 (typo for 280/120) got only "check for a typo"; diastolic is always 15 to under 100 here
        raise ValueError(f"Pulse pressure above 200 mmHg is implausible — check for a typo, or was the leading 1 left out of the diastolic (e.g. {diastolic:g} for {diastolic + 100:g})?")
    return round(diastolic + (systolic - diastolic) / 3, 1)


def pf_ratio(pao2: float, fio2: float) -> float:
    """P/F ratio = PaO2 / FiO2 (FiO2 as fraction 0-1)"""
    _require_finite(pao2, fio2)
    if 0 < pao2 <= 1 and fio2 >= 20:  # e.g. pf_ratio(0.5, 100): values typed in each other's box got "was it entered in kPa?"
        raise ValueError("PaO2 at most 1 with FiO2 ≥ 20 — were the PaO2 and FiO2 fields swapped?")
    _require_positive("mmHg", PaO2=pao2)
    if pao2 == fio2:  # P/F of exactly 1 is impossible; 0.5/0.5 got only "misplaced decimal (0.5 for 50)", 95/95 only "looks like a percentage"
        raise ValueError("PaO2 and FiO2 are identical — was the same value entered in both fields? Enter PaO2 in mmHg and FiO2 as a fraction (e.g. 0.5 for 50%)")
    if pao2 < 20:  # 0.5 was asked "entered in kPa?"; 10 (typo for 100) was told only about kPa
        dropped = f", or was a digit dropped (e.g. {pao2:g} for {pao2 * 10:g})" if pao2 * 10 <= 800 * fio2 <= 800 else ""
        meant = f" point (e.g. {pao2:g} for {pao2 * 100:g})" if 20 <= pao2 * 100 <= 800 * fio2 <= 800 else ""  # 0.95 (typo for 95) got no example
        raise ValueError("PaO2 below 20 mmHg is implausible — " + (f"was it entered in kPa{dropped}?" if pao2 >= 2 else f"too low even in kPa (2 kPa ≈ 15 mmHg) — check for a misplaced decimal{meant}"))
    if fio2 <= 0:  # 0 / negative got "between 0 and 1, and at least 0.21", which reads as if 0 were allowed
        raise ValueError("FiO2 must be above 0 — check for a missing or mistyped value (room air is 0.21)")
    if 21 <= fio2 <= 100:
        raise ValueError("FiO2 looks like a percentage — enter it as a fraction (e.g. 0.5 for 50%)")
    if fio2 > 100:  # e.g. 210 (typo for 21%) or 500 got the generic "between 0 and 1, and at least 0.21"
        extra = f"was an extra digit typed (e.g. {fio2:g} for {fio2 / 10:g}%)? Enter" if 210 <= fio2 <= 1000 else "enter"  # 500 (typo for 50%) was told only to use a fraction
        raise ValueError(f"FiO2 above 100 is implausible even as a percentage — {extra} it as a fraction (e.g. 0.5 for 50%)")
    if 1 < fio2 < 21:  # e.g. "2" from 2 L/min nasal cannula typed into the FiO2 box; 5 (typo for 0.5) was told only about flow
        raise ValueError("FiO2 must be between 0 and 1 — values of 1–21 look like an O₂ flow in L/min, not FiO2" + (f"; or was the decimal point misplaced (e.g. {fio2:g} for {fio2 / 10:g})?" if 2.1 <= fio2 <= 10 else ""))
    if fio2 < 0.21:
        tens, ones = divmod(round(fio2 * 100), 10)  # 0.12 (typo for 0.21) got only "check for a typo"
        swapped = f", or were the two decimals typed in the wrong order (e.g. {fio2:g} for 0.{ones}{tens})?" if tens == 1 and ones >= 2 and math.isclose(fio2 * 100, 10 + ones) else ""
        # only 0 < FiO2 < 0.21 remains out of range here; e.g. 0.05 got the generic "between 0 and 1, and at least 0.21"
        raise ValueError("FiO2 below 0.21 is less than room air — " + (f"check for a misplaced decimal (e.g. {fio2:g} for {fio2 * 10:g})" if 0.021 <= fio2 <= 0.1 else f"check for a typo (room air is 0.21){swapped}"))
    if pao2 >= 1000 and 20 <= pao2 / 10 <= 800 * fio2:  # e.g. 1000 (extra digit for 100) got only "implausibly high for this FiO2"
        raise ValueError(f"PaO2 of 1000 mmHg or more is implausible — was an extra digit typed (e.g. {pao2:g} for {pao2 / 10:g})?")
    if pao2 > 800 * fio2:  # P/F above 800 exceeds inspired O2 at sea level
        extra = f", or was an extra digit typed (e.g. {pao2:g} for {pao2 / 10:g})?" if 200 <= pao2 < 1000 else ""  # 950 (typo for 95) on room air got only "check both values"
        raise ValueError(f"PaO2 is implausibly high for this FiO2 (P/F > 800) — check both values{extra}")
    return round(pao2 / fio2, 1)


def anion_gap(sodium: float, chloride: float, bicarbonate: float) -> float:
    """AG = Na - (Cl + HCO3)"""
    _require_finite(sodium, chloride, bicarbonate)
    _require_positive("mEq/L", Sodium=sodium, Chloride=chloride, Bicarbonate=bicarbonate)
    if sodium < 90 <= bicarbonate:  # e.g. Na 24, HCO₃⁻ 140: values typed in each other's box
        raise ValueError("Sodium below 90 with bicarbonate ≥ 90 — were the Na⁺ and HCO₃⁻ fields swapped?")
    if 900 <= sodium <= 2000:  # e.g. 1400 (extra digit for 140) got only "Sodium outside 90–200"
        raise ValueError(f"Sodium above 200 mEq/L is implausible — was an extra digit typed (e.g. {sodium:g} for {sodium / 10:g})?")
    if 0.9 <= sodium < 20:  # e.g. 14 (dropped digit for 140); 2–9 (e.g. 4.0) is a K⁺ value; 0.9–2 (e.g. 1.4) a misplaced decimal — all got only "Sodium outside 90–200"
        raise ValueError("Sodium below 90 mEq/L is implausible — " + (f"was a digit dropped (e.g. {sodium:g} for {sodium * 10:g})?" if sodium >= 9 else "it looks like a potassium (K⁺) value; enter sodium" if sodium >= 2 else f"check for a misplaced decimal point (e.g. {sodium:g} for {sodium * 100:g})"))
    if 50 <= sodium < 90 <= chloride <= 160:  # e.g. Na 85, Cl 140: a low chloride (metabolic alkalosis) in the Na⁺ box got only "Sodium outside 90–200"
        raise ValueError("Sodium below 90 with chloride ≥ 90 — were the Na⁺ and Cl⁻ fields swapped?")
    if 30 <= sodium < 50:  # e.g. 40 (leading 1 missed for 140) got only "Sodium outside 90–200"
        raise ValueError(f"Sodium below 90 mEq/L is implausible — was the leading 1 left out (e.g. {sodium:g} for {sodium + 100:g})?")
    if not (90 <= sodium <= 200):
        first = f", or was the first digit mistyped (e.g. {sodium:g} for {sodium - 100:g})?" if 200 < sodium <= 300 and chloride < sodium - 100 and -10 <= sodium - 100 - chloride - bicarbonate <= 80 else ""  # 240 (typo for 140) got only "check for a typo"
        raise ValueError("Sodium and bicarbonate are identical — was the same value entered in both fields?" if sodium == bicarbonate else f"Sodium outside 90–200 mEq/L is implausible — check for a typo{first}")  # 24/104/24: HCO₃⁻ typed in the Na⁺ box too
    if chloride < 50 <= bicarbonate:  # e.g. Cl 24, HCO₃⁻ 104: values typed in each other's box
        raise ValueError("Chloride below 50 with bicarbonate ≥ 50 — were the Cl⁻ and HCO₃⁻ fields swapped?")
    if 500 <= chloride <= 1600:  # e.g. 1000 (extra digit for 100) got only "Chloride outside 50–160"
        raise ValueError(f"Chloride above 160 mEq/L is implausible — was an extra digit typed (e.g. {chloride:g} for {chloride / 10:g})?")
    if 2 <= chloride < 16:  # e.g. 10 (dropped digit for 100); 2–5 (e.g. 4.2) is a K⁺ value and got only "Chloride outside 50–160"
        raise ValueError("Chloride below 50 mEq/L is implausible — " + (f"was a digit dropped (e.g. {chloride:g} for {chloride * 10:g})?" if chloride >= 5 else "it looks like a potassium (K⁺) value; enter chloride"))
    if 0.5 <= chloride <= 1.6:  # e.g. 1.04 (misplaced decimal for 104) got only "Chloride outside 50–160"
        raise ValueError(f"Chloride below 50 mEq/L is implausible — check for a misplaced decimal point (e.g. {chloride:g} for {chloride * 100:g})")
    if not (50 <= chloride <= 160):
        missed = f", or was the leading 1 left out (e.g. {chloride:g} for {chloride + 100:g})?" if 16 <= chloride < 50 and chloride + 100 < sodium and chloride + 100 + bicarbonate <= sodium + 10 else ""  # 20 (typo for 120) got only "check for a typo"
        first = f", or was the first digit mistyped (e.g. {chloride:g} for {chloride - 100:g})?" if 160 < chloride <= 260 and chloride - 100 < sodium and -10 <= sodium - (chloride - 100) - bicarbonate <= 80 else ""  # 204 (typo for 104) got only "check for a typo"
        raise ValueError("Chloride and bicarbonate are identical — was the same value entered in both fields?" if chloride == bicarbonate else f"Chloride outside 50–160 mEq/L is implausible — check for a typo{missed}{first}")  # 140/24/24: HCO₃⁻ typed in the Cl⁻ box too
    if bicarbonate > 60 and bicarbonate in (chloride, sodium):  # e.g. 140/104/104: the Cl⁻ value retyped as HCO₃⁻ was asked "extra digit (104 for 10.4)?"
        raise ValueError(f"{'Chloride' if bicarbonate == chloride else 'Sodium'} and bicarbonate are identical — was the same value entered in both fields?")
    if 100 <= bicarbonate <= 600:  # e.g. 240 (extra digit for 24) got only "Bicarbonate outside 2–60"
        raise ValueError(f"Bicarbonate above 60 mEq/L is implausible — was an extra digit typed (e.g. {bicarbonate:g} for {bicarbonate / 10:g})?")
    if 0.2 <= bicarbonate < 2:  # 1.8 (misplaced decimal for 18) got the fixed example "0.24 for 24"; above 0.6, 100 times the value exceeds 60
        raise ValueError(f"Bicarbonate below 2 mEq/L is implausible — check for a misplaced decimal point (e.g. {bicarbonate:g} for {bicarbonate * (100 if bicarbonate <= 0.6 else 10):g})")
    if not (2 <= bicarbonate <= 60):
        raise ValueError("Bicarbonate outside 2–60 mEq/L is implausible — check for a typo")
    if chloride >= sodium:  # electroneutrality: Cl⁻ is always well below Na⁺
        raise ValueError("Sodium and chloride are identical — was the same value entered in both fields?" if chloride == sodium else "Chloride must be below sodium — were the Na⁺ and Cl⁻ fields swapped?")  # 140/140 was asked "swapped?", which cannot explain equal values
    if chloride + bicarbonate > sodium + 10:
        raise ValueError("Cl⁻ + HCO₃⁻ exceeds Na⁺ by more than 10 mEq/L — check for a typo or lab error")
    if sodium - (chloride + bicarbonate) > 80:  # e.g. Na 200, Cl 100, HCO₃⁻ 2 → 98
        raise ValueError("Anion gap above 80 mEq/L is implausible — check for a typo or lab error")
    return round(sodium - (chloride + bicarbonate), 1) + 0.0  # + 0.0 turns -0.0 into 0.0


def creatinine_clearance(
    age: float, weight: float, creatinine: float, sex: str
) -> float:
    """
    Cockcroft-Gault: CrCl = [(140 - age) * weight] / (72 * Cr)
    Multiply by 0.85 for female.
    weight in kg, creatinine in mg/dL.
    """
    _require_finite(age, weight, creatinine)
    _require_positive("mg/dL", Creatinine=creatinine)
    if creatinine < 0.1:  # 0.02–0.1 is likely mmol/L, e.g. 0.088 mmol/L (= 1.0 mg/dL); 0.09 (typo for 0.9) was told only about mmol/L
        raise ValueError("Creatinine below 0.1 mg/dL" + (f" — was it entered in mmol/L, or was the decimal point misplaced (e.g. {creatinine:g} for {creatinine * 10:g})? Enter mg/dL (1 mg/dL ≈ 0.088 mmol/L)" if creatinine >= 0.02 else " is implausible — check for a misplaced decimal" + (f" point (e.g. {creatinine:g} for {creatinine * 100:g})" if creatinine >= 0.001 else "")))  # 0.012 (typo for 1.2) got no example
    if 0 < weight < 20 and 20 <= creatinine <= 400:  # e.g. weight 1.0, Cr 70: values in each other's box got "was it entered in µmol/L?"
        raise ValueError("Weight below 20 kg with creatinine ≥ 20 — were the weight and creatinine fields swapped?")
    if 0 < age < 18 and 18 <= creatinine <= 120:  # e.g. age 1.2, Cr 65: values in each other's box got "was it entered in µmol/L?"
        raise ValueError("Age below 18 with creatinine ≥ 18 — were the age and creatinine fields swapped?")
    if creatinine > 30:  # 5000 is implausible even as µmol/L (30 mg/dL ≈ 2650 µmol/L) but was asked "entered in µmol/L?"
        same = " and ".join(n for n, v in (("age", age), ("weight", weight)) if v == creatinine)  # 50/70/70 (weight retyped as creatinine) was told only about µmol/L, as was 120 (typo for 1.20)
        raise ValueError("Creatinine above 30 mg/dL is implausible — " + ("was it entered in µmol/L" + (f", or was the {same} value typed again as creatinine?" if same else f", or was the decimal point left out (e.g. {creatinine:g} for {creatinine / 100:g})?" if creatinine % 1 == 0 else "?") if creatinine <= 2700 else "too high even in µmol/L (max ≈ 2650) — check for a typo"))
    _require_positive("kg", Weight=weight)
    if weight < 20:  # e.g. 7 (dropped digit for 70) or 0.7 (misplaced decimal) got only "check for a typo"
        raise ValueError("Weight below 20 kg is implausible for an adult — " + (f"was a digit dropped (e.g. {weight:g} for {weight * 10:g})?" if weight >= 3 else f"check for a misplaced decimal point (e.g. {weight:g} for {weight * 100:g})" if 0.2 <= weight <= 2 else "check for a typo"))
    if weight > 400:  # 700 (extra digit for 70) was told only about pounds, 1200 (for 120) only "check for a typo"; 5000 is neither
        extra = f"was an extra digit typed (e.g. {weight:g} for {weight / 10:g})" if weight <= 2000 else ""
        raise ValueError("Weight above 400 kg is implausible — " + (f"{extra}, or was it entered in pounds? Enter kg (1 kg ≈ 2.2 lb)" if weight <= 900 else f"{extra}?" if extra else "was it entered in grams? Enter kg" if 20000 <= weight <= 400000 else "check for a typo"))
    _require_positive("years", Age=age)
    if age < 18:
        raise ValueError("Cockcroft-Gault is validated only for adults (age ≥ 18) — use a paediatric formula" + (f", or was a digit dropped (e.g. {age:g} for {age * 10:g})?" if 18 <= age * 10 <= 120 else f", or was the decimal point misplaced (e.g. {age:g} for {age * 100:g})?" if 0.18 <= age <= 1.2 else ""))  # 7 or 0.7 (typos for 70) were told only about a paediatric formula
    if 1900 <= age <= 2100:  # e.g. 1975 typed into the age box got only "above 120 years"
        raise ValueError("Age looks like a birth year — enter age in years (e.g. 50), not 1975")
    first, second = divmod(age // 10000, 100)  # 15031975 → 15, 3 (day and month in either order)
    if 19000101 <= age <= 21001231 or (1900 <= age % 10000 <= 2100 and 1 <= min(first, second) <= 12 and max(first, second) <= 31):  # e.g. 19750315, 15031975 or 03151975 got only "check for a typo"
        raise ValueError("Age looks like a date of birth — enter age in years (e.g. 50)")
    unit = "months" if 216 <= age <= 1440 else "days" if 6570 <= age <= 43830 else None  # 18–120 years, e.g. 600 / 18250 for a 50-year-old
    if unit:
        extra = f", or was an extra digit typed (e.g. {age:g} for {age // 10:g})?" if age <= 1200 else "."  # 500 (typo for 50) was told only about months
        raise ValueError(f"Age above 120 years is implausible — it looks like age in {unit}{extra} Enter age in years")
    if age > 120:  # e.g. age 150, weight 60: values in each other's box; 2500 cannot be a weight, so is no swap
        extra = f", or was an extra 1 typed in front (e.g. {age:g} for {age - 100:g})?" if age < 216 else ""  # 150 (typo for 50) was told only about a swap or a typo
        raise ValueError("Age above 120 years is implausible — " + ("were the age and weight fields swapped" if age < 216 and weight <= 120 else "check for a typo") + extra)
    sex_key = sex.strip().lower() if isinstance(sex, str) else ""
    if sex_key not in ("m", "male", "f", "female"):
        got = "none was given" if sex_key == "" and (sex is None or isinstance(sex, str)) else f"not {sex.strip()[:20]!r}" if isinstance(sex, str) else f"not {type(sex).__name__}"
        raise ValueError(f"Sex must be 'male' or 'female' — {got}")  # "man", "" and 1 all got the same bare message
    result = ((140 - age) * weight) / (72 * creatinine)
    if sex_key in ("f", "female"):
        result *= 0.85
    if result > 1000:  # e.g. age 18, 400 kg, Cr 0.1 → 6778: inputs individually pass, combo cannot
        raise ValueError("CrCl above 1000 mL/min is implausible — check weight and creatinine")
    return round(result, 1)
