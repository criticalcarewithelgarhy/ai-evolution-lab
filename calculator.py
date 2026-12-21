"""
ICU Calculator — generation 0 seed.
Four formulas: MAP, P/F ratio, anion gap, creatinine clearance (Cockcroft-Gault).
"""

import math

DISCLAIMER = "EXPERIMENTAL — NOT FOR CLINICAL USE"


def mean_arterial_pressure(systolic: float, diastolic: float) -> float:
    """MAP = DBP + 1/3 (SBP - DBP)"""
    return round(diastolic + (systolic - diastolic) / 3, 1)


def pf_ratio(pao2: float, fio2: float) -> float:
    """P/F ratio = PaO2 / FiO2 (FiO2 as fraction 0-1)"""
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    return round(pao2 / fio2, 1)


def anion_gap(sodium: float, chloride: float, bicarbonate: float) -> float:
    """AG = Na - (Cl + HCO3)"""
    return round(sodium - (chloride + bicarbonate), 1)


def albumin_corrected_anion_gap(
    sodium: float, chloride: float, bicarbonate: float, albumin: float
) -> float:
    """
    Albumin-corrected AG = AG + 2.5 × (4.0 − albumin_g_dL).
    Corrects for hypoalbuminaemia which lowers the apparent anion gap.
    """
    if albumin < 0:
        raise ValueError("Albumin must be non-negative")
    ag = sodium - (chloride + bicarbonate)
    return round(ag + 2.5 * (4.0 - albumin), 1)


def osmolar_gap(
    measured_osmolality: float,
    sodium: float,
    glucose: float,
    bun: float,
) -> float:
    """
    Osmolar gap = measured osmolality − calculated osmolality.
    Calculated osmolality = 2×Na + glucose/18 + BUN/2.8
    glucose and BUN in mg/dL, osmolality in mOsm/kg.
    Normal OG < 10 mOsm/kg; elevated OG suggests toxic alcohols.
    """
    if glucose < 0:
        raise ValueError("Glucose must be non-negative")
    if bun < 0:
        raise ValueError("BUN must be non-negative")
    calc = 2 * sodium + glucose / 18 + bun / 2.8
    return round(measured_osmolality - calc, 1)


def effective_osmolality(sodium: float, glucose: float) -> float:
    """
    Effective serum osmolality (tonicity, mOsm/kg) = 2 × Na + glucose / 18.
    sodium in mEq/L, glucose in mg/dL; urea excluded as it crosses cell membranes freely.
    Normal ≈ 275–295; > 320 mOsm/kg is a diagnostic criterion for hyperosmolar hyperglycaemic state (HHS).
    """
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    if glucose < 0:
        raise ValueError("Glucose must be non-negative")
    return round(2 * sodium + glucose / 18, 1)


def corrected_calcium(calcium: float, albumin: float) -> float:
    """
    Corrected calcium for hypoalbuminaemia.
    Corrected Ca = measured Ca + 0.8 × (4.0 − albumin)
    calcium and result in mg/dL, albumin in g/dL.
    """
    if calcium < 0:
        raise ValueError("Calcium must be non-negative")
    if albumin < 0:
        raise ValueError("Albumin must be non-negative")
    return round(calcium + 0.8 * (4.0 - albumin), 1)


def winters_formula(bicarbonate: float) -> tuple:
    """
    Winter's formula: expected PaCO2 = 1.5 × HCO3 + 8 (± 2) mmHg.
    Returns (low, high) expected PaCO2 range for compensated metabolic acidosis.
    """
    if bicarbonate <= 0:
        raise ValueError("Bicarbonate must be positive")
    centre = 1.5 * bicarbonate + 8
    return round(centre - 2, 1), round(centre + 2, 1)


def expected_paco2_alkalosis(bicarbonate: float) -> tuple:
    """
    Expected PaCO2 in metabolic alkalosis = 0.7 × HCO3 + 21 (± 2) mmHg.
    Returns (low, high) expected PaCO2 range for compensated metabolic alkalosis.
    Respiratory compensation rarely raises PaCO2 above ≈ 55 mmHg.
    """
    if bicarbonate <= 0:
        raise ValueError("Bicarbonate must be positive")
    centre = 0.7 * bicarbonate + 21
    return round(centre - 2, 1), round(centre + 2, 1)


def respiratory_acidosis_compensation(paco2: float) -> tuple:
    """
    Expected HCO3 in respiratory acidosis (PaCO2 > 40 mmHg):
    acute = 24 + 0.1 × (PaCO2 − 40); chronic (> 3–5 days) = 24 + 0.35 × (PaCO2 − 40).
    Returns (acute, chronic) expected HCO3 in mEq/L. Measured HCO3 outside this
    window suggests a concomitant metabolic disorder.
    """
    if paco2 <= 40:
        raise ValueError("PaCO2 must exceed 40 mmHg for respiratory acidosis")
    delta = paco2 - 40
    return round(24 + 0.1 * delta, 1), round(24 + 0.35 * delta, 1)


def respiratory_alkalosis_compensation(paco2: float) -> tuple:
    """
    Expected HCO3 in respiratory alkalosis (PaCO2 < 40 mmHg):
    acute = 24 − 0.2 × (40 − PaCO2); chronic (> 2–3 days) = 24 − 0.4 × (40 − PaCO2).
    Returns (acute, chronic) expected HCO3 in mEq/L. Measured HCO3 outside this
    window suggests a concomitant metabolic disorder.
    """
    if not (0 < paco2 < 40):
        raise ValueError("PaCO2 must be between 0 and 40 mmHg for respiratory alkalosis")
    delta = 40 - paco2
    return round(24 - 0.2 * delta, 1), round(24 - 0.4 * delta, 1)


def delta_ratio(sodium: float, chloride: float, bicarbonate: float) -> float:
    """
    Delta ratio (delta-delta) = (AG − 12) / (24 − HCO3).
    Identifies mixed disorders in high anion gap metabolic acidosis.
    <0.4 hyperchloraemic NAGMA; 0.4–0.8 mixed HAGMA + NAGMA;
    0.8–2 pure HAGMA; >2 concurrent metabolic alkalosis.
    """
    if bicarbonate >= 24:
        raise ValueError("Bicarbonate must be below 24 for delta ratio")
    ag = sodium - (chloride + bicarbonate)
    return round((ag - 12) / (24 - bicarbonate), 2)


def aa_gradient(
    pao2: float, paco2: float, fio2: float, patm: float = 760, rq: float = 0.8
) -> float:
    """
    Alveolar-arterial O2 gradient = PAO2 − PaO2.
    PAO2 = FiO2 × (Patm − 47) − PaCO2 / RQ  (PH2O 47 mmHg, RQ 0.8).
    Normal ≈ age/4 + 4 mmHg on room air.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if paco2 < 0:
        raise ValueError("PaCO2 must be non-negative")
    alveolar = fio2 * (patm - 47) - paco2 / rq
    return round(alveolar - pao2, 1)


def arterial_alveolar_ratio(
    pao2: float, paco2: float, fio2: float, patm: float = 760, rq: float = 0.8
) -> float:
    """
    Arterial/alveolar O2 tension ratio (a/A) = PaO2 / PAO2,
    PAO2 = FiO2 × (Patm − 47) − PaCO2 / RQ (alveolar gas equation, as in aa_gradient).
    Normal > 0.75; unlike the A–a gradient it stays roughly constant as FiO2 changes,
    so it compares oxygenation across FiO2 settings. < 0.35 suggests refractory hypoxaemia.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if paco2 < 0:
        raise ValueError("PaCO2 must be non-negative")
    if pao2 < 0:
        raise ValueError("PaO2 must be non-negative")
    alveolar = fio2 * (patm - 47) - paco2 / rq
    if alveolar <= 0:
        raise ValueError("Alveolar PO2 must be positive")
    return round(pao2 / alveolar, 2)


def corrected_sodium(sodium: float, glucose: float) -> float:
    """
    Sodium corrected for hyperglycaemia (Katz).
    Corrected Na = Na + 1.6 × (glucose − 100) / 100
    sodium in mEq/L, glucose in mg/dL.
    """
    if glucose < 0:
        raise ValueError("Glucose must be non-negative")
    return round(sodium + 1.6 * (glucose - 100) / 100, 1)


def total_body_water(weight: float, sex: str) -> float:
    """
    Total body water (L) = weight × 0.6 (male) or 0.5 (female). weight in kg.
    Shared by the free water deficit, Adrogué–Madias and sodium deficit formulas.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    return weight * (0.5 if sex.lower() in ("f", "female") else 0.6)


def free_water_deficit(sodium: float, weight: float, sex: str, target: float = 140) -> float:
    """
    Free water deficit (L) = TBW × (Na / target − 1).
    TBW = weight × 0.6 (male) or 0.5 (female). weight in kg, sodium in mEq/L.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if sodium <= 0 or target <= 0:
        raise ValueError("Sodium must be positive")
    tbw = total_body_water(weight, sex)
    return round(tbw * (sodium / target - 1), 1)


def adrogue_madias(
    serum_sodium: float, infusate_sodium: float, weight: float, sex: str,
    infusate_potassium: float = 0,
) -> float:
    """
    Adrogué–Madias: expected change in serum Na (mEq/L) after 1 L of infusate =
    (infusate Na + infusate K − serum Na) / (TBW + 1).
    TBW = weight × 0.6 (male) or 0.5 (female). weight in kg, electrolytes in mEq/L.
    Limit correction to ≤ 8–10 mEq/L per 24 h in chronic dysnatraemia (osmotic demyelination risk).
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if serum_sodium <= 0:
        raise ValueError("Serum sodium must be positive")
    if infusate_sodium < 0 or infusate_potassium < 0:
        raise ValueError("Infusate electrolytes must be non-negative")
    tbw = total_body_water(weight, sex)
    return round((infusate_sodium + infusate_potassium - serum_sodium) / (tbw + 1), 1)


def sodium_deficit(sodium: float, weight: float, sex: str, target: float = 135) -> float:
    """
    Sodium deficit (mEq) = TBW × (target Na − measured Na).
    TBW = weight × 0.6 (male) or 0.5 (female). weight in kg, sodium in mEq/L.
    Hyponatraemia: correct chronic cases by ≤ 8–10 mEq/L per 24 h (osmotic demyelination risk).
    3% saline contains 513 mEq Na per litre.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if sodium <= 0 or target <= 0:
        raise ValueError("Sodium must be positive")
    tbw = total_body_water(weight, sex)
    return round(tbw * (target - sodium), 1)


def ideal_body_weight(height_cm: float, sex: str) -> float:
    """
    Ideal body weight (Devine): 50 kg (male) or 45.5 kg (female)
    + 2.3 kg per inch of height over 60 in. height in cm, result in kg.
    Used for lung-protective tidal volume (6–8 mL/kg IBW).
    """
    if height_cm <= 0:
        raise ValueError("Height must be positive")
    base = 45.5 if sex.lower() in ("f", "female") else 50.0
    return round(base + 2.3 * (height_cm / 2.54 - 60), 1)


