"""
ICU Calculator — generation 0 seed.
Four formulas: MAP, P/F ratio, anion gap, creatinine clearance (Cockcroft-Gault).
"""

import math

DISCLAIMER = "EXPERIMENTAL — NOT FOR CLINICAL USE"


def _check_fio2(fio2: float) -> None:
    """Shared validation: FiO2 must be a fraction in (0, 1]."""
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")


def _is_female(sex: str) -> bool:
    return sex.lower() in ("f", "female")


def mean_arterial_pressure(systolic: float, diastolic: float) -> float:
    """MAP = DBP + 1/3 (SBP - DBP)"""
    return round(diastolic + (systolic - diastolic) / 3, 1)


def pf_ratio(pao2: float, fio2: float) -> float:
    """P/F ratio = PaO2 / FiO2 (FiO2 as fraction 0-1)"""
    _check_fio2(fio2)
    return round(pao2 / fio2, 1)


def anion_gap(sodium: float, chloride: float, bicarbonate: float) -> float:
    """AG = Na - (Cl + HCO3)"""
    return round(sodium - (chloride + bicarbonate), 1)


def corrected_anion_gap(
    sodium: float, chloride: float, bicarbonate: float, albumin: float
) -> float:
    """
    Albumin-corrected anion gap: AG + 2.5 * (4.0 - albumin)
    Corrects for hypoalbuminaemia, common in ICU patients.
    albumin in g/dL (normal ~4.0).
    """
    if albumin < 0:
        raise ValueError("Albumin must be non-negative")
    ag = sodium - (chloride + bicarbonate)
    return round(ag + 2.5 * (4.0 - albumin), 1)


def corrected_sodium(sodium: float, glucose: float, factor: float = 1.6) -> float:
    """
    Corrected sodium for hyperglycaemia: measured Na + factor × (glucose − 100) / 100.
    factor 1.6 (Katz, 1973) by default; 2.4 (Hillier, 1999) fits better, especially with glucose > 400.
    sodium in mEq/L, glucose in mg/dL.
    """
    if glucose < 0:
        raise ValueError("Glucose must be non-negative")
    return round(sodium + factor * (glucose - 100) / 100, 1)


def winters_formula(bicarbonate: float) -> float:
    """
    Winter's formula: expected PaCO2 = 1.5 × HCO3 + 8 (± 2 mmHg).
    Assesses respiratory compensation in metabolic acidosis.
    bicarbonate in mEq/L.
    """
    if bicarbonate < 0:
        raise ValueError("Bicarbonate must be non-negative")
    return round(1.5 * bicarbonate + 8, 1)


def alkalosis_expected_paco2(bicarbonate: float) -> float:
    """
    Expected PaCO2 in metabolic alkalosis = 0.7 × HCO3 + 21 (± 2 mmHg). bicarbonate in mEq/L.
    Measured PaCO2 outside this range suggests a concomitant respiratory disorder.
    """
    if bicarbonate < 0:
        raise ValueError("Bicarbonate must be non-negative")
    return round(0.7 * bicarbonate + 21, 1)


def delta_ratio(sodium: float, chloride: float, bicarbonate: float) -> float:
    """
    Delta ratio (delta-delta) = (AG − 12) / (24 − HCO3).
    Detects mixed disorders in high-AG metabolic acidosis.
    All inputs in mEq/L.
    """
    if bicarbonate == 24:
        raise ValueError("Bicarbonate must differ from 24 mEq/L")
    ag = sodium - (chloride + bicarbonate)
    return round((ag - 12) / (24 - bicarbonate), 2)


def aa_gradient(pao2: float, paco2: float, fio2: float, patm: float = 760) -> float:
    """
    Alveolar-arterial O2 gradient = PAO2 − PaO2,
    where PAO2 = FiO2 × (Patm − 47) − PaCO2 / 0.8.
    Pressures in mmHg, FiO2 as fraction 0-1.
    """
    _check_fio2(fio2)
    alveolar = fio2 * (patm - 47) - paco2 / 0.8
    return round(alveolar - pao2, 1)


