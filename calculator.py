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


def glasgow_coma_scale(eye: int, verbal: int, motor: int) -> int:
    """
    Glasgow Coma Scale: total score 3–15.
    eye: 1–4 (none=1, to pain=2, to voice=3, spontaneous=4)
    verbal: 1–5 (none=1, sounds=2, words=3, confused=4, oriented=5)
    motor: 1–6 (none=1, extension=2, flexion=3, withdrawal=4, localises=5, obeys=6)
    """
    if not (1 <= eye <= 4):
        raise ValueError("Eye response must be between 1 and 4")
    if not (1 <= verbal <= 5):
        raise ValueError("Verbal response must be between 1 and 5")
    if not (1 <= motor <= 6):
        raise ValueError("Motor response must be between 1 and 6")
    return eye + verbal + motor


def corrected_sodium(measured_na: float, glucose: float) -> float:
    """
    Corrected serum sodium for hyperglycemia (Katz formula).
    corrected_Na = measured_Na + 1.6 × (glucose − 100) / 100
    glucose in mg/dL, sodium in mEq/L.
    """
    if glucose < 0:
        raise ValueError("Glucose must be non-negative")
    return round(measured_na + 1.6 * (glucose - 100) / 100, 1)


def curb65(confusion: int, urea_high: int, resp_rate: float, sbp: float, dbp: float, age: float) -> int:
    """
    CURB-65 pneumonia severity score (0–5).
    confusion/urea_high: 1=present, 0=absent.
    resp_rate >= 30, SBP < 90 or DBP <= 60, age >= 65 each score 1 point.
    """
    score = int(bool(confusion)) + int(bool(urea_high))
    score += 1 if resp_rate >= 30 else 0
    score += 1 if (sbp < 90 or dbp <= 60) else 0
    score += 1 if age >= 65 else 0
    return score


def corrected_calcium(total_ca: float, albumin: float) -> float:
    """
    Albumin-corrected calcium (Payne formula).
    corrected_Ca = total_Ca + 0.8 × (4.0 − albumin)
    calcium in mg/dL, albumin in g/dL.
    """
    if total_ca < 0:
        raise ValueError("Calcium must be non-negative")
    if albumin < 0:
        raise ValueError("Albumin must be non-negative")
    return round(total_ca + 0.8 * (4.0 - albumin), 1)


def serum_osmolality(sodium: float, glucose: float, bun: float) -> float:
    """
    Calculated serum osmolality.
    Osm = 2 × Na + glucose / 18 + BUN / 2.8
    sodium in mEq/L, glucose and BUN in mg/dL; result in mOsm/kg.
    """
    if sodium < 0 or glucose < 0 or bun < 0:
        raise ValueError("Sodium, glucose and BUN must be non-negative")
    return round(2 * sodium + glucose / 18 + bun / 2.8, 1)


def qsofa(resp_rate: float, sbp: float, altered_mentation: int) -> int:
    """
    qSOFA (quick Sepsis-related Organ Failure Assessment), score 0–3.
    1 point each: RR >= 22/min, SBP <= 100 mmHg, altered mentation (GCS < 15).
    """
    if resp_rate < 0 or sbp < 0:
        raise ValueError("Respiratory rate and SBP must be non-negative")
    score = 1 if resp_rate >= 22 else 0
    score += 1 if sbp <= 100 else 0
    score += int(bool(altered_mentation))
    return score


def shock_index(heart_rate: float, sbp: float) -> float:
    """
    Shock index = heart rate / systolic BP.
    heart rate in beats/min, SBP in mmHg. Normal ~0.5–0.7.
    """
    if heart_rate < 0:
        raise ValueError("Heart rate must be non-negative")
    if sbp <= 0:
        raise ValueError("Systolic BP must be positive")
    return round(heart_rate / sbp, 2)


def aa_gradient(pao2: float, paco2: float, fio2: float, patm: float = 760.0) -> float:
    """
    Alveolar–arterial (A–a) oxygen gradient.
    PAO2 = FiO2 × (Patm − 47) − PaCO2 / 0.8 ; A–a = PAO2 − PaO2
    pressures in mmHg, FiO2 as fraction 0–1. Expected normal ≈ age/4 + 4.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if pao2 < 0 or paco2 < 0:
        raise ValueError("PaO2 and PaCO2 must be non-negative")
    if patm <= 47:
        raise ValueError("Atmospheric pressure must exceed water vapour pressure (47 mmHg)")
    alveolar = fio2 * (patm - 47) - paco2 / 0.8
    return round(alveolar - pao2, 1)


def winters_formula(bicarbonate: float) -> float:
    """
    Winter's formula — expected PaCO2 in primary metabolic acidosis.
    expected PaCO2 = 1.5 × HCO3 + 8 (± 2), HCO3 in mEq/L, result in mmHg.
    """
    if bicarbonate < 0:
        raise ValueError("Bicarbonate must be non-negative")
    return round(1.5 * bicarbonate + 8, 1)


def delta_ratio(sodium: float, chloride: float, bicarbonate: float) -> float:
    """
    Delta–delta ratio = (AG − 12) / (24 − HCO3), AG = Na − (Cl + HCO3).
    Detects mixed acid–base disorders in high anion gap metabolic acidosis.
    <0.4 hyperchloraemic NAGMA; 0.4–0.8 mixed; 0.8–2 pure HAGMA; >2 concurrent metabolic alkalosis.
    """
    if bicarbonate >= 24:
        raise ValueError("Bicarbonate must be below 24 mEq/L for delta ratio")
    ag = sodium - (chloride + bicarbonate)
    return round((ag - 12) / (24 - bicarbonate), 2)


def free_water_deficit(sodium: float, weight: float, sex: str, age: float = 40) -> float:
    """
    Free water deficit in hypernatraemia.
    FWD = TBW × (Na / 140 − 1), TBW = weight × factor.
    factor: male 0.6 (0.5 if age ≥ 65), female 0.5 (0.45 if age ≥ 65).
    sodium in mEq/L, weight in kg; result in litres.
    """
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    female = sex.lower() in ("f", "female")
    if age >= 65:
        factor = 0.45 if female else 0.5
    else:
        factor = 0.5 if female else 0.6
    return round(weight * factor * (sodium / 140 - 1), 1)


def ideal_body_weight(height_cm: float, sex: str) -> float:
    """
    Ideal (predicted) body weight — Devine formula, as used by ARDSnet.
    male: 50 + 0.91 × (height_cm − 152.4); female: 45.5 + 0.91 × (height_cm − 152.4).
    height in cm; result in kg. Lung-protective tidal volume = 6 mL/kg IBW.
    """
    if height_cm <= 0:
        raise ValueError("Height must be positive")
    base = 45.5 if sex.lower() in ("f", "female") else 50.0
    return round(base + 0.91 * (height_cm - 152.4), 1)


def rsbi(resp_rate: float, tidal_volume_ml: float) -> float:
    """
    Rapid Shallow Breathing Index (Yang–Tobin) = RR / VT (litres).
    resp_rate in breaths/min, tidal volume in mL. < 105 predicts weaning success.
    """
    if resp_rate < 0:
        raise ValueError("Respiratory rate must be non-negative")
    if tidal_volume_ml <= 0:
        raise ValueError("Tidal volume must be positive")
    return round(resp_rate / (tidal_volume_ml / 1000), 1)


def oxygenation_index(fio2: float, mean_airway_pressure: float, pao2: float) -> float:
    """
    Oxygenation index = FiO2 × mean airway pressure × 100 / PaO2.
    FiO2 as fraction 0–1, mean airway pressure in cmH2O, PaO2 in mmHg.
    Higher = worse oxygenation; > 25 severe, ≥ 40 consider ECMO referral.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if mean_airway_pressure < 0:
        raise ValueError("Mean airway pressure must be non-negative")
    if pao2 <= 0:
        raise ValueError("PaO2 must be positive")
    return round(fio2 * mean_airway_pressure * 100 / pao2, 1)


def driving_pressure(plateau_pressure: float, peep: float) -> float:
    """
    Driving pressure (ΔP) = plateau pressure − PEEP, both in cmH2O.
    ΔP > 15 cmH2O is associated with increased mortality in ARDS (Amato 2015).
    """
    if peep < 0:
        raise ValueError("PEEP must be non-negative")
    if plateau_pressure < peep:
        raise ValueError("Plateau pressure must be at least PEEP")
    return round(plateau_pressure - peep, 1)


def rox_index(spo2: float, fio2: float, resp_rate: float) -> float:
    """
    ROX index (Roca 2016) = (SpO2 / FiO2) / respiratory rate.
    SpO2 in %, FiO2 as fraction 0–1, RR in breaths/min.
    On high-flow nasal cannula: ≥ 4.88 predicts HFNC success; < 3.85 high risk of intubation.
    """
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100")
    if resp_rate <= 0:
        raise ValueError("Respiratory rate must be positive")
    return round(spo2 / fio2 / resp_rate, 2)


def qtc_bazett(qt_ms: float, heart_rate: float) -> float:
    """
    Corrected QT interval (Bazett) = QT / sqrt(RR), RR = 60 / HR in seconds.
    QT in ms, heart rate in beats/min; result in ms.
    Prolonged: > 450 ms (male) / > 470 ms (female); > 500 ms high torsades risk.
    """
    if qt_ms <= 0:
        raise ValueError("QT interval must be positive")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(qt_ms / (60 / heart_rate) ** 0.5, 1)


def osmolal_gap(measured_osm: float, sodium: float, glucose: float, bun: float) -> float:
    """
    Osmolal gap = measured osmolality − calculated osmolality.
    calculated = 2 × Na + glucose / 18 + BUN / 2.8 (mOsm/kg).
    > 10 mOsm/kg suggests unmeasured osmoles (toxic alcohols, mannitol).
    """
    if measured_osm <= 0:
        raise ValueError("Measured osmolality must be positive")
    if sodium < 0 or glucose < 0 or bun < 0:
        raise ValueError("Sodium, glucose and BUN must be non-negative")
    return round(measured_osm - (2 * sodium + glucose / 18 + bun / 2.8), 1)


def albumin_corrected_anion_gap(sodium: float, chloride: float, bicarbonate: float, albumin: float) -> float:
    """
    Albumin-corrected anion gap (Figge) = AG + 2.5 × (4.0 − albumin).
    AG = Na − (Cl + HCO3) in mEq/L, albumin in g/dL.
    Unmasks a high anion gap acidosis hidden by hypoalbuminaemia; normal ≈ 8–12.
    """
    if albumin < 0:
        raise ValueError("Albumin must be non-negative")
    return round(sodium - (chloride + bicarbonate) + 2.5 * (4.0 - albumin), 1)


def parkland_formula(weight: float, tbsa_percent: float) -> float:
    """
    Parkland formula — 24 h crystalloid (Ringer's lactate) for burn resuscitation.
    volume = 4 mL × weight (kg) × %TBSA (partial + full thickness burns); result in mL.
    Give half in the first 8 h from time of burn, the remainder over the next 16 h.
    """
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if not (0 <= tbsa_percent <= 100):
        raise ValueError("TBSA must be between 0 and 100 %")
    return round(4 * weight * tbsa_percent, 1)


def body_surface_area(height_cm: float, weight: float) -> float:
    """
    Body surface area — Mosteller formula.
    BSA = sqrt(height_cm × weight_kg / 3600); result in m².
    Used for cardiac index, chemotherapy and some drug dosing. Typical adult ≈ 1.7–2.0 m².
    """
    if height_cm <= 0:
        raise ValueError("Height must be positive")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    return round((height_cm * weight / 3600) ** 0.5, 2)


def egfr_ckd_epi_2021(creatinine: float, age: float, sex: str) -> float:
    """
    eGFR — CKD-EPI 2021 race-free creatinine equation.
    eGFR = 142 × min(Scr/κ, 1)^α × max(Scr/κ, 1)^−1.200 × 0.9938^age × 1.012 [female]
    κ = 0.7 (F) / 0.9 (M); α = −0.241 (F) / −0.302 (M).
    creatinine in mg/dL, age in years; result in mL/min/1.73 m². Assumes steady-state creatinine.
    """
    if creatinine <= 0:
        raise ValueError("Creatinine must be positive")
    if age < 18:
        raise ValueError("CKD-EPI is validated for adults (age ≥ 18)")
    female = sex.lower() in ("f", "female")
    kappa, alpha = (0.7, -0.241) if female else (0.9, -0.302)
    ratio = creatinine / kappa
    result = 142 * min(ratio, 1) ** alpha * max(ratio, 1) ** -1.2 * 0.9938 ** age
    if female:
        result *= 1.012
    return round(result, 1)


def wells_pe(dvt_signs: int, pe_most_likely: int, heart_rate: float, immobilisation: int,
             prior_vte: int, haemoptysis: int, malignancy: int) -> float:
    """
    Wells score for pulmonary embolism (0–12.5).
    Clinical signs of DVT 3; PE the most likely diagnosis 3; HR > 100 1.5;
    immobilisation ≥ 3 days or surgery in past 4 weeks 1.5; prior DVT/PE 1.5;
    haemoptysis 1; active malignancy 1. Flags: 1 = present, 0 = absent.
    Two-tier: ≤ 4 PE unlikely (D-dimer), > 4 PE likely (CTPA).
    """
    if heart_rate < 0:
        raise ValueError("Heart rate must be non-negative")
    score = 3.0 * bool(dvt_signs) + 3.0 * bool(pe_most_likely)
    score += 1.5 if heart_rate > 100 else 0
    score += 1.5 * bool(immobilisation) + 1.5 * bool(prior_vte)
    score += 1.0 * bool(haemoptysis) + 1.0 * bool(malignancy)
    return score


def cha2ds2_vasc(chf: int, hypertension: int, age: float, diabetes: int, stroke_tia: int,
                 vascular_disease: int, sex: str) -> int:
    """
    CHA2DS2-VASc stroke risk score in atrial fibrillation (0–9).
    CHF 1; hypertension 1; age ≥ 75 2 (65–74 1); diabetes 1; prior stroke/TIA/thromboembolism 2;
    vascular disease (MI, PAD, aortic plaque) 1; female sex 1. Flags: 1 = present, 0 = absent.
    Anticoagulation generally recommended at ≥ 2 (male) / ≥ 3 (female).
    """
    if age < 0:
        raise ValueError("Age must be non-negative")
    score = int(bool(chf)) + int(bool(hypertension)) + int(bool(diabetes)) + int(bool(vascular_disease))
    score += 2 * int(bool(stroke_tia))
    score += 2 if age >= 75 else (1 if age >= 65 else 0)
    score += 1 if sex.lower() in ("f", "female") else 0
    return score


def has_bled(hypertension: int, renal: int, liver: int, stroke: int, bleeding: int,
             labile_inr: int, age: float, drugs: int, alcohol: int) -> int:
    """
    HAS-BLED major bleeding risk score on anticoagulation (0–9).
    Uncontrolled hypertension (SBP > 160) 1; abnormal renal function 1; abnormal liver function 1;
    prior stroke 1; major bleeding history or predisposition 1; labile INR 1; elderly (age > 65) 1;
    antiplatelet/NSAID use 1; alcohol ≥ 8 drinks/week 1. Flags: 1 = present, 0 = absent.
    ≥ 3 = high bleeding risk: address modifiable factors, review closely (not a reason to withhold OAC alone).
    """
    if age < 0:
        raise ValueError("Age must be non-negative")
    flags = (hypertension, renal, liver, stroke, bleeding, labile_inr, drugs, alcohol)
    return sum(int(bool(f)) for f in flags) + (1 if age > 65 else 0)


def meld_na(creatinine: float, bilirubin: float, inr: float, sodium: float, dialysis: int = 0) -> int:
    """
    MELD-Na (UNOS 2016) — end-stage liver disease mortality / transplant priority (6–40).
    MELD = 9.57 ln(Cr) + 3.78 ln(bilirubin) + 11.2 ln(INR) + 6.43, rounded to integer.
    If MELD > 11: MELD-Na = MELD + 1.32 × (137 − Na) − 0.033 × MELD × (137 − Na).
    Bounds: Cr, bilirubin, INR floored at 1.0; Cr capped at 4.0 (set to 4.0 if dialysis ≥ 2×/week
    or CVVHD in past week); Na bounded 125–137; result capped at 40.
    creatinine and bilirubin in mg/dL, sodium in mEq/L.
    """
    if creatinine <= 0 or bilirubin <= 0 or inr <= 0:
        raise ValueError("Creatinine, bilirubin and INR must be positive")
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    import math
    cr = 4.0 if dialysis else min(max(creatinine, 1.0), 4.0)
    bili, inr_b = max(bilirubin, 1.0), max(inr, 1.0)
    na = min(max(sodium, 125.0), 137.0)
    meld = round(9.57 * math.log(cr) + 3.78 * math.log(bili) + 11.2 * math.log(inr_b) + 6.43)
    if meld > 11:
        meld = round(meld + 1.32 * (137 - na) - 0.033 * meld * (137 - na))
    return min(meld, 40)


def child_pugh(bilirubin: float, albumin: float, inr: float, ascites: int, encephalopathy: int) -> int:
    """
    Child-Pugh score for cirrhosis severity (5–15).
    Bilirubin (mg/dL) < 2 → 1, 2–3 → 2, > 3 → 3; albumin (g/dL) > 3.5 → 1, 2.8–3.5 → 2, < 2.8 → 3;
    INR < 1.7 → 1, 1.7–2.3 → 2, > 2.3 → 3; ascites and encephalopathy graded 1 (none),
    2 (mild / grade 1–2), 3 (moderate–severe / grade 3–4).
    Class A 5–6, B 7–9, C 10–15.
    """
    if bilirubin < 0 or albumin < 0 or inr <= 0:
        raise ValueError("Bilirubin and albumin must be non-negative and INR positive")
    if ascites not in (1, 2, 3) or encephalopathy not in (1, 2, 3):
        raise ValueError("Ascites and encephalopathy must be graded 1, 2 or 3")
    score = 1 if bilirubin < 2 else (2 if bilirubin <= 3 else 3)
    score += 1 if albumin > 3.5 else (2 if albumin >= 2.8 else 3)
    score += 1 if inr < 1.7 else (2 if inr <= 2.3 else 3)
    return score + ascites + encephalopathy


def fena(urine_na: float, plasma_na: float, urine_cr: float, plasma_cr: float) -> float:
    """
    Fractional excretion of sodium (FENa) = (U_Na × P_Cr) / (P_Na × U_Cr) × 100.
    Sodium in mEq/L, creatinine in mg/dL (urine and plasma in the same units); result in %.
    In oliguric AKI: < 1 % suggests prerenal; > 2 % suggests intrinsic (ATN). Unreliable on diuretics.
    """
    if urine_na < 0:
        raise ValueError("Urine sodium must be non-negative")
    if plasma_na <= 0 or urine_cr <= 0 or plasma_cr <= 0:
        raise ValueError("Plasma sodium, urine creatinine and plasma creatinine must be positive")
    return round(urine_na * plasma_cr / (plasma_na * urine_cr) * 100, 2)


def feurea(urine_urea: float, plasma_urea: float, urine_cr: float, plasma_cr: float) -> float:
    """
    Fractional excretion of urea (FEUrea) = (U_urea × P_Cr) / (P_urea × U_Cr) × 100.
    Urea/BUN and creatinine in consistent units (urine and plasma alike); result in %.
    Useful when on diuretics: ≤ 35 % suggests prerenal AKI; > 50 % suggests intrinsic (ATN).
    """
    if urine_urea < 0:
        raise ValueError("Urine urea must be non-negative")
    if plasma_urea <= 0 or urine_cr <= 0 or plasma_cr <= 0:
        raise ValueError("Plasma urea, urine creatinine and plasma creatinine must be positive")
    return round(urine_urea * plasma_cr / (plasma_urea * urine_cr) * 100, 2)


def urine_anion_gap(urine_na: float, urine_k: float, urine_cl: float) -> float:
    """
    Urine anion gap (UAG) = U_Na + U_K − U_Cl, all in mEq/L.
    Evaluates normal anion gap (hyperchloraemic) metabolic acidosis:
    negative (≈ −20 to −50) suggests appropriate NH4+ excretion (GI bicarbonate loss, e.g. diarrhoea);
    positive suggests impaired renal acidification (distal RTA, type 4 RTA).
    """
    if urine_na < 0 or urine_k < 0 or urine_cl < 0:
        raise ValueError("Urine sodium, potassium and chloride must be non-negative")
    return round(urine_na + urine_k - urine_cl, 1)


def lights_criteria(pleural_protein: float, serum_protein: float, pleural_ldh: float,
                    serum_ldh: float, serum_ldh_uln: float = 222.0) -> bool:
    """
    Light's criteria — pleural effusion is an exudate if ANY of:
    pleural/serum protein > 0.5; pleural/serum LDH > 0.6; pleural LDH > 2/3 × serum LDH upper limit of normal.
    Protein in g/dL, LDH in U/L. Returns True for exudate, False for transudate.
    May misclassify ~25 % of transudates (e.g. diuresed heart failure) as exudates.
    """
    if pleural_protein < 0 or pleural_ldh < 0:
        raise ValueError("Pleural protein and LDH must be non-negative")
    if serum_protein <= 0 or serum_ldh <= 0 or serum_ldh_uln <= 0:
        raise ValueError("Serum protein, serum LDH and LDH upper limit must be positive")
    return (pleural_protein / serum_protein > 0.5
            or pleural_ldh / serum_ldh > 0.6
            or pleural_ldh > 2 / 3 * serum_ldh_uln)


def saag(serum_albumin: float, ascites_albumin: float) -> float:
    """
    Serum–ascites albumin gradient (SAAG) = serum albumin − ascitic fluid albumin, both in g/dL.
    Samples should be drawn on the same day.
    ≥ 1.1 g/dL → portal hypertension (cirrhosis, heart failure, Budd–Chiari), ~97 % accurate;
    < 1.1 g/dL → non-portal causes (peritoneal carcinomatosis, TB, pancreatitis, nephrotic syndrome).
    """
    if serum_albumin <= 0:
        raise ValueError("Serum albumin must be positive")
    if ascites_albumin < 0:
        raise ValueError("Ascitic albumin must be non-negative")
    return round(serum_albumin - ascites_albumin, 2)


def ttkg(urine_k: float, plasma_k: float, urine_osm: float, plasma_osm: float) -> float:
    """
    Transtubular potassium gradient (TTKG) = (U_K × P_osm) / (P_K × U_osm).
    Potassium in mEq/L, osmolality in mOsm/kg. Valid only if U_osm > P_osm and urine Na > 25 mEq/L.
    Hypokalaemia: < 3 suggests extrarenal loss, > 7 renal wasting.
    Hyperkalaemia: < 7 (esp. < 5) suggests hypoaldosteronism / aldosterone resistance.
    """
    if urine_k < 0:
        raise ValueError("Urine potassium must be non-negative")
    if plasma_k <= 0 or urine_osm <= 0 or plasma_osm <= 0:
        raise ValueError("Plasma potassium, urine osmolality and plasma osmolality must be positive")
    if urine_osm <= plasma_osm:
        raise ValueError("TTKG is only valid when urine osmolality exceeds plasma osmolality")
    return round(urine_k * plasma_osm / (plasma_k * urine_osm), 1)


def adrogue_madias(infusate_na: float, serum_na: float, weight: float, sex: str,
                   age: float = 40, infusate_k: float = 0.0) -> float:
    """
    Adrogue–Madias formula — expected change in serum Na after 1 L of infusate.
    ΔNa = (infusate Na + infusate K − serum Na) / (TBW + 1), TBW = weight × factor.
    factor: male 0.6 (0.5 if age ≥ 65), female 0.5 (0.45 if age ≥ 65).
    Sodium/potassium in mEq/L, weight in kg; result in mEq/L per litre infused.
    Limit correction of chronic hyponatraemia to ≤ 8–10 mEq/L per 24 h (osmotic demyelination risk).
    """
    if infusate_na < 0 or infusate_k < 0:
        raise ValueError("Infusate sodium and potassium must be non-negative")
    if serum_na <= 0:
        raise ValueError("Serum sodium must be positive")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    female = sex.lower() in ("f", "female")
    if age >= 65:
        factor = 0.45 if female else 0.5
    else:
        factor = 0.5 if female else 0.6
    return round((infusate_na + infusate_k - serum_na) / (weight * factor + 1), 2)


def qtc_fridericia(qt_ms: float, heart_rate: float) -> float:
    """
    Corrected QT interval (Fridericia) = QT / cbrt(RR), RR = 60 / HR in seconds.
    QT in ms, heart rate in beats/min; result in ms.
    Less over-correction than Bazett at high heart rates; preferred for drug QT monitoring.
    Prolonged: > 450 ms (male) / > 470 ms (female); > 500 ms high torsades risk.
    """
    if qt_ms <= 0:
        raise ValueError("QT interval must be positive")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(qt_ms / (60 / heart_rate) ** (1 / 3), 1)