def adjusted_body_weight(height_cm: float, weight: float, sex: str) -> float:
    """
    Adjusted body weight (kg) = IBW + 0.4 × (actual weight − IBW), IBW by Devine.
    height in cm, weight in kg. Used for drug dosing (e.g. aminoglycosides) and
    Cockcroft-Gault in obesity, typically when actual weight > 120% of IBW.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    ibw = ideal_body_weight(height_cm, sex)
    return round(ibw + 0.4 * (weight - ibw), 1)


def body_surface_area(height_cm: float, weight: float) -> float:
    """
    Body surface area (Mosteller, m²) = √(height_cm × weight_kg / 3600).
    Used to index cardiac output, chemotherapy and some drug doses. Average adult ≈ 1.7–1.9 m².
    """
    if height_cm <= 0 or weight <= 0:
        raise ValueError("Height and weight must be positive")
    return round((height_cm * weight / 3600) ** 0.5, 2)


def shock_index(heart_rate: float, systolic: float) -> float:
    """
    Shock index = heart rate / systolic BP.
    Normal 0.5–0.7; > 1.0 suggests haemodynamic instability / occult shock.
    """
    if heart_rate < 0:
        raise ValueError("Heart rate must be non-negative")
    if systolic <= 0:
        raise ValueError("Systolic BP must be positive")
    return round(heart_rate / systolic, 2)


def abc_score(penetrating: bool, systolic: float, heart_rate: float, fast_positive: bool) -> int:
    """
    ABC score (Assessment of Blood Consumption, Nunez 2009): predicts massive transfusion in trauma.
    1 point each: penetrating mechanism, ED systolic BP <= 90 mmHg, ED heart rate >= 120 bpm,
    positive FAST. Score 0-4; >= 2 predicts massive transfusion (sensitivity ~75%, specificity ~86%).
    """
    if heart_rate < 0:
        raise ValueError("Heart rate must be non-negative")
    if systolic < 0:
        raise ValueError("Systolic BP must be non-negative")
    return ((1 if penetrating else 0)
            + (1 if systolic <= 90 else 0)
            + (1 if heart_rate >= 120 else 0)
            + (1 if fast_positive else 0))


def revised_trauma_score(gcs: int, systolic: float, respiratory_rate: float) -> float:
    """
    Revised Trauma Score (Champion 1989): RTS = 0.9368 GCSc + 0.7326 SBPc + 0.2908 RRc.
    Coded values 0-4: GCS 13-15 4 / 9-12 3 / 6-8 2 / 4-5 1 / 3 0;
    SBP > 89 4 / 76-89 3 / 50-75 2 / 1-49 1 / 0 0; RR 10-29 4 / > 29 3 / 6-9 2 / 1-5 1 / 0 0.
    Range 0-7.8408; lower = more severe (< 4 often used as a trauma-centre triage threshold).
    """
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    if systolic < 0:
        raise ValueError("Systolic BP must be non-negative")
    if respiratory_rate < 0:
        raise ValueError("Respiratory rate must be non-negative")
    g = 4 if gcs >= 13 else 3 if gcs >= 9 else 2 if gcs >= 6 else 1 if gcs >= 4 else 0
    s = 4 if systolic > 89 else 3 if systolic >= 76 else 2 if systolic >= 50 else 1 if systolic > 0 else 0
    if 10 <= respiratory_rate <= 29:
        r = 4
    elif respiratory_rate > 29:
        r = 3
    elif respiratory_rate >= 6:
        r = 2
    else:
        r = 1 if respiratory_rate > 0 else 0
    return round(0.9368 * g + 0.7326 * s + 0.2908 * r, 4)


def injury_severity_score(head_neck: int, face: int, chest: int, abdomen: int,
                          extremities: int, external: int) -> int:
    """
    Injury Severity Score (Baker 1974): highest AIS (0-6) in each of six body regions
    (head/neck, face, chest, abdomen/pelvic contents, extremities/pelvic girdle, external).
    ISS = sum of squares of the three highest region AIS values; any AIS 6 sets ISS to 75.
    Range 0-75; > 15 defines major trauma.
    """
    ais = [head_neck, face, chest, abdomen, extremities, external]
    for a in ais:
        if a != int(a) or not 0 <= a <= 6:
            raise ValueError("Each AIS must be an integer 0-6")
    if 6 in ais:
        return 75
    top = sorted(ais, reverse=True)[:3]
    return sum(int(a) ** 2 for a in top)


def triss_probability(rts: float, iss: int, age: float, penetrating: bool) -> float:
    """
    TRISS probability of survival (Boyd 1987, MTOS coefficients revised Champion 1995):
    Ps = 1 / (1 + e^-b), b = b0 + b1 RTS + b2 ISS + b3 AgeIndex (AgeIndex 0 if age < 55, 1 if >= 55).
    Blunt: b0 -0.4499, b1 0.8085, b2 -0.0835, b3 -1.7430.
    Penetrating: b0 -2.5355, b1 0.9934, b2 -0.0651, b3 -1.1360.
    Patients < 15 years use blunt coefficients regardless of mechanism. Returns Ps 0-1 (4 dp).
    """
    if not 0 <= rts <= 7.8408:
        raise ValueError("RTS must be 0-7.8408")
    if iss != int(iss) or not 0 <= iss <= 75:
        raise ValueError("ISS must be an integer 0-75")
    if age < 0:
        raise ValueError("Age must be non-negative")
    if penetrating and age >= 15:
        b0, b1, b2, b3 = -2.5355, 0.9934, -0.0651, -1.1360
    else:
        b0, b1, b2, b3 = -0.4499, 0.8085, -0.0835, -1.7430
    b = b0 + b1 * rts + b2 * iss + b3 * (1 if age >= 55 else 0)
    return round(1 / (1 + math.exp(-b)), 4)


def mgap_score(gcs: int, age: float, systolic: float, penetrating: bool) -> int:
    """
    MGAP trauma score (Sartorius 2010): Mechanism + GCS + Age + arterial Pressure.
    GCS 3-15 (points = GCS value); blunt mechanism 4 / penetrating 0; age < 60 5 / >= 60 0;
    SBP > 120 5 / 60-120 3 / < 60 0. Range 3-29; 23-29 low, 18-22 intermediate, 3-17 high risk
    of in-hospital death.
    """
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    if age < 0:
        raise ValueError("Age must be non-negative")
    if systolic < 0:
        raise ValueError("Systolic BP must be non-negative")
    s = 5 if systolic > 120 else 3 if systolic >= 60 else 0
    return int(gcs) + (0 if penetrating else 4) + (5 if age < 60 else 0) + s


def gap_score(gcs: int, age: float, systolic: float) -> int:
    """
    GAP trauma score (Kondo 2011): GCS + Age + arterial Pressure (MGAP without mechanism).
    GCS 3-15 (points = GCS value); age < 60 3 / >= 60 0; SBP > 120 6 / 60-120 4 / < 60 0.
    Range 3-24; 19-24 low, 11-18 moderate, 3-10 severe risk of in-hospital death.
    """
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    if age < 0:
        raise ValueError("Age must be non-negative")
    if systolic < 0:
        raise ValueError("Systolic BP must be non-negative")
    s = 6 if systolic > 120 else 4 if systolic >= 60 else 0
    return int(gcs) + (3 if age < 60 else 0) + s


def qsofa_score(resp_rate: float, systolic: float, altered_mentation: bool) -> int:
    """
    Quick SOFA (qSOFA, Sepsis-3 2016) = 1 point each for respiratory rate ≥ 22/min,
    systolic BP ≤ 100 mmHg and altered mentation (GCS < 15). Score 0–3.
    ≥ 2 in suspected infection identifies patients at higher risk of death or prolonged ICU stay;
    a screening prompt for full SOFA assessment, not a diagnostic criterion for sepsis.
    """
    if resp_rate < 0:
        raise ValueError("Respiratory rate must be non-negative")
    if systolic < 0:
        raise ValueError("Systolic BP must be non-negative")
    return int(resp_rate >= 22) + int(systolic <= 100) + int(bool(altered_mentation))


def sirs_criteria(
    temp_c: float, heart_rate: float, resp_rate: float, wbc: float,
    paco2: float | None = None, bands_pct: float = 0,
) -> int:
    """
    SIRS criteria (ACCP/SCCM 1992 consensus, Bone 1992) = 1 point each for
    temperature > 38 or < 36 °C, heart rate > 90/min, RR > 20/min or PaCO2 < 32 mmHg,
    WBC > 12 or < 4 ×10⁹/L or > 10% immature (band) forms. Score 0–4.
    ≥ 2 = SIRS present (with suspected infection: Sepsis-1 definition, superseded by Sepsis-3).
    paco2 is optional (None = not measured).
    """
    if temp_c <= 0 or heart_rate < 0 or resp_rate < 0 or wbc < 0:
        raise ValueError("Temperature must be positive; heart rate, respiratory rate and WBC non-negative")
    if paco2 is not None and paco2 <= 0:
        raise ValueError("PaCO2 must be positive")
    if not 0 <= bands_pct <= 100:
        raise ValueError("Band forms must be 0–100%")
    return (int(temp_c > 38 or temp_c < 36) + int(heart_rate > 90)
            + int(resp_rate > 20 or (paco2 is not None and paco2 < 32))
            + int(wbc > 12 or wbc < 4 or bands_pct > 10))


def cpis_score(
    temp_c: float, wbc: float, bands_ge_50: bool, secretions: int, pf: float,
    ards: bool, cxr: int, culture: int = 0,
) -> int:
    """
    Clinical Pulmonary Infection Score (Pugin 1991, modified) for ventilator-associated pneumonia.
    Temperature 36.5–38.4 °C 0 / 38.5–38.9 1 / ≥ 39 or ≤ 36 2;
    WBC 4–11 ×10⁹/L 0 / < 4 or > 11 1 (+1 if band forms ≥ 50%);
    tracheal secretions 0 none / 1 non-purulent / 2 purulent;
    P/F > 240 or ARDS 0 / ≤ 240 without ARDS 2;
    chest X-ray 0 no infiltrate / 1 diffuse or patchy / 2 localised;
    tracheal aspirate culture 0 none or light / 1 moderate or heavy / 2 plus same organism on Gram stain.
    Score 0–12; > 6 suggests VAP.
    """
    if temp_c <= 0 or wbc < 0 or pf <= 0:
        raise ValueError("Temperature and P/F must be positive; WBC non-negative")
    for name, v in (("Secretions", secretions), ("Chest X-ray", cxr), ("Culture", culture)):
        if v not in (0, 1, 2):
            raise ValueError(f"{name} grade must be 0, 1 or 2")
    if temp_c >= 39 or temp_c <= 36:
        t = 2
    elif temp_c >= 38.5:
        t = 1
    else:
        t = 0
    w = int(wbc < 4 or wbc > 11) + int(bool(bands_ge_50))
    oxy = 0 if (pf > 240 or ards) else 2
    return t + w + secretions + oxy + cxr + culture


def curb65_score(
    confused: bool, bun: float, resp_rate: float, systolic: float, diastolic: float, age: float
) -> int:
    """
    CURB-65 (Lim 2003) community-acquired pneumonia severity = 1 point each for
    Confusion, Urea > 7 mmol/L (BUN > 19 mg/dL), RR ≥ 30/min, SBP < 90 or DBP ≤ 60 mmHg, age ≥ 65.
    bun in mg/dL. Score 0–5: 0–1 low (30-day mortality < 3%, consider outpatient),
    2 intermediate (~9%, consider admission), 3–5 severe (15–40%, consider ICU at 4–5).
    """
    if bun < 0 or resp_rate < 0 or systolic < 0 or diastolic < 0 or age < 0:
        raise ValueError("BUN, respiratory rate, blood pressures and age must be non-negative")
    return (int(bool(confused)) + int(bun > 19) + int(resp_rate >= 30)
            + int(systolic < 90 or diastolic <= 60) + int(age >= 65))


def wells_pe_score(
    dvt_signs: bool, pe_most_likely: bool, heart_rate: float, immobilisation_or_surgery: bool,
    previous_vte: bool, haemoptysis: bool, malignancy: bool,
) -> float:
    """
    Wells score for pulmonary embolism (Wells 2000) pre-test probability:
    clinical signs of DVT 3, PE the most likely diagnosis 3, HR > 100/min 1.5,
    immobilisation ≥ 3 days or surgery in the previous 4 weeks 1.5, previous DVT/PE 1.5,
    haemoptysis 1, malignancy (treated within 6 months or palliative) 1. Score 0–12.5.
    Two-tier: ≤ 4 PE unlikely (D-dimer first), > 4 PE likely (CT pulmonary angiography).
    Three-tier: < 2 low, 2–6 moderate, > 6 high.
    """
    if heart_rate < 0:
        raise ValueError("Heart rate must be non-negative")
    return (3.0 * bool(dvt_signs) + 3.0 * bool(pe_most_likely) + 1.5 * (heart_rate > 100)
            + 1.5 * bool(immobilisation_or_surgery) + 1.5 * bool(previous_vte)
            + 1.0 * bool(haemoptysis) + 1.0 * bool(malignancy))


def wells_dvt_score(
    active_cancer: bool, paralysis_or_cast: bool, bedridden_or_surgery: bool, deep_vein_tenderness: bool,
    entire_leg_swollen: bool, calf_swelling: bool, pitting_oedema: bool, collateral_veins: bool,
    previous_dvt: bool, alternative_diagnosis_likely: bool,
) -> int:
    """
    Wells score for deep vein thrombosis (Wells 1997/2003) pre-test probability = 1 point each for
    active cancer, paralysis/paresis or recent leg cast, bedridden ≥ 3 days or major surgery ≤ 12 weeks,
    localised tenderness along the deep venous system, entire leg swollen, calf swelling > 3 cm versus
    the other leg, pitting oedema confined to the symptomatic leg, collateral superficial (non-varicose)
    veins, previously documented DVT; −2 if an alternative diagnosis is at least as likely. Score −2 to 9.
    Two-tier: ≤ 1 DVT unlikely (D-dimer first), ≥ 2 DVT likely (compression ultrasound).
    Three-tier: ≤ 0 low, 1–2 moderate, ≥ 3 high.
    """
    return sum(bool(x) for x in (
        active_cancer, paralysis_or_cast, bedridden_or_surgery, deep_vein_tenderness, entire_leg_swollen,
        calf_swelling, pitting_oedema, collateral_veins, previous_dvt)) - 2 * bool(alternative_diagnosis_likely)


def perc_rule(
    age: float, heart_rate: float, spo2: float, haemoptysis: bool, oestrogen_use: bool,
    previous_vte: bool, unilateral_leg_swelling: bool, recent_surgery_or_trauma: bool,
) -> int:
    """
    Pulmonary Embolism Rule-out Criteria (PERC, Kline 2004/2008) = count of positive criteria:
    age ≥ 50, HR ≥ 100/min, SpO2 < 95% on room air, haemoptysis, oestrogen use,
    previous DVT/PE, unilateral leg swelling, surgery or trauma requiring hospitalisation ≤ 4 weeks.
    Score 0–8: 0 = PERC negative — in LOW gestalt pre-test probability (< 15%) PE excluded
    without D-dimer (miss rate < 2%); ≥ 1 = PERC positive — cannot rule out, proceed to D-dimer.
    Not validated in high pre-test probability or inpatient/ICU populations.
    """
    if age < 0 or heart_rate < 0:
        raise ValueError("Age and heart rate must be non-negative")
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100%")
    return (int(age >= 50) + int(heart_rate >= 100) + int(spo2 < 95) + int(bool(haemoptysis))
            + int(bool(oestrogen_use)) + int(bool(previous_vte)) + int(bool(unilateral_leg_swelling))
            + int(bool(recent_surgery_or_trauma)))


def geneva_score(
    age: float, previous_vte: bool, surgery_or_fracture: bool, active_malignancy: bool,
    unilateral_leg_pain: bool, haemoptysis: bool, heart_rate: float, leg_palpation_pain_oedema: bool,
) -> int:
    """
    Simplified revised Geneva score for pulmonary embolism (Klok 2008) = 1 point each for
    age > 65, previous DVT/PE, surgery or lower-limb fracture within 1 month, active malignancy,
    unilateral lower-limb pain, haemoptysis, pain on lower-limb deep venous palpation with
    unilateral oedema; HR 75–94/min 1 point, HR ≥ 95/min 2 points. Score 0–9.
    Two-tier: ≤ 2 PE unlikely (D-dimer first), ≥ 3 PE likely (CT pulmonary angiography).
    Three-tier: 0–1 low, 2–4 intermediate, ≥ 5 high. Uses no clinician gestalt (unlike Wells).
    """
    if age < 0 or heart_rate < 0:
        raise ValueError("Age and heart rate must be non-negative")
    hr_points = 2 if heart_rate >= 95 else int(heart_rate >= 75)
    return (int(age > 65) + int(bool(previous_vte)) + int(bool(surgery_or_fracture))
            + int(bool(active_malignancy)) + int(bool(unilateral_leg_pain)) + int(bool(haemoptysis))
            + hr_points + int(bool(leg_palpation_pain_oedema)))


def spesi_score(
    age: float, cancer: bool, cardiopulmonary_disease: bool, heart_rate: float, systolic: float, spo2: float
) -> int:
    """
    Simplified Pulmonary Embolism Severity Index (sPESI, Jiménez 2010) = 1 point each for
    age > 80, cancer, chronic heart failure or chronic lung disease, HR ≥ 110/min,
    SBP < 100 mmHg and SpO2 < 90%. Score 0–6: 0 low risk (30-day mortality ~1%),
    ≥ 1 high risk (~10.9%). Requires confirmed acute PE; combine with RV imaging and troponin (ESC 2019).
    """
    if age < 0 or heart_rate < 0 or systolic < 0:
        raise ValueError("Age, heart rate and systolic BP must be non-negative")
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100%")
    return (int(age > 80) + int(bool(cancer)) + int(bool(cardiopulmonary_disease))
            + int(heart_rate >= 110) + int(systolic < 100) + int(spo2 < 90))


def four_ts_score(thrombocytopenia: int, timing: int, thrombosis: int, other_causes: int) -> int:
    """
    4Ts pre-test probability score for heparin-induced thrombocytopenia (Warkentin / Lo 2006):
    Thrombocytopenia, Timing of platelet fall, Thrombosis or other sequelae, oTher causes —
    each graded 0, 1 or 2 points. Score 0–8: 0–3 low (negative predictive value > 99%,
    HIT testing usually unnecessary), 4–5 intermediate, 6–8 high (stop heparin, start a
    non-heparin anticoagulant and send PF4 antibody testing).
    """
    parts = (("Thrombocytopenia", thrombocytopenia), ("Timing", timing),
             ("Thrombosis", thrombosis), ("Other causes", other_causes))
    for name, value in parts:
        if value not in (0, 1, 2):
            raise ValueError(f"{name} grade must be 0, 1 or 2")
    return sum(int(v) for _, v in parts)


def isth_dic_score(platelets: float, fibrin_marker: int, pt_prolongation: float, fibrinogen: float) -> int:
    """
    ISTH overt disseminated intravascular coagulation score (Taylor 2001):
    platelets (×10³/µL) > 100 → 0, 50–100 → 1, < 50 → 2;
    fibrin-related marker (e.g. D-dimer) no increase 0, moderate increase 2, strong increase 3;
    PT prolongation over upper normal limit < 3 s → 0, 3–6 s → 1, > 6 s → 2;
    fibrinogen (g/L) ≥ 1.0 → 0, < 1.0 → 1. Score 0–8.
    ≥ 5 compatible with overt DIC (repeat daily); < 5 suggestive of non-overt DIC (repeat in 1–2 days).
    Use only with an underlying disorder known to be associated with DIC.
    """
    if platelets < 0 or pt_prolongation < 0 or fibrinogen < 0:
        raise ValueError("Platelets, PT prolongation and fibrinogen must be non-negative")
    if fibrin_marker not in (0, 2, 3):
        raise ValueError("Fibrin marker grade must be 0, 2 or 3")
    plt_points = 2 if platelets < 50 else int(platelets <= 100)
    pt_points = 2 if pt_prolongation > 6 else int(pt_prolongation >= 3)
    return plt_points + int(fibrin_marker) + pt_points + int(fibrinogen < 1.0)


def sic_score(platelets: float, inr: float, sofa_four: int) -> int:
    """
    Sepsis-induced coagulopathy score (Iba 2017, ISTH 2019):
    platelets (×10³/µL) ≥ 150 → 0, 100–149 → 1, < 100 → 2;
    PT-INR ≤ 1.2 → 0, > 1.2–1.4 → 1, > 1.4 → 2;
    SOFA sum of respiratory, cardiovascular, hepatic and renal items (0–16): 0 → 0, 1 → 1, ≥ 2 → 2.
    Score 0–6. SIC = total ≥ 4 with platelet + INR points > 2 (screen before ISTH overt DIC).
    """
    if platelets < 0 or inr < 0:
        raise ValueError("Platelets and INR must be non-negative")
    if sofa_four != int(sofa_four) or not (0 <= sofa_four <= 16):
        raise ValueError("Four-item SOFA must be an integer from 0 to 16")
    plt_points = 2 if platelets < 100 else int(platelets < 150)
    inr_points = 2 if inr > 1.4 else int(inr > 1.2)
    return plt_points + inr_points + min(int(sofa_four), 2)


def cha2ds2_vasc(
    age: float, female: bool, chf: bool, hypertension: bool,
    diabetes: bool, stroke_tia: bool, vascular: bool,
) -> int:
    """
    CHA2DS2-VASc stroke risk in non-valvular atrial fibrillation (Lip 2010):
    CHF/LV dysfunction 1, hypertension 1, age >= 75 2 (65-74 1), diabetes 1,
    prior stroke/TIA/thromboembolism 2, vascular disease (MI, PAD, aortic plaque) 1, female sex 1.
    Score 0-9. ESC 2020: oral anticoagulation recommended at >= 2 (men) / >= 3 (women),
    considered at 1 (men) / 2 (women); 0 (men) / 1 (women) = low risk, no antithrombotic.
    """
    if age < 0:
        raise ValueError("Age must be non-negative")
    age_points = 2 if age >= 75 else int(age >= 65)
    return (age_points + 2 * bool(stroke_tia) + bool(female) + bool(chf)
            + bool(hypertension) + bool(diabetes) + bool(vascular))


def has_bled(
    age: float, hypertension: bool, abnormal_renal: bool, abnormal_liver: bool, stroke: bool,
    bleeding: bool, labile_inr: bool, drugs: bool, alcohol: bool,
) -> int:
    """
    HAS-BLED major bleeding risk on anticoagulation in atrial fibrillation (Pisters 2010):
    Hypertension (uncontrolled, SBP > 160) 1, Abnormal renal function (dialysis, transplant,
    Cr >= 2.26 mg/dL) 1, Abnormal liver function (cirrhosis, bilirubin > 2x ULN with AST/ALT > 3x ULN) 1,
    Stroke 1, Bleeding history or predisposition 1, Labile INR (TTR < 60%) 1, Elderly age > 65 1,
    Drugs (antiplatelets/NSAIDs) 1, Alcohol >= 8 drinks/week 1. Score 0-9.
    >= 3 = high risk: address modifiable factors and review more often — not a reason to withhold OAC.
    """
    if age < 0:
        raise ValueError("Age must be non-negative")
    return int(age > 65) + sum(bool(x) for x in (
        hypertension, abnormal_renal, abnormal_liver, stroke, bleeding, labile_inr, drugs, alcohol))


def padua_score(
    age: float, active_cancer: bool, previous_vte: bool, reduced_mobility: bool, thrombophilia: bool,
    recent_trauma_surgery: bool, heart_respiratory_failure: bool, acute_mi_stroke: bool,
    infection_rheumatologic: bool, bmi: float, hormonal_treatment: bool,
) -> int:
    """
    Padua Prediction Score for VTE risk in hospitalised medical patients (Barbar 2010):
    active cancer 3, previous VTE 3, reduced mobility (bed rest >= 3 days) 3, known thrombophilia 3,
    recent trauma and/or surgery (<= 1 month) 2, age >= 70 1, heart and/or respiratory failure 1,
    acute MI or ischaemic stroke 1, acute infection and/or rheumatologic disorder 1, BMI >= 30 1,
    ongoing hormonal treatment 1. Score 0-20.
    >= 4 = high risk (VTE ~11% without prophylaxis; consider pharmacological prophylaxis).
    """
    if age < 0 or bmi <= 0:
        raise ValueError("Age must be non-negative and BMI positive")
    return (3 * sum(bool(x) for x in (active_cancer, previous_vte, reduced_mobility, thrombophilia))
            + 2 * bool(recent_trauma_surgery) + int(age >= 70) + int(bmi >= 30)
            + sum(bool(x) for x in (heart_respiratory_failure, acute_mi_stroke,
                                    infection_rheumatologic, hormonal_treatment)))


def news2_score(
    resp_rate: float, spo2: float, on_oxygen: bool, systolic: float,
    heart_rate: float, new_confusion: bool, temperature: float,
) -> tuple:
    """
    National Early Warning Score 2 (Royal College of Physicians 2017), SpO2 scale 1:
    RR ≤ 8 → 3, 9–11 → 1, 12–20 → 0, 21–24 → 2, ≥ 25 → 3; SpO2 ≤ 91 → 3, 92–93 → 2, 94–95 → 1;
    supplemental oxygen → 2; SBP ≤ 90 → 3, 91–100 → 2, 101–110 → 1, ≥ 220 → 3;
    pulse ≤ 40 → 3, 41–50 → 1, 91–110 → 1, 111–130 → 2, ≥ 131 → 3;
    new confusion / responds to voice, pain or unresponsive (ACVPU) → 3;
    temperature ≤ 35.0 → 3, 35.1–36.0 → 1, 38.1–39.0 → 1, ≥ 39.1 → 2. Total 0–20.
    Returns (total, any single parameter scoring 3).
    Response: 0–4 low (single 3 → urgent ward review), 5–6 medium (urgent), ≥ 7 high (emergency).
    """
    if resp_rate < 0 or heart_rate < 0 or systolic <= 0 or not (0 <= spo2 <= 100) or temperature <= 0:
        raise ValueError("RR and HR must be non-negative, SBP and temperature positive, SpO2 0–100%")
    rr = 3 if resp_rate <= 8 else 1 if resp_rate <= 11 else 0 if resp_rate <= 20 else 2 if resp_rate <= 24 else 3
    sat = 3 if spo2 <= 91 else 2 if spo2 <= 93 else 1 if spo2 <= 95 else 0
    sbp = 3 if systolic <= 90 else 2 if systolic <= 100 else 1 if systolic <= 110 else 0 if systolic < 220 else 3
    hr = 3 if heart_rate <= 40 else 1 if heart_rate <= 50 else 0 if heart_rate <= 90 else \
        1 if heart_rate <= 110 else 2 if heart_rate <= 130 else 3
    temp = 3 if temperature <= 35.0 else 1 if temperature <= 36.0 else 0 if temperature <= 38.0 else \
        1 if temperature <= 39.0 else 2
    parts = (rr, sat, 2 * bool(on_oxygen), sbp, hr, 3 * bool(new_confusion), temp)
    return sum(parts), any(p == 3 for p in parts)


def glasgow_coma_scale(eye: int, verbal: int, motor: int) -> int:
    """
    Glasgow Coma Scale (Teasdale & Jennett 1974) = eye (1–4) + verbal (1–5) + motor (1–6), total 3–15.
    TBI severity: 13–15 mild, 9–12 moderate, ≤ 8 severe (consider definitive airway protection).
    Report the components (e.g. E3V4M5) — the motor score carries most prognostic weight;
    when intubated the verbal score is untestable ("VT") and the total is not comparable.
    """
    for name, value, top in (("Eye", eye, 4), ("Verbal", verbal, 5), ("Motor", motor, 6)):
        if value != int(value) or not (1 <= value <= top):
            raise ValueError(f"{name} score must be an integer from 1 to {top}")
    return int(eye) + int(verbal) + int(motor)


def four_score(eye: int, motor: int, brainstem: int, respiration: int) -> int:
    """
    FOUR score — Full Outline of UnResponsiveness (Wijdicks 2005): four components graded 0-4 each:
    Eye response (4 tracking/blinking to command ... 0 eyelids closed to pain);
    Motor response (4 thumbs-up/fist/peace sign ... 0 no response to pain or myoclonus status);
    Brainstem reflexes (4 pupil and corneal reflexes present ... 0 absent pupil, corneal and cough reflexes);
    Respiration (4 not intubated, regular ... 0 breathes at ventilator rate or apnoea). Score 0-16.
    Lower = worse; unlike GCS it remains fully testable in intubated patients.
    """
    parts = (eye, motor, brainstem, respiration)
    if any(int(p) != p or not 0 <= p <= 4 for p in parts):
        raise ValueError("Each FOUR component must be an integer 0-4")
    return int(sum(parts))


def gcs_pupils_score(gcs: int, unreactive_pupils: int) -> int:
    """
    GCS-Pupils score (Brennan 2018, CRASH/IMPACT TBI data): GCS-P = GCS (3-15) - Pupil Reactivity
    Score (0 both pupils react, 1 one pupil unreactive, 2 both unreactive). Range 1-15; extends the
    lower end of GCS so that GCS-P 1-2 identifies the worst-prognosis patients after TBI.
    """
    if int(gcs) != gcs or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    if unreactive_pupils not in (0, 1, 2):
        raise ValueError("Unreactive pupils must be 0, 1 or 2")
    return int(gcs) - int(unreactive_pupils)


def cam_icu(acute_fluctuating: bool, inattention_errors: int, rass: int, disorganized_errors: int) -> bool:
    """
    CAM-ICU (Ely 2001): delirium present when Feature 1 (acute change or fluctuating mental status)
    AND Feature 2 (inattention: > 2 errors on the 10-letter SAVEAHAART test) AND either Feature 3
    (altered level of consciousness: RASS != 0) OR Feature 4 (disorganised thinking: > 1 error on
    4 yes/no questions + 1 command). Not assessable when RASS is -4 or -5 (coma).
    """
    if any(int(x) != x for x in (inattention_errors, rass, disorganized_errors)):
        raise ValueError("Errors and RASS must be integers")
    if not 0 <= inattention_errors <= 10:
        raise ValueError("Inattention errors must be 0-10")
    if not 0 <= disorganized_errors <= 5:
        raise ValueError("Disorganised-thinking errors must be 0-5")
    if not -5 <= rass <= 4:
        raise ValueError("RASS must be -5 to +4")
    if rass <= -4:
        raise ValueError("RASS -4/-5: comatose, CAM-ICU unable to assess; reassess later")
    return bool(acute_fluctuating and inattention_errors > 2 and (rass != 0 or disorganized_errors > 1))


def ich_score(gcs: int, volume_ml: float, intraventricular: bool, infratentorial: bool, age: float) -> int:
    """
    ICH score (Hemphill 2001): 30-day mortality in spontaneous intracerebral haemorrhage.
    GCS 13-15 0 / 5-12 1 / 3-4 2; ICH volume >= 30 mL 1 (ABC/2); intraventricular extension 1;
    infratentorial origin 1; age >= 80 1. Score 0-6; 30-day mortality 0 0%, 1 13%, 2 26%, 3 72%, 4 97%, 5-6 100%.
    """
    if int(gcs) != gcs or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    if volume_ml < 0 or age < 0:
        raise ValueError("ICH volume and age must be non-negative")
    return ((0 if gcs >= 13 else 1 if gcs >= 5 else 2)
            + (1 if volume_ml >= 30 else 0)
            + (1 if intraventricular else 0)
            + (1 if infratentorial else 0)
            + (1 if age >= 80 else 0))


def wfns_grade(gcs: int, motor_deficit: bool) -> int:
    """
    WFNS subarachnoid haemorrhage grade (Drake 1988): GCS 15 → I; GCS 13–14 without focal motor
    deficit → II, with deficit → III; GCS 7–12 → IV; GCS 3–6 → V (motor deficit only matters at 13–14).
    Returns 1–5; grades IV–V are "poor grade" SAH.
    """
    if int(gcs) != gcs or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    if gcs == 15:
        return 1
    if gcs >= 13:
        return 3 if motor_deficit else 2
    return 4 if gcs >= 7 else 5


def modified_fisher_grade(thick_sah: bool, ivh: bool, any_sah: bool = True) -> int:
    """
    Modified Fisher scale (Frontera 2006): CT grade predicting symptomatic vasospasm after aneurysmal SAH.
    0 no SAH or IVH; 1 focal/diffuse thin SAH, no IVH; 2 thin SAH with IVH;
    3 thick SAH (fills >= 1 cistern or fissure), no IVH; 4 thick SAH with IVH.
    Symptomatic vasospasm ~ 0 0%, 1 24%, 2 33%, 3 33%, 4 40%.
    """
    if not any_sah:
        if thick_sah:
            raise ValueError("Thick SAH requires SAH to be present")
        return 0
    return (3 if thick_sah else 1) + (1 if ivh else 0)


HUNT_HESS_LEVELS = ("minimal", "headache", "drowsy", "stupor", "coma")


def hunt_hess_grade(level: str, systemic_disease: bool = False) -> int:
    """
    Hunt and Hess SAH grade (Hunt 1968). level: "minimal" asymptomatic / mild headache, slight
    nuchal rigidity → I; "headache" moderate–severe headache, nuchal rigidity, no deficit beyond
    cranial nerve palsy → II; "drowsy" drowsiness, confusion or mild focal deficit → III;
    "stupor" stupor, moderate–severe hemiparesis, possible early decerebrate rigidity → IV;
    "coma" deep coma, decerebrate rigidity, moribund → V. Serious systemic disease (hypertension,
    diabetes, severe atherosclerosis, COPD) or severe angiographic vasospasm adds one grade (max V).
    """
    if level not in HUNT_HESS_LEVELS:
        raise ValueError("Unknown Hunt and Hess clinical level")
    return min(5, HUNT_HESS_LEVELS.index(level) + 1 + (1 if systemic_disease else 0))


def sofa_score(
    pf: float, ventilated: bool, platelets: float, bilirubin: float, map_mmhg: float,
    vasopressor_level: int, gcs: int, creatinine: float, urine_output: float = None,
) -> tuple:
    """
    Sequential Organ Failure Assessment (SOFA, Vincent 1996), six organs scored 0–4, total 0–24.
    Respiration P/F: ≥ 400 → 0, < 400 → 1, < 300 → 2, < 200 → 3, < 100 → 4 (3–4 only with
    respiratory support, otherwise capped at 2). Platelets ×10³/µL: < 150/100/50/20 → 1/2/3/4.
    Bilirubin mg/dL: 1.2–1.9/2.0–5.9/6.0–11.9/≥ 12 → 1/2/3/4. GCS 13–14/10–12/6–9/< 6 → 1/2/3/4.
    Cardiovascular: MAP < 70 → 1; vasopressor_level 1 (dopamine ≤ 5 or any dobutamine) → 2,
    2 (dopamine > 5 or norepinephrine/epinephrine ≤ 0.1 µg/kg/min) → 3, 3 (dopamine > 15 or
    NE/epi > 0.1) → 4. Renal creatinine mg/dL 1.2–1.9/2.0–3.4/3.5–4.9/≥ 5 → 1/2/3/4, or urine
    output < 500 / < 200 mL/day → 3/4 (worse of the two).
    Returns (total, (resp, coag, liver, cardio, cns, renal)). Sepsis-3: acute rise ≥ 2.
    """
    if pf <= 0 or platelets < 0 or bilirubin <= 0 or creatinine <= 0 or map_mmhg <= 0:
        raise ValueError("P/F, bilirubin, creatinine and MAP must be positive; platelets non-negative")
    if vasopressor_level not in (0, 1, 2, 3):
        raise ValueError("Vasopressor level must be 0, 1, 2 or 3")
    if gcs != int(gcs) or not (3 <= gcs <= 15):
        raise ValueError("GCS must be an integer from 3 to 15")
    if urine_output is not None and urine_output < 0:
        raise ValueError("Urine output must be non-negative")

    def band(value, cuts):
        return sum(value >= c for c in cuts)

    resp = 4 - band(pf, (100, 200, 300, 400))
    if not ventilated:
        resp = min(resp, 2)
    coag = 4 - band(platelets, (20, 50, 100, 150))
    liver = band(bilirubin, (1.2, 2.0, 6.0, 12.0))
    cardio = vasopressor_level + 1 if vasopressor_level else int(map_mmhg < 70)
    cns = 4 - band(gcs, (6, 10, 13, 15))
    renal = band(creatinine, (1.2, 2.0, 3.5, 5.0))
    if urine_output is not None:
        renal = max(renal, 4 if urine_output < 200 else 3 if urine_output < 500 else 0)
    parts = (resp, coag, liver, cardio, cns, renal)
    return sum(parts), parts


def rox_index(spo2: float, fio2: float, resp_rate: float) -> float:
    """
    ROX index = (SpO2 / FiO2) / respiratory rate.
    SpO2 in %, FiO2 as fraction 0-1, RR in breaths/min.
    On high-flow nasal oxygen, ≥ 4.88 predicts HFNC success; < 3.85 high risk of intubation.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100")
    if resp_rate <= 0:
        raise ValueError("Respiratory rate must be positive")
    return round((spo2 / fio2) / resp_rate, 2)