def serum_osmolality(sodium: float, glucose: float, bun: float) -> float:
    """
    Calculated serum osmolality = 2 × Na + glucose / 18 + BUN / 2.8.
    sodium in mEq/L, glucose and BUN in mg/dL; result in mOsm/kg.
    """
    if glucose < 0 or bun < 0:
        raise ValueError("Glucose and BUN must be non-negative")
    return round(2 * sodium + glucose / 18 + bun / 2.8, 1)


def corrected_calcium(calcium: float, albumin: float) -> float:
    """
    Albumin-corrected calcium (Payne, 1973) = Ca + 0.8 × (4.0 − albumin).
    calcium in mg/dL, albumin in g/dL.
    """
    if calcium < 0 or albumin < 0:
        raise ValueError("Calcium and albumin must be non-negative")
    return round(calcium + 0.8 * (4.0 - albumin), 1)


def predicted_body_weight(height_cm: float, sex: str) -> float:
    """
    ARDSnet predicted body weight (Devine):
    male 50 + 0.91 × (height − 152.4); female 45.5 + 0.91 × (height − 152.4).
    height in cm; result in kg. Used to set lung-protective tidal volume (6 mL/kg).
    """
    if height_cm <= 0:
        raise ValueError("Height must be positive")
    base = 45.5 if _is_female(sex) else 50.0
    return round(base + 0.91 * (height_cm - 152.4), 1)


def shock_index(heart_rate: float, systolic: float) -> float:
    """
    Shock index = HR / SBP. Normal 0.5–0.7; > 0.9 suggests occult shock.
    heart_rate in bpm, systolic in mmHg.
    """
    if systolic <= 0 or heart_rate < 0:
        raise ValueError("SBP must be positive and HR non-negative")
    return round(heart_rate / systolic, 2)


def total_body_water(weight: float, sex: str) -> float:
    """Total body water (L) = 0.6 × weight (male) or 0.5 × weight (female); weight in kg. Unrounded."""
    return weight * (0.5 if _is_female(sex) else 0.6)


def free_water_deficit(sodium: float, weight: float, sex: str) -> float:
    """
    Free water deficit = TBW × (Na / 140 − 1), TBW = 0.6 × weight (male) or 0.5 × weight (female).
    sodium in mEq/L, weight in kg; result in litres. Negative means no deficit.
    """
    if sodium <= 0 or weight <= 0:
        raise ValueError("Sodium and weight must be positive")
    tbw = total_body_water(weight, sex)
    return round(tbw * (sodium / 140 - 1), 1)


def rox_index(spo2: float, fio2: float, resp_rate: float) -> float:
    """
    ROX index = (SpO2 / FiO2) / RR (Roca, 2016). Predicts high-flow nasal cannula success.
    spo2 in %, FiO2 as fraction 0-1, resp_rate in breaths/min. >= 4.88 suggests HFNC success.
    """
    _check_fio2(fio2)
    if resp_rate <= 0 or not (0 <= spo2 <= 100):
        raise ValueError("RR must be positive and SpO2 between 0 and 100")
    return round(spo2 / fio2 / resp_rate, 2)


def qsofa_score(resp_rate: float, systolic: float, altered_mentation: bool) -> int:
    """
    qSOFA (Seymour, 2016): 1 point each for RR >= 22, SBP <= 100, altered mentation (GCS < 15).
    Score >= 2 flags higher risk of poor outcome in suspected infection.
    """
    if resp_rate < 0 or systolic < 0:
        raise ValueError("RR and SBP must be non-negative")
    return int(resp_rate >= 22) + int(systolic <= 100) + int(bool(altered_mentation))


def driving_pressure(plateau: float, peep: float) -> float:
    """
    Driving pressure = Pplat − PEEP (Amato, 2015). cmH2O; <= 15 associated with lower ARDS mortality.
    """
    if peep < 0 or plateau < peep:
        raise ValueError("PEEP must be non-negative and Pplat >= PEEP")
    return round(plateau - peep, 1)