def dead_space_fraction(paco2: float, peco2: float) -> float:
    """
    Physiological dead space fraction (Bohr–Enghoff) Vd/Vt = (PaCO2 − PeCO2) / PaCO2.
    PaCO2 = arterial CO2, PeCO2 = mixed expired CO2, both in mmHg; result as fraction 0–1.
    Normal ≈ 0.2–0.35; ≥ 0.57 in early ARDS is independently associated with mortality (Nuckton 2002).
    """
    if paco2 <= 0:
        raise ValueError("PaCO2 must be positive")
    if peco2 < 0:
        raise ValueError("Mixed expired CO2 must be non-negative")
    if peco2 > paco2:
        raise ValueError("Mixed expired CO2 cannot exceed PaCO2")
    return round((paco2 - peco2) / paco2, 2)


def perc_rule(age: float, heart_rate: float, spo2: float, leg_swelling: int, haemoptysis: int,
              recent_surgery_trauma: int, prior_vte: int, hormone_use: int) -> int:
    """
    PERC (Pulmonary Embolism Rule-out Criteria) — count of positive criteria (0–8).
    Age ≥ 50, HR ≥ 100, SpO2 < 95 % on room air, unilateral leg swelling, haemoptysis,
    surgery/trauma within 4 weeks, prior PE/DVT, oestrogen/hormone use (flags 0/1).
    Apply only when pre-test probability is low (< 15 %, e.g. Wells ≤ 4 / gestalt);
    0 criteria → PE can be ruled out without D-dimer (Kline 2004).
    """
    if age < 0 or heart_rate < 0 or not (0 <= spo2 <= 100):
        raise ValueError("Age and heart rate must be non-negative and SpO2 between 0 and 100")
    flags = (leg_swelling, haemoptysis, recent_surgery_trauma, prior_vte, hormone_use)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("Clinical criteria must be 0 or 1")
    return int(age >= 50) + int(heart_rate >= 100) + int(spo2 < 95) + sum(flags)


def bicarbonate_deficit(bicarbonate: float, weight: float, target: float = 24.0) -> float:
    """
    Bicarbonate deficit = 0.5 × weight × (target HCO3 − measured HCO3).
    0.5 L/kg approximates the apparent bicarbonate space (larger in severe acidosis).
    HCO3 in mEq/L, weight in kg; result in mEq. Typically replace ~half over 3–4 h, then reassess ABG.
    """
    if bicarbonate < 0:
        raise ValueError("Bicarbonate must be non-negative")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if target <= 0:
        raise ValueError("Target bicarbonate must be positive")
    return round(0.5 * weight * (target - bicarbonate), 1)


def static_compliance(tidal_volume_ml: float, plateau_pressure: float, peep: float) -> float:
    """
    Static respiratory system compliance Cstat = Vt / (Pplat − PEEP).
    Vt in mL, pressures in cmH2O; result in mL/cmH2O.
    Normal ≈ 50–100 mL/cmH2O in ventilated adults; < 40 suggests stiff lungs/chest wall (ARDS, fibrosis).
    """
    if tidal_volume_ml <= 0:
        raise ValueError("Tidal volume must be positive")
    if peep < 0:
        raise ValueError("PEEP must be non-negative")
    if plateau_pressure <= peep:
        raise ValueError("Plateau pressure must exceed PEEP")
    return round(tidal_volume_ml / (plateau_pressure - peep), 1)


def mechanical_power(resp_rate: float, tidal_volume_ml: float, peak_pressure: float,
                     plateau_pressure: float, peep: float) -> float:
    """
    Mechanical power of ventilation — simplified Gattinoni equation (volume control).
    MP = 0.098 × RR × Vt(L) × (Ppeak − ½ × (Pplat − PEEP)).
    RR in breaths/min, Vt in mL, pressures in cmH2O; result in J/min.
    > 17 J/min is associated with higher ICU mortality (Serpa Neto 2018).
    """
    if resp_rate <= 0:
        raise ValueError("Respiratory rate must be positive")
    if tidal_volume_ml <= 0:
        raise ValueError("Tidal volume must be positive")
    if peep < 0:
        raise ValueError("PEEP must be non-negative")
    if not (peep <= plateau_pressure <= peak_pressure):
        raise ValueError("Pressures must satisfy PEEP ≤ plateau ≤ peak")
    return round(0.098 * resp_rate * tidal_volume_ml / 1000
                 * (peak_pressure - 0.5 * (plateau_pressure - peep)), 1)


def cerebral_perfusion_pressure(map_mmhg: float, icp: float) -> float:
    """
    Cerebral perfusion pressure CPP = MAP − ICP, both in mmHg.
    Brain Trauma Foundation (2016) target in severe TBI: CPP 60–70 mmHg; treat ICP > 22 mmHg.
    CPP < 50 mmHg risks cerebral ischaemia; > 70 mmHg with aggressive support risks ARDS.
    """
    if map_mmhg <= 0:
        raise ValueError("MAP must be positive")
    if icp < 0:
        raise ValueError("ICP must be non-negative")
    return round(map_mmhg - icp, 1)


def sodium_deficit(sodium: float, weight: float, sex: str, age: float = 40,
                   target: float = 130.0) -> float:
    """
    Sodium deficit in hyponatraemia = TBW × (target Na − measured Na).
    TBW = weight × factor; male 0.6 (0.5 if age ≥ 65), female 0.5 (0.45 if age ≥ 65).
    Sodium in mEq/L, weight in kg; result in mEq. Default target 130 mEq/L.
    Replace cautiously: limit chronic correction to ≤ 8–10 mEq/L per 24 h.
    """
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    if target <= 0:
        raise ValueError("Target sodium must be positive")
    female = sex.lower() in ("f", "female")
    if age >= 65:
        factor = 0.45 if female else 0.5
    else:
        factor = 0.5 if female else 0.6
    return round(weight * factor * (target - sodium), 1)


def arterial_oxygen_content(hemoglobin: float, sao2: float, pao2: float) -> float:
    """
    Arterial oxygen content CaO2 = (1.34 × Hb × SaO2) + (0.003 × PaO2).
    Hb in g/dL, SaO2 as percent (0–100), PaO2 in mmHg; result in mL O2/dL blood.
    Normal ≈ 16–22 mL/dL; anaemia lowers CaO2 far more than a modest fall in PaO2.
    """
    if hemoglobin <= 0:
        raise ValueError("Haemoglobin must be positive")
    if not (0 <= sao2 <= 100):
        raise ValueError("SaO2 must be between 0 and 100 %")
    if pao2 < 0:
        raise ValueError("PaO2 must be non-negative")
    return round(1.34 * hemoglobin * sao2 / 100 + 0.003 * pao2, 1)


def oxygen_delivery(hemoglobin: float, sao2: float, pao2: float, cardiac_output: float) -> float:
    """
    Systemic oxygen delivery DO2 = CaO2 × CO × 10.
    CaO2 = (1.34 × Hb × SaO2) + (0.003 × PaO2); Hb in g/dL, SaO2 percent, PaO2 mmHg.
    Cardiac output in L/min; the ×10 converts mL/dL to mL/L. Result in mL O2/min.
    Normal ≈ 900–1100 mL/min in a resting adult (DO2I ≈ 500–600 mL/min/m²).
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if hemoglobin <= 0:
        raise ValueError("Haemoglobin must be positive")
    if not (0 <= sao2 <= 100):
        raise ValueError("SaO2 must be between 0 and 100 %")
    if pao2 < 0:
        raise ValueError("PaO2 must be non-negative")
    cao2 = 1.34 * hemoglobin * sao2 / 100 + 0.003 * pao2
    return round(cao2 * cardiac_output * 10, 1)


def oxygen_extraction_ratio(sao2: float, svo2: float) -> float:
    """
    Oxygen extraction ratio O2ER = (SaO2 − SvO2) / SaO2 × 100 (percent).
    Simplified form ignoring dissolved O2 (equal Hb assumed); ScvO2 may substitute for SvO2.
    Normal ≈ 20–30 %; > 30–40 % suggests inadequate DO2; < 20 % suggests impaired extraction.
    """
    if not (0 < sao2 <= 100):
        raise ValueError("SaO2 must be between 0 and 100 %")
    if not (0 <= svo2 <= 100):
        raise ValueError("SvO2 must be between 0 and 100 %")
    if svo2 > sao2:
        raise ValueError("SvO2 cannot exceed SaO2")
    return round((sao2 - svo2) / sao2 * 100, 1)


def oxygen_consumption(hemoglobin: float, sao2: float, svo2: float, cardiac_output: float) -> float:
    """
    Systemic oxygen consumption by reverse Fick: VO2 = CO × (CaO2 − CvO2) × 10.
    Dissolved O2 ignored: CaO2 − CvO2 ≈ 1.34 × Hb × (SaO2 − SvO2) / 100.
    Hb in g/dL, saturations as percent, CO in L/min; result in mL O2/min.
    Normal ≈ 200–300 mL/min at rest (VO2I ≈ 110–160 mL/min/m²).
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if hemoglobin <= 0:
        raise ValueError("Haemoglobin must be positive")
    if not (0 <= svo2 <= sao2 <= 100):
        raise ValueError("Require 0 ≤ SvO2 ≤ SaO2 ≤ 100 %")
    return round(1.34 * hemoglobin * (sao2 - svo2) / 100 * cardiac_output * 10, 1)


def pulse_pressure_variation(pp_max: float, pp_min: float) -> float:
    """
    Pulse pressure variation PPV = (PPmax − PPmin) / ((PPmax + PPmin) / 2) × 100.
    Pulse pressures in mmHg over one respiratory cycle; result in percent.
    Predicts fluid responsiveness only in sedated, controlled ventilation (Vt ≥ 8 mL/kg),
    sinus rhythm and closed chest: > 13 % responsive, < 9 % unlikely, 9–13 % grey zone (Cannesson 2011).
    """
    if pp_min <= 0:
        raise ValueError("Minimum pulse pressure must be positive")
    if pp_max < pp_min:
        raise ValueError("Maximum pulse pressure must be at least the minimum")
    return round((pp_max - pp_min) / ((pp_max + pp_min) / 2) * 100, 1)


def systemic_vascular_resistance(map_mmhg: float, cvp: float, cardiac_output: float) -> int:
    """
    Systemic vascular resistance SVR = 80 × (MAP − CVP) / CO.
    MAP and CVP in mmHg, cardiac output in L/min; result in dyn·s·cm⁻⁵ (80 converts Wood units).
    Normal ≈ 800–1200 dyn·s·cm⁻⁵; low in distributive (septic, anaphylactic) shock,
    high in cardiogenic/hypovolaemic shock or vasopressor excess. Index to BSA for SVRI.
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if map_mmhg <= 0:
        raise ValueError("MAP must be positive")
    if cvp < 0:
        raise ValueError("CVP must be non-negative")
    if cvp >= map_mmhg:
        raise ValueError("CVP must be below MAP")
    return int(round(80 * (map_mmhg - cvp) / cardiac_output))


def pulmonary_vascular_resistance(mpap: float, pawp: float, cardiac_output: float) -> int:
    """
    Pulmonary vascular resistance PVR = 80 × (mPAP − PAWP) / CO.
    Mean PA pressure and PA wedge pressure in mmHg, cardiac output in L/min; result in dyn·s·cm⁻⁵
    (divide by 80 for Wood units). Normal < 160 (≤ 2 WU); > 2 WU with mPAP > 20 mmHg and
    PAWP ≤ 15 mmHg defines pre-capillary pulmonary hypertension (ESC/ERS 2022).
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if mpap <= 0:
        raise ValueError("Mean PA pressure must be positive")
    if pawp < 0:
        raise ValueError("PAWP must be non-negative")
    if pawp >= mpap:
        raise ValueError("PAWP must be below mean PA pressure")
    return int(round(80 * (mpap - pawp) / cardiac_output))


def cardiac_power_output(map_mmhg: float, cardiac_output: float) -> float:
    """
    Cardiac power output CPO = MAP × CO / 451.
    MAP in mmHg, cardiac output in L/min; result in watts (451 converts mmHg·L/min to W).
    Normal ≈ 1 W at rest; < 0.6 W is the strongest haemodynamic predictor of
    in-hospital mortality in cardiogenic shock (Fincke 2004, SHOCK registry).
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if map_mmhg <= 0:
        raise ValueError("MAP must be positive")
    return round(map_mmhg * cardiac_output / 451, 2)


def cardiac_index(cardiac_output: float, bsa: float) -> float:
    """
    Cardiac index CI = CO / BSA.
    Cardiac output in L/min, body surface area in m²; result in L/min/m².
    Normal 2.5–4.0; < 2.2 with signs of hypoperfusion defines cardiogenic shock
    (SHOCK trial haemodynamic criterion, < 1.8 without support).
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if bsa <= 0:
        raise ValueError("BSA must be positive")
    return round(cardiac_output / bsa, 2)


def stroke_volume_index(cardiac_output: float, heart_rate: float, bsa: float) -> float:
    """
    Stroke volume index SVI = (CO × 1000 / HR) / BSA.
    Cardiac output in L/min, heart rate in beats/min, BSA in m²; result in mL/beat/m².
    Normal 33–47; < 30 suggests low stroke volume (hypovolaemia or pump failure),
    < 35 marks the low-flow state in low-gradient aortic stenosis.
    """
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    if bsa <= 0:
        raise ValueError("BSA must be positive")
    return round(cardiac_output * 1000 / heart_rate / bsa, 1)


def fib4_index(age: float, ast: float, alt: float, platelets: float) -> float:
    """
    Fibrosis-4 index FIB-4 = (age × AST) / (platelets × √ALT).
    Age in years, AST and ALT in U/L, platelets in 10⁹/L.
    < 1.30 low risk of advanced fibrosis (< 2.0 if age ≥ 65), > 2.67 high risk;
    1.30–2.67 indeterminate — consider elastography.
    """
    if age <= 0:
        raise ValueError("Age must be positive")
    if ast <= 0 or alt <= 0:
        raise ValueError("AST and ALT must be positive")
    if platelets <= 0:
        raise ValueError("Platelets must be positive")
    return round(age * ast / (platelets * alt ** 0.5), 2)


def apri_score(ast: float, platelets: float, ast_uln: float = 40.0) -> float:
    """
    AST to Platelet Ratio Index APRI = (AST / AST upper limit of normal) / platelets × 100.
    AST in U/L, platelets in 10⁹/L; default AST ULN 40 U/L.
    ≤ 0.5 significant fibrosis unlikely; > 1.5 significant fibrosis likely;
    > 2.0 cirrhosis likely (WHO 2015 hepatitis guidance). Complements FIB-4.
    """
    if ast <= 0:
        raise ValueError("AST must be positive")
    if platelets <= 0:
        raise ValueError("Platelets must be positive")
    if ast_uln <= 0:
        raise ValueError("AST upper limit of normal must be positive")
    return round(ast / ast_uln / platelets * 100, 2)


def maddrey_discriminant_function(pt_patient: float, pt_control: float, bilirubin: float) -> float:
    """
    Maddrey discriminant function DF = 4.6 × (patient PT − control PT) + total bilirubin.
    PT in seconds, bilirubin in mg/dL.
    ≥ 32 indicates severe alcoholic hepatitis with high short-term mortality and
    identifies candidates for corticosteroid therapy (consider Lille score at day 7).
    """
    if pt_patient <= 0 or pt_control <= 0:
        raise ValueError("Prothrombin times must be positive")
    if bilirubin < 0:
        raise ValueError("Bilirubin cannot be negative")
    return round(4.6 * (pt_patient - pt_control) + bilirubin, 1)


def lille_model(age: float, albumin_g_l: float, bilirubin_d0: float, bilirubin_d7: float,
                pt_seconds: float, renal_insufficiency: int) -> float:
    """
    Lille model for corticosteroid response in severe alcoholic hepatitis (day 7).
    R = 3.19 − 0.101 × age + 0.147 × albumin (g/L) + 0.0165 × (bili d0 − bili d7)
        − 0.206 × renal insufficiency − 0.0065 × bili d0 − 0.0096 × PT (s)
    Bilirubin in µmol/L; renal insufficiency = creatinine > 1.3 mg/dL (115 µmol/L).
    Score = exp(−R) / (1 + exp(−R)); ≥ 0.45 indicates non-response (stop steroids).
    """
    if age <= 0 or albumin_g_l <= 0 or pt_seconds <= 0:
        raise ValueError("Age, albumin and PT must be positive")
    if bilirubin_d0 < 0 or bilirubin_d7 < 0:
        raise ValueError("Bilirubin cannot be negative")
    r = (3.19 - 0.101 * age + 0.147 * albumin_g_l + 0.0165 * (bilirubin_d0 - bilirubin_d7)
         - 0.206 * (1 if renal_insufficiency else 0) - 0.0065 * bilirubin_d0 - 0.0096 * pt_seconds)
    return round(math.exp(-r) / (1 + math.exp(-r)), 3)