def sf_ratio(spo2: float, fio2: float) -> float:
    """
    S/F ratio = SpO2 / FiO2 (SpO2 in %, FiO2 as fraction 0-1).
    Non-invasive surrogate for P/F (Rice 2007): S/F 235 ≈ P/F 200, S/F 315 ≈ P/F 300.
    Only reliable when SpO2 ≤ 97% (flat top of the dissociation curve).
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100")
    return round(spo2 / fio2, 1)


def driving_pressure(plateau: float, peep: float) -> float:
    """
    Driving pressure (ΔP) = plateau pressure − PEEP (cmH2O).
    In ARDS, ΔP ≥ 15 cmH2O is associated with increased mortality.
    """
    if peep < 0:
        raise ValueError("PEEP must be non-negative")
    if plateau < peep:
        raise ValueError("Plateau pressure must be at least PEEP")
    return round(plateau - peep, 1)


def static_compliance(tidal_volume: float, plateau: float, peep: float) -> float:
    """
    Static respiratory system compliance (mL/cmH2O) = Vt / (Pplat − PEEP).
    tidal_volume in mL, pressures in cmH2O. Normal ≈ 50–100 mL/cmH2O; < 40 suggests stiff lungs (ARDS).
    """
    if tidal_volume <= 0:
        raise ValueError("Tidal volume must be positive")
    if peep < 0:
        raise ValueError("PEEP must be non-negative")
    if plateau <= peep:
        raise ValueError("Plateau pressure must exceed PEEP")
    return round(tidal_volume / (plateau - peep), 1)


def oxygenation_index(fio2: float, mean_airway_pressure: float, pao2: float) -> float:
    """
    Oxygenation index (OI) = (FiO2 × mean airway pressure × 100) / PaO2.
    FiO2 as fraction 0-1, mean airway pressure in cmH2O, PaO2 in mmHg.
    Higher OI = worse oxygenation; > 25 severe hypoxaemic respiratory failure.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if mean_airway_pressure < 0:
        raise ValueError("Mean airway pressure must be non-negative")
    if pao2 <= 0:
        raise ValueError("PaO2 must be positive")
    return round(fio2 * mean_airway_pressure * 100 / pao2, 1)