def oxygenation_index(fio2: float, mean_airway_pressure: float, pao2: float) -> float:
    """
    Oxygenation index = FiO2 × mPaw × 100 / PaO2. FiO2 as fraction 0-1, mPaw in cmH2O, PaO2 in mmHg.
    Higher is worse; > 40 is a common threshold for considering ECMO.
    """
    _check_fio2(fio2)
    if pao2 <= 0 or mean_airway_pressure < 0:
        raise ValueError("PaO2 must be positive and mPaw non-negative")
    return round(fio2 * mean_airway_pressure * 100 / pao2, 1)


def sf_ratio(spo2: float, fio2: float) -> float:
    """
    S/F ratio = SpO2 / FiO2 (Rice, 2007). Non-invasive P/F surrogate; S/F 235 ≈ P/F 200, 315 ≈ P/F 300.
    spo2 in %, FiO2 as fraction 0-1. Valid only when SpO2 <= 97%.
    """
    _check_fio2(fio2)
    if not (0 <= spo2 <= 100):
        raise ValueError("SpO2 must be between 0 and 100")
    return round(spo2 / fio2, 1)


def static_compliance(tidal_volume: float, plateau: float, peep: float) -> float:
    """
    Static respiratory system compliance = VT / (Pplat − PEEP). VT in mL, pressures in cmH2O; result mL/cmH2O.
    Normal ~50–100 in ventilated adults; < 40 suggests stiff lungs (e.g. ARDS).
    """
    if tidal_volume <= 0 or peep < 0 or plateau <= peep:
        raise ValueError("VT must be positive, PEEP non-negative and Pplat > PEEP")
    return round(tidal_volume / (plateau - peep), 1)


def rsbi(resp_rate: float, tidal_volume: float) -> float:
    """
    Rapid shallow breathing index (Yang & Tobin, 1991) = RR / VT(L). RR in breaths/min, VT in mL.
    < 105 breaths/min/L during a spontaneous breathing trial predicts weaning success.
    """
    if resp_rate < 0 or tidal_volume <= 0:
        raise ValueError("RR must be non-negative and VT positive")
    return round(resp_rate / (tidal_volume / 1000), 1)


def qtc_bazett(qt_ms: float, heart_rate: float) -> float:
    """
    Bazett corrected QT = QT / sqrt(RR), RR = 60 / HR in seconds. QT in ms, HR in bpm; result in ms.
    > 500 ms markedly raises torsades risk (relevant to QT-prolonging ICU drugs).
    """
    if qt_ms <= 0 or heart_rate <= 0:
        raise ValueError("QT and HR must be positive")
    return round(qt_ms / (60 / heart_rate) ** 0.5, 1)



def qtc_fridericia(qt_ms: float, heart_rate: float) -> float:
    """
    Fridericia corrected QT = QT / cbrt(RR), RR = 60 / HR in seconds. QT in ms, HR in bpm; result in ms.
    Less over-correction than Bazett at high heart rates (common in ICU tachycardia).
    """
    if qt_ms <= 0 or heart_rate <= 0:
        raise ValueError("QT and HR must be positive")
    return round(qt_ms / (60 / heart_rate) ** (1 / 3), 1)

def _fractional_excretion(urine_x: float, plasma_x: float, urine_cr: float, plasma_cr: float, name: str) -> float:
    """Unrounded FE (%) = (U_x × P_Cr) / (P_x × U_Cr) × 100, shared by FENa and FEUrea."""
    if plasma_x <= 0 or urine_cr <= 0 or urine_x < 0 or plasma_cr < 0:
        raise ValueError(f"Plasma {name} and urine Cr must be positive; others non-negative")
    return urine_x * plasma_cr / (plasma_x * urine_cr) * 100