def glasgow_blatchford(urea_mmol_l: float, haemoglobin_g_dl: float, systolic: float, heart_rate: float,
                       sex: str, melaena: int = 0, syncope: int = 0,
                       hepatic_disease: int = 0, cardiac_failure: int = 0) -> int:
    """
    Glasgow-Blatchford score for upper GI bleeding (0–23).
    Urea (mmol/L): 6.5–8 = 2, 8–10 = 3, 10–25 = 4, ≥ 25 = 6.
    Hb (g/dL) men: 12–13 = 1, 10–12 = 3, < 10 = 6; women: 10–12 = 1, < 10 = 6.
    SBP (mmHg): 100–109 = 1, 90–99 = 2, < 90 = 3. HR ≥ 100 = 1; melaena = 1;
    syncope = 2; hepatic disease = 2; cardiac failure = 2.
    Score ≤ 1 identifies very-low-risk patients suitable for outpatient management.
    """
    if urea_mmol_l < 0 or haemoglobin_g_dl <= 0 or systolic <= 0 or heart_rate <= 0:
        raise ValueError("Urea must be non-negative; Hb, SBP and HR must be positive")
    if sex not in ("male", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    score = 0
    if urea_mmol_l >= 25:
        score += 6
    elif urea_mmol_l >= 10:
        score += 4
    elif urea_mmol_l >= 8:
        score += 3
    elif urea_mmol_l >= 6.5:
        score += 2
    if sex == "male":
        score += 6 if haemoglobin_g_dl < 10 else 3 if haemoglobin_g_dl < 12 else 1 if haemoglobin_g_dl < 13 else 0
    else:
        score += 6 if haemoglobin_g_dl < 10 else 1 if haemoglobin_g_dl < 12 else 0
    score += 3 if systolic < 90 else 2 if systolic < 100 else 1 if systolic < 110 else 0
    score += 1 if heart_rate >= 100 else 0
    score += (1 if melaena else 0) + (2 if syncope else 0)
    score += (2 if hepatic_disease else 0) + (2 if cardiac_failure else 0)
    return score


def aims65(albumin_g_dl: float, inr: float, altered_mental_status: int, systolic: float, age: float) -> int:
    """
    AIMS65 score for in-hospital mortality in upper GI bleeding (0–5).
    One point each: Albumin < 3.0 g/dL, INR > 1.5, altered Mental status,
    SBP ≤ 90 mmHg, age ≥ 65 years.
    Approximate mortality: 0 = 0.3 %, 1 = 1.2 %, 2 = 5.3 %, 3 = 10.3 %, 4 = 16.5 %, 5 = 24.5 %.
    """
    if albumin_g_dl <= 0 or inr <= 0 or systolic <= 0 or age < 0:
        raise ValueError("Albumin, INR and SBP must be positive; age must be non-negative")
    return sum((albumin_g_dl < 3.0, inr > 1.5, bool(altered_mental_status), systolic <= 90, age >= 65))


def rockall_pre_endoscopy(age: float, heart_rate: float, systolic: float, comorbidity: int) -> int:
    """
    Pre-endoscopy (clinical) Rockall score for upper GI bleeding (0–7).
    Age: < 60 = 0, 60–79 = 1, ≥ 80 = 2.
    Shock: none = 0; HR > 100 with SBP ≥ 100 = 1; SBP < 100 = 2.
    Comorbidity: 0 none; 2 cardiac failure, ischaemic heart disease or other major comorbidity;
    3 renal failure, liver failure or disseminated malignancy.
    Score 0 identifies very-low-risk patients; full Rockall adds endoscopic diagnosis and stigmata.
    """
    if age < 0 or heart_rate <= 0 or systolic <= 0:
        raise ValueError("Age must be non-negative; HR and SBP must be positive")
    if comorbidity not in (0, 2, 3):
        raise ValueError("Comorbidity must be 0, 2 or 3")
    score = 2 if age >= 80 else 1 if age >= 60 else 0
    score += 2 if systolic < 100 else 1 if heart_rate > 100 else 0
    return score + comorbidity


def bisap(bun_mg_dl: float, impaired_mental_status: int, sirs: int, age: float, pleural_effusion: int) -> int:
    """
    BISAP score for in-hospital mortality in acute pancreatitis (0–5), assessed within 24 h.
    One point each: BUN > 25 mg/dL, Impaired mental status (GCS < 15),
    SIRS (≥ 2 criteria), Age > 60 years, Pleural effusion on imaging.
    Approximate mortality: 0 < 1 %, 1–2 ≈ 2 %, 3 ≈ 5–8 %, 4 ≈ 13 %, 5 ≈ 22 %.
    """
    if bun_mg_dl < 0 or age < 0:
        raise ValueError("BUN and age must be non-negative")
    return sum((bun_mg_dl > 25, bool(impaired_mental_status), bool(sirs), age > 60, bool(pleural_effusion)))


def sirs_criteria(temperature_c: float, heart_rate: float, resp_rate: float, wbc: float,
                  paco2: float = 40.0, bands_percent: float = 0.0) -> int:
    """
    Systemic Inflammatory Response Syndrome (SIRS) criteria count (0–4), ACCP/SCCM 1992.
    Temperature > 38 °C or < 36 °C; HR > 90/min; RR > 20/min or PaCO2 < 32 mmHg;
    WBC > 12 or < 4 × 10⁹/L or > 10 % immature (band) forms.
    ≥ 2 criteria = SIRS (feeds the BISAP score); no longer used to define sepsis (Sepsis-3).
    """
    if temperature_c <= 0 or heart_rate < 0 or resp_rate < 0 or paco2 <= 0:
        raise ValueError("Temperature and PaCO2 must be positive; HR and RR non-negative")
    if wbc < 0 or not (0 <= bands_percent <= 100):
        raise ValueError("WBC must be non-negative and bands between 0 and 100 %")
    return sum((temperature_c > 38 or temperature_c < 36, heart_rate > 90,
                resp_rate > 20 or paco2 < 32, wbc > 12 or wbc < 4 or bands_percent > 10))


def glasgow_imrie(pao2_mmhg: float, age: float, wbc: float, calcium_mmol: float, urea_mmol: float,
                  ldh: float, albumin_g_l: float, glucose_mmol: float) -> int:
    """
    Modified Glasgow (Glasgow-Imrie) score for severity of acute pancreatitis (0–8), within 48 h.
    One point each (PANCREAS mnemonic): PaO2 < 60 mmHg (8 kPa), Age > 55 y,
    Neutrophilia WBC > 15 × 10⁹/L, Calcium < 2.0 mmol/L, Renal: urea > 16 mmol/L,
    Enzymes: LDH > 600 IU/L, Albumin < 32 g/L, Sugar: glucose > 10 mmol/L.
    ≥ 3 = severe pancreatitis (consider HDU/ICU).
    """
    if min(pao2_mmhg, calcium_mmol, albumin_g_l, glucose_mmol) <= 0 or min(age, wbc, urea_mmol, ldh) < 0:
        raise ValueError("PaO2, calcium, albumin and glucose must be positive; age, WBC, urea and LDH non-negative")
    return sum((pao2_mmhg < 60, age > 55, wbc > 15, calcium_mmol < 2.0, urea_mmol > 16,
                ldh > 600, albumin_g_l < 32, glucose_mmol > 10))


def ranson_criteria(age: float, wbc: float, glucose_mg_dl: float, ldh: float, ast: float,
                    hct_drop: float, bun_rise_mg_dl: float, calcium_mg_dl: float, pao2_mmhg: float,
                    base_deficit: float, fluid_sequestration_l: float) -> int:
    """
    Ranson criteria for non-gallstone acute pancreatitis (0–11), Ranson 1974.
    On admission: age > 55 y, WBC > 16 × 10⁹/L, glucose > 200 mg/dL, LDH > 350 IU/L, AST > 250 IU/L.
    Within 48 h: haematocrit fall > 10 points, BUN rise > 5 mg/dL, calcium < 8 mg/dL,
    PaO2 < 60 mmHg, base deficit > 4 mEq/L, fluid sequestration > 6 L.
    ≥ 3 = severe; mortality ≈ 0–3 % (0–2), 15 % (3–4), 40 % (5–6), ≈ 100 % (≥ 7).
    """
    if min(glucose_mg_dl, calcium_mg_dl, pao2_mmhg) <= 0 or min(age, wbc, ldh, ast) < 0:
        raise ValueError("Glucose, calcium and PaO2 must be positive; age, WBC, LDH and AST non-negative")
    return sum((age > 55, wbc > 16, glucose_mg_dl > 200, ldh > 350, ast > 250,
                hct_drop > 10, bun_rise_mg_dl > 5, calcium_mg_dl < 8, pao2_mmhg < 60,
                base_deficit > 4, fluid_sequestration_l > 6))


def news2(resp_rate: float, spo2: float, supplemental_o2: int, systolic: float, heart_rate: float,
          new_confusion: int, temperature_c: float) -> int:
    """
    National Early Warning Score 2 (NEWS2, RCP 2017) — ward deterioration score (0–20), SpO2 scale 1.
    RR: ≤ 8 = 3, 9–11 = 1, 12–20 = 0, 21–24 = 2, ≥ 25 = 3.  SpO2: ≤ 91 = 3, 92–93 = 2, 94–95 = 1.
    Supplemental O2 = 2.  SBP: ≤ 90 = 3, 91–100 = 2, 101–110 = 1, ≥ 220 = 3.
    HR: ≤ 40 = 3, 41–50 = 1, 91–110 = 1, 111–130 = 2, ≥ 131 = 3.  New confusion / V / P / U = 3.
    Temp (°C): ≤ 35.0 = 3, 35.1–36.0 = 1, 38.1–39.0 = 1, ≥ 39.1 = 2.
    0–4 low, 5–6 medium (urgent review), ≥ 7 high (emergency response); any single 3 = urgent ward review.
    """
    if resp_rate < 0 or heart_rate < 0 or systolic <= 0 or temperature_c <= 0:
        raise ValueError("RR and HR must be non-negative; SBP and temperature must be positive")
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100 %")
    score = 3 if resp_rate <= 8 else 1 if resp_rate <= 11 else 0 if resp_rate <= 20 else 2 if resp_rate <= 24 else 3
    score += 3 if spo2 <= 91 else 2 if spo2 <= 93 else 1 if spo2 <= 95 else 0
    score += 2 if supplemental_o2 else 0
    score += 3 if systolic <= 90 else 2 if systolic <= 100 else 1 if systolic <= 110 else 3 if systolic >= 220 else 0
    score += (3 if heart_rate <= 40 else 1 if heart_rate <= 50 else 0 if heart_rate <= 90
              else 1 if heart_rate <= 110 else 2 if heart_rate <= 130 else 3)
    score += 3 if new_confusion else 0
    score += (3 if temperature_c <= 35.0 else 1 if temperature_c <= 36.0 else 0 if temperature_c <= 38.0
              else 1 if temperature_c <= 39.0 else 2)
    return score


def sofa_score(pf: float, respiratory_support: int, platelets: float, bilirubin_mg_dl: float,
               map_mmhg: float, gcs: int, creatinine_mg_dl: float, urine_output_ml_day: float = None,
               dopamine: float = 0, dobutamine: float = 0, epinephrine: float = 0,
               norepinephrine: float = 0) -> int:
    """
    Sequential Organ Failure Assessment (SOFA, Vincent 1996) — 6 organ systems, each 0–4 (total 0–24).
    Resp P/F: ≥ 400 = 0, < 400 = 1, < 300 = 2, < 200 + resp support = 3, < 100 + resp support = 4.
    Platelets (×10⁹/L): < 150 = 1, < 100 = 2, < 50 = 3, < 20 = 4.
    Bilirubin (mg/dL): 1.2–1.9 = 1, 2.0–5.9 = 2, 6.0–11.9 = 3, ≥ 12 = 4.
    CV (vasopressors µg/kg/min): MAP < 70 = 1; dopamine ≤ 5 or any dobutamine = 2;
    dopamine > 5 or epi/norepi ≤ 0.1 = 3; dopamine > 15 or epi/norepi > 0.1 = 4.
    GCS: 13–14 = 1, 10–12 = 2, 6–9 = 3, < 6 = 4.
    Creatinine (mg/dL): 1.2–1.9 = 1, 2.0–3.4 = 2, 3.5–4.9 = 3, ≥ 5 = 4; UO < 500 mL/d = 3, < 200 = 4.
    Acute rise ≥ 2 points = organ dysfunction (Sepsis-3).
    """
    if min(pf, map_mmhg, creatinine_mg_dl) <= 0 or min(platelets, bilirubin_mg_dl) < 0:
        raise ValueError("P/F, MAP and creatinine must be positive; platelets and bilirubin non-negative")
    if not (3 <= gcs <= 15):
        raise ValueError("GCS must be between 3 and 15")
    if min(dopamine, dobutamine, epinephrine, norepinephrine) < 0:
        raise ValueError("Vasopressor doses must be non-negative")
    resp = 0 if pf >= 400 else 1 if pf >= 300 else 2
    if respiratory_support and pf < 200:
        resp = 4 if pf < 100 else 3
    coag = 0 if platelets >= 150 else 1 if platelets >= 100 else 2 if platelets >= 50 else 3 if platelets >= 20 else 4
    liver = 0 if bilirubin_mg_dl < 1.2 else 1 if bilirubin_mg_dl < 2 else 2 if bilirubin_mg_dl < 6 else 3 if bilirubin_mg_dl < 12 else 4
    if dopamine > 15 or epinephrine > 0.1 or norepinephrine > 0.1:
        cv = 4
    elif dopamine > 5 or epinephrine > 0 or norepinephrine > 0:
        cv = 3
    elif dopamine > 0 or dobutamine > 0:
        cv = 2
    else:
        cv = 1 if map_mmhg < 70 else 0
    cns = 0 if gcs == 15 else 1 if gcs >= 13 else 2 if gcs >= 10 else 3 if gcs >= 6 else 4
    renal = (0 if creatinine_mg_dl < 1.2 else 1 if creatinine_mg_dl < 2 else 2 if creatinine_mg_dl < 3.5
             else 3 if creatinine_mg_dl < 5 else 4)
    if urine_output_ml_day is not None:
        if urine_output_ml_day < 0:
            raise ValueError("Urine output must be non-negative")
        renal = max(renal, 4 if urine_output_ml_day < 200 else 3 if urine_output_ml_day < 500 else 0)
    return resp + coag + liver + cv + cns + renal


def four_ts_hit(thrombocytopenia: int, timing: int, thrombosis: int, other_causes: int) -> int:
    """
    4Ts pre-test probability score for heparin-induced thrombocytopenia (Lo 2006), each item 0–2 (total 0–8).
    Thrombocytopenia: fall > 50 % and nadir ≥ 20 = 2; fall 30–50 % or nadir 10–19 = 1; fall < 30 % or nadir < 10 = 0.
    Timing: onset day 5–10 or ≤ 1 day with heparin in past 30 d = 2; unclear / > day 10 / ≤ 1 day with exposure 30–100 d ago = 1;
    < 4 days without recent exposure = 0.
    Thrombosis: new proven thrombosis, skin necrosis or systemic reaction to UFH bolus = 2; progressive/recurrent/suspected = 1.
    Other causes: none apparent = 2; possible = 1; definite = 0.
    0–3 low (NPV ≈ 99 %), 4–5 intermediate, 6–8 high probability.
    """
    items = (thrombocytopenia, timing, thrombosis, other_causes)
    if any(i not in (0, 1, 2) for i in items):
        raise ValueError("Each 4Ts item must be scored 0, 1 or 2")
    return sum(items)


def isth_dic_score(platelets: float, fibrin_marker: int, pt_prolongation_s: float, fibrinogen_g_l: float) -> int:
    """
    ISTH overt DIC score (Taylor 2001); use only when an underlying disorder associated with DIC is present.
    Platelets (×10⁹/L): ≥ 100 = 0, 50–99 = 1, < 50 = 2.
    Fibrin-related marker (e.g. D-dimer): 0 = no increase, 2 = moderate increase, 3 = strong increase.
    PT prolongation over upper limit (s): < 3 = 0, 3–6 = 1, > 6 = 2.
    Fibrinogen (g/L): ≥ 1.0 = 0, < 1.0 = 1.
    ≥ 5 compatible with overt DIC (repeat daily); < 5 suggestive of non-overt DIC (repeat in 1–2 days).
    """
    if platelets < 0 or pt_prolongation_s < 0 or fibrinogen_g_l < 0:
        raise ValueError("Platelets, PT prolongation and fibrinogen must be non-negative")
    if fibrin_marker not in (0, 2, 3):
        raise ValueError("Fibrin marker must be scored 0, 2 or 3")
    plt = 0 if platelets >= 100 else 1 if platelets >= 50 else 2
    pt = 0 if pt_prolongation_s < 3 else 1 if pt_prolongation_s <= 6 else 2
    fib = 1 if fibrinogen_g_l < 1.0 else 0
    return plt + fibrin_marker + pt + fib


def plasmic_score(platelets: float, haemolysis: int, active_cancer: int, transplant: int,
                  mcv: float, inr: float, creatinine_mg_dl: float) -> int:
    """
    PLASMIC score for pre-test probability of severe ADAMTS13 deficiency / TTP (Bendapudi 2017), total 0–7.
    One point each: platelets < 30 ×10⁹/L; haemolysis (reticulocytes > 2.5 %, undetectable haptoglobin
    or indirect bilirubin > 2 mg/dL); NO active cancer; NO solid-organ or stem-cell transplant;
    MCV < 90 fL; INR < 1.5; creatinine < 2.0 mg/dL.
    0–4 low (≈ 0–4 % severe ADAMTS13 deficiency), 5 intermediate (≈ 5–24 %), 6–7 high (≈ 62–82 %).
    """
    if any(f not in (0, 1) for f in (haemolysis, active_cancer, transplant)):
        raise ValueError("Haemolysis, active cancer and transplant must be 0 or 1")
    if platelets < 0 or mcv <= 0 or inr <= 0 or creatinine_mg_dl <= 0:
        raise ValueError("Platelets must be non-negative; MCV, INR and creatinine must be positive")
    return (int(platelets < 30) + haemolysis + (1 - active_cancer) + (1 - transplant)
            + int(mcv < 90) + int(inr < 1.5) + int(creatinine_mg_dl < 2.0))


def reticulocyte_production_index(retic_percent: float, haematocrit: float, normal_hct: float = 45.0) -> float:
    """
    Reticulocyte production index (RPI) = retic % × (Hct / normal Hct) / maturation correction.
    Maturation correction by Hct: ≥ 40 % = 1.0, 35–39 = 1.5, 25–34 = 2.0, 15–24 = 2.5, < 15 = 3.0.
    In anaemia: RPI < 2 hypoproliferative (inadequate marrow response); ≥ 2 adequate
    (haemolysis or blood loss); > 3 brisk regeneration.
    """
    if retic_percent < 0:
        raise ValueError("Reticulocyte percentage must be non-negative")
    if not 0 < haematocrit <= 100 or not 0 < normal_hct <= 100:
        raise ValueError("Haematocrit must be between 0 and 100 %")
    maturation = 1.0 if haematocrit >= 40 else 1.5 if haematocrit >= 35 else 2.0 if haematocrit >= 25 \
        else 2.5 if haematocrit >= 15 else 3.0
    return round(retic_percent * (haematocrit / normal_hct) / maturation, 2)


def mentzer_index(mcv: float, rbc: float) -> float:
    """
    Mentzer index = MCV (fL) / RBC count (×10¹²/L), for microcytic anaemia.
    < 13 suggests thalassaemia trait; > 13 suggests iron deficiency anaemia; 13 indeterminate.
    """
    if mcv <= 0 or rbc <= 0:
        raise ValueError("MCV and RBC count must be positive")
    return round(mcv / rbc, 1)


def absolute_neutrophil_count(wbc: float, segs_percent: float, bands_percent: float = 0.0) -> float:
    """
    Absolute neutrophil count (ANC, ×10⁹/L) = WBC (×10⁹/L) × (segmented % + bands %) / 100.
    ≥ 1.5 normal; 1.0–1.5 mild, 0.5–1.0 moderate, < 0.5 severe neutropenia
    (< 0.5 with fever = febrile neutropenia emergency).
    """
    if wbc < 0:
        raise ValueError("WBC must be non-negative")
    if segs_percent < 0 or bands_percent < 0 or segs_percent + bands_percent > 100:
        raise ValueError("Neutrophil percentages must be 0–100 % in total")
    return round(wbc * (segs_percent + bands_percent) / 100, 2)


def corrected_count_increment(pre_platelets: float, post_platelets: float, bsa: float,
                              platelets_transfused: float) -> int:
    """
    Corrected count increment (CCI) after platelet transfusion
    = (post − pre count, ×10⁹/L × 1000 → /µL) × BSA (m²) / platelets transfused (×10¹¹).
    1-h CCI < 7500 (or 24-h < 4500) on two consecutive ABO-compatible transfusions
    suggests platelet refractoriness (1-h failure → immune/HLA; 24-h only → non-immune consumption).
    """
    if pre_platelets < 0 or post_platelets < 0:
        raise ValueError("Platelet counts must be non-negative")
    if bsa <= 0 or platelets_transfused <= 0:
        raise ValueError("BSA and platelet dose must be positive")
    return round((post_platelets - pre_platelets) * 1000 * bsa / platelets_transfused)


def khorana_score(cancer_site_risk: int, platelets: float, haemoglobin_g_dl: float, esa_use: int,
                  wbc: float, bmi: float) -> int:
    """
    Khorana score for chemotherapy-associated VTE risk in ambulatory cancer patients.
    Cancer site: 2 = very high risk (stomach, pancreas), 1 = high risk (lung, lymphoma,
    gynaecological, bladder, testicular), 0 = other. +1 each: pre-chemo platelets ≥ 350 ×10⁹/L,
    Hb < 10 g/dL or ESA use, WBC > 11 ×10⁹/L, BMI ≥ 35 kg/m².
    0 low risk; 1–2 intermediate; ≥ 3 high risk (consider thromboprophylaxis).
    """
    if cancer_site_risk not in (0, 1, 2):
        raise ValueError("Cancer site risk must be 0, 1 or 2")
    if esa_use not in (0, 1):
        raise ValueError("ESA use must be 0 or 1")
    if platelets < 0 or haemoglobin_g_dl <= 0 or wbc < 0 or bmi <= 0:
        raise ValueError("Platelets and WBC must be non-negative; Hb and BMI must be positive")
    return (cancer_site_risk + int(platelets >= 350) + int(haemoglobin_g_dl < 10 or esa_use == 1)
            + int(wbc > 11) + int(bmi >= 35))


def heart_score(history: int, ecg: int, age: float, risk_factors: int, known_atherosclerosis: int,
                troponin: int) -> int:
    """
    HEART score for 6-week major adverse cardiac events in undifferentiated chest pain.
    History 0–2 (slightly / moderately / highly suspicious); ECG 0–2 (normal / non-specific
    repolarisation / significant ST deviation); Age < 45 = 0, 45–64 = 1, ≥ 65 = 2;
    Risk factors: none = 0, 1–2 = 1, ≥ 3 or known atherosclerotic disease = 2;
    Troponin 0–2 (≤ normal limit / 1–3× / > 3× normal limit).
    0–3 low (≈ 1.7 % MACE); 4–6 moderate (≈ 12–17 %); 7–10 high (≈ 50–65 %).
    """
    for name, v in (("History", history), ("ECG", ecg), ("Troponin", troponin)):
        if v not in (0, 1, 2):
            raise ValueError(f"{name} points must be 0, 1 or 2")
    if known_atherosclerosis not in (0, 1):
        raise ValueError("Known atherosclerosis must be 0 or 1")
    if age < 0 or risk_factors < 0:
        raise ValueError("Age and risk-factor count must be non-negative")
    age_pts = 0 if age < 45 else 1 if age < 65 else 2
    rf_pts = 2 if risk_factors >= 3 or known_atherosclerosis == 1 else 1 if risk_factors >= 1 else 0
    return history + ecg + age_pts + rf_pts + troponin


def timi_ua_nstemi(age: float, risk_factors: int, known_cad: int, aspirin_7d: int,
                   severe_angina: int, st_deviation: int, positive_marker: int) -> int:
    """
    TIMI risk score for unstable angina / NSTEMI (0–7), Antman 2000.
    +1 each: age ≥ 65; ≥ 3 CAD risk factors (family history, HTN, hyperlipidaemia, DM, smoking);
    known CAD (stenosis ≥ 50 %); aspirin use in past 7 days; ≥ 2 anginal episodes in 24 h;
    ST deviation ≥ 0.5 mm; elevated cardiac marker. Flags: 1 = present, 0 = absent.
    14-day death/MI/urgent revascularisation: 0–1 ≈ 4.7 %, 2 ≈ 8.3 %, 3 ≈ 13.2 %,
    4 ≈ 19.9 %, 5 ≈ 26.2 %, 6–7 ≈ 40.9 %. ≥ 3 favours early invasive strategy.
    """
    flags = (known_cad, aspirin_7d, severe_angina, st_deviation, positive_marker)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("Clinical criteria must be 0 or 1")
    if age < 0 or risk_factors < 0:
        raise ValueError("Age and risk-factor count must be non-negative")
    return int(age >= 65) + int(risk_factors >= 3) + sum(flags)


def timi_stemi(age: float, dm_htn_angina: int, sbp: float, hr: float, killip_2_4: int,
               weight: float, anterior_ste_or_lbbb: int, time_to_treatment_gt_4h: int) -> int:
    """
    TIMI risk score for STEMI (0–14), Morrow 2000 (InTIME II).
    Age 65–74 = 2, ≥ 75 = 3; DM / HTN / angina history = 1; SBP < 100 mmHg = 3;
    HR > 100 bpm = 2; Killip class II–IV = 2; weight < 67 kg = 1;
    anterior STE or LBBB = 1; time to reperfusion > 4 h = 1. Flags: 1 = present, 0 = absent.
    30-day mortality: 0 ≈ 0.8 %, 1 ≈ 1.6 %, 2 ≈ 2.2 %, 3 ≈ 4.4 %, 4 ≈ 7.3 %,
    5 ≈ 12.4 %, 6 ≈ 16.1 %, 7 ≈ 23.4 %, 8 ≈ 26.8 %, > 8 ≈ 35.9 %.
    """
    flags = (dm_htn_angina, killip_2_4, anterior_ste_or_lbbb, time_to_treatment_gt_4h)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("Clinical criteria must be 0 or 1")
    if age < 0 or sbp <= 0 or hr <= 0 or weight <= 0:
        raise ValueError("Age must be non-negative; SBP, HR and weight must be positive")
    age_pts = 3 if age >= 75 else 2 if age >= 65 else 0
    return (age_pts + dm_htn_angina + (3 if sbp < 100 else 0) + (2 if hr > 100 else 0)
            + 2 * killip_2_4 + int(weight < 67) + anterior_ste_or_lbbb + time_to_treatment_gt_4h)


def sgarbossa(concordant_ste: int, concordant_std_v1_v3: int, discordant_ste_5mm: int) -> int:
    """
    Sgarbossa criteria for acute MI in the presence of LBBB or ventricular paced rhythm (0–10),
    Sgarbossa 1996. Concordant ST elevation ≥ 1 mm in any lead = 5;
    concordant ST depression ≥ 1 mm in V1–V3 = 3; excessively discordant ST elevation ≥ 5 mm = 2.
    Flags: 1 = present, 0 = absent. Score ≥ 3 is ≈ 98 % specific for acute MI (low sensitivity).
    """
    flags = (concordant_ste, concordant_std_v1_v3, discordant_ste_5mm)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("ECG criteria must be 0 or 1")
    return 5 * concordant_ste + 3 * concordant_std_v1_v3 + 2 * discordant_ste_5mm


def smith_modified_sgarbossa(concordant_ste: int, concordant_std_v1_v3: int,
                             discordant_ste_mm: float, s_wave_depth_mm: float) -> float:
    """
    Smith-modified Sgarbossa criteria for acute coronary occlusion in LBBB / paced rhythm
    (Smith 2012). Positive if any: concordant ST elevation ≥ 1 mm in any lead; concordant
    ST depression ≥ 1 mm in V1–V3; or excessively discordant ST elevation with
    ST/S ratio ≥ 0.25 (STE magnitude ÷ preceding S-wave depth, worst lead).
    Flags: 1 = present, 0 = absent. Returns the discordant ST/S ratio (rounded to 2 dp);
    use smith_sgarbossa_positive() for the overall verdict.
    """
    if any(f not in (0, 1) for f in (concordant_ste, concordant_std_v1_v3)):
        raise ValueError("Concordance criteria must be 0 or 1")
    if discordant_ste_mm < 0 or s_wave_depth_mm < 0:
        raise ValueError("ST elevation and S-wave depth must be non-negative")
    if s_wave_depth_mm == 0:
        if discordant_ste_mm > 0:
            raise ValueError("S-wave depth must be positive when discordant ST elevation is present")
        return 0.0
    return round(discordant_ste_mm / s_wave_depth_mm, 2)


def smith_sgarbossa_positive(concordant_ste: int, concordant_std_v1_v3: int,
                             discordant_ste_mm: float, s_wave_depth_mm: float) -> bool:
    """True if any Smith-modified Sgarbossa criterion is met (ST/S ratio ≥ 0.25)."""
    ratio = smith_modified_sgarbossa(concordant_ste, concordant_std_v1_v3, discordant_ste_mm, s_wave_depth_mm)
    return bool(concordant_ste or concordant_std_v1_v3 or ratio >= 0.25)


def revised_cardiac_risk_index(high_risk_surgery: int, ischemic_heart_disease: int, heart_failure: int,
                               cerebrovascular_disease: int, insulin_diabetes: int,
                               creatinine_gt_2: int) -> int:
    """
    Revised Cardiac Risk Index (Lee 1999) for perioperative major cardiac events (0–6).
    One point each: high-risk surgery (intraperitoneal, intrathoracic, suprainguinal vascular);
    ischaemic heart disease; congestive heart failure; cerebrovascular disease;
    insulin-treated diabetes; preoperative creatinine > 2.0 mg/dL (> 177 µmol/L).
    Flags: 1 = present, 0 = absent. Class I = 0, II = 1, III = 2, IV ≥ 3.
    30-day MI/cardiac arrest/death (Duceppe 2017): 0 ≈ 3.9 %, 1 ≈ 6.0 %, 2 ≈ 10.1 %, ≥ 3 ≈ 15 %.
    """
    flags = (high_risk_surgery, ischemic_heart_disease, heart_failure,
             cerebrovascular_disease, insulin_diabetes, creatinine_gt_2)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("RCRI criteria must be 0 or 1")
    return sum(flags)


def stop_bang(snoring: int, tired: int, observed_apnoea: int, pressure: int,
              bmi_gt_35: int, age_gt_50: int, neck_gt_40cm: int, male: int) -> int:
    """
    STOP-Bang questionnaire for obstructive sleep apnoea risk (Chung 2008), 0–8.
    One point each: Snoring loudly; Tired/sleepy in daytime; Observed apnoea/choking;
    high blood Pressure (treated or untreated); BMI > 35 kg/m²; Age > 50 y;
    Neck circumference > 40 cm; male sex.
    Flags: 1 = yes, 0 = no. 0–2 low, 3–4 intermediate, 5–8 high risk of moderate–severe OSA.
    """
    flags = (snoring, tired, observed_apnoea, pressure, bmi_gt_35, age_gt_50, neck_gt_40cm, male)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("STOP-Bang items must be 0 or 1")
    return sum(flags)


def ariscat_score(age: float, spo2: float, respiratory_infection: int, anaemia: int,
                  incision: str, duration_h: float, emergency: int) -> int:
    """
    ARISCAT score for postoperative pulmonary complications (Canet 2010), 0–123.
    Age ≤ 50 = 0, 51–80 = 3, > 80 = 16; preop SpO2 ≥ 96 % = 0, 91–95 = 8, ≤ 90 = 24;
    respiratory infection in last month 17; preop anaemia (Hb ≤ 10 g/dL) 11;
    incision peripheral 0 / upper abdominal 15 / intrathoracic 24;
    duration < 2 h = 0, 2–3 h = 16, > 3 h = 23; emergency surgery 8.
    < 26 low (≈ 1.6 %), 26–44 intermediate (≈ 13.3 %), ≥ 45 high risk (≈ 42.1 %).
    """
    if any(f not in (0, 1) for f in (respiratory_infection, anaemia, emergency)):
        raise ValueError("ARISCAT flags must be 0 or 1")
    if age < 0 or not (0 < spo2 <= 100) or duration_h < 0:
        raise ValueError("Invalid age, SpO2 or duration")
    incision_pts = {"peripheral": 0, "upper_abdominal": 15, "intrathoracic": 24}
    if incision not in incision_pts:
        raise ValueError("Incision must be peripheral, upper_abdominal or intrathoracic")
    score = 0 if age <= 50 else 3 if age <= 80 else 16
    score += 0 if spo2 >= 96 else 8 if spo2 > 90 else 24
    score += 17 * respiratory_infection + 11 * anaemia + 8 * emergency + incision_pts[incision]
    score += 0 if duration_h < 2 else 16 if duration_h <= 3 else 23
    return score


def apfel_score(female: int, non_smoker: int, ponv_history: int, postop_opioids: int) -> int:
    """
    Simplified Apfel score for postoperative nausea and vomiting (Apfel 1999), 0–4.
    One point each: female sex; non-smoker; history of PONV or motion sickness;
    postoperative opioids anticipated.
    Flags: 1 = yes, 0 = no. Approximate PONV risk 10 / 21 / 39 / 61 / 79 % for 0–4 points.
    """
    flags = (female, non_smoker, ponv_history, postop_opioids)
    if any(f not in (0, 1) for f in flags):
        raise ValueError("Apfel items must be 0 or 1")
    return sum(flags)


def surgical_apgar_score(ebl_ml: float, lowest_map: float, lowest_hr: float) -> int:
    """
    Surgical Apgar Score (Gawande 2007), 0–10, from intraoperative data.
    Estimated blood loss > 1000 mL = 0, 601–1000 = 1, 101–600 = 2, ≤ 100 = 3;
    lowest MAP < 40 mmHg = 0, 40–54 = 1, 55–69 = 2, ≥ 70 = 3;
    lowest heart rate > 85 = 0, 76–85 = 1, 66–75 = 2, 56–65 = 3, ≤ 55 = 4.
    0–4 high risk of major complications/death, 5–6 intermediate, 7–10 low risk.
    """
    if ebl_ml < 0 or lowest_map <= 0 or lowest_hr <= 0:
        raise ValueError("Blood loss must be ≥ 0; MAP and heart rate must be > 0")
    score = 0 if ebl_ml > 1000 else 1 if ebl_ml > 600 else 2 if ebl_ml > 100 else 3
    score += 0 if lowest_map < 40 else 1 if lowest_map < 55 else 2 if lowest_map < 70 else 3
    score += 0 if lowest_hr > 85 else 1 if lowest_hr > 75 else 2 if lowest_hr > 65 else 3 if lowest_hr > 55 else 4
    return score


def aldrete_score(activity: int, respiration: int, circulation: int, consciousness: int, oxygenation: int) -> int:
    """
    Modified Aldrete score for post-anaesthesia recovery (Aldrete 1995), 0–10.
    Each item 0–2: activity (moves 4 / 2 / 0 limbs), respiration (deep breath and cough /
    dyspnoea or limited / apnoeic), circulation (BP within ±20 / ±20–49 / ±≥ 50 % of
    pre-anaesthetic), consciousness (fully awake / arousable / unresponsive), oxygenation
    (SpO2 > 92 % on air / needs O2 to keep > 90 % / < 90 % despite O2).
    Score ≥ 9 is the usual threshold for discharge from PACU phase I.
    """
    items = (activity, respiration, circulation, consciousness, oxygenation)
    if any(i not in (0, 1, 2) for i in items):
        raise ValueError("Aldrete items must be 0, 1 or 2")
    return sum(items)


def simplified_pesi(age: float, cancer: bool, chronic_cardiopulmonary: bool, heart_rate: float,
                    systolic_bp: float, spo2: float) -> int:
    """
    Simplified Pulmonary Embolism Severity Index (sPESI; Jiménez 2010), 0–6.
    1 point each: age > 80 y, cancer, chronic cardiopulmonary disease (heart failure or
    chronic lung disease), HR ≥ 110 bpm, SBP < 100 mmHg, SpO2 < 90 %.
    0 = low risk (30-day mortality ≈ 1.0 %); ≥ 1 = high risk (≈ 10.9 %).
    """
    if age < 0 or heart_rate < 0 or systolic_bp < 0 or not 0 <= spo2 <= 100:
        raise ValueError("Age, HR and SBP must be non-negative and SpO2 0–100 %")
    return sum((age > 80, bool(cancer), bool(chronic_cardiopulmonary), heart_rate >= 110,
                systolic_bp < 100, spo2 < 90))


def revised_geneva(age: float, previous_dvt_pe: bool, surgery_or_fracture: bool, active_malignancy: bool,
                   unilateral_leg_pain: bool, haemoptysis: bool, heart_rate: float,
                   leg_palpation_pain_oedema: bool) -> int:
    """
    Revised Geneva score for clinical probability of pulmonary embolism (Le Gal 2006), 0–22.
    Age > 65 = 1, previous DVT/PE = 3, surgery or lower-limb fracture within 1 month = 2,
    active malignancy = 2, unilateral lower-limb pain = 3, haemoptysis = 2,
    HR 75–94 = 3 or HR ≥ 95 = 5, pain on deep venous palpation and unilateral oedema = 4.
    0–3 low (≈ 8 % PE), 4–10 intermediate (≈ 28 %), ≥ 11 high probability (≈ 74 %).
    """
    if age < 0 or heart_rate < 0:
        raise ValueError("Age and heart rate must be non-negative")
    score = (age > 65) + 3 * bool(previous_dvt_pe) + 2 * bool(surgery_or_fracture) + 2 * bool(active_malignancy)
    score += 3 * bool(unilateral_leg_pain) + 2 * bool(haemoptysis) + 4 * bool(leg_palpation_pain_oedema)
    score += 5 if heart_rate >= 95 else 3 if heart_rate >= 75 else 0
    return int(score)


def bova_score(systolic_bp: float, elevated_troponin: bool, rv_dysfunction: bool, heart_rate: float) -> int:
    """
    BOVA score for 30-day PE-related complications in normotensive PE (Bova 2014), 0–7.
    SBP 90–100 mmHg = 2, elevated cardiac troponin = 2, RV dysfunction (echo or CT) = 2,
    HR ≥ 110 bpm = 1. Stage I 0–2 (≈ 4 %), stage II 3–4 (≈ 11 %), stage III > 4 (≈ 29 %).
    SBP < 90 mmHg is haemodynamically unstable (high-risk) PE, where BOVA does not apply.
    """
    if heart_rate < 0:
        raise ValueError("Heart rate must be non-negative")
    if systolic_bp < 90:
        raise ValueError("SBP < 90 mmHg = high-risk (unstable) PE; BOVA applies to normotensive PE only")
    score = 2 * (systolic_bp <= 100) + 2 * bool(elevated_troponin) + 2 * bool(rv_dysfunction)
    return int(score + (heart_rate >= 110))


HESTIA_ITEMS = (
    "Haemodynamically unstable (SBP < 100 mmHg with HR > 100, needing ICU care, or per clinician)",
    "Thrombolysis or embolectomy necessary",
    "Active bleeding or high risk of bleeding",
    "More than 24 h of supplemental O2 needed to keep SpO2 > 90 %",
    "PE diagnosed during anticoagulant treatment",
    "Severe pain needing IV analgesia for more than 24 h",
    "Medical or social reason for admission > 24 h",
    "Creatinine clearance < 30 mL/min",
    "Severe liver impairment",
    "Pregnant",
    "Documented history of heparin-induced thrombocytopenia",
)


def hestia_criteria(criteria) -> int:
    """
    Hestia exclusion criteria for outpatient treatment of acute PE (Zondag 2011).
    Takes 11 yes/no answers in HESTIA_ITEMS order; returns the number present.
    0 = eligible for outpatient treatment (3-month recurrent VTE ≈ 2 %, mortality ≈ 1 %);
    ≥ 1 = not eligible — admit.
    """
    criteria = tuple(criteria)
    if len(criteria) != len(HESTIA_ITEMS):
        raise ValueError(f"Hestia requires exactly {len(HESTIA_ITEMS)} answers")
    return sum(bool(c) for c in criteria)


PADUA_ITEMS = (
    ("Active cancer (metastases and/or chemo/radiotherapy within 6 months)", 3),
    ("Previous VTE (excluding superficial vein thrombosis)", 3),
    ("Reduced mobility (bed rest with bathroom privileges ≥ 3 days)", 3),
    ("Known thrombophilic condition", 3),
    ("Recent trauma and/or surgery (≤ 1 month)", 2),
    ("Age ≥ 70 years", 1),
    ("Heart and/or respiratory failure", 1),
    ("Acute myocardial infarction or ischaemic stroke", 1),
    ("Acute infection and/or rheumatological disorder", 1),
    ("Obesity (BMI ≥ 30 kg/m²)", 1),
    ("Ongoing hormonal treatment", 1),
)


def padua_score(criteria) -> int:
    """
    Padua Prediction Score for VTE risk in hospitalised medical patients (Barbar 2010), 0–20.
    Takes 11 yes/no answers in PADUA_ITEMS order; returns the weighted sum.
    ≥ 4 = high risk (≈ 11 % VTE without prophylaxis) → pharmacological prophylaxis
    unless contraindicated; < 4 = low risk (≈ 0.3 %).
    """
    criteria = tuple(criteria)
    if len(criteria) != len(PADUA_ITEMS):
        raise ValueError(f"Padua requires exactly {len(PADUA_ITEMS)} answers")
    return sum(w for c, (_, w) in zip(criteria, PADUA_ITEMS) if c)


IMPROVE_VTE_ITEMS = (
    ("Previous VTE", 3),
    ("Known thrombophilia", 2),
    ("Current lower-limb paralysis", 2),
    ("Current cancer", 2),
    ("Immobilised ≥ 7 days", 1),
    ("ICU/CCU stay", 1),
    ("Age > 60 years", 1),
)


def improve_vte_score(criteria) -> int:
    """
    IMPROVE VTE risk score for hospitalised medical patients (Spyropoulos 2011), 0–12.
    Takes 7 yes/no answers in IMPROVE_VTE_ITEMS order; returns the weighted sum.
    0–1 = low risk (3-month VTE < 1 %); 2–3 = moderate (≈ 1–2 %);
    ≥ 4 = high risk (≈ 6 %) → pharmacological prophylaxis unless contraindicated.
    """
    criteria = tuple(criteria)
    if len(criteria) != len(IMPROVE_VTE_ITEMS):
        raise ValueError(f"IMPROVE VTE requires exactly {len(IMPROVE_VTE_ITEMS)} answers")
    return sum(w for c, (_, w) in zip(criteria, IMPROVE_VTE_ITEMS) if c)


IMPROVE_BLEED_ITEMS = (
    ("Active gastroduodenal ulcer", 4.5),
    ("Bleeding in the 3 months before admission", 4),
    ("Platelet count < 50 ×10⁹/L", 4),
    ("Age ≥ 85 years", 3.5),
    ("Hepatic failure (INR > 1.5)", 2.5),
    ("Severe renal failure (GFR < 30 mL/min/m²)", 2.5),
    ("ICU/CCU stay", 2.5),
    ("Central venous catheter", 2),
    ("Rheumatic disease", 2),
    ("Current cancer", 2),
    ("Age 40–84 years", 1.5),
    ("Male sex", 1),
    ("Moderate renal failure (GFR 30–59 mL/min/m²)", 1),
)

# (index, index) pairs that cannot both be true: age bands and renal-failure bands.
_IMPROVE_BLEED_EXCLUSIVE = ((3, 10), (5, 12))


def improve_bleeding_score(criteria) -> float:
    """
    IMPROVE bleeding risk score for hospitalised medical patients (Decousus 2011), 0–30.5.
    Takes 13 yes/no answers in IMPROVE_BLEED_ITEMS order; returns the weighted sum.
    Age bands (40–84 vs ≥ 85) and renal bands (GFR 30–59 vs < 30) are mutually exclusive.
    ≥ 7 = high risk of major/clinically relevant bleeding (≈ 7.9 % vs 1.5 % at 14 days)
    → favour mechanical over pharmacological VTE prophylaxis.
    """
    criteria = tuple(bool(c) for c in criteria)
    if len(criteria) != len(IMPROVE_BLEED_ITEMS):
        raise ValueError(f"IMPROVE bleeding requires exactly {len(IMPROVE_BLEED_ITEMS)} answers")
    for a, b in _IMPROVE_BLEED_EXCLUSIVE:
        if criteria[a] and criteria[b]:
            raise ValueError(f"'{IMPROVE_BLEED_ITEMS[a][0]}' and '{IMPROVE_BLEED_ITEMS[b][0]}' are mutually exclusive")
    return sum(w for c, (_, w) in zip(criteria, IMPROVE_BLEED_ITEMS) if c)


WELLS_DVT_ITEMS = (
    ("Active cancer (treatment within 6 months or palliative)", 1),
    ("Paralysis, paresis or recent plaster immobilisation of the leg", 1),
    ("Bedridden ≥ 3 days or major surgery within 12 weeks", 1),
    ("Localised tenderness along the deep venous system", 1),
    ("Entire leg swollen", 1),
    ("Calf swelling > 3 cm vs asymptomatic side (10 cm below tibial tuberosity)", 1),
    ("Pitting oedema confined to the symptomatic leg", 1),
    ("Collateral superficial veins (non-varicose)", 1),
    ("Previously documented DVT", 1),
    ("Alternative diagnosis at least as likely as DVT", -2),
)


def wells_dvt(criteria) -> int:
    """
    Wells score for deep vein thrombosis (Wells 2003), −2 to 9.
    Takes 10 yes/no answers in WELLS_DVT_ITEMS order; returns the weighted sum.
    Two-tier: ≥ 2 = DVT likely (≈ 28 %) → compression ultrasound;
    ≤ 1 = DVT unlikely (≈ 6 %) → D-dimer, and a negative D-dimer excludes DVT.
    """
    criteria = tuple(criteria)
    if len(criteria) != len(WELLS_DVT_ITEMS):
        raise ValueError(f"Wells DVT requires exactly {len(WELLS_DVT_ITEMS)} answers")
    return sum(w for c, (_, w) in zip(criteria, WELLS_DVT_ITEMS) if c)


CAPRINI_ITEMS = (
    ("Age 41–60 years", 1),
    ("Minor surgery planned", 1),
    ("BMI > 25 kg/m²", 1),
    ("Swollen legs (current)", 1),
    ("Varicose veins", 1),
    ("Pregnant or postpartum", 1),
    ("History of unexplained stillborn, recurrent spontaneous abortion (≥ 3)", 1),
    ("Oral contraceptives or hormone replacement therapy", 1),
    ("Sepsis (< 1 month)", 1),
    ("Serious lung disease incl. pneumonia (< 1 month)", 1),
    ("Abnormal pulmonary function", 1),
    ("Acute myocardial infarction", 1),
    ("Congestive heart failure (< 1 month)", 1),
    ("History of inflammatory bowel disease", 1),
    ("Medical patient currently at bed rest", 1),
    ("Age 61–74 years", 2),
    ("Arthroscopic surgery", 2),
    ("Major open surgery (> 45 min)", 2),
    ("Laparoscopic surgery (> 45 min)", 2),
    ("Malignancy (present or previous)", 2),
    ("Confined to bed (> 72 h)", 2),
    ("Immobilising plaster cast", 2),
    ("Central venous access", 2),
    ("Age ≥ 75 years", 3),
    ("History of VTE", 3),
    ("Family history of VTE", 3),
    ("Factor V Leiden", 3),
    ("Prothrombin 20210A", 3),
    ("Lupus anticoagulant", 3),
    ("Anticardiolipin antibodies", 3),
    ("Elevated serum homocysteine", 3),
    ("Heparin-induced thrombocytopenia", 3),
    ("Other congenital or acquired thrombophilia", 3),
    ("Stroke (< 1 month)", 5),
    ("Elective major lower-extremity arthroplasty", 5),
    ("Hip, pelvis or leg fracture", 5),
    ("Acute spinal cord injury (< 1 month)", 5),
)

# Indices of the three age bands; at most one may be selected.
_CAPRINI_AGE_BANDS = (0, 15, 23)


def caprini_score(criteria) -> int:
    """
    Caprini risk assessment model for surgical VTE risk (Caprini 2005), 0–78.
    Takes 37 yes/no answers in CAPRINI_ITEMS order; returns the weighted sum.
    Age bands (41–60, 61–74, ≥ 75) are mutually exclusive.
    0 very low, 1–2 low, 3–4 moderate, ≥ 5 high risk of postoperative VTE.
    """
    criteria = tuple(bool(c) for c in criteria)
    if len(criteria) != len(CAPRINI_ITEMS):
        raise ValueError(f"Caprini requires exactly {len(CAPRINI_ITEMS)} answers")
    if sum(criteria[i] for i in _CAPRINI_AGE_BANDS) > 1:
        raise ValueError("Select at most one Caprini age band")
    return sum(w for c, (_, w) in zip(criteria, CAPRINI_ITEMS) if c)


CIWA_AR_ITEMS = (
    ("Nausea and vomiting", 7),
    ("Tremor", 7),
    ("Paroxysmal sweats", 7),
    ("Anxiety", 7),
    ("Agitation", 7),
    ("Tactile disturbances", 7),
    ("Auditory disturbances", 7),
    ("Visual disturbances", 7),
    ("Headache, fullness in head", 7),
    ("Orientation and clouding of sensorium", 4),
)


def ciwa_ar(scores) -> int:
    """
    Clinical Institute Withdrawal Assessment for Alcohol, revised (Sullivan 1989), 0–67.
    Takes 10 item scores in CIWA_AR_ITEMS order (nine items 0–7, orientation 0–4).
    < 8 minimal, 8–15 moderate, >= 16 severe withdrawal (risk of seizures/delirium tremens).
    """
    scores = tuple(scores)
    if len(scores) != len(CIWA_AR_ITEMS):
        raise ValueError(f"CIWA-Ar requires exactly {len(CIWA_AR_ITEMS)} item scores")
    for s, (name, mx) in zip(scores, CIWA_AR_ITEMS):
        if s != int(s) or not 0 <= s <= mx:
            raise ValueError(f"{name} must be an integer 0–{mx}")
    return int(sum(scores))


COWS_ITEMS = (
    ("Resting pulse rate", 4),
    ("Sweating", 4),
    ("Restlessness", 5),
    ("Pupil size", 5),
    ("Bone or joint aches", 4),
    ("Runny nose or tearing", 4),
    ("GI upset", 5),
    ("Tremor", 4),
    ("Yawning", 4),
    ("Anxiety or irritability", 4),
    ("Gooseflesh skin", 5),
)


def cows_score(scores) -> int:
    """
    Clinical Opiate Withdrawal Scale (Wesson & Ling 2003), 0–48.
    Takes 11 item scores in COWS_ITEMS order.
    5–12 mild, 13–24 moderate, 25–36 moderately severe, > 36 severe withdrawal.
    """
    scores = tuple(scores)
    if len(scores) != len(COWS_ITEMS):
        raise ValueError(f"COWS requires exactly {len(COWS_ITEMS)} item scores")
    for s, (name, mx) in zip(scores, COWS_ITEMS):
        if s != int(s) or not 0 <= s <= mx:
            raise ValueError(f"{name} must be an integer 0–{mx}")
    return int(sum(scores))


RASS_LEVELS = (
    (4, "Combative — overtly combative, violent, immediate danger to staff"),
    (3, "Very agitated — pulls or removes tubes/catheters, aggressive"),
    (2, "Agitated — frequent non-purposeful movement, fights ventilator"),
    (1, "Restless — anxious but movements not aggressive or vigorous"),
    (0, "Alert and calm"),
    (-1, "Drowsy — sustained awakening (eye contact > 10 s) to voice"),
    (-2, "Light sedation — briefly awakens (eye contact < 10 s) to voice"),
    (-3, "Moderate sedation — movement or eye opening to voice, no eye contact"),
    (-4, "Deep sedation — no response to voice, movement or eye opening to physical stimulation"),
    (-5, "Unarousable — no response to voice or physical stimulation"),
)


def rass(level) -> str:
    """
    Richmond Agitation-Sedation Scale (Sessler 2002), +4 to −5.
    Returns the descriptor for an integer level; target for most ventilated patients is 0 to −2.
    """
    if level != int(level):
        raise ValueError("RASS level must be an integer from −5 to +4")
    for v, desc in RASS_LEVELS:
        if v == level:
            return desc
    raise ValueError("RASS level must be an integer from −5 to +4")


CPOT_ITEMS = (
    ("Facial expression", 2),
    ("Body movements", 2),
    ("Muscle tension", 2),
    ("Compliance with ventilator (intubated) or vocalisation (extubated)", 2),
)


def cpot(scores) -> int:
    """
    Critical-Care Pain Observation Tool (Gélinas 2006), 0–8.
    Takes 4 item scores (0–2 each) in CPOT_ITEMS order.
    > 2 indicates significant pain in patients unable to self-report.
    """
    scores = tuple(scores)
    if len(scores) != len(CPOT_ITEMS):
        raise ValueError(f"CPOT requires exactly {len(CPOT_ITEMS)} item scores")
    for s, (name, mx) in zip(scores, CPOT_ITEMS):
        if s != int(s) or not 0 <= s <= mx:
            raise ValueError(f"{name} must be an integer 0–{mx}")
    return int(sum(scores))


BPS_ITEMS = (
    ("Facial expression", 1, 4),
    ("Upper limb movements", 1, 4),
    ("Compliance with ventilation", 1, 4),
)


def behavioral_pain_scale(scores) -> int:
    """
    Behavioral Pain Scale (Payen 2001), 3–12, for intubated sedated patients.
    Takes 3 item scores (1–4 each) in BPS_ITEMS order.
    > 5 indicates significant pain; 3 = no pain.
    """
    scores = tuple(scores)
    if len(scores) != len(BPS_ITEMS):
        raise ValueError(f"BPS requires exactly {len(BPS_ITEMS)} item scores")
    for s, (name, lo, hi) in zip(scores, BPS_ITEMS):
        if s != int(s) or not lo <= s <= hi:
            raise ValueError(f"{name} must be an integer {lo}–{hi}")
    return int(sum(scores))


ICDSC_ITEMS = (
    "Altered level of consciousness (exaggerated response or drowsiness to mild stimulation; not deep sedation/coma)",
    "Inattention (difficulty following conversation/instructions, easily distracted)",
    "Disorientation (to time, place or person)",
    "Hallucinations, delusions or psychosis",
    "Psychomotor agitation or retardation",
    "Inappropriate speech or mood",
    "Sleep/wake cycle disturbance",
    "Symptom fluctuation over 24 h",
)


def icdsc(criteria) -> int:
    """
    Intensive Care Delirium Screening Checklist (Bergeron 2001), 0–8.
    Takes 8 present/absent answers in ICDSC_ITEMS order over an 8–24 h shift.
    ≥ 4 = delirium; 1–3 = subsyndromal delirium; 0 = no delirium.
    Not valid if RASS −4/−5 (coma/deep sedation) — assess consciousness first.
    """
    criteria = tuple(criteria)
    if len(criteria) != len(ICDSC_ITEMS):
        raise ValueError(f"ICDSC requires exactly {len(ICDSC_ITEMS)} answers")
    return sum(bool(c) for c in criteria)


def cam_icu(acute_change: bool, inattention_errors: int, rass_level: int, disorganized_errors: int):
    """
    Confusion Assessment Method for the ICU (Ely 2001).
    Feature 1: acute change or fluctuating mental status.
    Feature 2: inattention — > 2 errors on 10-letter SAVEAHAART test (0–10).
    Feature 3: altered level of consciousness — RASS ≠ 0.
    Feature 4: disorganised thinking — > 1 error on 4 questions + command (0–5).
    Delirium = 1 AND 2 AND (3 OR 4). Returns True/False, or None if RASS −4/−5 (unable to assess).
    """
    if rass_level != int(rass_level) or not -5 <= rass_level <= 4:
        raise ValueError("RASS level must be an integer from −5 to +4")
    if inattention_errors != int(inattention_errors) or not 0 <= inattention_errors <= 10:
        raise ValueError("Inattention errors must be an integer 0–10")
    if disorganized_errors != int(disorganized_errors) or not 0 <= disorganized_errors <= 5:
        raise ValueError("Disorganised thinking errors must be an integer 0–5")
    if rass_level <= -4:
        return None
    f2 = inattention_errors > 2
    return bool(acute_change) and f2 and (rass_level != 0 or disorganized_errors > 1)


def murray_lung_injury_score(pf: float, cxr_quadrants: int, peep: float, compliance: float) -> float:
    """
    Murray Lung Injury Score (Murray 1988), 0–4 = mean of 4 components scored 0–4:
    P/F ≥ 300 / 225–299 / 175–224 / 100–174 / < 100;
    CXR quadrants with alveolar consolidation 0–4;
    PEEP (cmH2O) ≤ 5 / 6–8 / 9–11 / 12–14 / ≥ 15;
    static compliance (mL/cmH2O) ≥ 80 / 60–79 / 40–59 / 20–39 / ≤ 19.
    0 = no injury, 0.1–2.5 = mild–moderate, > 2.5 = severe (ECMO referral criterion ≥ 3).
    """
    if pf <= 0:
        raise ValueError("P/F ratio must be positive")
    if cxr_quadrants != int(cxr_quadrants) or not 0 <= cxr_quadrants <= 4:
        raise ValueError("CXR quadrants must be an integer 0–4")
    if peep < 0:
        raise ValueError("PEEP must be ≥ 0")
    if compliance <= 0:
        raise ValueError("Compliance must be positive")
    pf_pts = 0 if pf >= 300 else 1 if pf >= 225 else 2 if pf >= 175 else 3 if pf >= 100 else 4
    peep_pts = 0 if peep <= 5 else 1 if peep <= 8 else 2 if peep <= 11 else 3 if peep <= 14 else 4
    c_pts = 0 if compliance >= 80 else 1 if compliance >= 60 else 2 if compliance >= 40 else 3 if compliance >= 20 else 4
    return round((pf_pts + int(cxr_quadrants) + peep_pts + c_pts) / 4, 2)


def hacor_score(heart_rate: float, ph: float, gcs: int, pf: float, resp_rate: float) -> int:
    """
    HACOR score for non-invasive ventilation failure (Duan 2017), 0–25:
    Heart rate ≤ 120 = 0, ≥ 121 = 1;
    Acidosis pH ≥ 7.35 = 0, 7.30–7.34 = 2, 7.25–7.29 = 3, < 7.25 = 4;
    Consciousness GCS 15 = 0, 13–14 = 2, 11–12 = 5, ≤ 10 = 10;
    Oxygenation P/F ≥ 201 = 0, 176–200 = 2, 151–175 = 3, 126–150 = 4, 101–125 = 5, ≤ 100 = 6;
    Respiratory rate ≤ 30 = 0, 31–35 = 1, 36–40 = 2, 41–45 = 3, ≥ 46 = 4.
    > 5 after 1 h of NIV = high risk of failure (consider early intubation).
    """
    if heart_rate <= 0 or resp_rate <= 0 or pf <= 0:
        raise ValueError("Heart rate, respiratory rate and P/F must be positive")
    if not 6.5 <= ph <= 8.0:
        raise ValueError("pH must be between 6.5 and 8.0")
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3–15")
    hr_pts = 0 if heart_rate <= 120 else 1
    ph_pts = 0 if ph >= 7.35 else 2 if ph >= 7.30 else 3 if ph >= 7.25 else 4
    gcs_pts = 0 if gcs == 15 else 2 if gcs >= 13 else 5 if gcs >= 11 else 10
    pf_pts = 0 if pf > 200 else 2 if pf > 175 else 3 if pf > 150 else 4 if pf > 125 else 5 if pf > 100 else 6
    rr_pts = 0 if resp_rate <= 30 else 1 if resp_rate <= 35 else 2 if resp_rate <= 40 else 3 if resp_rate <= 45 else 4
    return hr_pts + ph_pts + gcs_pts + pf_pts + rr_pts


def ventilatory_ratio(minute_ventilation_l: float, paco2: float, pbw_kg: float) -> float:
    """
    Ventilatory ratio (Sinha 2009/2019), a bedside surrogate of dead space:
    VR = (VE_measured [mL/min] × PaCO2_measured) / (PBW × 100 mL/kg/min × 37.5 mmHg).
    Normal ≈ 1; > 2 marks high dead space and is associated with ARDS mortality.
    """
    if minute_ventilation_l <= 0 or paco2 <= 0 or pbw_kg <= 0:
        raise ValueError("Minute ventilation, PaCO2 and predicted body weight must be positive")
    return round((minute_ventilation_l * 1000 * paco2) / (pbw_kg * 100 * 37.5), 2)


def spo2_fio2_ratio(spo2: float, fio2: float):
    """
    SpO2/FiO2 ratio with Rice 2007 imputed P/F (FiO2 as fraction 0–1):
    S/F = SpO2 / FiO2; estimated P/F = (S/F − 64) / 0.84.
    S/F 235 ≈ P/F 200, S/F 315 ≈ P/F 300 (Kigali ARDS: S/F ≤ 315 with SpO2 ≤ 97 %).
    Only valid when SpO2 ≤ 97 % (flat top of the dissociation curve). Returns (S/F, est. P/F).
    """
    if not 0 < spo2 <= 100:
        raise ValueError("SpO2 must be between 0 and 100 %")
    if not 0 < fio2 <= 1:
        raise ValueError("FiO2 must be between 0 and 1")
    sf = spo2 / fio2
    return round(sf, 1), round((sf - 64) / 0.84, 1)


def oxygenation_saturation_index(fio2: float, mean_airway_pressure: float, spo2: float) -> float:
    """
    Oxygenation saturation index (Thomas 2010; PALICC 2015/2023) = FiO2 × MAP × 100 / SpO2.
    FiO2 as fraction 0–1, mean airway pressure in cmH2O, SpO2 in % (valid only with SpO2 ≤ 97 %).
    Non-invasive surrogate of the oxygenation index. PALICC-1 PARDS severity:
    5–7.5 mild, 7.5–12.3 moderate, ≥ 12.3 severe (PALICC-2: < 7.5 mild/moderate, ≥ 7.5 severe).
    """
    if not 0 < fio2 <= 1:
        raise ValueError("FiO2 must be between 0 and 1")
    if mean_airway_pressure < 0:
        raise ValueError("Mean airway pressure must be non-negative")
    if not 0 < spo2 <= 100:
        raise ValueError("SpO2 must be between 0 and 100 %")
    return round(fio2 * mean_airway_pressure * 100 / spo2, 1)


def mnutric_score(age: float, apache_ii: float, sofa: float, comorbidities: int, days_hospital_to_icu: float) -> int:
    """
    Modified NUTRIC score (Rahman 2016; NUTRIC without IL-6), 0–9, nutrition risk in ICU:
    Age < 50 = 0, 50–74 = 1, ≥ 75 = 2; APACHE II < 15 = 0, 15–19 = 1, 20–27 = 2, ≥ 28 = 3;
    SOFA < 6 = 0, 6–9 = 1, ≥ 10 = 2; comorbidities 0–1 = 0, ≥ 2 = 1;
    days from hospital to ICU admission 0 to < 1 = 0, ≥ 1 = 1.
    ≥ 5 high nutrition risk (likely to benefit from aggressive nutrition therapy); 0–4 low risk.
    """
    if age < 0 or days_hospital_to_icu < 0:
        raise ValueError("Age and days from hospital to ICU admission must be non-negative")
    if not 0 <= apache_ii <= 71:
        raise ValueError("APACHE II must be between 0 and 71")
    if not 0 <= sofa <= 24:
        raise ValueError("SOFA must be between 0 and 24")
    if comorbidities != int(comorbidities) or comorbidities < 0:
        raise ValueError("Comorbidities must be a non-negative integer")
    age_pts = 0 if age < 50 else 1 if age < 75 else 2
    ap_pts = 0 if apache_ii < 15 else 1 if apache_ii < 20 else 2 if apache_ii < 28 else 3
    sofa_pts = 0 if sofa < 6 else 1 if sofa < 10 else 2
    return age_pts + ap_pts + sofa_pts + (1 if comorbidities >= 2 else 0) + (1 if days_hospital_to_icu >= 1 else 0)


def penn_state_rmr(weight_kg: float, height_cm: float, age: float, sex: str,
                   minute_ventilation: float, tmax_c: float) -> tuple:
    """
    Penn State equation for resting metabolic rate in mechanically ventilated adults (kcal/day).
    Mifflin-St Jeor = 10 × wt(kg) + 6.25 × ht(cm) − 5 × age + 5 (male) or − 161 (female).
    2003b: RMR = Mifflin × 0.96 + VE(L/min) × 31 + Tmax(°C) × 167 − 6212.
    Modified 2010 (age ≥ 60 and BMI ≥ 30): RMR = Mifflin × 0.71 + VE × 64 + Tmax × 85 − 3085.
    Returns (RMR kcal/day rounded, equation label).
    """
    if weight_kg <= 0 or height_cm <= 0:
        raise ValueError("Weight and height must be positive")
    if age < 0:
        raise ValueError("Age must be non-negative")
    if minute_ventilation < 0:
        raise ValueError("Minute ventilation must be non-negative")
    if not 30 <= tmax_c <= 45:
        raise ValueError("Tmax must be between 30 and 45 °C")
    s = sex.strip().lower()
    if s not in ("male", "female", "m", "f"):
        raise ValueError("Sex must be 'male' or 'female'")
    mifflin = 10 * weight_kg + 6.25 * height_cm - 5 * age + (5 if s.startswith("m") else -161)
    bmi = weight_kg / (height_cm / 100) ** 2
    if age >= 60 and bmi >= 30:
        return round(mifflin * 0.71 + minute_ventilation * 64 + tmax_c * 85 - 3085), "Penn State 2010 (modified)"
    return round(mifflin * 0.96 + minute_ventilation * 31 + tmax_c * 167 - 6212), "Penn State 2003b"


def nitrogen_balance(protein_intake_g: float, uun_g_per_day: float, insensible_losses_g: float = 4.0) -> float:
    """
    24-hour nitrogen balance (g N/day) = protein intake (g) / 6.25 − (UUN (g/24 h) + insensible losses).
    Insensible (faecal, skin, non-urea urinary) losses conventionally 4 g/day (2–4 g used in practice).
    Positive = anabolic; 0 to −5 mild, −5 to −10 moderate, < −10 severe catabolism.
    """
    if protein_intake_g < 0 or uun_g_per_day < 0 or insensible_losses_g < 0:
        raise ValueError("Protein intake, UUN and insensible losses must be non-negative")
    return round(protein_intake_g / 6.25 - (uun_g_per_day + insensible_losses_g), 1)


def refeeding_risk_nice(bmi: float, weight_loss_pct: float, days_little_intake: float,
                        low_electrolytes: bool = False, alcohol_or_drugs: bool = False) -> tuple:
    """
    NICE CG32 (2006) criteria for high risk of refeeding syndrome.
    High risk if ONE of: BMI < 16; unintentional weight loss > 15 % in 3–6 months;
    little or no nutritional intake > 10 days; low K/PO4/Mg before feeding.
    Or TWO of: BMI < 18.5; weight loss > 10 % in 3–6 months; little/no intake > 5 days;
    history of alcohol misuse or drugs (insulin, chemotherapy, antacids, diuretics).
    Returns (high_risk: bool, list of criteria met).
    """
    if bmi <= 0:
        raise ValueError("BMI must be positive")
    if not 0 <= weight_loss_pct < 100:
        raise ValueError("Weight loss must be between 0 and 100 %")
    if days_little_intake < 0:
        raise ValueError("Days of little or no intake must be non-negative")
    major = [label for label, hit in (
        ("BMI < 16", bmi < 16),
        ("weight loss > 15 %", weight_loss_pct > 15),
        ("little/no intake > 10 days", days_little_intake > 10),
        ("low K/PO4/Mg before feeding", low_electrolytes),
    ) if hit]
    minor = [label for label, hit in (
        ("BMI < 18.5", bmi < 18.5),
        ("weight loss > 10 %", weight_loss_pct > 10),
        ("little/no intake > 5 days", days_little_intake > 5),
        ("alcohol misuse or relevant drugs", alcohol_or_drugs),
    ) if hit]
    return bool(major) or len(minor) >= 2, major + [m for m in minor if m not in major]


def propofol_calories(dose_mcg_kg_min: float, weight_kg: float, concentration_mg_ml: float = 10.0) -> tuple:
    """
    Non-nutritional calories from propofol (10 % lipid emulsion carrier, 1.1 kcal/mL for 1 % and 2 %).
    Rate (mL/h) = dose (mcg/kg/min) × weight (kg) × 60 / 1000 / concentration (mg/mL).
    Returns (mL/day, kcal/day) to subtract from the feeding target (ASPEN/SCCM 2016, ESPEN 2019).
    """
    if dose_mcg_kg_min < 0:
        raise ValueError("Propofol dose must be non-negative")
    if weight_kg <= 0:
        raise ValueError("Weight must be positive")
    if concentration_mg_ml not in (10, 20):
        raise ValueError("Concentration must be 10 (1 %) or 20 (2 %) mg/mL")
    ml_day = dose_mcg_kg_min * weight_kg * 60 / 1000 / concentration_mg_ml * 24
    return round(ml_day, 1), round(ml_day * 1.1)


def aspen_nutrition_targets(weight_kg: float, height_cm: float, sex: str) -> tuple:
    """
    ASPEN/SCCM 2016 weight-based energy and protein targets for critically ill adults
    (when indirect calorimetry is unavailable).
    BMI < 30: 25–30 kcal/kg actual weight; protein 1.2–2.0 g/kg actual weight.
    BMI 30–50: 11–14 kcal/kg actual weight (hypocaloric, high-protein);
    BMI > 50: 22–25 kcal/kg ideal body weight.
    Obese protein: 2.0 g/kg IBW for BMI 30–40, 2.5 g/kg IBW for BMI ≥ 40.
    Returns (kcal_low, kcal_high, protein_low_g, protein_high_g, bmi, basis).
    """
    if weight_kg <= 0 or height_cm <= 0:
        raise ValueError("Weight and height must be positive")
    if sex.strip().lower() not in ("male", "female", "m", "f"):
        raise ValueError("Sex must be 'male' or 'female'")
    bmi = round(weight_kg / (height_cm / 100) ** 2, 1)
    if bmi < 30:
        return (round(weight_kg * 25), round(weight_kg * 30),
                round(weight_kg * 1.2, 1), round(weight_kg * 2.0, 1), bmi, "actual weight (BMI < 30)")
    ibw = ideal_body_weight(height_cm, sex.strip())
    protein = round(ibw * (2.0 if bmi < 40 else 2.5), 1)
    if bmi <= 50:
        return (round(weight_kg * 11), round(weight_kg * 14), protein, protein, bmi,
                f"hypocaloric: actual weight for kcal, IBW {ibw} kg for protein (BMI 30–50)")
    return (round(ibw * 22), round(ibw * 25), protein, protein, bmi,
            f"hypocaloric: IBW {ibw} kg for kcal and protein (BMI > 50)")


def kdigo_aki_stage(baseline_cr: float, current_cr: float, uo_ml_kg_h: float = None,
                    uo_hours: float = 0, rrt: bool = False) -> tuple:
    """
    KDIGO 2012 acute kidney injury staging (creatinine in mg/dL; worst of Cr and UO criteria).
    Stage 1: Cr 1.5–1.9 × baseline or rise ≥ 0.3 mg/dL (48 h); UO < 0.5 mL/kg/h for 6–12 h.
    Stage 2: Cr 2.0–2.9 × baseline; UO < 0.5 mL/kg/h for ≥ 12 h.
    Stage 3: Cr ≥ 3 × baseline, Cr ≥ 4.0 mg/dL, or RRT started;
             UO < 0.3 mL/kg/h for ≥ 24 h or anuria for ≥ 12 h.
    Returns (stage 0–3, list of criteria met).
    """
    if baseline_cr <= 0 or current_cr <= 0:
        raise ValueError("Creatinine values must be positive")
    if uo_hours < 0 or (uo_ml_kg_h is not None and uo_ml_kg_h < 0):
        raise ValueError("Urine output and duration must be non-negative")
    ratio = current_cr / baseline_cr
    hits = []
    if rrt:
        hits.append((3, "RRT initiated"))
    if ratio >= 3:
        hits.append((3, f"Cr {ratio:.1f}× baseline"))
    elif ratio >= 2:
        hits.append((2, f"Cr {ratio:.1f}× baseline"))
    elif ratio >= 1.5:
        hits.append((1, f"Cr {ratio:.1f}× baseline"))
    if current_cr >= 4.0:
        hits.append((3, "Cr ≥ 4.0 mg/dL"))
    if current_cr - baseline_cr >= 0.3:
        hits.append((1, "Cr rise ≥ 0.3 mg/dL"))
    if uo_ml_kg_h is not None:
        if uo_ml_kg_h == 0 and uo_hours >= 12:
            hits.append((3, "anuria ≥ 12 h"))
        elif uo_ml_kg_h < 0.3 and uo_hours >= 24:
            hits.append((3, "UO < 0.3 mL/kg/h ≥ 24 h"))
        elif uo_ml_kg_h < 0.5 and uo_hours >= 12:
            hits.append((2, "UO < 0.5 mL/kg/h ≥ 12 h"))
        elif uo_ml_kg_h < 0.5 and uo_hours >= 6:
            hits.append((1, "UO < 0.5 mL/kg/h ≥ 6 h"))
    stage = max((s for s, _ in hits), default=0)
    return stage, [label for _, label in hits]


def furosemide_stress_test(weight_kg: float, loop_diuretic_naive: bool, uo_2h_ml: float = None) -> tuple:
    """
    Furosemide stress test (Chawla 2013; Koyner 2015) in early AKI (KDIGO stage 1–2), euvolaemic.
    Dose: 1.0 mg/kg IV furosemide if loop-diuretic naive, 1.5 mg/kg if previously exposed;
    replace urine output mL-for-mL with crystalloid for 6 h.
    Urine output < 200 mL in the first 2 h predicts progression to KDIGO stage 3
    (sensitivity 87 %, specificity 84 %).
    Returns (dose mg, progression predicted: True/False or None if UO not given).
    """
    if weight_kg <= 0:
        raise ValueError("Weight must be positive")
    if uo_2h_ml is not None and uo_2h_ml < 0:
        raise ValueError("Urine output must be non-negative")
    dose = round(weight_kg * (1.0 if loop_diuretic_naive else 1.5), 1)
    return dose, (None if uo_2h_ml is None else uo_2h_ml < 200)


def crrt_effluent_dose(weight_kg: float, dialysate_ml_h: float = 0, replacement_post_ml_h: float = 0,
                       replacement_pre_ml_h: float = 0, net_uf_ml_h: float = 0,
                       blood_flow_ml_min: float = 0, haematocrit: float = 0.30) -> tuple:
    """
    CRRT effluent dose (KDIGO 2012: deliver 20–25 mL/kg/h; prescribe ~25–30 to allow for downtime).
    Effluent (mL/h) = dialysate + pre- and post-filter replacement + net ultrafiltration.
    Pre-dilution correction factor = Qp / (Qp + Q_pre), Qp = Qb (mL/min) × 60 × (1 − Hct).
    Returns (effluent mL/h, dose mL/kg/h, dilution-corrected dose mL/kg/h).
    """
    if weight_kg <= 0:
        raise ValueError("Weight must be positive")
    if min(dialysate_ml_h, replacement_post_ml_h, replacement_pre_ml_h, net_uf_ml_h, blood_flow_ml_min) < 0:
        raise ValueError("Flow rates must be non-negative")
    if not 0 <= haematocrit < 1:
        raise ValueError("Haematocrit must be a fraction between 0 and 1")
    effluent = dialysate_ml_h + replacement_post_ml_h + replacement_pre_ml_h + net_uf_ml_h
    if effluent <= 0:
        raise ValueError("Total effluent must be positive")
    dose = effluent / weight_kg
    factor = 1.0
    if replacement_pre_ml_h > 0:
        if blood_flow_ml_min <= 0:
            raise ValueError("Blood flow is required to correct for pre-dilution")
        qp = blood_flow_ml_min * 60 * (1 - haematocrit)
        factor = qp / (qp + replacement_pre_ml_h)
    return round(effluent, 1), round(dose, 1), round(dose * factor, 1)


def citrate_calcium_ratio(total_ca: float, ionized_ca_mmol: float, total_unit: str = "mmol/L") -> tuple:
    """
    Total-to-ionized calcium ratio for citrate accumulation during regional citrate anticoagulation (RCA-CRRT).
    Ratio = total Ca (mmol/L) / ionized Ca (mmol/L); calcium gap = total − ionized (mmol/L).
    Ratio > 2.5 suggests citrate accumulation; ratio 2.1–2.5 borderline (gap reported for trending)
    (KDIGO 2012; Link 2012; Schneider 2017). Total Ca in mg/dL is converted by ÷ 4.008.
    Returns (ratio, calcium gap mmol/L).
    """
    if total_unit not in ("mmol/L", "mg/dL"):
        raise ValueError("Total calcium unit must be 'mmol/L' or 'mg/dL'")
    if total_ca <= 0 or ionized_ca_mmol <= 0:
        raise ValueError("Calcium values must be positive")
    total = total_ca / 4.008 if total_unit == "mg/dL" else total_ca
    if ionized_ca_mmol > total:
        raise ValueError("Ionized calcium cannot exceed total calcium")
    return round(total / ionized_ca_mmol, 2), round(total - ionized_ca_mmol, 2)


def mehran_cin_score(hypotension: bool, iabp: bool, chf: bool, age: float, anaemia: bool,
                     diabetes: bool, contrast_ml: float, egfr: float) -> int:
    """
    Mehran risk score for contrast-induced nephropathy after PCI (Mehran 2004, JACC).
    Hypotension 5, IABP 5, CHF 5, age > 75 4, anaemia 3, diabetes 3, contrast 1 per 100 mL,
    eGFR 40–60 → 2, 20–40 → 4, < 20 → 6 (mL/min/1.73 m²).
    Risk of CIN / dialysis: ≤ 5 7.5 % / 0.04 %; 6–10 14.0 % / 0.12 %; 11–15 26.1 % / 1.09 %;
    ≥ 16 57.3 % / 12.6 %.
    """
    if age < 0 or contrast_ml < 0 or egfr < 0:
        raise ValueError("Age, contrast volume and eGFR must be non-negative")
    score = 5 * (bool(hypotension) + bool(iabp) + bool(chf)) + 3 * bool(anaemia) + 3 * bool(diabetes)
    score += 4 if age > 75 else 0
    score += int(contrast_ml // 100)
    if egfr < 20:
        score += 6
    elif egfr < 40:
        score += 4
    elif egfr < 60:
        score += 2
    return score


def kinetic_egfr(baseline_cr: float, baseline_egfr: float, cr1: float, cr2: float,
                 hours: float, max_rise_per_day: float = 1.5) -> float:
    """
    Kinetic eGFR for non-steady-state creatinine in AKI (Chen 2013, JASN).
    KeGFR = (SSPCr × eGFR / MeanPCr) × (1 − 24 × ΔPCr / (Δt h × MaxΔPCr/day)),
    SSPCr = baseline steady-state creatinine, eGFR = baseline eGFR, MeanPCr = (Cr1 + Cr2) / 2,
    ΔPCr = Cr2 − Cr1, MaxΔPCr/day = maximal daily rise if GFR were zero (default 1.5 mg/dL/day).
    Units: creatinine mg/dL. Result floored at 0 (rise at or above the anuric maximum).
    """
    if min(baseline_cr, baseline_egfr, cr1, cr2, hours, max_rise_per_day) <= 0:
        raise ValueError("All inputs must be positive")
    mean_cr = (cr1 + cr2) / 2
    kegfr = baseline_cr * baseline_egfr / mean_cr * (1 - 24 * (cr2 - cr1) / (hours * max_rise_per_day))
    return round(max(kegfr, 0.0), 1)


def dialysis_kt_v(pre_bun: float, post_bun: float, session_hours: float, uf_litres: float,
                  post_weight_kg: float) -> tuple:
    """
    Single-pool Kt/V by the Daugirdas second-generation formula (Daugirdas 1993, JASN) and
    urea reduction ratio for intermittent haemodialysis adequacy.
    spKt/V = −ln(R − 0.008 × t) + (4 − 3.5 × R) × UF / W, R = post-BUN / pre-BUN,
    t = session length (h), UF = ultrafiltration volume (L), W = post-dialysis weight (kg).
    URR = (1 − R) × 100 %. KDOQI 2015: target spKt/V 1.4, minimum 1.2; URR ≥ 65 %.
    Returns (spKt/V, URR %).
    """
    if min(pre_bun, post_bun, session_hours, post_weight_kg) <= 0 or uf_litres < 0:
        raise ValueError("BUN, session time and weight must be positive; UF non-negative")
    if post_bun >= pre_bun:
        raise ValueError("Post-dialysis BUN must be lower than pre-dialysis BUN")
    r = post_bun / pre_bun
    inner = r - 0.008 * session_hours
    if inner <= 0:
        raise ValueError("Implausible BUN ratio for session length")
    ktv = -math.log(inner) + (4 - 3.5 * r) * uf_litres / post_weight_kg
    return round(ktv, 2), round((1 - r) * 100, 1)


def electrolyte_free_water_clearance(urine_ml_per_day: float, urine_na: float, urine_k: float,
                                     plasma_na: float, urine_osm: float = None,
                                     plasma_osm: float = None) -> tuple:
    """
    Electrolyte-free water clearance (Rose 1986; Goldberg 1981) for dysnatraemia.
    EFWC = V × (1 − (UNa + UK) / PNa); positive = net free-water loss (Na tends to rise),
    negative = free-water retention (Na tends to fall). Optional classic osmolar free water
    clearance CH2O = V × (1 − Uosm / Posm). Units: V mL/day, electrolytes mmol/L, osm mOsm/kg.
    Returns (EFWC mL/day, CH2O mL/day or None).
    """
    if urine_ml_per_day < 0 or urine_na < 0 or urine_k < 0:
        raise ValueError("Urine volume and electrolytes must be non-negative")
    if plasma_na <= 0:
        raise ValueError("Plasma sodium must be positive")
    efwc = urine_ml_per_day * (1 - (urine_na + urine_k) / plasma_na)
    ch2o = None
    if urine_osm is not None and plasma_osm is not None:
        if urine_osm < 0 or plasma_osm <= 0:
            raise ValueError("Osmolalities must be positive")
        ch2o = round(urine_ml_per_day * (1 - urine_osm / plasma_osm))
    return round(efwc), ch2o


def urine_protein_creatinine_ratio(urine_protein_mg_dl: float, urine_creatinine_mg_dl: float) -> tuple:
    """
    Spot urine protein-to-creatinine ratio (UPCR; Ginsberg 1983, KDIGO 2012 CKD).
    UPCR (mg/g) = urine protein (mg/dL) / urine creatinine (mg/dL) × 1000; the mg/mg ratio
    approximates 24-h protein excretion in g/day. Categories: < 150 mg/g normal,
    150–499 mild, 500–3499 moderate/heavy (sub-nephrotic), ≥ 3500 nephrotic range.
    Returns (UPCR mg/g, estimated protein g/day).
    """
    if urine_protein_mg_dl < 0:
        raise ValueError("Urine protein must be non-negative")
    if urine_creatinine_mg_dl <= 0:
        raise ValueError("Urine creatinine must be positive")
    ratio = urine_protein_mg_dl / urine_creatinine_mg_dl
    return round(ratio * 1000), round(ratio, 2)


def measured_creatinine_clearance(urine_cr_mg_dl: float, urine_volume_ml: float, plasma_cr_mg_dl: float,
                                  collection_minutes: float = 1440, bsa_m2: float = None) -> tuple:
    """
    Measured (timed urine) creatinine clearance (KDIGO 2012; Sunder 2014 ICU 2–24 h collections).
    CrCl (mL/min) = UCr × V / (PCr × t); BSA-normalised = CrCl × 1.73 / BSA.
    Overestimates GFR by ~10–20 % from tubular secretion; collection completeness
    expected ≈ 20–25 mg/kg/day creatinine (men) or 15–20 (women).
    Returns (CrCl mL/min, CrCl mL/min/1.73 m² or None, creatinine excretion mg per collection).
    """
    if urine_cr_mg_dl < 0 or urine_volume_ml < 0:
        raise ValueError("Urine creatinine and volume must be non-negative")
    if plasma_cr_mg_dl <= 0:
        raise ValueError("Plasma creatinine must be positive")
    if collection_minutes <= 0:
        raise ValueError("Collection time must be positive")
    crcl = urine_cr_mg_dl * urine_volume_ml / (plasma_cr_mg_dl * collection_minutes)
    normalised = None
    if bsa_m2 is not None:
        if bsa_m2 <= 0:
            raise ValueError("BSA must be positive")
        normalised = round(crcl * 1.73 / bsa_m2, 1)
    excreted_mg = round(urine_cr_mg_dl * urine_volume_ml / 100)
    return round(crcl, 1), normalised, excreted_mg


def renal_failure_index(urine_na: float, urine_cr_mg_dl: float, plasma_cr_mg_dl: float) -> tuple:
    """
    Renal failure index (Miller 1978) for oliguric AKI: RFI = UNa / (UCr / PCr).
    RFI < 1 suggests prerenal azotaemia, > 1 (classically > 2) intrinsic/ATN.
    Units: UNa mmol/L, creatinine mg/dL (same units for both). Diuretics raise UNa and confound.
    Returns (RFI, category string: 'prerenal' | 'indeterminate' | 'intrinsic').
    """
    if urine_na < 0:
        raise ValueError("Urine sodium must be non-negative")
    if urine_cr_mg_dl <= 0 or plasma_cr_mg_dl <= 0:
        raise ValueError("Creatinine values must be positive")
    rfi = urine_na * plasma_cr_mg_dl / urine_cr_mg_dl
    if rfi < 1:
        category = "prerenal"
    elif rfi <= 2:
        category = "indeterminate"
    else:
        category = "intrinsic"
    return round(rfi, 2), category


def bun_creatinine_ratio(bun_mg_dl: float, creatinine_mg_dl: float) -> tuple:
    """
    BUN-to-creatinine ratio (both mg/dL) for azotaemia differentiation.
    > 20 suggests prerenal azotaemia, upper GI bleeding, catabolism or steroids;
    10–20 normal / intrinsic renal; < 10 suggests intrinsic renal injury, low protein
    intake, liver disease or rhabdomyolysis. SI: urea mmol/L ÷ creatinine µmol/L × 1000
    (> 100 ≈ BUN:Cr > 20) — convert to mg/dL first (urea mmol/L × 2.8 = BUN mg/dL).
    Returns (ratio, category string: 'low' | 'normal' | 'high').
    """
    if bun_mg_dl < 0:
        raise ValueError("BUN must be non-negative")
    if creatinine_mg_dl <= 0:
        raise ValueError("Creatinine must be positive")
    ratio = bun_mg_dl / creatinine_mg_dl
    if ratio < 10:
        category = "low"
    elif ratio <= 20:
        category = "normal"
    else:
        category = "high"
    return round(ratio, 1), category


def fractional_excretion_magnesium(urine_mg: float, plasma_mg: float, urine_cr: float, plasma_cr: float) -> tuple:
    """
    Fractional excretion of magnesium (Elisaf 1997) in hypomagnesaemia:
    FEMg % = (UMg × PCr) / (0.7 × PMg × UCr) × 100 — 0.7 corrects for the ~70 % of
    plasma Mg that is filterable (non-protein-bound). Mg and creatinine each in matching units.
    In hypomagnesaemia, FEMg > 2 % suggests renal wasting (loop/thiazide diuretics, aminoglycosides,
    cisplatin, amphotericin, calcineurin inhibitors); < 2 % suggests extrarenal (GI) loss.
    Returns (FEMg %, category string: 'extrarenal' | 'renal').
    """
    if urine_mg < 0:
        raise ValueError("Urine magnesium must be non-negative")
    if plasma_mg <= 0 or urine_cr <= 0 or plasma_cr <= 0:
        raise ValueError("Plasma magnesium and creatinine values must be positive")
    femg = urine_mg * plasma_cr / (0.7 * plasma_mg * urine_cr) * 100
    category = "renal" if femg > 2 else "extrarenal"
    return round(femg, 2), category


def tmp_gfr_phosphate(urine_po4: float, plasma_po4: float, urine_cr: float, plasma_cr: float) -> tuple:
    """
    Renal phosphate threshold TmP/GFR (Kenny & Glen 1973 algorithm for the Walton-Bijvoet nomogram).
    FEPO4 = (UPO4 × PCr) / (PPO4 × UCr); TRP = 1 − FEPO4.
    TRP ≤ 0.86: TmP/GFR = TRP × PPO4; TRP > 0.86: TmP/GFR = 0.3 × TRP / (1 − 0.8 × TRP) × PPO4.
    Phosphate and creatinine each in matching units; TmP/GFR is returned in the plasma phosphate unit
    (adult reference ≈ 2.5–4.2 mg/dL, 0.8–1.35 mmol/L; age- and lab-dependent).
    In hypophosphataemia, FEPO4 > 5 % suggests renal wasting (hyperparathyroidism, FGF23 excess,
    Fanconi); ≤ 5 % suggests redistribution (refeeding, alkalosis, insulin) or GI loss.
    Returns (FEPO4 %, TmP/GFR, category string: 'extrarenal' | 'renal').
    """
    if urine_po4 < 0:
        raise ValueError("Urine phosphate must be non-negative")
    if plasma_po4 <= 0 or urine_cr <= 0 or plasma_cr <= 0:
        raise ValueError("Plasma phosphate and creatinine values must be positive")
    fe = urine_po4 * plasma_cr / (plasma_po4 * urine_cr)
    if fe > 1:
        raise ValueError("Phosphate excretion exceeds filtered load; check units and samples")
    trp = 1 - fe
    alpha = trp if trp <= 0.86 else 0.3 * trp / (1 - 0.8 * trp)
    fe_pct = round(fe * 100, 2)
    return fe_pct, round(alpha * plasma_po4, 2), "renal" if fe_pct > 5 else "extrarenal"


def urine_potassium_creatinine_ratio(urine_k: float, urine_cr_mg_dl: float) -> tuple:
    """
    Spot urine potassium-to-creatinine ratio for hypokalaemia work-up.
    K/Cr (mEq/g) = UK (mEq/L) × 100 / UCr (mg/dL); mEq/mmol = mEq/g / 8.84.
    In hypokalaemia, > 13 mEq/g (≈ 1.5 mEq/mmol) suggests renal potassium wasting; ≤ 13 suggests
    GI loss, transcellular shift, poor intake or remote diuretic use. Unlike the TTKG it needs no
    osmolalities; unreliable with abnormal creatinine production (e.g. low muscle mass).
    Returns (mEq/g, mEq/mmol, category string: 'extrarenal' | 'renal').
    """
    if urine_k < 0:
        raise ValueError("Urine potassium must be non-negative")
    if urine_cr_mg_dl <= 0:
        raise ValueError("Urine creatinine must be positive")
    ratio = urine_k * 100 / urine_cr_mg_dl
    return round(ratio, 1), round(ratio / 8.84, 2), "renal" if ratio > 13 else "extrarenal"


def fractional_excretion_uric_acid(urine_ua: float, plasma_ua: float, urine_cr: float, plasma_cr: float) -> tuple:
    """
    Fractional excretion of uric acid for hypotonic hyponatraemia (Fenske 2008).
    FEUA % = (UUA × PCr) / (PUA × UCr) × 100. Uric acid and creatinine each in matching units.
    > 12 % supports SIADH, < 8 % argues against it, 8–12 % indeterminate. Useful on diuretics, when
    urine Na is unreliable. Also raised in renal/cerebral salt wasting (persists after Na correction),
    proximal tubulopathy and with uricosuric drugs.
    Returns (FEUA %, category string: 'siadh_unlikely' | 'indeterminate' | 'siadh_likely').
    """
    if urine_ua < 0:
        raise ValueError("Urine uric acid must be non-negative")
    if plasma_ua <= 0 or urine_cr <= 0 or plasma_cr <= 0:
        raise ValueError("Plasma uric acid and creatinine values must be positive")
    feua = round(urine_ua * plasma_cr / (plasma_ua * urine_cr) * 100, 2)
    if feua < 8:
        return feua, "siadh_unlikely"
    return feua, "siadh_likely" if feua > 12 else "indeterminate"


def furst_ratio(urine_na: float, urine_k: float, plasma_na: float) -> tuple:
    """
    Furst urine-to-plasma electrolyte ratio for hypotonic hyponatraemia (Furst 2000).
    Ratio = (UNa + UK) / PNa, all in mmol/L; predicts the response to fluid restriction.
    < 0.5: restrict to ~1 L/day; 0.5–1.0: restrict to ~0.5 L/day; > 1.0: the urine holds no
    electrolyte-free water, so restriction alone is unlikely to raise Na.
    Returns (ratio, category string: 'likely' | 'partial' | 'unlikely' response to restriction).
    """
    if urine_na < 0 or urine_k < 0:
        raise ValueError("Urine sodium and potassium must be non-negative")
    if plasma_na <= 0:
        raise ValueError("Plasma sodium must be positive")
    ratio = (urine_na + urine_k) / plasma_na
    if ratio < 0.5:
        category = "likely"
    elif ratio <= 1:
        category = "partial"
    else:
        category = "unlikely"
    return round(ratio, 2), category


def urine_osmolal_gap(urine_osm: float, urine_na: float, urine_k: float, urine_urea_n: float,
                      urine_glucose: float = 0) -> tuple:
    """
    Urine osmolal gap (UOG), an indirect estimate of urinary NH4+ in normal anion gap acidosis.
    UOG = measured Uosm - [2 x (UNa + UK) + urine urea N / 2.8 + urine glucose / 18];
    NH4+ (mmol/L) is approximately UOG / 2 (NH4+ plus its accompanying anion).
    Na and K in mmol/L, urea nitrogen and glucose in mg/dL, osmolality in mOsm/kg.
    < 150 suggests impaired NH4+ excretion (RTA), > 400 an appropriate response (e.g. diarrhoea).
    Unlike the urine anion gap it stays usable with unmeasured anions (ketones, hippurate);
    unreliable with urease-positive UTI, mannitol or toxic alcohols.
    Returns (UOG, estimated NH4+ floored at 0, 'impaired' | 'indeterminate' | 'appropriate').
    """
    if urine_osm <= 0:
        raise ValueError("Urine osmolality must be positive")
    if min(urine_na, urine_k, urine_urea_n, urine_glucose) < 0:
        raise ValueError("Urine sodium, potassium, urea nitrogen and glucose must be non-negative")
    gap = round(urine_osm - (2 * (urine_na + urine_k) + urine_urea_n / 2.8 + urine_glucose / 18), 1)
    if gap < 150:
        category = "impaired"
    elif gap <= 400:
        category = "indeterminate"
    else:
        category = "appropriate"
    return gap, round(max(gap, 0) / 2, 1), category


def calcium_creatinine_clearance_ratio(urine_ca: float, plasma_ca: float, urine_cr: float, plasma_cr: float) -> tuple:
    """
    Calcium-to-creatinine clearance ratio (CCCR) for PTH-dependent hypercalcaemia.
    CCCR = (UCa × PCr) / (PCa × UCr); total calcium and creatinine each in matching units,
    ideally from a 24-h urine. The ratio × 100 is the fractional excretion of calcium (%).
    < 0.01 suggests familial hypocalciuric hypercalcaemia (FHH), > 0.02 primary hyperparathyroidism,
    0.01–0.02 is an overlap zone (consider CASR genetic testing). Lowered by thiazides, lithium,
    vitamin D deficiency, low calcium intake and CKD.
    Returns (CCCR, category string: 'fhh_likely' | 'indeterminate' | 'phpt_likely').
    """
    if urine_ca < 0:
        raise ValueError("Urine calcium must be non-negative")
    if plasma_ca <= 0 or urine_cr <= 0 or plasma_cr <= 0:
        raise ValueError("Plasma calcium and creatinine values must be positive")
    ratio = round(urine_ca * plasma_cr / (plasma_ca * urine_cr), 4)
    if ratio < 0.01:
        return ratio, "fhh_likely"
    return ratio, "phpt_likely" if ratio > 0.02 else "indeterminate"


def ich_score(gcs: int, volume_ml: float, intraventricular: bool, infratentorial: bool, age: float) -> tuple:
    """
    ICH score for spontaneous intracerebral haemorrhage (Hemphill 2001), 0–6.
    GCS 3–4 = 2, 5–12 = 1, 13–15 = 0; haematoma volume ≥ 30 mL 1; intraventricular extension 1;
    infratentorial origin 1; age ≥ 80 years 1.
    30-day mortality in the derivation cohort: 0 = 0 %, 1 = 13 %, 2 = 26 %, 3 = 72 %, 4 = 97 %, 5 = 100 %
    (no patient scored 6; 100 % assumed). A severity grade, not a basis for limiting care on its own.
    Returns (score, 30-day mortality %).
    """
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3–15")
    if volume_ml < 0 or age < 0:
        raise ValueError("Haematoma volume and age must be non-negative")
    score = 2 if gcs <= 4 else 1 if gcs <= 12 else 0
    score += int(volume_ml >= 30) + int(bool(intraventricular)) + int(bool(infratentorial)) + int(age >= 80)
    return score, (0, 13, 26, 72, 97, 100, 100)[score]


def wfns_grade(gcs: int, motor_deficit: bool) -> int:
    """
    WFNS grade for aneurysmal subarachnoid haemorrhage (1988), 1–5.
    GCS 15 = 1; 13–14 without motor deficit = 2; 13–14 with motor deficit = 3; 7–12 = 4; 3–6 = 5.
    Motor deficit only separates grades 2 and 3; GCS 15 with a deficit is not defined by the
    original scale and is returned as grade 1. Grade after resuscitation; higher = worse outcome.
    """
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3–15")
    if gcs == 15:
        return 1
    if gcs >= 13:
        return 3 if motor_deficit else 2
    return 4 if gcs >= 7 else 5


def modified_fisher_scale(sah: str, ivh: bool) -> tuple:
    """
    Modified Fisher scale for aneurysmal SAH on CT (Frontera 2006), 0–4.
    No SAH or IVH = 0; thin SAH without IVH = 1, with IVH = 2; thick SAH without IVH = 3, with IVH = 4.
    sah: 'none' | 'thin' | 'thick'. IVH without SAH is not defined by the scale and is rejected.
    Crude odds ratio for symptomatic vasospasm versus grades 0–1: 1.6 (2), 1.6 (3), 2.2 (4).
    Returns (grade, odds ratio; 1.0 for the reference grades 0–1).
    """
    if sah not in ("none", "thin", "thick"):
        raise ValueError("SAH must be 'none', 'thin' or 'thick'")
    if sah == "none":
        if ivh:
            raise ValueError("IVH without SAH is not graded by the modified Fisher scale")
        return 0, 1.0
    grade = (1 if sah == "thin" else 3) + int(bool(ivh))
    return grade, {1: 1.0, 2: 1.6, 3: 1.6, 4: 2.2}[grade]


FOUR_SCORE_ITEMS = (
    ("Eye response", (
        "Eyelids closed even with pain",
        "Eyelids closed but open to pain",
        "Eyelids closed but open to loud voice",
        "Eyelids open but not tracking",
        "Eyelids open or opened, tracking or blinking to command",
    )),
    ("Motor response", (
        "No response to pain or generalised myoclonus status",
        "Extension response to pain",
        "Flexion response to pain",
        "Localising to pain",
        "Thumbs-up, fist or peace sign to command",
    )),
    ("Brainstem reflexes", (
        "Absent pupil, corneal and cough reflexes",
        "Pupil and corneal reflexes absent",
        "Pupil or corneal reflexes absent",
        "One pupil wide and fixed",
        "Pupil and corneal reflexes present",
    )),
    ("Respiration", (
        "Breathes at ventilator rate or apnoea",
        "Breathes above ventilator rate",
        "Not intubated, irregular breathing",
        "Not intubated, Cheyne-Stokes breathing",
        "Not intubated, regular breathing",
    )),
)


def four_score(scores) -> int:
    """
    FOUR score (Full Outline of UnResponsiveness, Wijdicks 2005), 0–16; lower = deeper coma.
    Takes 4 item scores (0–4 each) in FOUR_SCORE_ITEMS order: eye, motor, brainstem, respiration.
    Has no verbal item, so unlike the GCS it can be scored fully in intubated patients.
    A total of 0 prompts formal brain death evaluation; it does not establish brain death.
    """
    scores = tuple(scores)
    if len(scores) != len(FOUR_SCORE_ITEMS):
        raise ValueError(f"FOUR score requires exactly {len(FOUR_SCORE_ITEMS)} item scores")
    for s, (name, _) in zip(scores, FOUR_SCORE_ITEMS):
        if s not in (0, 1, 2, 3, 4):
            raise ValueError(f"{name} must be an integer 0–4")
    return int(sum(scores))


HUNT_HESS_LEVELS = (
    "Asymptomatic, or mild headache and slight neck stiffness",
    "Moderate to severe headache, neck stiffness, no deficit other than cranial nerve palsy",
    "Drowsiness, confusion or mild focal deficit",
    "Stupor, moderate to severe hemiparesis",
    "Deep coma, decerebrate posturing, moribund appearance",
)


def hunt_hess_grade(level: int, serious_systemic_disease: bool = False) -> int:
    """
    Hunt and Hess grade for aneurysmal subarachnoid haemorrhage (1968), 1–5; higher = worse outcome.
    level: clinical picture 1–5 in HUNT_HESS_LEVELS order. Serious systemic disease (e.g. hypertension,
    diabetes, severe atherosclerosis, chronic lung disease) or severe angiographic vasospasm
    raises the grade by one, capped here at 5. Returns the adjusted grade.
    """
    if level not in (1, 2, 3, 4, 5):
        raise ValueError("Hunt and Hess level must be an integer 1–5")
    return min(int(level) + int(bool(serious_systemic_disease)), 5)


def abc2_haematoma_volume(a_cm: float, b_cm: float, slices: float, slice_thickness_mm: float) -> float:
    """
    Intracerebral haematoma volume on CT by the ABC/2 method (Kothari 1996), in mL.
    A = largest haemorrhage diameter on the index slice (cm); B = largest diameter perpendicular
    to A on the same slice (cm); C = number of slices with haemorrhage x slice thickness (cm).
    Standard method: count every slice with haemorrhage as 1. Half slices are accepted for the
    modified variant (area > 75 % of the index slice = 1, 25-75 % = 0.5, < 25 % = 0). Approximates an ellipsoid; less accurate for
    irregular or multilobular haematomas. The result feeds the volume item of ich_score.
    """
    if min(a_cm, b_cm, slices, slice_thickness_mm) <= 0:
        raise ValueError("Diameters, slice count and slice thickness must be positive")
    if b_cm > a_cm:
        raise ValueError("B cannot exceed A, the largest diameter")
    if slices * 2 != int(slices * 2):
        raise ValueError("Slice count must be a multiple of 0.5")
    return round(a_cm * b_cm * (slices * slice_thickness_mm / 10) / 2, 1)


def abcd2_score(age: float, systolic: float, diastolic: float, clinical: str,
                duration_min: float, diabetes: bool) -> tuple:
    """
    ABCD2 score for early stroke risk after transient ischaemic attack (Johnston 2007), 0–7.
    Age ≥ 60 years 1; first BP ≥ 140 systolic or ≥ 90 diastolic 1; unilateral weakness 2, speech
    disturbance without weakness 1; duration ≥ 60 min 2, 10–59 min 1; diabetes 1.
    clinical: 'weakness' | 'speech' | 'other'.
    2-day stroke risk: 0–3 = 1.0 %, 4–5 = 4.1 %, 6–7 = 8.1 %. A low score does not exclude high-risk
    causes (carotid stenosis, atrial fibrillation), so it should not be used alone for triage.
    Returns (score, 2-day stroke risk %).
    """
    points = {"weakness": 2, "speech": 1, "other": 0}
    if clinical not in points:
        raise ValueError("Clinical features must be 'weakness', 'speech' or 'other'")
    if age < 0 or duration_min < 0:
        raise ValueError("Age and duration must be non-negative")
    if systolic <= 0 or diastolic <= 0:
        raise ValueError("Blood pressures must be positive")
    score = int(age >= 60) + int(systolic >= 140 or diastolic >= 90) + points[clinical]
    score += 2 if duration_min >= 60 else 1 if duration_min >= 10 else 0
    score += int(bool(diabetes))
    return score, 1.0 if score <= 3 else 4.1 if score <= 5 else 8.1


_NIHSS_ARM = ("No drift for 10 s", "Drift before 10 s, does not hit support", "Some effort against gravity",
              "No effort against gravity", "No movement")
_NIHSS_LEG = ("No drift for 5 s", "Drift before 5 s, does not hit support", "Some effort against gravity",
              "No effort against gravity", "No movement")

# (item, level descriptors from 0 upwards, may be recorded as untestable)
NIHSS_ITEMS = (
    ("1a. Level of consciousness", ("Alert", "Arousable by minor stimulation", "Needs repeated or painful stimulation",
                                    "Reflex responses only or unresponsive"), False),
    ("1b. LOC questions (month, age)", ("Both correct", "One correct", "Neither correct"), False),
    ("1c. LOC commands (eyes, grip)", ("Both performed", "One performed", "Neither performed"), False),
    ("2. Best gaze", ("Normal", "Partial gaze palsy", "Forced deviation or total gaze paresis"), False),
    ("3. Visual fields", ("No visual loss", "Partial hemianopia", "Complete hemianopia",
                          "Bilateral hemianopia or blind"), False),
    ("4. Facial palsy", ("Normal", "Minor", "Partial (lower face)", "Complete (upper and lower face)"), False),
    ("5a. Left arm motor", _NIHSS_ARM, True),
    ("5b. Right arm motor", _NIHSS_ARM, True),
    ("6a. Left leg motor", _NIHSS_LEG, True),
    ("6b. Right leg motor", _NIHSS_LEG, True),
    ("7. Limb ataxia", ("Absent", "Present in one limb", "Present in two limbs"), True),
    ("8. Sensory", ("Normal", "Mild to moderate loss", "Severe or total loss"), False),
    ("9. Best language", ("No aphasia", "Mild to moderate aphasia", "Severe aphasia", "Mute or global aphasia"), False),
    ("10. Dysarthria", ("Normal", "Mild to moderate", "Severe, unintelligible or mute"), True),
    ("11. Extinction and inattention", ("None", "One modality", "Profound or more than one modality"), False),
)


def nihss(scores) -> tuple:
    """
    National Institutes of Health Stroke Scale, 0-42; higher = more severe deficit.
    Takes 15 item scores in NIHSS_ITEMS order. None marks an untestable item (NIH code UN), allowed
    only for limb motor, ataxia and dysarthria; it adds nothing, so the total may understate severity.
    0 no symptoms, 1-4 minor, 5-15 moderate, 16-20 moderate to severe, 21-42 severe.
    Weighted towards the dominant hemisphere; may be low in posterior circulation stroke.
    Returns (total, severity string, number of untestable items).
    """
    scores = tuple(scores)
    if len(scores) != len(NIHSS_ITEMS):
        raise ValueError(f"NIHSS requires exactly {len(NIHSS_ITEMS)} item scores")
    for s, (name, levels, untestable_ok) in zip(scores, NIHSS_ITEMS):
        if s is None:
            if not untestable_ok:
                raise ValueError(f"{name} cannot be recorded as untestable")
        elif s not in range(len(levels)):
            raise ValueError(f"{name} must be an integer 0–{len(levels) - 1}")
    total = int(sum(s for s in scores if s is not None))
    severity = ("no symptoms" if total == 0 else "minor" if total <= 4 else "moderate" if total <= 15
                else "moderate to severe" if total <= 20 else "severe")
    return total, severity, scores.count(None)


def revised_trauma_score(gcs: int, systolic: float, resp_rate: float) -> tuple:
    """
    Revised Trauma Score (Champion 1989) from first physiological values after injury.
    Coded 4 / 3 / 2 / 1 / 0: GCS 13-15 / 9-12 / 6-8 / 4-5 / 3; SBP > 89 / 76-89 / 50-75 / 1-49 / 0 mmHg;
    respiratory rate 10-29 / > 29 / 6-9 / 1-5 / 0 per min (a rate > 29 codes 3, not 4).
    RTS = 0.9368 x GCS code + 0.7326 x SBP code + 0.2908 x RR code, 0-7.8408; higher = better survival.
    Triage RTS = unweighted sum of the codes, 0-12; <= 11 suggests trauma centre care.
    Returns (RTS, triage RTS).
    """
    if gcs != int(gcs) or not 3 <= gcs <= 15:
        raise ValueError("GCS must be an integer 3–15")
    if systolic < 0 or resp_rate < 0:
        raise ValueError("Systolic BP and respiratory rate must be non-negative")
    g = 4 if gcs >= 13 else 3 if gcs >= 9 else 2 if gcs >= 6 else 1 if gcs >= 4 else 0
    s = 4 if systolic > 89 else 3 if systolic > 75 else 2 if systolic >= 50 else 1 if systolic > 0 else 0
    r = 3 if resp_rate > 29 else 4 if resp_rate >= 10 else 2 if resp_rate >= 6 else 1 if resp_rate > 0 else 0
    return round(0.9368 * g + 0.7326 * s + 0.2908 * r, 4), g + s + r


# Injury Severity Score body regions (not the same as the AIS chapters)
ISS_REGIONS = ("Head or neck", "Face", "Chest", "Abdomen or pelvic contents",
               "Extremities or pelvic girdle", "External")


def injury_severity_score(ais) -> int:
    """
    Injury Severity Score (Baker 1974), 0-75; higher = more severe anatomical injury.
    Takes the highest Abbreviated Injury Scale (AIS) code in each of the six ISS_REGIONS, in order:
    0 none, 1 minor, 2 moderate, 3 serious, 4 severe, 5 critical, 6 maximal (currently untreatable).
    ISS = sum of squares of the three highest regional codes; any AIS 6 sets ISS to 75.
    > 15 is the usual definition of major trauma. Counts one injury per region, so it
    underestimates multiple injuries within the same region.
    """
    ais = tuple(ais)
    if len(ais) != len(ISS_REGIONS):
        raise ValueError(f"ISS requires exactly {len(ISS_REGIONS)} regional AIS codes")
    for code, region in zip(ais, ISS_REGIONS):
        if code not in range(7):
            raise ValueError(f"{region} AIS must be an integer 0–6")
    if 6 in ais:
        return 75
    return int(sum(code ** 2 for code in sorted(ais)[-3:]))


# TRISS coefficients (MTOS, 1995 revision): intercept, RTS, ISS, age index
TRISS_COEFFICIENTS = {
    "blunt": (-0.4499, 0.8085, -0.0835, -1.7430),
    "penetrating": (-2.5355, 0.9934, -0.0651, -1.1360),
}


def triss_survival(rts: float, iss: int, age: float, mechanism: str) -> float:
    """
    TRISS probability of survival after trauma (Boyd 1987; MTOS coefficients, 1995 revision), in %.
    Ps = 1 / (1 + e^-b), b = b0 + b1 x RTS + b2 x ISS + b3 x age index (1 if age >= 55 years, else 0).
    rts: weighted Revised Trauma Score 0-7.8408 (not the 0-12 triage RTS); iss: 0-75.
    mechanism: 'blunt' | 'penetrating'; under 15 years the blunt coefficients are used for both.
    Meant for audit and benchmarking of groups, not for decisions in an individual patient.
    """
    if mechanism not in TRISS_COEFFICIENTS:
        raise ValueError("Mechanism must be 'blunt' or 'penetrating'")
    if not 0 <= rts <= 7.8408:
        raise ValueError("RTS must be between 0 and 7.8408")
    if iss not in range(76):
        raise ValueError("ISS must be an integer 0–75")
    if age < 0:
        raise ValueError("Age must be non-negative")
    b0, b_rts, b_iss, b_age = TRISS_COEFFICIENTS["blunt" if age < 15 else mechanism]
    b = b0 + b_rts * rts + b_iss * iss + b_age * (age >= 55)
    return round(100 / (1 + math.exp(-b)), 1)


def abc_transfusion_score(penetrating: bool, systolic: float, heart_rate: float, fast_positive: bool) -> int:
    """
    ABC score (Assessment of Blood Consumption, Nunez 2009) for massive transfusion in trauma, 0-4.
    1 point each: penetrating mechanism, arrival SBP <= 90 mmHg, arrival HR >= 120 /min, positive FAST.
    >= 2 predicts massive transfusion (derivation cohort: sensitivity 75 %, specificity 86 %).
    Needs no laboratory values. A score below 2 does not exclude massive transfusion.
    """
    if systolic < 0 or heart_rate < 0:
        raise ValueError("Systolic BP and heart rate must be non-negative")
    return int(bool(penetrating)) + int(systolic <= 90) + int(heart_rate >= 120) + int(bool(fast_positive))


def vasoactive_inotropic_score(dopamine: float = 0, dobutamine: float = 0, epinephrine: float = 0,
                               norepinephrine: float = 0, milrinone: float = 0,
                               vasopressin_u_min: float = 0, weight_kg: float = None) -> float:
    """
    Vasoactive-Inotropic Score (Gaies 2010); higher = more cardiovascular drug support.
    VIS = dopamine + dobutamine + 100 x epinephrine + 100 x norepinephrine + 10 x milrinone
          + 10 000 x vasopressin (U/kg/min). All other doses in mcg/kg/min.
    Vasopressin is taken in U/min, as prescribed in adults, and divided by weight_kg (needed only then).
    Validated in infants after cardiac surgery. Adult cardiac surgery bands for the highest score in
    the first 24 h (Koponen 2019): 0-5, > 5-15, > 15-30, > 30-45, > 45.
    """
    if min(dopamine, dobutamine, epinephrine, norepinephrine, milrinone, vasopressin_u_min) < 0:
        raise ValueError("Doses must be non-negative")
    if weight_kg is not None and weight_kg <= 0:
        raise ValueError("Weight must be positive")
    if vasopressin_u_min > 0 and weight_kg is None:
        raise ValueError("Weight is required when vasopressin is given")
    vasopressin = vasopressin_u_min / weight_kg if vasopressin_u_min > 0 else 0
    return round(dopamine + dobutamine + 100 * (epinephrine + norepinephrine) + 10 * milrinone
                 + 10000 * vasopressin, 1)


def lrinec_score(crp_mg_l: float, wbc: float, hemoglobin: float, sodium: float,
                 creatinine: float, glucose: float) -> int:
    """
    LRINEC score (Laboratory Risk Indicator for Necrotizing Fasciitis, Wong 2004), 0-13.
    CRP >= 150 mg/L 4; WBC 15-25 x10^9/L 1, > 25 2; Hb 11-13.5 g/dL 1, < 11 2; Na < 135 mmol/L 2;
    creatinine > 1.6 mg/dL 2; glucose > 180 mg/dL 1.
    < 6 low, 6-7 intermediate, >= 8 high risk. Sensitivity at >= 6 was much lower in later cohorts
    than in the original, so a low score must not delay surgical exploration when suspicion is high.
    """
    if min(crp_mg_l, wbc) < 0:
        raise ValueError("CRP and WBC must be non-negative")
    if min(hemoglobin, sodium, creatinine, glucose) <= 0:
        raise ValueError("Haemoglobin, sodium, creatinine and glucose must be positive")
    score = 4 if crp_mg_l >= 150 else 0
    score += 2 if wbc > 25 else 1 if wbc >= 15 else 0
    score += 2 if hemoglobin < 11 else 1 if hemoglobin <= 13.5 else 0
    return score + 2 * (sodium < 135) + 2 * (creatinine > 1.6) + int(glucose > 180)


def scorten(age: float, malignancy: bool, heart_rate: float, detachment_pct: float,
            urea_mmol_l: float, glucose_mmol_l: float, bicarbonate: float) -> tuple:
    """
    SCORTEN (Bastuji-Garin 2000) for Stevens-Johnson syndrome / toxic epidermal necrolysis, 0-7.
    1 point each: age > 40 years, malignancy, heart rate > 120 /min, epidermal detachment > 10 % BSA,
    serum urea > 10 mmol/L (BUN > 28 mg/dL), glucose > 14 mmol/L (252 mg/dL), bicarbonate < 20 mmol/L.
    Predicted mortality: 0-1 3.2 %, 2 12.1 %, 3 35.3 %, 4 58.3 %, >= 5 90 %.
    Some references use >= for age and heart rate. Score within the first 24 h of admission.
    Returns (score, predicted mortality %).
    """
    if min(age, heart_rate, urea_mmol_l, glucose_mmol_l, bicarbonate) < 0:
        raise ValueError("Age, heart rate, urea, glucose and bicarbonate must be non-negative")
    if not 0 <= detachment_pct <= 100:
        raise ValueError("Epidermal detachment must be between 0 and 100 % BSA")
    score = sum((age > 40, bool(malignancy), heart_rate > 120, detachment_pct > 10,
                 urea_mmol_l > 10, glucose_mmol_l > 14, bicarbonate < 20))
    return score, (3.2, 3.2, 12.1, 35.3, 58.3, 90.0)[min(score, 5)]


def revised_baux_score(age: float, tbsa_pct: float, inhalation_injury: bool) -> float:
    """
    Revised Baux score for burn mortality (Osler 2010) = age (years) + % TBSA burned + 17 if inhalation injury.
    tbsa_pct counts partial- and full-thickness burns only, not superficial erythema.
    Higher = higher mortality; without inhalation injury it equals the original Baux score (1961).
    Not a stand-alone basis for limiting treatment.
    """
    if age < 0:
        raise ValueError("Age must be non-negative")
    if not 0 < tbsa_pct <= 100:
        raise ValueError("TBSA burned must be above 0 and at most 100 %")
    return round(age + tbsa_pct + (17 if inhalation_injury else 0), 1)


def abbreviated_burn_severity_index(age: float, sex: str, tbsa_pct: float, inhalation_injury: bool,
                                    full_thickness: bool) -> tuple:
    """
    Abbreviated Burn Severity Index (ABSI, Tobiasen 1982), 2-18; higher = lower survival.
    Female sex 1; age 0-20 1, 21-40 2, 41-60 3, 61-80 4, > 80 5; inhalation injury 1; any full-thickness burn 1;
    TBSA burned 1 point per started 10 % (1-10 % = 1 ... 91-100 % = 10).
    Survival: 2-3 >= 99 %, 4-5 98 %, 6-7 80-90 %, 8-9 50-70 %, 10-11 20-40 %, >= 12 <= 10 %.
    Bands date from 1982 and may underestimate survival with modern burn care.
    Returns (score, survival band as text).
    """
    if age < 0:
        raise ValueError("Age must be non-negative")
    if sex.lower() not in ("m", "male", "f", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    if not 0 < tbsa_pct <= 100:
        raise ValueError("TBSA burned must be above 0 and at most 100 %")
    years = int(age)  # completed years, so 20.9 stays in the 0-20 band
    score = 1 if years <= 20 else 2 if years <= 40 else 3 if years <= 60 else 4 if years <= 80 else 5
    score += int(sex.lower() in ("f", "female")) + int(bool(inhalation_injury)) + int(bool(full_thickness))
    score += math.ceil(tbsa_pct / 10)
    bands = ((3, "≥ 99 %"), (5, "98 %"), (7, "80–90 %"), (9, "50–70 %"), (11, "20–40 %"))
    return score, next((text for top, text in bands if score <= top), "≤ 10 %")


def mgap_score(penetrating: bool, gcs: int, age: float, systolic: float) -> tuple:
    """
    MGAP score (Sartorius 2010) for prehospital trauma triage, 3-29; higher = better survival.
    Mechanism blunt 4, penetrating 0; GCS 3-15 as is; Age < 60 years 5;
    arterial Pressure (systolic) > 120 mmHg 5, 60-120 3, < 60 0.
    In-hospital mortality in the derivation cohort: 23-29 low risk 2.8 %, 18-22 intermediate 15 %,
    < 18 high 48 %. Returns (score, risk group, mortality %).
    """
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if not (age >= 0 and systolic >= 0):
        raise ValueError("Age and systolic BP must be non-negative")
    score = int(gcs) + (0 if penetrating else 4) + (5 if age < 60 else 0)
    score += 5 if systolic > 120 else 3 if systolic >= 60 else 0
    return (score, *(("low", 2.8) if score >= 23 else ("intermediate", 15.0) if score >= 18 else ("high", 48.0)))


def gap_score(gcs: int, age: float, systolic: float) -> tuple:
    """
    GAP score (Kondo 2011) for in-hospital mortality after trauma, 3-24; higher = better survival.
    GCS 3-15 as is; Age < 60 years 3; arterial Pressure (systolic) > 120 mmHg 6, 60-120 4, < 60 0.
    MGAP without the mechanism item, so it can be used when the mechanism is unknown.
    19-24 low (mortality < 5 %), 11-18 moderate, 3-10 high risk (> 50 %). Returns (score, risk group).
    """
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if not (age >= 0 and systolic >= 0):
        raise ValueError("Age and systolic BP must be non-negative")
    score = int(gcs) + (3 if age < 60 else 0) + (6 if systolic > 120 else 4 if systolic >= 60 else 0)
    return score, "low" if score >= 19 else "moderate" if score >= 11 else "high"


def reverse_shock_index_gcs(systolic: float, heart_rate: float, gcs: int) -> float:
    """
    Reverse shock index x GCS (rSIG, Kimura 2018) for in-hospital mortality after trauma; lower = worse.
    rSIG = (systolic BP / heart rate) x GCS. No fixed cut-off: later cohorts proposed values from
    10.2 to 18, including 14 (severe trauma with head injury) and 16.5 (318 506 adults).
    A high value does not exclude risk in traumatic brain injury, where hypertension with
    bradycardia (Cushing response) raises the score.
    """
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if not systolic >= 0:
        raise ValueError("Systolic BP must be non-negative")
    if not heart_rate > 0:
        raise ValueError("Heart rate must be positive")
    return round(systolic / heart_rate * gcs, 2)


def big_score(base_deficit: float, inr: float, gcs: int) -> tuple:
    """
    BIG score (Borgman 2011) for mortality in paediatric trauma; higher = worse.
    BIG = admission Base deficit (mmol/L) + 2.5 x INR + (15 - GCS).
    Predicted mortality = 1 / (1 + e^-x), x = 0.2 x BIG - 5.208 (50 % at a score of about 26).
    Base deficit is the negative of base excess: base excess -8 is entered as 8. A base excess
    above 0 gives a negative deficit, which is used as is.
    Returns (score, predicted mortality %).
    """
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if not inr > 0:
        raise ValueError("INR must be positive")
    if not -40 <= base_deficit <= 40:
        raise ValueError("Base deficit must be between -40 and 40 mmol/L")
    score = base_deficit + 2.5 * inr + (15 - int(gcs))
    return round(score, 1), round(100 / (1 + math.exp(5.208 - 0.2 * score)), 1)


NEXUS_ITEMS = (
    "Midline cervical spine tenderness",
    "Focal neurological deficit",
    "Reduced alertness (GCS < 15, disorientation, delayed or inappropriate response)",
    "Evidence of intoxication",
    "Painful distracting injury",
)


def nexus_cspine(criteria) -> int:
    """
    NEXUS low-risk criteria for cervical spine imaging after blunt trauma (Hoffman 2000), 0-5.
    Takes 5 yes/no answers in NEXUS_ITEMS order (True = finding present); returns the number present.
    0 = low probability of injury, imaging not required by the rule; >= 1 = cannot be cleared clinically.
    Validation cohort (34 069 patients): sensitivity 99.0 %, specificity 12.9 %; a 2012 review of later
    studies found sensitivity 83-100 %. Every item must have been assessed: unknown counts as present.
    """
    criteria = tuple(criteria)
    if len(criteria) != len(NEXUS_ITEMS):
        raise ValueError(f"NEXUS requires exactly {len(NEXUS_ITEMS)} answers")
    if any(c not in (0, 1) for c in criteria):
        raise ValueError("NEXUS answers must be yes or no; count an unassessed item as present")
    return int(sum(criteria))


CCR_LOW_RISK_ITEMS = (
    "Simple rear-end motor vehicle collision",
    "Sitting position in the emergency department",
    "Ambulatory at any time since injury",
    "Delayed (not immediate) onset of neck pain",
    "Absence of midline cervical spine tenderness",
)


def canadian_cspine_rule(age: float, gcs: int, dangerous_mechanism: bool, paraesthesias: bool,
                         low_risk, can_rotate: bool) -> tuple:
    """
    Canadian C-Spine Rule (Stiell 2001) for imaging in alert, stable adults after blunt trauma.
    1. Any high-risk factor (age >= 65, dangerous mechanism, extremity paraesthesias): image.
    2. No low-risk factor (5 yes/no answers in CCR_LOW_RISK_ITEMS order): image; do not test movement.
    3. Unable to actively rotate the neck 45 degrees both left and right: image. Otherwise not required.
    Derivation (8924 patients): sensitivity 100 %, specificity 42.5 %; lower in some later studies.
    Not applicable if GCS < 15 or age < 16. Pass can_rotate=False if rotation was not tested.
    Returns (imaging indicated, deciding step: 'high_risk' | 'no_low_risk' | 'rotation' | 'cleared').
    """
    low_risk = tuple(low_risk)
    if len(low_risk) != len(CCR_LOW_RISK_ITEMS):
        raise ValueError(f"Canadian C-Spine Rule requires exactly {len(CCR_LOW_RISK_ITEMS)} low-risk answers")
    if any(a not in (0, 1) for a in (dangerous_mechanism, paraesthesias, can_rotate, *low_risk)):
        raise ValueError("Canadian C-Spine Rule answers must be yes or no")
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if gcs < 15:
        raise ValueError("Rule not applicable: GCS must be 15 (alert patient)")
    if not age >= 16:
        raise ValueError("Rule not applicable below 16 years of age")
    if age >= 65 or dangerous_mechanism or paraesthesias:
        return True, "high_risk"
    if not any(low_risk):
        return True, "no_low_risk"
    return (False, "cleared") if can_rotate else (True, "rotation")


CCHR_HIGH_RISK_ITEMS = (
    "GCS < 15 at 2 h after injury",
    "Suspected open or depressed skull fracture",
    "Any sign of basal skull fracture (haemotympanum, raccoon eyes, CSF otorrhoea or rhinorrhoea, Battle's sign)",
    "Two or more episodes of vomiting",
)

CCHR_MEDIUM_RISK_ITEMS = (
    "Amnesia before impact of 30 min or more",
    "Dangerous mechanism (pedestrian struck by vehicle, ejected from vehicle, fall > 3 ft / 0.9 m or 5 stairs)",
)


def canadian_ct_head_rule(age: float, gcs: int, high_risk, medium_risk) -> tuple:
    """
    Canadian CT Head Rule (Stiell 2001) for CT in minor head injury (initial GCS 13-15) with witnessed loss
    of consciousness, amnesia or disorientation.
    high_risk / medium_risk: yes/no answers in CCHR_HIGH_RISK_ITEMS / CCHR_MEDIUM_RISK_ITEMS order.
    Any high-risk item or age >= 65: at risk of needing neurological intervention.
    Otherwise any medium-risk item: at risk of clinically important brain injury on CT.
    Derivation (3121 patients): high-risk factors 100 % sensitive, 68.7 % specific for intervention;
    all seven factors 98.4 % sensitive, 49.6 % specific for clinically important brain injury.
    Not applicable below 16 years, on anticoagulants or after a seizure. Count an unassessed item as present.
    Returns (CT indicated, risk level: 'high' | 'medium' | 'low', number of factors present).
    """
    high_risk, medium_risk = tuple(high_risk), tuple(medium_risk)
    if len(high_risk) != len(CCHR_HIGH_RISK_ITEMS) or len(medium_risk) != len(CCHR_MEDIUM_RISK_ITEMS):
        raise ValueError(f"Canadian CT Head Rule requires {len(CCHR_HIGH_RISK_ITEMS)} high-risk and "
                         f"{len(CCHR_MEDIUM_RISK_ITEMS)} medium-risk answers")
    if any(a not in (0, 1) for a in high_risk + medium_risk):
        raise ValueError("Canadian CT Head Rule answers must be yes or no; count an unassessed item as present")
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if gcs < 13:
        raise ValueError("Rule not applicable: initial GCS must be 13–15 (minor head injury)")
    if not age >= 16:
        raise ValueError("Rule not applicable below 16 years of age")
    high = int(sum(high_risk)) + int(age >= 65)
    medium = int(sum(medium_risk))
    return high + medium > 0, "high" if high else "medium" if medium else "low", high + medium


NOC_ITEMS = (
    "Headache",
    "Vomiting",
    "Drug or alcohol intoxication",
    "Persistent anterograde amnesia (short-term memory deficit)",
    "Visible trauma above the clavicles",
    "Seizure",
)


def new_orleans_criteria(age: float, gcs: int, findings) -> tuple:
    """
    New Orleans Criteria (Haydel 2000) for CT in minor head injury with loss of consciousness and GCS 15.
    findings: 6 yes/no answers in NOC_ITEMS order; age > 60 years is the seventh criterion.
    Any criterion present: CT indicated. None present: CT not required by the rule.
    Validation (909 patients): sensitivity 100 %, specificity 25 %; both were lower in some later studies.
    Not applicable if GCS < 15 or below 3 years (youngest age studied). Count an unassessed item as present.
    Returns (CT indicated, number of criteria present 0-7).
    """
    findings = tuple(findings)
    if len(findings) != len(NOC_ITEMS):
        raise ValueError(f"New Orleans Criteria require exactly {len(NOC_ITEMS)} answers")
    if any(f not in (0, 1) for f in findings):
        raise ValueError("New Orleans Criteria answers must be yes or no; count an unassessed item as present")
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if gcs < 15:
        raise ValueError("Rule not applicable: GCS must be 15")
    if not age >= 3:
        raise ValueError("Rule not applicable below 3 years of age")
    present = int(sum(findings)) + int(age > 60)
    return present > 0, present


# APACHE II bands: (lower bound, points) from the highest band down; values below the last bound score 4
APACHE_II_BANDS = {
    "Temperature": ((41, 4), (39, 3), (38.5, 1), (36, 0), (34, 1), (32, 2), (30, 3)),
    "MAP": ((160, 4), (130, 3), (110, 2), (70, 0), (50, 2)),
    "Heart rate": ((180, 4), (140, 3), (110, 2), (70, 0), (55, 2), (40, 3)),
    "Respiratory rate": ((50, 4), (35, 3), (25, 1), (12, 0), (10, 1), (6, 2)),
    "Arterial pH": ((7.7, 4), (7.6, 3), (7.5, 1), (7.33, 0), (7.25, 2), (7.15, 3)),
    "Sodium": ((180, 4), (160, 3), (155, 2), (150, 1), (130, 0), (120, 2), (111, 3)),
    "Potassium": ((7, 4), (6, 3), (5.5, 1), (3.5, 0), (3, 1), (2.5, 2)),
    "Haematocrit": ((60, 4), (50, 2), (46, 1), (30, 0), (20, 2)),
    "WBC": ((40, 4), (20, 2), (15, 1), (3, 0), (1, 2)),
}
APACHE_II_CHRONIC = {"none": 0, "elective": 2, "nonoperative_or_emergency": 5}


def apache_ii(temperature_c: float, map_mmhg: float, heart_rate: float, resp_rate: float, fio2: float,
              pao2: float, paco2: float, ph: float, sodium: float, potassium: float, creatinine: float,
              acute_renal_failure: bool, haematocrit: float, wbc: float, gcs: int, age: float,
              chronic: str = "none") -> tuple:
    """
    APACHE II (Knaus 1985), 0-71, from the worst values in the first 24 h of ICU admission; higher = worse.
    Acute physiology score (0-60) = 9 variables in APACHE_II_BANDS (0-4 each) + oxygenation + creatinine + (15 - GCS).
    Oxygenation: FiO2 >= 0.5 uses the A-a gradient (>= 500 4, 350-499 3, 200-349 2, < 200 0; sea level, R 0.8);
    FiO2 < 0.5 uses PaO2 (> 70 0, 61-70 1, 55-60 3, < 55 4 mmHg).
    Creatinine mg/dL: >= 3.5 4, 2-3.4 3, 1.5-1.9 2, 0.6-1.4 0, < 0.6 2; doubled in acute renal failure.
    Age: < 45 0, 45-54 2, 55-64 3, 65-74 5, >= 75 6. Severe chronic organ insufficiency or immunocompromise
    (chronic): 'elective' postoperative 2, 'nonoperative_or_emergency' 5, otherwise 'none' 0.
    Predicted mortality is not returned: the published equation also needs an admission diagnosis weight.
    Returns (total, acute physiology score, age points, chronic health points).
    """
    values = dict(zip(APACHE_II_BANDS, (temperature_c, map_mmhg, heart_rate, resp_rate, ph, sodium, potassium,
                                        haematocrit, wbc)))
    for name, v in values.items():
        if not 0 <= v < math.inf:
            raise ValueError(f"{name} must be a non-negative number")
    if not 10 <= temperature_c <= 50:
        raise ValueError("Temperature must be in °C (10–50)")
    if not 6 <= ph <= 8.5:
        raise ValueError("Arterial pH must be between 6 and 8.5")
    if not haematocrit <= 100:
        raise ValueError("Haematocrit must be between 0 and 100 %")
    if not 0.21 <= fio2 <= 1:
        raise ValueError("FiO2 must be a fraction between 0.21 and 1")
    if not (pao2 > 0 and paco2 > 0 and creatinine > 0):
        raise ValueError("PaO2, PaCO2 and creatinine must be positive")
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if not age >= 0:
        raise ValueError("Age must be non-negative")
    if chronic not in APACHE_II_CHRONIC:
        raise ValueError(f"Chronic health must be one of {', '.join(APACHE_II_CHRONIC)}")
    aps = sum(next((pts for low, pts in APACHE_II_BANDS[name] if v >= low), 4) for name, v in values.items())
    if fio2 >= 0.5:
        gradient = aa_gradient(pao2, paco2, fio2)
        aps += 4 if gradient >= 500 else 3 if gradient >= 350 else 2 if gradient >= 200 else 0
    else:
        aps += 0 if pao2 > 70 else 1 if pao2 > 60 else 3 if pao2 >= 55 else 4
    renal = 4 if creatinine >= 3.5 else 3 if creatinine >= 2 else 2 if creatinine >= 1.5 or creatinine < 0.6 else 0
    aps += renal * (2 if acute_renal_failure else 1) + 15 - int(gcs)
    age_pts = 6 if age >= 75 else 5 if age >= 65 else 3 if age >= 55 else 2 if age >= 45 else 0
    chronic_pts = APACHE_II_CHRONIC[chronic]
    return aps + age_pts + chronic_pts, aps, age_pts, chronic_pts


# SAPS II bands: (lower bound, points) from the highest band down; the last bound is 0
SAPS_II_BANDS = {
    "Age": ((80, 18), (75, 16), (70, 15), (60, 12), (40, 7), (0, 0)),
    "Heart rate": ((160, 7), (120, 4), (70, 0), (40, 2), (0, 11)),
    "Systolic BP": ((200, 2), (100, 0), (70, 5), (0, 13)),
    "Temperature": ((39, 3), (0, 0)),
    "Urine output": ((1, 0), (0.5, 4), (0, 11)),
    "Serum urea": ((30, 10), (10, 6), (0, 0)),
    "WBC": ((20, 3), (1, 0), (0, 12)),
    "Potassium": ((5, 3), (3, 0), (0, 3)),
    "Sodium": ((145, 1), (125, 0), (0, 5)),
    "Bicarbonate": ((20, 0), (15, 3), (0, 6)),
    "Bilirubin": ((6, 9), (4, 4), (0, 0)),
}
SAPS_II_CHRONIC = {"none": 0, "metastatic_cancer": 9, "haematological_malignancy": 10, "aids": 17}
SAPS_II_ADMISSION = {"scheduled_surgical": 0, "medical": 6, "unscheduled_surgical": 8}


def saps_ii(age: float, heart_rate: float, systolic: float, temperature_c: float, urine_l_day: float,
            urea_mmol_l: float, wbc: float, potassium: float, sodium: float, bicarbonate: float,
            bilirubin: float, gcs: int, admission: str, chronic: str = "none", pf: float = None) -> tuple:
    """
    SAPS II (Le Gall 1993), 0-163, from the worst values in the first 24 h of ICU admission; higher = worse.
    11 variables in SAPS_II_BANDS (urine output L/24 h, urea mmol/L, WBC x10^9/L, bilirubin mg/dL) plus
    GCS < 6 26, 6-8 13, 9-10 7, 11-13 5, 14-15 0 (value before sedation);
    PaO2/FiO2 (pf, mmHg) only if ventilated or on CPAP: < 100 11, 100-199 9, >= 200 6; None = not ventilated, 0;
    type of admission (SAPS_II_ADMISSION) and chronic disease (SAPS_II_CHRONIC, highest applicable one).
    Worst value = the one scoring most points, so check both extremes of each variable.
    Hospital mortality = 1 / (1 + e^-x), x = -7.7631 + 0.0737 x score + 0.9971 x ln(score + 1); the 1993
    calibration is outdated and does not fit all current ICU populations.
    Returns (score, predicted hospital mortality %).
    """
    values = dict(zip(SAPS_II_BANDS, (age, heart_rate, systolic, temperature_c, urine_l_day, urea_mmol_l, wbc,
                                      potassium, sodium, bicarbonate, bilirubin)))
    for name, v in values.items():
        if not 0 <= v < math.inf:
            raise ValueError(f"{name} must be a non-negative number")
    if not 10 <= temperature_c <= 50:
        raise ValueError("Temperature must be in °C (10–50)")
    if urine_l_day > 50:
        raise ValueError("Urine output must be in litres per 24 h, not mL")
    if gcs not in range(3, 16):
        raise ValueError("GCS must be an integer 3–15")
    if pf is not None and not 0 < pf < math.inf:
        raise ValueError("PaO2/FiO2 must be positive")
    if admission not in SAPS_II_ADMISSION:
        raise ValueError(f"Admission type must be one of {', '.join(SAPS_II_ADMISSION)}")
    if chronic not in SAPS_II_CHRONIC:
        raise ValueError(f"Chronic disease must be one of {', '.join(SAPS_II_CHRONIC)}")
    score = sum(next(pts for low, pts in SAPS_II_BANDS[name] if v >= low) for name, v in values.items())
    score += 26 if gcs < 6 else 13 if gcs < 9 else 7 if gcs < 11 else 5 if gcs < 14 else 0
    if pf is not None:
        score += 11 if pf < 100 else 9 if pf < 200 else 6
    score += SAPS_II_ADMISSION[admission] + SAPS_II_CHRONIC[chronic]
    x = -7.7631 + 0.0737 * score + 0.9971 * math.log(score + 1)
    return score, round(100 / (1 + math.exp(-x)), 1)


def meld_3(creatinine: float, bilirubin: float, inr: float, sodium: float, albumin: float, sex: str,
           dialysis: bool = False) -> int:
    """
    MELD 3.0 (Kim 2021; OPTN allocation score since 2023) for adults with end-stage liver disease, 6-40; higher = worse.
    1.33 (female) + 4.56 ln(bili) + 0.82 (137 - Na) - 0.24 (137 - Na) ln(bili) + 9.09 ln(INR) + 11.14 ln(Cr)
    + 1.85 (3.5 - alb) - 1.83 (3.5 - alb) ln(Cr) + 6, rounded to an integer.
    Bounds: Cr, bilirubin, INR floored at 1.0; Cr capped at 3.0 (set to 3.0 if dialysis >= 2x/week or 24 h CVVHD
    in the past week); Na 125-137; albumin 1.5-3.5. Creatinine and bilirubin mg/dL, Na mmol/L, albumin g/dL.
    Ages 12-17 use a different equation, which is not implemented. meld_na is the older 2016 score.
    """
    for name, v in (("Creatinine", creatinine), ("Bilirubin", bilirubin), ("INR", inr), ("Sodium", sodium),
                    ("Albumin", albumin)):
        if not 0 < v < math.inf:
            raise ValueError(f"{name} must be a positive number")
    if albumin > 10:
        raise ValueError("Albumin must be in g/dL, not g/L")
    if sex.lower() not in ("m", "male", "f", "female"):
        raise ValueError("Sex must be 'male' or 'female'")
    ln_cr = math.log(3.0 if dialysis else min(max(creatinine, 1.0), 3.0))
    ln_bili = math.log(max(bilirubin, 1.0))
    na_gap = 137 - min(max(sodium, 125.0), 137.0)
    alb_gap = 3.5 - min(max(albumin, 1.5), 3.5)
    score = (6 + 4.56 * ln_bili + 0.82 * na_gap - 0.24 * na_gap * ln_bili + 9.09 * math.log(max(inr, 1.0))
             + 11.14 * ln_cr + 1.85 * alb_gap - 1.83 * alb_gap * ln_cr)
    if sex.lower() in ("f", "female"):
        score += 1.33
    return min(round(score), 40)


def albi_grade(bilirubin: float, albumin: float) -> tuple:
    """
    ALBI (albumin-bilirubin) grade of liver function in hepatocellular carcinoma (Johnson 2015); higher = worse.
    Score = 0.66 x log10(bilirubin in umol/L) - 0.085 x albumin in g/L.
    Inputs are bilirubin mg/dL (x 17.1 = umol/L) and albumin g/dL (x 10 = g/L), as in meld_3.
    Grade 1: <= -2.60, grade 2: > -2.60 to -1.39, grade 3: > -1.39, applied to the unrounded score.
    Unlike Child-Pugh it has no subjective items (ascites, encephalopathy).
    Returns (score, grade).
    """
    for name, v in (("Bilirubin", bilirubin), ("Albumin", albumin)):
        if not 0 < v < math.inf:
            raise ValueError(f"{name} must be a positive number")
    if albumin > 10:
        raise ValueError("Albumin must be in g/dL, not g/L")
    score = 0.66 * math.log10(bilirubin * 17.1) - 0.085 * albumin * 10
    return round(score, 2), 1 if score <= -2.60 else 2 if score <= -1.39 else 3


def kings_college_criteria(paracetamol: bool, inr: float, ph: float = None, creatinine: float = None,
                           encephalopathy_grade: int = None, age: float = None, bilirubin: float = None,
                           unfavourable_aetiology: bool = False, jaundice_over_7_days: bool = False) -> tuple:
    """
    King's College Criteria for poor prognosis without transplant in acute liver failure (O'Grady 1989).
    Paracetamol: arterial pH < 7.3 after fluid resuscitation, or all of INR > 6.5, creatinine > 300 umol/L
    and encephalopathy grade 3-4. Needs ph, creatinine and encephalopathy_grade.
    Non-paracetamol: INR > 6.5, or >= 3 of 5: age < 10 or > 40, unfavourable aetiology (non-A non-B hepatitis,
    drug-induced), jaundice to encephalopathy > 7 days, INR > 3.5, bilirubin > 300 umol/L. Needs age and bilirubin.
    Creatinine (x 88.4) and bilirubin (x 17.1) in mg/dL. The later lactate modification is not included.
    Returns (criteria met, list of the criteria present).
    """
    needed = {"INR": inr}
    needed.update({"pH": ph, "Creatinine": creatinine} if paracetamol else {"Age": age, "Bilirubin": bilirubin})
    for name, v in needed.items():
        if v is None or not (0 <= v if name == "Age" else 0 < v) or not v < math.inf:
            raise ValueError(f"{name} is required and must be a valid number")
    if paracetamol:
        if not 6.5 <= ph <= 8:
            raise ValueError("Arterial pH must be 6.5–8.0")
        if encephalopathy_grade not in range(5):
            raise ValueError("Encephalopathy grade must be an integer 0–4")
        acidosis = ph < 7.3
        triad = {"INR > 6.5": inr > 6.5, "creatinine > 300 µmol/L": creatinine * 88.4 > 300,
                 "encephalopathy grade 3–4": encephalopathy_grade >= 3}
        return acidosis or all(triad.values()), [k for k, v in {"pH < 7.3": acidosis, **triad}.items() if v]
    minor = {"age < 10 or > 40": age < 10 or age > 40, "unfavourable aetiology": unfavourable_aetiology,
             "jaundice to encephalopathy > 7 days": jaundice_over_7_days, "INR > 3.5": inr > 3.5,
             "bilirubin > 300 µmol/L": bilirubin * 17.1 > 300}
    major = inr > 6.5
    return major or sum(map(bool, minor.values())) >= 3, [k for k, v in {"INR > 6.5": major, **minor}.items() if v]


BWPS_CNS = {"absent": 0, "mild": 10, "moderate": 20, "severe": 30}
BWPS_GI = {"absent": 0, "moderate": 10, "severe": 20}
BWPS_HEART_FAILURE = {"absent": 0, "mild": 5, "moderate": 10, "severe": 15}


def burch_wartofsky(temperature_c: float, heart_rate: float, cns: str = "absent", gi: str = "absent",
                    heart_failure: str = "absent", atrial_fibrillation: bool = False,
                    precipitant: bool = False) -> tuple:
    """
    Burch-Wartofsky Point Scale (1993) for thyroid storm in a patient with thyrotoxicosis, 0-140; higher = more likely.
    Temperature C: 37.2 5, 37.8 10, 38.3 15, 38.9 20, 39.4 25, >= 40 30 (lower bounds; 99-104 F in 1 F steps).
    Heart rate: 99-109 5, 110-119 10, 120-129 15, 130-139 20, >= 140 25 (some versions start at 90).
    CNS: mild agitation 10, moderate (delirium, psychosis, extreme lethargy) 20, severe (seizure, coma) 30.
    GI-hepatic: moderate (diarrhoea, nausea/vomiting, abdominal pain) 10, severe (unexplained jaundice) 20.
    Heart failure: mild (pedal oedema) 5, moderate (bibasal crackles) 10, severe (pulmonary oedema) 15.
    Atrial fibrillation 10; precipitating event 10.
    >= 45 highly suggestive of storm, 25-44 impending storm, < 25 storm unlikely.
    Returns (score, 'unlikely' | 'impending' | 'highly_suggestive').
    """
    if not 10 <= temperature_c <= 50:
        raise ValueError("Temperature must be in °C (10–50)")
    if not 0 <= heart_rate < math.inf:
        raise ValueError("Heart rate must be a non-negative number")
    score = 0
    for name, level, points in (("CNS", cns, BWPS_CNS), ("GI-hepatic", gi, BWPS_GI),
                                ("Heart failure", heart_failure, BWPS_HEART_FAILURE)):
        if level not in points:
            raise ValueError(f"{name} level must be one of {', '.join(points)}")
        score += points[level]
    score += 5 * sum(temperature_c >= low for low in (37.2, 37.8, 38.3, 38.9, 39.4, 40))
    score += 5 * sum(heart_rate >= low for low in (99, 110, 120, 130, 140))
    score += 10 * bool(atrial_fibrillation) + 10 * bool(precipitant)
    return score, "highly_suggestive" if score >= 45 else "impending" if score >= 25 else "unlikely"


def sic_score(platelets: float, inr: float, sofa_resp: int, sofa_cv: int, sofa_liver: int, sofa_renal: int) -> tuple:
    """
    Sepsis-induced coagulopathy (SIC) score (Iba 2017), 0-6; only for patients with sepsis.
    Platelets (x10^9/L): < 100 2, 100-149 1, >= 150 0. INR: > 1.4 2, > 1.2 1, <= 1.2 0.
    SOFA: sum of the respiratory, cardiovascular, hepatic and renal items (0-4 each), capped at 2 points.
    SIC = total >= 4 and platelet + INR points > 2.
    Returns (score, SIC present).
    """
    for name, v in (("Platelets", platelets), ("INR", inr)):
        if not (0 <= v if name == "Platelets" else 0 < v) or not v < math.inf:
            raise ValueError(f"{name} must be a valid number")
    items = (sofa_resp, sofa_cv, sofa_liver, sofa_renal)
    if any(i not in range(5) for i in items):
        raise ValueError("Each SOFA item must be an integer 0–4")
    coag = (2 if platelets < 100 else 1 if platelets < 150 else 0) + (2 if inr > 1.4 else 1 if inr > 1.2 else 0)
    score = coag + min(sum(items), 2)
    return score, score >= 4 and coag > 2


def lactate_clearance(initial: float, repeat: float, hours: float) -> tuple:
    """
    Relative lactate clearance (%) = (initial - repeat) / initial x 100; lactates in the same unit.
    Negative = lactate is rising. Goals used in trials: >= 10 % at >= 2 h (Jones 2010), 20 % (Jansen 2010).
    Lactate kinetics are not linear, so the mean rate per hour only describes the measured interval.
    Returns (clearance %, mean clearance % per hour).
    """
    for name, v in (("Initial lactate", initial), ("Interval", hours)):
        if not 0 < v < math.inf:
            raise ValueError(f"{name} must be positive")
    if not 0 <= repeat < math.inf:
        raise ValueError("Repeat lactate must be non-negative")
    clearance = (initial - repeat) / initial * 100
    return round(clearance, 1), round(clearance / hours, 1)


def co2_gap(pvco2: float, paco2: float, hemoglobin: float, sao2: float, svo2: float, pao2: float,
            pvo2: float) -> tuple:
    """
    Venous-arterial CO2 gap (mmHg) = PvCO2 - PaCO2, and its ratio to the arteriovenous O2 content difference.
    Ratio = gap / (CaO2 - CvO2), O2 content = 1.34 x Hb x saturation + 0.003 x PO2 (mL/dL), as in
    arterial_oxygen_content. Hb g/dL, saturations %, pressures mmHg; samples drawn at the same time.
    Gap >= 6 mmHg: flow may be too low for CO2 production, even when ScvO2 is normal.
    Ratio > 1.4 mmHg/(mL/dL): associated with hyperlactataemia (Mekontso-Dessap 2002, mixed venous blood).
    Returns (gap, ratio).
    """
    for name, v in (("PvCO2", pvco2), ("PaCO2", paco2), ("Haemoglobin", hemoglobin), ("PaO2", pao2), ("PvO2", pvo2)):
        if not 0 < v < math.inf:
            raise ValueError(f"{name} must be a positive number")
    if not (0 < svo2 <= 100 and 0 < sao2 <= 100):
        raise ValueError("Saturations must be percentages above 0 and up to 100")
    o2_difference = 1.34 * hemoglobin * (sao2 - svo2) / 100 + 0.003 * (pao2 - pvo2)
    if o2_difference <= 0:
        raise ValueError("Arterial O2 content must exceed venous O2 content — check the samples")
    gap = pvco2 - paco2
    return round(gap, 1), round(gap / o2_difference, 2)


def pulmonary_artery_pulsatility_index(systolic_pap: float, diastolic_pap: float, rap: float) -> float:
    """
    Pulmonary artery pulsatility index (PAPi) = (systolic PAP - diastolic PAP) / right atrial pressure.
    Pressures in mmHg from a pulmonary artery catheter; no unit. Low = right ventricular dysfunction.
    Cut-offs depend on the population: <= 0.9 in acute inferior MI (Korabathina 2012),
    < 1.85 for right ventricular failure after LVAD (Morine 2016).
    """
    if not 0 < rap < math.inf:
        raise ValueError("Right atrial pressure must be a positive number")
    if not 0 <= diastolic_pap < systolic_pap < math.inf:
        raise ValueError("Systolic PAP must exceed diastolic PAP, and both must be non-negative")
    return round((systolic_pap - diastolic_pap) / rap, 2)


def diastolic_shock_index(heart_rate: float, diastolic: float) -> float:
    """
    Diastolic shock index (DSI, Ospina-Tascon 2020) = heart rate / diastolic BP; higher = worse.
    Heart rate /min, diastolic BP mmHg. In septic shock, a high value before or at the start of vasopressors
    suggests severe vasodilation and is associated with higher mortality. > 2.2 is the cited cut-off;
    >= 2.0 is also used, and none is universally agreed. shock_index uses the systolic BP instead.
    """
    for name, v in (("Heart rate", heart_rate), ("Diastolic BP", diastolic)):
        if not 0 < v < math.inf:
            raise ValueError(f"{name} must be a positive number")
    return round(heart_rate / diastolic, 2)


def modified_shock_index(heart_rate: float, systolic: float, diastolic: float) -> float:
    """
    Modified shock index (MSI, Liu 2012) = heart rate / mean arterial pressure; higher = worse.
    Heart rate /min, pressures mmHg; MAP = diastolic + (systolic - diastolic) / 3, not rounded here.
    Cut-offs for in-hospital mortality in emergency patients vary by study: >= 1.3 and > 1.7 are both reported.
    shock_index uses the systolic BP and diastolic_shock_index the diastolic BP instead.
    """
    if not 0 < heart_rate < math.inf:
        raise ValueError("Heart rate must be a positive number")
    if not 0 < diastolic < systolic < math.inf:
        raise ValueError("Systolic BP must exceed diastolic BP, and both must be positive")
    return round(heart_rate / (diastolic + (systolic - diastolic) / 3), 2)


def tapse_pasp_ratio(tapse: float, pasp: float) -> float:
    """
    TAPSE/PASP ratio (mm/mmHg) = tricuspid annular plane systolic excursion / systolic pulmonary artery pressure.
    Echocardiographic surrogate of right ventricular-pulmonary arterial coupling; lower = worse.
    TAPSE in mm (not cm), PASP in mmHg, usually estimated from the tricuspid regurgitation jet.
    < 0.31 = uncoupling against invasive Ees/Ea in pulmonary hypertension (Tello 2019);
    < 0.55 = an echo sign that supports pulmonary hypertension (ESC/ERS 2022). Other cut-offs are also in use.
    """
    for name, v in (("TAPSE", tapse), ("PASP", pasp)):
        if not 0 < v < math.inf:
            raise ValueError(f"{name} must be a positive number")
    if tapse < 4:
        raise ValueError("TAPSE must be in mm, not cm")
    return round(tapse / pasp, 2)


def age_adjusted_d_dimer(age: float, d_dimer: float) -> tuple:
    """
    Age-adjusted D-dimer cut-off for suspected pulmonary embolism (ADJUST-PE, Righini 2014).
    Cut-off = age x 10 ug/L from 50 years, 500 ug/L below; negative = D-dimer strictly below the cut-off.
    D-dimer in ug/L (= ng/mL) fibrinogen-equivalent units (FEU); not valid for results reported in D-dimer units (DDU).
    Use only when the clinical probability is not high / PE is unlikely (e.g. wells_pe <= 4, revised_geneva <= 10).
    3-month failure rate with a value between 500 and the adjusted cut-off: 1 of 331 patients (0.3 %).
    Returns (cut-off ug/L, negative).
    """
    if not 18 <= age <= 120:
        raise ValueError("Age must be between 18 and 120 years")
    if not 0 <= d_dimer < math.inf:
        raise ValueError("D-dimer must be a non-negative number")
    cutoff = round(age * 10, 1) if age >= 50 else 500
    return cutoff, d_dimer < cutoff


YEARS_ITEMS = [
    ("years_dvt", "Clinical signs of deep vein thrombosis"),
    ("years_haemoptysis", "Haemoptysis"),
    ("years_likely", "PE is the most likely diagnosis"),
]


def years_algorithm(items: dict, d_dimer: float) -> tuple:
    """
    YEARS algorithm for suspected pulmonary embolism in adults (van der Hulle 2017).
    items maps the YEARS_ITEMS keys to true/false; every key is required.
    D-dimer cut-off = 1000 ug/L with no item present, 500 ug/L with one or more.
    PE is excluded without CT only if the D-dimer is strictly below the cut-off.
    D-dimer in ug/L (= ng/mL) fibrinogen-equivalent units (FEU), not D-dimer units (DDU).
    3-month VTE rate after PE was ruled out at baseline: 18 of 2946 patients (0.61 %).
    Returns (number of items, cut-off ug/L, PE excluded).
    """
    if set(items) != {key for key, _ in YEARS_ITEMS}:
        raise ValueError("All three YEARS items are required")
    if not 0 <= d_dimer < math.inf:
        raise ValueError("D-dimer must be a non-negative number")
    count = sum(bool(v) for v in items.values())
    cutoff = 500 if count else 1000
    return count, cutoff, d_dimer < cutoff


def occlusion_pressure_effort(delta_pocc: float, peak_pressure: float, peep: float) -> tuple:
    """
    Inspiratory effort and lung stress in assisted ventilation from the occlusion pressure (Bertoni 2019).
    delta_pocc = size of the airway pressure drop below PEEP during an end-expiratory occlusion, as a positive number.
    Predicted Pmus = 3/4 x delta_pocc.
    Predicted dynamic transpulmonary driving pressure = (peak pressure - PEEP) + 2/3 x delta_pocc.
    Peak pressure comes from a normal, non-occluded breath. All pressures in cmH2O.
    Studied detection limits: Pmus > 10 and transpulmonary driving pressure > 15 cmH2O.
    Detects likely excess; too imprecise to replace oesophageal manometry.
    Returns (predicted Pmus, predicted dynamic transpulmonary driving pressure).
    """
    if not 0 <= delta_pocc < math.inf:
        raise ValueError("Occlusion pressure must be entered as a non-negative number")
    if not 0 <= peep <= peak_pressure < math.inf:
        raise ValueError("Peak pressure must be at least PEEP, and PEEP must be non-negative")
    return round(0.75 * delta_pocc, 1), round(peak_pressure - peep + 2 / 3 * delta_pocc, 1)