def oxygen_saturation_index(fio2: float, mean_airway_pressure: float, spo2: float) -> float:
    """
    Oxygen saturation index (OSI) = (FiO2 × mean airway pressure × 100) / SpO2.
    FiO2 as fraction 0-1, mean airway pressure in cmH2O, SpO2 in % (0-100).
    Non-invasive OI surrogate (PALICC 2015): 5–7.5 mild, 7.5–12.3 moderate, ≥ 12.3 severe PARDS.
    Only reliable when SpO2 ≤ 97%.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if mean_airway_pressure < 0:
        raise ValueError("Mean airway pressure must be non-negative")
    if not (0 < spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100")
    return round(fio2 * mean_airway_pressure * 100 / spo2, 1)


def mechanical_power(
    resp_rate: float, tidal_volume: float, peak: float, plateau: float, peep: float
) -> float:
    """
    Mechanical power (simplified Gattinoni), J/min =
    0.098 × RR × Vt(L) × (Ppeak − ½ × (Pplat − PEEP)).
    tidal_volume in mL, pressures in cmH2O. > 17 J/min associated with higher ARDS mortality.
    """
    if resp_rate <= 0:
        raise ValueError("Respiratory rate must be positive")
    if tidal_volume <= 0:
        raise ValueError("Tidal volume must be positive")
    if peep < 0:
        raise ValueError("PEEP must be non-negative")
    if plateau < peep:
        raise ValueError("Plateau pressure must be at least PEEP")
    if peak < plateau:
        raise ValueError("Peak pressure must be at least plateau pressure")
    return round(0.098 * resp_rate * tidal_volume / 1000 * (peak - (plateau - peep) / 2), 1)


def fractional_excretion_sodium(
    urine_sodium: float, plasma_sodium: float, urine_creatinine: float, plasma_creatinine: float
) -> float:
    """
    FENa (%) = (U_Na × P_Cr) / (P_Na × U_Cr) × 100.
    Sodium in mEq/L, creatinine in mg/dL (same units for urine and plasma).
    < 1% suggests prerenal AKI; > 2% suggests intrinsic renal (ATN). Unreliable on diuretics.
    """
    if urine_sodium < 0:
        raise ValueError("Urine sodium must be non-negative")
    if plasma_sodium <= 0:
        raise ValueError("Plasma sodium must be positive")
    if urine_creatinine <= 0 or plasma_creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    return round(urine_sodium * plasma_creatinine / (plasma_sodium * urine_creatinine) * 100, 2)


def fractional_excretion_urea(
    urine_urea: float, plasma_urea: float, urine_creatinine: float, plasma_creatinine: float
) -> float:
    """
    FEUrea (%) = (U_urea × P_Cr) / (P_urea × U_Cr) × 100.
    Urea (BUN) in mg/dL, creatinine in mg/dL (same units for urine and plasma).
    < 35% suggests prerenal AKI; > 50% suggests intrinsic renal (ATN). Useful on diuretics.
    """
    if urine_urea < 0:
        raise ValueError("Urine urea must be non-negative")
    if plasma_urea <= 0:
        raise ValueError("Plasma urea must be positive")
    if urine_creatinine <= 0 or plasma_creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    return round(urine_urea * plasma_creatinine / (plasma_urea * urine_creatinine) * 100, 1)


def qtc_bazett(qt_ms: float, heart_rate: float) -> float:
    """
    Corrected QT interval (Bazett) = QT / √(RR), RR = 60 / HR in seconds.
    qt_ms in milliseconds, heart_rate in bpm, result in ms.
    > 450 ms (M) / > 470 ms (F) prolonged; > 500 ms high risk of torsades de pointes.
    """
    if qt_ms <= 0:
        raise ValueError("QT interval must be positive")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(qt_ms / (60 / heart_rate) ** 0.5, 1)


def qtc_fridericia(qt_ms: float, heart_rate: float) -> float:
    """
    Corrected QT interval (Fridericia) = QT / ∛(RR), RR = 60 / HR in seconds.
    qt_ms in milliseconds, heart_rate in bpm, result in ms.
    More accurate than Bazett at heart rates outside 60–100 bpm.
    """
    if qt_ms <= 0:
        raise ValueError("QT interval must be positive")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(qt_ms / (60 / heart_rate) ** (1 / 3), 1)


def qtc_framingham(qt_ms: float, heart_rate: float) -> float:
    """
    Corrected QT interval (Framingham, Sagie 1992) = QT + 154 × (1 − RR), RR = 60 / HR in seconds.
    qt_ms in milliseconds, heart_rate in bpm, result in ms.
    Linear correction; less over-correction than Bazett at high heart rates.
    """
    if qt_ms <= 0:
        raise ValueError("QT interval must be positive")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(qt_ms + 154 * (1 - 60 / heart_rate), 1)


def rapid_shallow_breathing_index(resp_rate: float, tidal_volume: float) -> float:
    """
    Rapid shallow breathing index (Yang–Tobin) = RR / Vt(L), breaths/min/L.
    tidal_volume in mL during a spontaneous breathing trial.
    < 105 predicts successful weaning from mechanical ventilation.
    """
    if resp_rate < 0:
        raise ValueError("Respiratory rate must be non-negative")
    if tidal_volume <= 0:
        raise ValueError("Tidal volume must be positive")
    return round(resp_rate / (tidal_volume / 1000), 1)


def ventilatory_ratio(minute_ventilation: float, paco2: float, pbw: float) -> float:
    """
    Ventilatory ratio (Sinha) = (VE × PaCO2) / (PBW × 100 × 37.5).
    minute_ventilation in mL/min, PaCO2 in mmHg, predicted body weight in kg.
    Bedside surrogate of dead-space fraction: normal ≈ 1; > 2 associated with higher ARDS mortality.
    """
    if minute_ventilation <= 0:
        raise ValueError("Minute ventilation must be positive")
    if paco2 <= 0:
        raise ValueError("PaCO2 must be positive")
    if pbw <= 0:
        raise ValueError("Predicted body weight must be positive")
    return round(minute_ventilation * paco2 / (pbw * 100 * 37.5), 2)


def target_respiratory_rate(current_rr: float, current_paco2: float, target_paco2: float) -> float:
    """
    Ventilator rate needed to reach a target PaCO2 (breaths/min) = current RR × current PaCO2 / target PaCO2.
    Assumes constant tidal volume, dead space and CO2 production (alveolar ventilation ∝ 1 / PaCO2).
    Rates > 35 breaths/min risk dynamic hyperinflation (auto-PEEP); in ARDS accept permissive
    hypercapnia (pH ≥ 7.20–7.25) rather than raising Vt above 6–8 mL/kg PBW.
    """
    if current_rr <= 0:
        raise ValueError("Respiratory rate must be positive")
    if current_paco2 <= 0 or target_paco2 <= 0:
        raise ValueError("PaCO2 values must be positive")
    return round(current_rr * current_paco2 / target_paco2, 1)


def dead_space_fraction(paco2: float, peco2: float) -> float:
    """
    Physiological dead space fraction (Enghoff modification of Bohr) =
    (PaCO2 − PECO2) / PaCO2, with PECO2 = mixed expired CO2 (mmHg).
    Normal ≈ 0.2–0.3; ≥ 0.6 in early ARDS associated with higher mortality (Nuckton 2002).
    """
    if paco2 <= 0:
        raise ValueError("PaCO2 must be positive")
    if peco2 < 0:
        raise ValueError("Mixed expired CO2 must be non-negative")
    if peco2 > paco2:
        raise ValueError("Mixed expired CO2 cannot exceed PaCO2")
    return round((paco2 - peco2) / paco2, 2)


def arterial_oxygen_content(hemoglobin: float, sao2: float, pao2: float) -> float:
    """
    Arterial oxygen content (CaO2, mL O2/dL) = 1.34 × Hb × SaO2 + 0.003 × PaO2.
    hemoglobin in g/dL, SaO2 in % (0-100), PaO2 in mmHg. Normal ≈ 16–22 mL/dL.
    """
    if hemoglobin < 0:
        raise ValueError("Haemoglobin must be non-negative")
    if not (0 <= sao2 <= 100):
        raise ValueError("SaO2 must be between 0 and 100")
    if pao2 < 0:
        raise ValueError("PaO2 must be non-negative")
    return round(1.34 * hemoglobin * sao2 / 100 + 0.003 * pao2, 1)


def oxygen_delivery(cardiac_output: float, cao2: float) -> float:
    """
    Systemic oxygen delivery (DO2, mL O2/min) = CO × CaO2 × 10.
    cardiac_output in L/min, cao2 in mL O2/dL (×10 converts dL to L).
    Normal ≈ 900–1100 mL/min at rest.
    """
    if cardiac_output < 0:
        raise ValueError("Cardiac output must be non-negative")
    if cao2 < 0:
        raise ValueError("CaO2 must be non-negative")
    return round(cardiac_output * cao2 * 10, 1)


def oxygen_extraction_ratio(sao2: float, svo2: float) -> float:
    """
    Oxygen extraction ratio (O2ER, %) ≈ (SaO2 − SvO2) / SaO2 × 100.
    SaO2 and SvO2 (mixed or central venous) in % (0-100); dissolved O2 neglected.
    Normal ≈ 20–30%; > 40% suggests O2 delivery inadequate for demand.
    """
    if not (0 < sao2 <= 100):
        raise ValueError("SaO2 must be between 0 and 100")
    if not (0 <= svo2 <= 100):
        raise ValueError("SvO2 must be between 0 and 100")
    if svo2 > sao2:
        raise ValueError("SvO2 cannot exceed SaO2")
    return round((sao2 - svo2) / sao2 * 100, 1)


def venous_arterial_co2_gap(pcvco2: float, paco2: float) -> float:
    """
    Venous-to-arterial CO2 gap (Pv-aCO2, "delta PCO2", mmHg) = central venous PCO2 − arterial PCO2.
    Inversely related to cardiac output (Fick principle applied to CO2).
    Normal ≤ 6 mmHg; > 6 mmHg suggests inadequate flow even when ScvO2 ≥ 70%.
    Paired samples should be drawn simultaneously (ScvO2 from a CVC tip near the RA).
    """
    if pcvco2 <= 0 or paco2 <= 0:
        raise ValueError("PCO2 values must be positive")
    return round(pcvco2 - paco2, 1)


def oxygen_consumption(cardiac_output: float, cao2: float, cvo2: float) -> float:
    """
    Oxygen consumption by reverse Fick (VO2, mL O2/min) = CO × (CaO2 − CvO2) × 10.
    cardiac_output in L/min, cao2/cvo2 in mL O2/dL (×10 converts dL to L).
    Normal ≈ 200–250 mL/min (≈ 110–160 mL/min/m²) at rest.
    """
    if cardiac_output < 0:
        raise ValueError("Cardiac output must be non-negative")
    if cao2 < 0 or cvo2 < 0:
        raise ValueError("O2 content must be non-negative")
    if cvo2 > cao2:
        raise ValueError("CvO2 cannot exceed CaO2")
    return round(cardiac_output * (cao2 - cvo2) * 10, 1)


def fick_cardiac_output(vo2: float, cao2: float, cvo2: float) -> float:
    """
    Direct Fick cardiac output (L/min) = VO2 / ((CaO2 − CvO2) × 10).
    vo2 in mL O2/min (measured, or assumed ≈ 125 mL/min/m² × BSA), cao2/cvo2 in mL O2/dL.
    Inverse of oxygen_consumption(); normal resting CO ≈ 4–8 L/min.
    """
    if vo2 <= 0:
        raise ValueError("VO2 must be positive")
    if cao2 < 0 or cvo2 < 0:
        raise ValueError("O2 content must be non-negative")
    if cvo2 >= cao2:
        raise ValueError("CvO2 must be less than CaO2")
    return round(vo2 / ((cao2 - cvo2) * 10), 2)


def shunt_fraction(cco2: float, cao2: float, cvo2: float) -> float:
    """
    Pulmonary shunt fraction (Qs/Qt, %) = (CcO2 − CaO2) / (CcO2 − CvO2) × 100 (Berggren shunt equation).
    cco2 = end-capillary O2 content (from alveolar PAO2, SaO2 ≈ 100%), cao2 arterial, cvo2 mixed venous,
    all in mL O2/dL. Normal < 5%; 10–20% moderate, > 30% severe (often refractory to FiO2 alone).
    Most accurate on FiO2 1.0; at lower FiO2 it measures venous admixture (shunt + V/Q mismatch).
    """
    if min(cco2, cao2, cvo2) < 0:
        raise ValueError("O2 content must be non-negative")
    if cao2 > cco2:
        raise ValueError("CaO2 cannot exceed end-capillary CcO2")
    if cvo2 >= cco2:
        raise ValueError("CvO2 must be less than end-capillary CcO2")
    return round((cco2 - cao2) / (cco2 - cvo2) * 100, 1)


def cardiac_index(cardiac_output: float, height_cm: float, weight_kg: float) -> float:
    """
    Cardiac index (L/min/m²) = CO / BSA, BSA by Mosteller = √(height_cm × weight_kg / 3600).
    Normal ≈ 2.5–4.0 L/min/m²; < 2.2 with hypoperfusion suggests cardiogenic shock.
    """
    if cardiac_output < 0:
        raise ValueError("Cardiac output must be non-negative")
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Height and weight must be positive")
    return round(cardiac_output / (height_cm * weight_kg / 3600) ** 0.5, 2)


def systemic_vascular_resistance(map_mmhg: float, cvp: float, cardiac_output: float) -> float:
    """
    Systemic vascular resistance (SVR, dyn·s/cm⁵) = 80 × (MAP − CVP) / CO.
    Pressures in mmHg, cardiac_output in L/min. Normal ≈ 800–1200 dyn·s/cm⁵;
    low in vasodilatory (septic) shock, high in cardiogenic / hypovolaemic shock.
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if cvp < 0:
        raise ValueError("CVP must be non-negative")
    if map_mmhg < cvp:
        raise ValueError("MAP must be at least CVP")
    return round(80 * (map_mmhg - cvp) / cardiac_output)