def fractional_excretion_sodium(urine_na: float, plasma_na: float, urine_cr: float, plasma_cr: float) -> float:
    """
    FENa (%) = (UNa × PCr) / (PNa × UCr) × 100. Na in mEq/L, Cr in mg/dL (same units urine/plasma).
    < 1% suggests prerenal AKI; > 2% suggests intrinsic renal (e.g. ATN). Unreliable on diuretics.
    """
    return round(_fractional_excretion(urine_na, plasma_na, urine_cr, plasma_cr, "Na"), 2)


def fractional_excretion_urea(urine_urea: float, plasma_urea: float, urine_cr: float, plasma_cr: float) -> float:
    """
    FEUrea (%) = (UUrea × PCr) / (PUrea × UCr) × 100. Urea/BUN in mg/dL, Cr in mg/dL (same units urine/plasma).
    < 35% suggests prerenal AKI; > 50% suggests intrinsic renal. Preferred over FENa in patients on diuretics.
    """
    return round(_fractional_excretion(urine_urea, plasma_urea, urine_cr, plasma_cr, "urea"), 1)


def ventilatory_ratio(minute_ventilation: float, paco2: float, pbw: float) -> float:
    """
    Ventilatory ratio (Sinha, 2009) = (VE × 1000 × PaCO2) / (PBW × 100 × 37.5). VE in L/min, PaCO2 in mmHg, PBW in kg.
    Dead-space surrogate: ~1 normal; > 2 associated with higher ARDS mortality.
    """
    if minute_ventilation <= 0 or paco2 <= 0 or pbw <= 0:
        raise ValueError("VE, PaCO2 and PBW must be positive")
    return round(minute_ventilation * 1000 * paco2 / (pbw * 100 * 37.5), 2)


def parkland_formula(weight: float, tbsa: float) -> float:
    """
    Parkland formula (Baxter, 1968): 24-h crystalloid volume = 4 mL × weight × %TBSA burned.
    weight in kg, tbsa in % (0-100); result in mL. Give half in the first 8 h from time of burn.
    """
    if weight <= 0 or not (0 <= tbsa <= 100):
        raise ValueError("Weight must be positive and TBSA between 0 and 100")
    return round(4 * weight * tbsa, 1)


def bicarbonate_deficit(bicarbonate: float, weight: float, target: float = 24) -> float:
    """
    Bicarbonate deficit = 0.5 × weight × (target HCO3 − measured HCO3). HCO3 in mEq/L, weight in kg; result in mEq.
    Negative means no deficit. Typically replace half over the first few hours, guided by repeat gases.
    """
    if bicarbonate < 0 or weight <= 0:
        raise ValueError("Bicarbonate must be non-negative and weight positive")
    return round(0.5 * weight * (target - bicarbonate), 1)


def cerebral_perfusion_pressure(map_mmhg: float, icp: float) -> float:
    """
    Cerebral perfusion pressure = MAP − ICP. Both in mmHg.
    Brain Trauma Foundation target 60–70 mmHg in severe TBI.
    """
    if map_mmhg < 0 or icp < 0:
        raise ValueError("MAP and ICP must be non-negative")
    return round(map_mmhg - icp, 1)

def glasgow_coma_scale(eye: int, verbal: int, motor: int) -> int:
    """
    Glasgow Coma Scale (Teasdale & Jennett, 1974) = E (1-4) + V (1-5) + M (1-6); range 3-15.
    <= 8 is the conventional threshold for severe brain injury / airway protection.
    """
    if not (1 <= eye <= 4 and 1 <= verbal <= 5 and 1 <= motor <= 6):
        raise ValueError("E must be 1-4, V 1-5 and M 1-6")
    return int(eye + verbal + motor)


def oxygen_delivery(cardiac_output: float, hb: float, sao2: float, pao2: float) -> float:
    """
    DO2 (mL O2/min) = CO × CaO2 × 10, with CaO2 = 1.34 × Hb × SaO2/100 + 0.003 × PaO2.
    CO in L/min, Hb in g/dL, SaO2 in %, PaO2 in mmHg. Normal ~ 900-1100 mL/min.
    """
    if cardiac_output <= 0 or hb <= 0 or not (0 < sao2 <= 100) or pao2 < 0:
        raise ValueError("CO and Hb must be positive, SaO2 0-100%, PaO2 non-negative")
    return round(cardiac_output * (1.34 * hb * sao2 / 100 + 0.003 * pao2) * 10, 1)


def mechanical_power(resp_rate: float, tidal_volume: float, peak: float, plateau: float, peep: float) -> float:
    """
    Simplified mechanical power (Gattinoni, 2016) = 0.098 × RR × VT(L) × (Ppeak − (Pplat − PEEP) / 2).
    RR in breaths/min, VT in mL, pressures in cmH2O; result in J/min. > 17 J/min associated with higher mortality.
    """
    if resp_rate < 0 or tidal_volume <= 0 or peep < 0 or not (peep <= plateau <= peak):
        raise ValueError("RR non-negative, VT positive and PEEP <= Pplat <= Ppeak required")
    return round(0.098 * resp_rate * tidal_volume / 1000 * (peak - (plateau - peep) / 2), 1)


def adrogue_madias(sodium: float, infusate_na: float, weight: float, sex: str) -> float:
    """
    Adrogué-Madias: change in serum Na per 1 L infusate = (infusate Na − serum Na) / (TBW + 1),
    TBW = 0.6 × weight (male) or 0.5 × weight (female). Na in mEq/L, weight in kg; result in mEq/L.
    Aim for <= 8–10 mEq/L change per 24 h to avoid osmotic demyelination.
    """
    if sodium <= 0 or infusate_na < 0 or weight <= 0:
        raise ValueError("Sodium and weight must be positive, infusate Na non-negative")
    tbw = total_body_water(weight, sex)
    return round((infusate_na - sodium) / (tbw + 1), 1)


def cardiac_index(cardiac_output: float, height_cm: float, weight: float) -> float:
    """
    Cardiac index = CO / BSA, BSA (Mosteller) = sqrt(height × weight / 3600).
    CO in L/min, height in cm, weight in kg; result in L/min/m². Normal ~2.5–4.0; < 2.2 suggests low output.
    """
    if cardiac_output < 0 or height_cm <= 0 or weight <= 0:
        raise ValueError("CO must be non-negative, height and weight positive")
    return round(cardiac_output / (height_cm * weight / 3600) ** 0.5, 2)


def oxygen_extraction_ratio(sao2: float, svo2: float) -> float:
    """
    O2 extraction ratio (%) = (SaO2 − SvO2) / SaO2 × 100 (SvO2 or ScvO2). Saturations in %.
    Normal ~25–30%; > 40% suggests inadequate O2 delivery; < 20% may reflect impaired extraction (e.g. sepsis).
    """
    if not (0 < sao2 <= 100) or not (0 <= svo2 <= sao2):
        raise ValueError("SaO2 must be 0-100% and SvO2 between 0 and SaO2")
    return round((sao2 - svo2) / sao2 * 100, 1)


def urine_output_rate(volume_ml: float, weight: float, hours: float) -> float:
    """
    Urine output rate (mL/kg/h) = volume / (weight × hours). Volume in mL, weight in kg, hours > 0.
    KDIGO AKI urine criteria: < 0.5 mL/kg/h for 6–12 h (stage 1), >= 12 h (stage 2); < 0.3 for >= 24 h (stage 3).
    """
    if volume_ml < 0 or weight <= 0 or hours <= 0:
        raise ValueError("Volume must be non-negative, weight and hours positive")
    return round(volume_ml / (weight * hours), 2)