def pulmonary_vascular_resistance(mpap: float, pawp: float, cardiac_output: float) -> float:
    """
    Pulmonary vascular resistance (PVR, Wood units) = (mPAP − PAWP) / CO.
    Pressures in mmHg, cardiac_output in L/min; × 80 converts to dyn·s/cm⁵.
    Normal < 2 WU; > 2 WU with mPAP > 20 mmHg defines pre-capillary pulmonary hypertension (ESC/ERS 2022).
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if pawp < 0:
        raise ValueError("PAWP must be non-negative")
    if mpap < pawp:
        raise ValueError("Mean PA pressure must be at least PAWP")
    return round((mpap - pawp) / cardiac_output, 2)


def cardiac_power_output(map_mmhg: float, cardiac_output: float) -> float:
    """
    Cardiac power output (CPO, W) = MAP × CO / 451.
    map_mmhg in mmHg, cardiac_output in L/min (451 converts mmHg·L/min to watts).
    Normal ≈ 1 W at rest; < 0.6 W is the strongest haemodynamic predictor of
    in-hospital mortality in cardiogenic shock (Fincke 2004, SHOCK trial).
    """
    if map_mmhg < 0:
        raise ValueError("MAP must be non-negative")
    if cardiac_output < 0:
        raise ValueError("Cardiac output must be non-negative")
    return round(map_mmhg * cardiac_output / 451, 2)


def stroke_volume(cardiac_output: float, heart_rate: float) -> float:
    """
    Stroke volume (SV, mL/beat) = CO × 1000 / HR.
    cardiac_output in L/min, heart_rate in beats/min.
    Normal ≈ 60–100 mL/beat; low SV with tachycardia suggests compensated low output.
    """
    if cardiac_output < 0:
        raise ValueError("Cardiac output must be non-negative")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(cardiac_output * 1000 / heart_rate, 1)


def pulse_pressure_variation(pp_max: float, pp_min: float) -> float:
    """
    Pulse pressure variation (PPV, %) = (PPmax − PPmin) / ((PPmax + PPmin) / 2) × 100.
    PPmax / PPmin = largest / smallest pulse pressure (mmHg) over one respiratory cycle.
    > 13% predicts fluid responsiveness; 9–13% grey zone (Cannesson 2011).
    Valid only with controlled ventilation, Vt ≥ 8 mL/kg, sinus rhythm, closed chest.
    """
    if pp_min <= 0:
        raise ValueError("Minimum pulse pressure must be positive")
    if pp_max < pp_min:
        raise ValueError("Maximum pulse pressure must be at least minimum")
    return round((pp_max - pp_min) / ((pp_max + pp_min) / 2) * 100, 1)


def lactate_clearance(initial_lactate: float, repeat_lactate: float) -> float:
    """
    Lactate clearance (%) = (initial lactate − repeat lactate) / initial lactate × 100.
    Lactate in mmol/L; repeat typically 2–6 h after resuscitation begins.
    ≥ 10% associated with improved survival in septic shock (Nguyen 2004, Jones 2010);
    negative value = rising lactate.
    """
    if initial_lactate <= 0:
        raise ValueError("Initial lactate must be positive")
    if repeat_lactate < 0:
        raise ValueError("Repeat lactate must be non-negative")
    return round((initial_lactate - repeat_lactate) / initial_lactate * 100, 1)


def bicarbonate_deficit(bicarbonate: float, weight: float, target: float = 24) -> float:
    """
    Bicarbonate deficit (mEq) = 0.5 × weight × (target HCO3 − measured HCO3).
    weight in kg, bicarbonate in mEq/L; 0.5 L/kg = apparent HCO3 space (rises in severe acidosis).
    Typically replace only half the deficit initially and recheck blood gas.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if bicarbonate < 0 or target <= 0:
        raise ValueError("Bicarbonate must be non-negative")
    return round(0.5 * weight * (target - bicarbonate), 1)


def urine_output_rate(volume_ml: float, weight: float, hours: float) -> float:
    """
    Urine output rate (mL/kg/h) = urine volume / (weight × hours).
    volume in mL, weight in kg, collection period in hours.
    KDIGO AKI: < 0.5 mL/kg/h for 6–12 h stage 1, ≥ 12 h stage 2; < 0.3 for ≥ 24 h or anuria ≥ 12 h stage 3.
    """
    if volume_ml < 0:
        raise ValueError("Urine volume must be non-negative")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if hours <= 0:
        raise ValueError("Collection period must be positive")
    return round(volume_ml / (weight * hours), 2)


def strong_ion_difference(
    sodium: float, potassium: float, chloride: float,
    ionised_calcium: float = 0, magnesium: float = 0, lactate: float = 0,
) -> float:
    """
    Apparent strong ion difference (SIDa, Stewart) =
    Na + K + 2 × iCa + 2 × Mg − Cl − lactate (mEq/L).
    Na/K/Cl in mEq/L; ionised calcium, magnesium and lactate in mmol/L (divalent ×2).
    Normal ≈ 40–44 mEq/L; low SIDa = strong-ion (e.g. hyperchloraemic) metabolic acidosis.
    """
    if min(sodium, potassium, chloride, ionised_calcium, magnesium, lactate) < 0:
        raise ValueError("Electrolytes must be non-negative")
    sid = sodium + potassium + 2 * ionised_calcium + 2 * magnesium - chloride - lactate
    return round(sid, 1)