def lactate_clearance(initial: float, repeat: float) -> float:
    """
    Lactate clearance (%) = (initial − repeat) / initial × 100 (Nguyen, 2004). Lactate in mmol/L.
    >= 10% over ~2-6 h of resuscitation is associated with lower sepsis mortality; negative means rising lactate.
    """
    if initial <= 0 or repeat < 0:
        raise ValueError("Initial lactate must be positive and repeat lactate non-negative")
    return round((initial - repeat) / initial * 100, 1)


def dead_space_fraction(paco2: float, peco2: float) -> float:
    """
    Physiological dead-space fraction (Bohr–Enghoff) VD/VT = (PaCO2 − PECO2) / PaCO2. Pressures in mmHg.
    PECO2 is mixed expired CO2 (volumetric capnography). Normal ~0.2–0.35; >= 0.57 early in ARDS predicts higher mortality.
    """
    if paco2 <= 0 or not (0 <= peco2 <= paco2):
        raise ValueError("PaCO2 must be positive and PECO2 between 0 and PaCO2")
    return round((paco2 - peco2) / paco2, 2)


def henderson_hasselbalch_ph(bicarbonate: float, paco2: float) -> float:
    """
    Henderson–Hasselbalch pH = 6.1 + log10(HCO3 / (0.03 × PaCO2)). HCO3 in mEq/L, PaCO2 in mmHg.
    A calculated pH differing from measured pH by > 0.05 suggests an internally inconsistent ABG.
    """
    if bicarbonate <= 0 or paco2 <= 0:
        raise ValueError("Bicarbonate and PaCO2 must be positive")
    return round(6.1 + math.log10(bicarbonate / (0.03 * paco2)), 2)


def strong_ion_difference(sodium: float, potassium: float, chloride: float, lactate: float = 0) -> float:
    """
    Apparent strong ion difference (Stewart) SIDa = Na + K − Cl − lactate (simplified; Ca/Mg omitted). All in mEq/L.
    Normal ~38–42; low SID indicates strong-ion (e.g. hyperchloraemic) metabolic acidosis.
    """
    if sodium <= 0 or potassium < 0 or chloride < 0 or lactate < 0:
        raise ValueError("Sodium must be positive; K, Cl and lactate non-negative")
    return round(sodium + potassium - chloride - lactate, 1)


def systemic_vascular_resistance(map_mmhg: float, cvp: float, cardiac_output: float) -> int:
    """
    Systemic vascular resistance = 80 × (MAP − CVP) / CO. Pressures in mmHg, CO in L/min; result in dyn·s·cm⁻⁵.
    Normal ~800–1200; low in vasodilatory (e.g. septic) shock, high in cardiogenic/hypovolaemic shock.
    """
    if cardiac_output <= 0 or cvp < 0 or map_mmhg < cvp:
        raise ValueError("CO must be positive, CVP non-negative and MAP >= CVP")
    return int(round(80 * (map_mmhg - cvp) / cardiac_output))


def pulmonary_vascular_resistance(mpap: float, pawp: float, cardiac_output: float) -> int:
    """
    Pulmonary vascular resistance = 80 × (mPAP − PAWP) / CO. Pressures in mmHg, CO in L/min; result in dyn·s·cm⁻⁵.
    Normal ~100–200 (< 2 Wood units); > 240 (3 WU) with mPAP > 20 indicates pre-capillary pulmonary hypertension.
    """
    if cardiac_output <= 0 or pawp < 0 or mpap < pawp:
        raise ValueError("CO must be positive, PAWP non-negative and mPAP >= PAWP")
    return int(round(80 * (mpap - pawp) / cardiac_output))

def co2_gap(pcvco2: float, paco2: float) -> float:
    """Venous-arterial CO2 gap = PcvCO2 − PaCO2 (mmHg); > 6 suggests inadequate cardiac output even if ScvO2 normal."""
    if pcvco2 <= 0 or paco2 <= 0:
        raise ValueError("PcvCO2 and PaCO2 must be positive")
    return round(pcvco2 - paco2, 1)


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
    if _is_female(sex):
        result *= 0.85
    return round(result, 1)