def strong_ion_gap(
    sida: float, bicarbonate: float, albumin: float, phosphate: float, ph: float
) -> float:
    """
    Strong ion gap (SIG, Stewart / Figge–Fencl) = SIDa − SIDe (mEq/L).
    SIDe = HCO3 + albumin(g/L) × (0.123 × pH − 0.631) + phosphate(mmol/L) × (0.309 × pH − 0.469).
    albumin in g/dL (×10 → g/L), phosphate in mmol/L, HCO3 in mEq/L.
    Normal ≈ 0–2 mEq/L; > 2 suggests unmeasured anions (e.g. ketones, toxins), independent of albumin.
    """
    if bicarbonate < 0 or albumin < 0 or phosphate < 0:
        raise ValueError("Bicarbonate, albumin and phosphate must be non-negative")
    if not (6.5 <= ph <= 8.0):
        raise ValueError("pH must be between 6.5 and 8.0")
    side = bicarbonate + albumin * 10 * (0.123 * ph - 0.631) + phosphate * (0.309 * ph - 0.469)
    return round(sida - side, 1)


def urine_anion_gap(urine_sodium: float, urine_potassium: float, urine_chloride: float) -> float:
    """
    Urine anion gap (UAG, mEq/L) = urine Na + urine K − urine Cl.
    Indirect marker of urinary NH4+ excretion in normal anion gap metabolic acidosis:
    negative (≈ −20 to −50) suggests appropriate NH4+ excretion (GI bicarbonate loss);
    positive suggests impaired renal acidification (distal RTA). Unreliable if urine Na < 20.
    """
    if min(urine_sodium, urine_potassium, urine_chloride) < 0:
        raise ValueError("Urine electrolytes must be non-negative")
    return round(urine_sodium + urine_potassium - urine_chloride, 1)


def urine_osmolal_gap(
    urine_osmolality: float, urine_sodium: float, urine_potassium: float,
    urine_urea: float, urine_glucose: float = 0,
) -> float:
    """
    Urine osmolal gap (UOG, mOsm/kg) = measured U_osm − (2 × (U_Na + U_K) + U_urea / 2.8 + U_glucose / 18).
    Electrolytes in mEq/L, urine urea nitrogen and glucose in mg/dL.
    Estimated urine NH4+ ≈ UOG / 2. In NAGMA, UOG < 100 suggests impaired NH4+ excretion (RTA);
    > 150 appropriate renal response (GI loss). More reliable than urine anion gap with unmeasured anions.
    """
    if urine_osmolality <= 0:
        raise ValueError("Urine osmolality must be positive")
    if min(urine_sodium, urine_potassium, urine_urea, urine_glucose) < 0:
        raise ValueError("Urine solutes must be non-negative")
    calc = 2 * (urine_sodium + urine_potassium) + urine_urea / 2.8 + urine_glucose / 18
    return round(urine_osmolality - calc, 1)


def transtubular_potassium_gradient(
    urine_potassium: float, plasma_potassium: float,
    urine_osmolality: float, plasma_osmolality: float,
) -> float:
    """
    Transtubular potassium gradient (TTKG) = (U_K / P_K) / (U_osm / P_osm).
    Potassium in mEq/L, osmolality in mOsm/kg. Estimates cortical collecting duct K+ secretion.
    Hypokalaemia: < 3 appropriate renal conservation (extrarenal loss), > 7 renal K+ wasting.
    Hyperkalaemia: < 7 suggests hypoaldosteronism / impaired secretion.
    Valid only when U_osm > P_osm and urine Na > 25 mEq/L.
    """
    if urine_potassium < 0:
        raise ValueError("Urine potassium must be non-negative")
    if plasma_potassium <= 0:
        raise ValueError("Plasma potassium must be positive")
    if urine_osmolality <= 0 or plasma_osmolality <= 0:
        raise ValueError("Osmolality must be positive")
    return round((urine_potassium / plasma_potassium) / (urine_osmolality / plasma_osmolality), 1)


def electrolyte_free_water_clearance(
    urine_volume: float, urine_sodium: float, urine_potassium: float, plasma_sodium: float,
) -> float:
    """
    Electrolyte-free water clearance (EFWC, L) = V × (1 − (U_Na + U_K) / P_Na).
    urine_volume in L (over the collection period, typically 24 h), electrolytes in mEq/L.
    Positive = net free water loss (raises serum Na); negative = free water retention (lowers serum Na).
    Better than classic free water clearance (osmolality-based) for predicting sodium trajectory.
    """
    if urine_volume < 0:
        raise ValueError("Urine volume must be non-negative")
    if urine_sodium < 0 or urine_potassium < 0:
        raise ValueError("Urine electrolytes must be non-negative")
    if plasma_sodium <= 0:
        raise ValueError("Plasma sodium must be positive")
    return round(urine_volume * (1 - (urine_sodium + urine_potassium) / plasma_sodium), 2)


def henderson_hydrogen(paco2: float, hco3: float) -> float:
    """
    Henderson equation: [H+] (nmol/L) = 24 × PaCO2 / HCO3.
    PaCO2 in mmHg, HCO3 in mEq/L. Normal ≈ 40 nmol/L (pH 7.40).
    Used to check ABG internal consistency: compare with measured [H+] = 10^(9 − pH);
    a discrepancy > ~10% suggests a transcription or analyser error.
    """
    if paco2 <= 0:
        raise ValueError("PaCO2 must be positive")
    if hco3 <= 0:
        raise ValueError("Bicarbonate must be positive")
    return round(24 * paco2 / hco3, 1)


def parkland_formula(weight: float, tbsa_percent: float) -> float:
    """
    Parkland formula: 24-h crystalloid (Ringer's lactate) requirement (mL) = 4 × weight × %TBSA.
    weight in kg, %TBSA = total body surface area of partial/full-thickness burns (0-100).
    Give half in the first 8 h from time of burn, the remainder over the next 16 h;
    titrate to urine output 0.5 mL/kg/h (adults). Typically used for burns ≥ 20% TBSA.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if not (0 <= tbsa_percent <= 100):
        raise ValueError("TBSA must be between 0 and 100%")
    return round(4 * weight * tbsa_percent, 1)


def maintenance_fluid_rate(weight: float) -> float:
    """
    Holliday–Segar "4-2-1" maintenance fluid rate (mL/h):
    4 mL/kg/h for the first 10 kg, + 2 mL/kg/h for the next 10 kg, + 1 mL/kg/h above 20 kg.
    weight in kg. Equivalent to 100/50/20 mL/kg/day; adults are commonly capped near
    25–30 mL/kg/day — ICU maintenance needs are often lower (fluid creep, SIADH risk).
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    rate = 4 * min(weight, 10) + 2 * min(max(weight - 10, 0), 10) + max(weight - 20, 0)
    return round(rate, 1)


def nitrogen_balance(protein_intake: float, urine_urea_nitrogen: float, insensible: float = 4) -> float:
    """
    Nitrogen balance (g N/24 h) = protein intake / 6.25 − (24-h urine urea nitrogen + insensible losses).
    protein_intake in g/24 h (enteral + parenteral), UUN in g/24 h; insensible (faecal, skin,
    non-urea urinary) losses ≈ 4 g/day. Positive = anabolic; negative = net protein catabolism.
    Unreliable in AKI / RRT (urea retention or dialytic loss) and with high-output fistulae or burns.
    """
    if protein_intake < 0:
        raise ValueError("Protein intake must be non-negative")
    if urine_urea_nitrogen < 0 or insensible < 0:
        raise ValueError("Nitrogen losses must be non-negative")
    return round(protein_intake / 6.25 - (urine_urea_nitrogen + insensible), 1)


def serum_ascites_albumin_gradient(serum_albumin: float, ascites_albumin: float) -> float:
    """
    Serum-ascites albumin gradient (SAAG, g/dL) = serum albumin − ascitic fluid albumin.
    Both albumins in g/dL, ideally drawn the same day. SAAG ≥ 1.1 g/dL indicates portal
    hypertension (cirrhosis, heart failure, Budd–Chiari) with ≈ 97% accuracy; < 1.1 suggests
    non-portal causes (peritoneal carcinomatosis, TB, pancreatitis, nephrotic syndrome).
    """
    if serum_albumin <= 0:
        raise ValueError("Serum albumin must be positive")
    if ascites_albumin < 0:
        raise ValueError("Ascitic albumin must be non-negative")
    return round(serum_albumin - ascites_albumin, 1)


def lights_criteria(
    fluid_protein: float, serum_protein: float, fluid_ldh: float, serum_ldh: float,
    ldh_uln: float = 222,
) -> tuple:
    """
    Light's criteria (1972) for pleural effusion. Returns
    (protein ratio, LDH ratio, exudate) where exudate is True if ANY of:
    fluid/serum protein > 0.5, fluid/serum LDH > 0.6, fluid LDH > 2/3 × serum LDH ULN.
    Protein in g/dL, LDH in U/L. Sensitive (~98%) but ~25% of diuresed heart-failure
    transudates are misclassified as exudates — check serum-effusion albumin gradient > 1.2.
    """
    if serum_protein <= 0 or serum_ldh <= 0 or ldh_uln <= 0:
        raise ValueError("Serum protein, serum LDH and LDH ULN must be positive")
    if fluid_protein < 0 or fluid_ldh < 0:
        raise ValueError("Pleural fluid values must be non-negative")
    protein_ratio = round(fluid_protein / serum_protein, 2)
    ldh_ratio = round(fluid_ldh / serum_ldh, 2)
    exudate = (fluid_protein / serum_protein > 0.5 or fluid_ldh / serum_ldh > 0.6
               or fluid_ldh > 2 / 3 * ldh_uln)
    return protein_ratio, ldh_ratio, exudate


def serum_effusion_albumin_gradient(serum_albumin: float, pleural_albumin: float) -> float:
    """
    Serum-effusion (pleural) albumin gradient (g/dL) = serum albumin − pleural fluid albumin.
    Both in g/dL, drawn within a few hours. Gradient > 1.2 g/dL indicates a transudate even when
    Light's criteria suggest an exudate — reclassifies most diuresed heart-failure effusions (Roth 1990).
    """
    if serum_albumin <= 0:
        raise ValueError("Serum albumin must be positive")
    if pleural_albumin < 0:
        raise ValueError("Pleural albumin must be non-negative")
    return round(serum_albumin - pleural_albumin, 1)


def allowable_blood_loss(
    weight: float, sex: str, initial_hct: float, target_hct: float
) -> float:
    """
    Maximum allowable blood loss (mL) = EBV × (Hct_initial − Hct_target) / Hct_initial.
    EBV (estimated blood volume) = weight × 70 mL/kg (male) or 65 mL/kg (female).
    weight in kg, haematocrit in % (0-100). Loss beyond this suggests transfusion threshold reached.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if not (0 < initial_hct <= 100) or not (0 <= target_hct <= 100):
        raise ValueError("Haematocrit must be between 0 and 100")
    ebv = weight * (65 if sex.lower() in ("f", "female") else 70)
    return round(ebv * (initial_hct - target_hct) / initial_hct)


def cerebral_perfusion_pressure(map_mmhg: float, icp: float) -> float:
    """
    Cerebral perfusion pressure (CPP, mmHg) = MAP − ICP.
    map_mmhg and icp in mmHg. Brain Trauma Foundation 2016: target CPP 60–70 mmHg
    and treat ICP > 22 mmHg in severe TBI; CPP < 50 mmHg risks cerebral ischaemia.
    """
    if map_mmhg < 0:
        raise ValueError("MAP must be non-negative")
    if icp < 0:
        raise ValueError("ICP must be non-negative")
    return round(map_mmhg - icp, 1)


def mean_perfusion_pressure(map_mmhg: float, cvp: float) -> float:
    """
    Mean perfusion pressure (MPP, mmHg) = MAP − CVP.
    map_mmhg and cvp in mmHg. Organ (especially renal) perfusion driving pressure;
    in septic shock MPP < 60 mmHg is associated with AKI progression (Wong 2015).
    """
    if map_mmhg < 0:
        raise ValueError("MAP must be non-negative")
    if cvp < 0:
        raise ValueError("CVP must be non-negative")
    return round(map_mmhg - cvp, 1)


def corrected_phenytoin(measured: float, albumin: float, renal_failure: bool = False) -> float:
    """
    Sheiner–Tozer albumin-corrected total phenytoin (mg/L) =
    measured / (0.2 × albumin + 0.1), or measured / (0.1 × albumin + 0.1) if CrCl < 20 mL/min.
    measured phenytoin in mg/L (= µg/mL), albumin in g/dL. Therapeutic total ≈ 10–20 mg/L.
    Tends to underestimate free fraction in critical illness; measure free phenytoin (1–2 mg/L) if available.
    """
    if measured < 0:
        raise ValueError("Phenytoin level must be non-negative")
    if albumin <= 0:
        raise ValueError("Albumin must be positive")
    factor = 0.1 if renal_failure else 0.2
    return round(measured / (factor * albumin + 0.1), 1)


def vasoactive_inotropic_score(
    dopamine: float = 0, dobutamine: float = 0, epinephrine: float = 0,
    norepinephrine: float = 0, milrinone: float = 0, vasopressin: float = 0,
) -> float:
    """
    Vasoactive-inotropic score (VIS, Gaies 2010) = dopamine + dobutamine
    + 100 × epinephrine + 100 × norepinephrine + 10 × milrinone + 10 000 × vasopressin.
    Catecholamines and milrinone in µg/kg/min, vasopressin in U/kg/min.
    Quantifies cumulative haemodynamic support; higher VIS (e.g. > 30) is associated
    with worse outcomes after cardiac surgery and in shock (Koponen 2019).
    """
    doses = (dopamine, dobutamine, epinephrine, norepinephrine, milrinone, vasopressin)
    if min(doses) < 0:
        raise ValueError("Drug doses must be non-negative")
    vis = (dopamine + dobutamine + 100 * (epinephrine + norepinephrine)
           + 10 * milrinone + 10000 * vasopressin)
    return round(vis, 1)


def ckd_epi_egfr(creatinine: float, age: float, sex: str) -> float:
    """
    eGFR (CKD-EPI 2021, race-free), mL/min/1.73 m² =
    142 × min(Scr/κ, 1)^α × max(Scr/κ, 1)^−1.200 × 0.9938^age × 1.012 (female).
    κ = 0.7 (F) / 0.9 (M); α = −0.241 (F) / −0.302 (M). creatinine in mg/dL, age in years (≥ 18).
    Assumes steady-state creatinine — unreliable in AKI, extremes of muscle mass, or on RRT.
    """
    if creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    if age < 18:
        raise ValueError("Age must be at least 18 years")
    female = sex.lower() in ("f", "female")
    kappa, alpha = (0.7, -0.241) if female else (0.9, -0.302)
    ratio = creatinine / kappa
    egfr = 142 * min(ratio, 1) ** alpha * max(ratio, 1) ** -1.2 * 0.9938 ** age
    return round(egfr * (1.012 if female else 1), 1)


def crrt_effluent_dose(
    effluent_rate: float, weight: float, predilution_rate: float = 0,
    blood_flow: float = 150, hematocrit: float = 30,
) -> float:
    """
    CRRT delivered effluent dose (mL/kg/h) = effluent rate / weight × predilution factor.
    Predilution factor = Qp / (Qp + Q_pre), plasma flow Qp = Qb × 60 × (1 − Hct/100).
    effluent and predilution replacement in mL/h, blood flow in mL/min, haematocrit in %.
    KDIGO 2012: deliver 20–25 mL/kg/h (prescribe ≈ 25–30 to allow for downtime).
    """
    if effluent_rate < 0 or predilution_rate < 0:
        raise ValueError("Flow rates must be non-negative")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if blood_flow <= 0:
        raise ValueError("Blood flow must be positive")
    if not (0 <= hematocrit < 100):
        raise ValueError("Haematocrit must be between 0 and 100")
    plasma_flow = blood_flow * 60 * (1 - hematocrit / 100)
    return round(effluent_rate / weight * plasma_flow / (plasma_flow + predilution_rate), 1)


def fluid_overload_percent(fluid_in: float, fluid_out: float, weight: float) -> float:
    """
    Fluid overload (%) = (cumulative fluid in − fluid out) / admission weight × 100 (Goldstein 2001).
    fluid in/out in L (1 L ≈ 1 kg), weight = ICU admission (baseline) weight in kg.
    ≥ 10% is associated with higher mortality in critically ill adults and children and
    is a common trigger for de-resuscitation or RRT; ≥ 20% severe.
    """
    if fluid_in < 0 or fluid_out < 0:
        raise ValueError("Fluid volumes must be non-negative")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    return round((fluid_in - fluid_out) / weight * 100, 1)


def aki_creatinine_ratio(baseline_creatinine: float, current_creatinine: float) -> float:
    """
    KDIGO AKI creatinine criterion: ratio = current serum creatinine / baseline creatinine.
    Both in mg/dL. KDIGO 2012 staging: stage 1 = 1.5–1.9 × baseline (or rise ≥ 0.3 mg/dL in 48 h);
    stage 2 = 2.0–2.9 ×; stage 3 = ≥ 3.0 ×, creatinine ≥ 4.0 mg/dL, or initiation of RRT.
    """
    if baseline_creatinine <= 0:
        raise ValueError("Baseline creatinine must be positive")
    if current_creatinine <= 0:
        raise ValueError("Current creatinine must be positive")
    return round(current_creatinine / baseline_creatinine, 2)


def sodium_correction_rate(initial_sodium: float, current_sodium: float, hours: float) -> float:
    """
    Sodium correction rate (mmol/L per 24 h) = (current Na − initial Na) / hours × 24.
    Positive = rising, negative = falling. In chronic hyponatraemia limit the rise to
    ≤ 8–10 mmol/L in 24 h (≤ 8 if high ODS risk) to avoid osmotic demyelination;
    in hypernatraemia lower by ≤ 10–12 mmol/L per 24 h (≈ 0.5 mmol/L/h).
    """
    if initial_sodium <= 0 or current_sodium <= 0:
        raise ValueError("Sodium values must be positive")
    if hours <= 0:
        raise ValueError("Elapsed hours must be positive")
    return round((current_sodium - initial_sodium) / hours * 24, 1)


def urea_reduction_ratio(pre_bun: float, post_bun: float) -> float:
    """
    Urea reduction ratio (URR, %) = (pre-dialysis BUN − post-dialysis BUN) / pre-dialysis BUN × 100.
    BUN (or urea) in any consistent unit. Intermittent haemodialysis adequacy (KDOQI):
    URR ≥ 65% (≈ Kt/V ≥ 1.2) per session is the minimum target; < 65% suggests underdialysis.
    Post-dialysis sample must be drawn after slowing blood flow to avoid recirculation error.
    """
    if pre_bun <= 0:
        raise ValueError("Pre-dialysis BUN must be positive")
    if post_bun < 0:
        raise ValueError("Post-dialysis BUN must be non-negative")
    return round((pre_bun - post_bun) / pre_bun * 100, 1)


def daugirdas_kt_v(
    pre_bun: float, post_bun: float, hours: float, uf_litres: float, post_weight: float
) -> float:
    """
    Single-pool Kt/V (Daugirdas second generation, 1993):
    spKt/V = −ln(R − 0.008 × t) + (4 − 3.5 × R) × UF / W
    R = post/pre BUN, t = session hours, UF = ultrafiltration volume (L), W = post weight (kg).
    KDOQI minimum spKt/V 1.2 per thrice-weekly session (target 1.4).
    """
    if pre_bun <= 0 or post_bun <= 0:
        raise ValueError("BUN values must be positive")
    if hours <= 0 or post_weight <= 0:
        raise ValueError("Session hours and post-dialysis weight must be positive")
    if uf_litres < 0:
        raise ValueError("Ultrafiltration volume must be non-negative")
    r = post_bun / pre_bun
    inner = r - 0.008 * hours
    if inner <= 0:
        raise ValueError("Post/pre BUN ratio too low for session length")
    return round(-math.log(inner) + (4 - 3.5 * r) * uf_litres / post_weight, 2)


def meld_na(
    bilirubin: float, inr: float, creatinine: float, sodium: float, dialysis: bool = False
) -> int:
    """
    MELD-Na (UNOS 2016). MELD(i) = 0.957 ln(Cr) + 0.378 ln(bilirubin) + 1.120 ln(INR) + 0.643,
    rounded to 0.1 then × 10. Bilirubin/INR/Cr < 1 are set to 1; Cr capped at 4.0 mg/dL
    (set to 4.0 if dialysed ≥ 2×/week or CVVHD in the past week). If MELD > 11:
    MELD-Na = MELD + 1.32 × (137 − Na) − 0.033 × MELD × (137 − Na), Na bounded 125–137.
    Bilirubin and Cr in mg/dL, Na in mmol/L. Result capped at 40.
    """
    if bilirubin <= 0 or inr <= 0 or creatinine <= 0:
        raise ValueError("Bilirubin, INR and creatinine must be positive")
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    cr = 4.0 if dialysis else min(max(creatinine, 1.0), 4.0)
    bili = max(bilirubin, 1.0)
    inr_ = max(inr, 1.0)
    meld_i = 0.957 * math.log(cr) + 0.378 * math.log(bili) + 1.120 * math.log(inr_) + 0.643
    meld = round(meld_i, 1) * 10
    if meld > 11:
        na = min(max(sodium, 125), 137)
        meld = meld + 1.32 * (137 - na) - 0.033 * meld * (137 - na)
    return min(int(round(meld)), 40)


def child_pugh(
    bilirubin: float, albumin: float, inr: float, ascites: int, encephalopathy: int
) -> int:
    """
    Child-Turcotte-Pugh score (5–15). Bilirubin mg/dL: < 2 → 1, 2–3 → 2, > 3 → 3.
    Albumin g/dL: > 3.5 → 1, 2.8–3.5 → 2, < 2.8 → 3. INR: < 1.7 → 1, 1.7–2.3 → 2, > 2.3 → 3.
    Ascites and encephalopathy graded 0 (none), 1 (mild / grade 1–2), 2 (moderate-severe /
    grade 3–4) → 1, 2, 3 points. Class A 5–6, B 7–9, C 10–15.
    """
    if bilirubin <= 0 or albumin <= 0 or inr <= 0:
        raise ValueError("Bilirubin, albumin and INR must be positive")
    if ascites not in (0, 1, 2) or encephalopathy not in (0, 1, 2):
        raise ValueError("Ascites and encephalopathy grades must be 0, 1 or 2")
    score = 1 if bilirubin < 2 else 2 if bilirubin <= 3 else 3
    score += 1 if albumin > 3.5 else 2 if albumin >= 2.8 else 3
    score += 1 if inr < 1.7 else 2 if inr <= 2.3 else 3
    return score + ascites + 1 + encephalopathy + 1


def albi_score(bilirubin: float, albumin: float) -> float:
    """
    ALBI (albumin-bilirubin) score, Johnson 2015:
    ALBI = 0.66 × log10(bilirubin µmol/L) − 0.085 × albumin (g/L).
    Inputs in mg/dL (bilirubin, × 17.1 → µmol/L) and g/dL (albumin, × 10 → g/L).
    Grade 1 ≤ −2.60, grade 2 > −2.60 to ≤ −1.39, grade 3 > −1.39.
    """
    if bilirubin <= 0 or albumin <= 0:
        raise ValueError("Bilirubin and albumin must be positive")
    return round(0.66 * math.log10(bilirubin * 17.1) - 0.085 * albumin * 10, 2)


def maddrey_discriminant_function(pt_patient: float, pt_control: float, bilirubin: float) -> float:
    """
    Maddrey discriminant function for alcoholic hepatitis:
    DF = 4.6 × (patient PT − control PT, seconds) + bilirubin (mg/dL).
    DF ≥ 32 → severe alcoholic hepatitis (consider corticosteroids).
    """
    if pt_patient <= 0 or pt_control <= 0 or bilirubin <= 0:
        raise ValueError("Prothrombin times and bilirubin must be positive")
    return round(4.6 * (pt_patient - pt_control) + bilirubin, 1)


def lille_score(
    age: float, albumin: float, bilirubin_day0: float, bilirubin_day7: float,
    creatinine: float, pt_seconds: float,
) -> float:
    """
    Lille model (Louvet 2007) for steroid response in alcoholic hepatitis:
    R = 3.19 − 0.101 × age + 0.147 × albumin (g/L) + 0.0165 × Δbilirubin (µmol/L)
        − 0.206 × renal insufficiency (Cr > 1.3 mg/dL) − 0.0065 × day-0 bilirubin (µmol/L)
        − 0.0096 × PT (s);  Lille = e^(−R) / (1 + e^(−R)).
    Δbilirubin = day-0 − day-7. Inputs in g/dL (albumin) and mg/dL (bilirubin, creatinine).
    Lille ≥ 0.45 → non-responder (consider stopping corticosteroids).
    """
    if age <= 0 or albumin <= 0 or bilirubin_day0 <= 0 or bilirubin_day7 <= 0:
        raise ValueError("Age, albumin and bilirubin values must be positive")
    if creatinine <= 0 or pt_seconds <= 0:
        raise ValueError("Creatinine and prothrombin time must be positive")
    bili0 = bilirubin_day0 * 17.1
    r = (3.19 - 0.101 * age + 0.147 * albumin * 10 + 0.0165 * (bili0 - bilirubin_day7 * 17.1)
         - 0.206 * (1 if creatinine > 1.3 else 0) - 0.0065 * bili0 - 0.0096 * pt_seconds)
    return round(math.exp(-r) / (1 + math.exp(-r)), 3)


def bisap_score(bun: float, impaired_mental_status: bool, sirs: bool, age: float, pleural_effusion: bool) -> int:
    """
    BISAP acute pancreatitis severity (Wu 2008), assessed within 24 h of presentation:
    1 point each for BUN > 25 mg/dL, Impaired mental status (GCS < 15), SIRS (>= 2 criteria),
    Age > 60 years, Pleural effusion on imaging. Score 0-5.
    In-hospital mortality ~0.1% (0), 0.4% (1), 1.6% (2), 3.6% (3), 7.4% (4), 9.5% (5);
    >= 3 marks increased risk of mortality and organ failure.
    """
    if bun < 0 or age < 0:
        raise ValueError("BUN and age must be non-negative")
    return int(bun > 25) + int(age > 60) + sum(bool(x) for x in (impaired_mental_status, sirs, pleural_effusion))


def ranson_score(
    age: float, wbc: float, glucose: float, ldh: float, ast: float,
    hct_fall: float, bun_rise: float, calcium: float, pao2: float, base_deficit: float, fluid_sequestration: float,
) -> int:
    """
    Ranson criteria for non-gallstone acute pancreatitis (Ranson 1974), 1 point each.
    On admission: age > 55 years, WBC > 16 x10^9/L, glucose > 200 mg/dL, LDH > 350 IU/L, AST > 250 IU/L.
    Within 48 h: haematocrit fall > 10 percentage points, BUN rise > 5 mg/dL, calcium < 8 mg/dL,
    PaO2 < 60 mmHg, base deficit > 4 mEq/L, fluid sequestration > 6 L. Score 0-11.
    Mortality ~0-3% (0-2), ~15% (3-4), ~40% (5-6), ~100% (>= 7); >= 3 marks severe pancreatitis.
    """
    if min(age, wbc, glucose, ldh, ast, calcium, pao2) < 0:
        raise ValueError("Age, WBC, glucose, LDH, AST, calcium and PaO2 must be non-negative")
    admission = (age > 55, wbc > 16, glucose > 200, ldh > 350, ast > 250)
    at_48h = (hct_fall > 10, bun_rise > 5, calcium < 8, pao2 < 60, base_deficit > 4, fluid_sequestration > 6)
    return sum(admission) + sum(at_48h)


def glasgow_imrie_score(
    pao2: float, age: float, wbc: float, calcium: float, bun: float, ldh: float, albumin: float, glucose: float,
) -> int:
    """
    Modified Glasgow (Imrie) severity score for acute pancreatitis (Blamey 1984), worst values within 48 h,
    1 point each (PANCREAS mnemonic): PaO2 < 60 mmHg, age > 55 years, WBC > 15 x10^9/L,
    calcium < 8 mg/dL, BUN > 45 mg/dL (urea > 16 mmol/L), LDH > 600 IU/L, albumin < 3.2 g/dL,
    glucose > 180 mg/dL. Score 0-8; >= 3 predicts severe pancreatitis.
    """
    if min(pao2, age, wbc, calcium, bun, ldh, albumin, glucose) < 0:
        raise ValueError("All Glasgow-Imrie inputs must be non-negative")
    return sum((pao2 < 60, age > 55, wbc > 15, calcium < 8, bun > 45, ldh > 600, albumin < 3.2, glucose > 180))


def balthazar_ctsi(grade: str, necrosis_percent: float) -> int:
    """
    Balthazar CT severity index for acute pancreatitis (Balthazar 1990).
    CT grade: A normal pancreas 0, B focal/diffuse enlargement 1, C pancreatic + peripancreatic
    inflammation 2, D single peripancreatic fluid collection 3, E >= 2 collections and/or gas 4.
    Necrosis: none 0, <= 30% 2, > 30-50% 4, > 50% 6. Index 0-10;
    0-3 mild, 4-6 moderate, 7-10 severe (mortality ~3%, ~6%, ~17%; complications ~8%, ~35%, ~92%).
    """
    grades = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4}
    g = str(grade).strip().upper()
    if g not in grades:
        raise ValueError("CT grade must be A, B, C, D or E")
    if not (0 <= necrosis_percent <= 100):
        raise ValueError("Necrosis must be between 0 and 100%")
    if necrosis_percent == 0:
        necrosis = 0
    elif necrosis_percent <= 30:
        necrosis = 2
    elif necrosis_percent <= 50:
        necrosis = 4
    else:
        necrosis = 6
    return grades[g] + necrosis


def modified_ctsi(inflammation: int, necrosis_percent: float, extrapancreatic: bool) -> int:
    """
    Modified CT severity index for acute pancreatitis (Mortele 2004).
    Pancreatic inflammation: 0 normal pancreas, 2 intrinsic pancreatic abnormality with or without
    peripancreatic fat stranding, 4 pancreatic/peripancreatic fluid collection or peripancreatic fat necrosis.
    Necrosis: none 0, <= 30% 2, > 30% 4. Extrapancreatic complications (pleural effusion, ascites,
    vascular, parenchymal or GI tract involvement) 2. Index 0-10; 0-2 mild, 4-6 moderate, 8-10 severe.
    """
    if inflammation not in (0, 2, 4):
        raise ValueError("Inflammation points must be 0, 2 or 4")
    if not (0 <= necrosis_percent <= 100):
        raise ValueError("Necrosis must be between 0 and 100%")
    necrosis = 0 if necrosis_percent == 0 else 2 if necrosis_percent <= 30 else 4
    return inflammation + necrosis + 2 * int(bool(extrapancreatic))


def haps_score(peritonism: bool, hematocrit: float, sex: str, creatinine: float) -> bool:
    """
    Harmless Acute Pancreatitis Score (Lankisch 2009), assessed within 30 min of admission.
    Harmless course predicted only if ALL: no rebound tenderness or guarding, normal haematocrit
    (< 43% men, < 39.6% women) and normal creatinine (< 2 mg/dL). Returns True when harmless.
    """
    sex = str(sex).lower()
    if sex not in ("male", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    if not (0 < hematocrit <= 100):
        raise ValueError("Haematocrit must be between 0 and 100%")
    if creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    hct_limit = 43.0 if sex == "male" else 39.6
    return (not peritonism) and hematocrit < hct_limit and creatinine < 2.0


def glasgow_blatchford_score(
    bun: float, hemoglobin: float, sex: str, systolic: float, heart_rate: float,
    melena: bool, syncope: bool, hepatic_disease: bool, cardiac_failure: bool,
) -> int:
    """
    Glasgow-Blatchford upper GI bleeding score (Blatchford 2000), BUN in mg/dL, Hb in g/dL:
    BUN 18.2-22.3 2, 22.4-27.9 3, 28-70 4, > 70 6;
    Hb men 12-12.9 1, 10-11.9 3, < 10 6; women 10-11.9 1, < 10 6;
    SBP 100-109 1, 90-99 2, < 90 3; HR >= 100 1; melaena 1; syncope 2;
    hepatic disease 2; cardiac failure 2. Score 0-23.
    <= 1 very low risk (consider outpatient management); >= 7 high risk of needing intervention.
    """
    if bun < 0 or hemoglobin < 0 or systolic < 0 or heart_rate < 0:
        raise ValueError("BUN, haemoglobin, SBP and HR must be non-negative")
    male = sex.lower() in ("m", "male")
    if not male and sex.lower() not in ("f", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    score = 6 if bun > 70 else 4 if bun >= 28 else 3 if bun >= 22.4 else 2 if bun >= 18.2 else 0
    if male:
        score += 6 if hemoglobin < 10 else 3 if hemoglobin < 12 else 1 if hemoglobin < 13 else 0
    else:
        score += 6 if hemoglobin < 10 else 1 if hemoglobin < 12 else 0
    score += 3 if systolic < 90 else 2 if systolic < 100 else 1 if systolic < 110 else 0
    score += int(heart_rate >= 100) + int(bool(melena)) + 2 * sum(bool(x) for x in (syncope, hepatic_disease, cardiac_failure))
    return score


def aims65_score(albumin: float, inr: float, altered_mental_status: bool, systolic: float, age: float) -> int:
    """
    AIMS65 upper GI bleeding in-hospital mortality score (Saltzman 2011):
    1 point each for Albumin < 3.0 g/dL, INR > 1.5, altered Mental status,
    Systolic BP <= 90 mmHg, age >= 65 years. Score 0-5.
    In-hospital mortality ~0.3% (0), 1.2% (1), 5.3% (2), 10.3% (3), 16.5% (4), 24.5% (5);
    >= 2 marks high risk.
    """
    if albumin < 0 or inr < 0 or systolic < 0 or age < 0:
        raise ValueError("Albumin, INR, SBP and age must be non-negative")
    return int(albumin < 3.0) + int(inr > 1.5) + int(bool(altered_mental_status)) + int(systolic <= 90) + int(age >= 65)


def clinical_rockall_score(age: float, heart_rate: float, systolic: float, comorbidity: int) -> int:
    """
    Pre-endoscopy (clinical) Rockall score for upper GI bleeding (Rockall 1996):
    age < 60 0, 60-79 1, >= 80 2;
    shock: none (HR < 100 and SBP >= 100) 0, tachycardia (HR >= 100, SBP >= 100) 1,
    hypotension (SBP < 100) 2;
    comorbidity: 0 none, 2 cardiac failure / ischaemic heart disease / any major,
    3 renal failure / liver failure / disseminated malignancy. Score 0-7.
    0 low risk of rebleeding and death; full Rockall adds endoscopic findings.
    """
    if age < 0 or heart_rate < 0 or systolic < 0:
        raise ValueError("Age, HR and SBP must be non-negative")
    if comorbidity not in (0, 2, 3):
        raise ValueError("Comorbidity points must be 0, 2 or 3")
    score = 2 if age >= 80 else 1 if age >= 60 else 0
    score += 2 if systolic < 100 else 1 if heart_rate >= 100 else 0
    return score + comorbidity


def full_rockall_score(
    age: float, heart_rate: float, systolic: float, comorbidity: int, diagnosis: int, stigmata: int,
) -> int:
    """
    Complete (post-endoscopy) Rockall score for upper GI bleeding (Rockall 1996):
    clinical Rockall (0-7) + endoscopic diagnosis (0 Mallory-Weiss tear / no lesion / no SRH,
    1 all other diagnoses, 2 upper GI malignancy) + major stigmata of recent haemorrhage
    (0 none or dark spot only, 2 blood in upper GI tract, adherent clot, visible or spurting vessel).
    Score 0-11. <= 2 low risk (rebleed ~4-5%, mortality ~0.1%); >= 8 high risk (mortality ~40%).
    """
    if diagnosis not in (0, 1, 2):
        raise ValueError("Diagnosis points must be 0, 1 or 2")
    if stigmata not in (0, 2):
        raise ValueError("Stigmata points must be 0 or 2")
    return clinical_rockall_score(age, heart_rate, systolic, comorbidity) + diagnosis + stigmata


def hacor_score(heart_rate: float, ph: float, gcs: int, pao2: float, fio2: float, respiratory_rate: float) -> int:
    """
    HACOR score for non-invasive ventilation failure in hypoxaemic respiratory failure (Duan 2017):
    Heart rate >= 121 1; Acidosis pH >= 7.35 0 / 7.30-7.34 2 / 7.25-7.29 3 / < 7.25 4;
    Consciousness GCS 15 0 / 13-14 2 / 11-12 5 / <= 10 10;
    Oxygenation PaO2/FiO2 >= 201 0 / 176-200 2 / 151-175 3 / 126-150 4 / 101-125 5 / <= 100 6;
    Respiratory rate <= 30 0 / 31-35 1 / 36-40 2 / 41-45 3 / >= 46 4. Score 0-25.
    > 5 after 1 h of NIV marks high risk of NIV failure (consider early intubation).
    """
    if heart_rate < 0 or respiratory_rate < 0 or pao2 < 0 or ph <= 0:
        raise ValueError("Heart rate, respiratory rate and PaO2 must be non-negative and pH positive")
    if not 0.21 <= fio2 <= 1.0:
        raise ValueError("FiO2 must be between 0.21 and 1.0")
    if int(gcs) != gcs or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3-15")
    pf = pao2 / fio2
    hr_pts = int(heart_rate >= 121)
    ph_pts = 0 if ph >= 7.35 else 2 if ph >= 7.30 else 3 if ph >= 7.25 else 4
    gcs_pts = 0 if gcs == 15 else 2 if gcs >= 13 else 5 if gcs >= 11 else 10
    pf_pts = 0 if pf >= 201 else 2 if pf >= 176 else 3 if pf >= 151 else 4 if pf >= 126 else 5 if pf > 100 else 6
    rr_pts = 0 if respiratory_rate <= 30 else 1 if respiratory_rate <= 35 else 2 if respiratory_rate <= 40 else 3 if respiratory_rate <= 45 else 4
    return hr_pts + ph_pts + gcs_pts + pf_pts + rr_pts


def murray_lis(cxr_quadrants: int, pao2: float, fio2: float, peep: float, compliance: float = None) -> float:
    """
    Murray Lung Injury Score (Murray 1988): mean of the component scores used (0-4 each):
    CXR consolidation quadrants 0-4;
    Hypoxaemia PaO2/FiO2 >= 300 0 / 225-299 1 / 175-224 2 / 100-174 3 / < 100 4;
    PEEP (cmH2O) <= 5 0 / 6-8 1 / 9-11 2 / 12-14 3 / >= 15 4;
    Static compliance (mL/cmH2O, optional) >= 80 0 / 60-79 1 / 40-59 2 / 20-39 3 / <= 19 4.
    Score 0 none, 0.1-2.5 mild-moderate lung injury, > 2.5 severe (ARDS); rounded to 2 dp.
    """
    if int(cxr_quadrants) != cxr_quadrants or not 0 <= cxr_quadrants <= 4:
        raise ValueError("CXR quadrants must be an integer 0-4")
    if pao2 < 0 or peep < 0:
        raise ValueError("PaO2 and PEEP must be non-negative")
    if not 0.21 <= fio2 <= 1.0:
        raise ValueError("FiO2 must be between 0.21 and 1.0")
    pf = pao2 / fio2
    pts = [int(cxr_quadrants),
           0 if pf >= 300 else 1 if pf >= 225 else 2 if pf >= 175 else 3 if pf >= 100 else 4,
           0 if peep <= 5 else 1 if peep <= 8 else 2 if peep <= 11 else 3 if peep <= 14 else 4]
    if compliance is not None:
        if compliance <= 0:
            raise ValueError("Compliance must be positive")
        pts.append(0 if compliance >= 80 else 1 if compliance >= 60 else 2 if compliance >= 40 else 3 if compliance >= 20 else 4)
    return round(sum(pts) / len(pts), 2)


def nutric_score(age: float, apache_ii: float, sofa: float, comorbidities: int, days_to_icu: float) -> int:
    """
    Modified NUTRIC score (Heyland 2011 / Rahman 2016, without IL-6): nutrition risk in the critically ill.
    Age < 50 0 / 50-74 1 / >= 75 2; APACHE II < 15 0 / 15-19 1 / 20-27 2 / >= 28 3;
    SOFA < 6 0 / 6-9 1 / >= 10 2; comorbidities 0-1 0 / >= 2 1; days in hospital before ICU < 1 0 / >= 1 1.
    Score 0-9: 5-9 high nutrition risk (likely to benefit from aggressive feeding), 0-4 low risk.
    """
    if int(comorbidities) != comorbidities or comorbidities < 0:
        raise ValueError("Comorbidities must be a non-negative integer")
    if min(age, apache_ii, sofa, days_to_icu) < 0:
        raise ValueError("Age, APACHE II, SOFA and days to ICU must be non-negative")
    if apache_ii > 71 or sofa > 24:
        raise ValueError("APACHE II must be 0-71 and SOFA 0-24")
    return ((0 if age < 50 else 1 if age < 75 else 2)
            + (0 if apache_ii < 15 else 1 if apache_ii < 20 else 2 if apache_ii < 28 else 3)
            + (0 if sofa < 6 else 1 if sofa < 10 else 2)
            + (1 if comorbidities >= 2 else 0)
            + (1 if days_to_icu >= 1 else 0))


def creatinine_clearance(
    age: float, weight: float, creatinine: float, sex: str
) -> float:
    """
    Cockcroft-Gault: CrCl = [(140 - age) * weight] / (72 * Cr)
    Multiply by 0.85 for female.
    weight in kg, creatinine in mg/dL.
    """
    if creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    result = ((140 - age) * weight) / (72 * creatinine)
    if sex.lower() in ("f", "female"):
        result *= 0.85
    return round(result, 1)
