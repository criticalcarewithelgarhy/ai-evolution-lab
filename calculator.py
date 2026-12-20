"""
ICU Calculator — generation 0 seed.
Four formulas: MAP, P/F ratio, anion gap, creatinine clearance (Cockcroft-Gault).
"""

DISCLAIMER = "EXPERIMENTAL — NOT FOR CLINICAL USE"


def _is_female(sex: str) -> bool:
    """Validate sex ('m', 'male', 'f', 'female'; any case) and return True if female."""
    sex_lower = sex.lower()
    if sex_lower not in ("m", "male", "f", "female"):
        raise ValueError("Sex must be 'm', 'male', 'f', or 'female'")
    return sex_lower in ("f", "female")


def _total_body_water(weight: float, sex: str) -> float:
    """TBW (L) = 0.6 * kg (male) or 0.5 * kg (female)"""
    return (0.5 if _is_female(sex) else 0.6) * weight


def _check_fio2(fio2: float) -> None:
    """Validate FiO2 as a fraction in (0, 1]."""
    if not (0 < fio2 <= 1):
        raise ValueError("FiO2 must be between 0 and 1")


def mean_arterial_pressure(systolic: float, diastolic: float) -> float:
    """MAP = DBP + 1/3 (SBP - DBP)"""
    if systolic <= 0 or diastolic <= 0:
        raise ValueError("Pressures must be positive")
    if systolic < diastolic:
        raise ValueError("Systolic must be >= diastolic")
    return round(diastolic + (systolic - diastolic) / 3, 1)


def pf_ratio(pao2: float, fio2: float) -> float:
    """P/F ratio = PaO2 / FiO2 (FiO2 as fraction 0-1)"""
    if pao2 <= 0:
        raise ValueError("PaO2 must be positive")
    _check_fio2(fio2)
    return round(pao2 / fio2, 1)


def anion_gap(sodium: float, chloride: float, bicarbonate: float) -> float:
    """AG = Na - (Cl + HCO3)"""
    if sodium <= 0 or chloride <= 0 or bicarbonate <= 0:
        raise ValueError("Electrolytes must be positive")
    return round(sodium - (chloride + bicarbonate), 1)


def corrected_anion_gap(
    sodium: float, chloride: float, bicarbonate: float, albumin: float
) -> float:
    """Albumin-corrected AG = AG + 2.5 * (4.0 - albumin), albumin in g/dL"""
    if albumin <= 0:
        raise ValueError("Albumin must be positive")
    return round(anion_gap(sodium, chloride, bicarbonate) + 2.5 * (4.0 - albumin), 1)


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
    if age <= 0:
        raise ValueError("Age must be positive")
    if weight <= 0:
        raise ValueError("Weight must be positive")
    result = ((140 - age) * weight) / (72 * creatinine)
    if _is_female(sex):
        result *= 0.85
    return round(result, 1)


def shock_index(heart_rate: float, systolic: float) -> float:
    """Shock index = HR / SBP; > 1.0 suggests haemodynamic instability"""
    if heart_rate <= 0 or systolic <= 0:
        raise ValueError("Heart rate and systolic pressure must be positive")
    return round(heart_rate / systolic, 2)


def ards_severity(pao2: float, fio2: float) -> str:
    """Berlin ARDS severity by P/F: severe <=100, moderate <=200, mild <=300"""
    ratio = pf_ratio(pao2, fio2)
    if ratio <= 100:
        return "severe"
    if ratio <= 200:
        return "moderate"
    if ratio <= 300:
        return "mild"
    return "none"


def winters_formula(bicarbonate: float) -> tuple:
    """Expected PaCO2 in metabolic acidosis = 1.5 * HCO3 + 8 (± 2), mmHg"""
    if bicarbonate <= 0:
        raise ValueError("Bicarbonate must be positive")
    expected = 1.5 * bicarbonate + 8
    return (round(expected - 2, 1), round(expected + 2, 1))


def metabolic_alkalosis_paco2(bicarbonate: float) -> tuple:
    """Expected PaCO2 in metabolic alkalosis = 0.7 * HCO3 + 21 (± 2), mmHg"""
    if bicarbonate <= 0:
        raise ValueError("Bicarbonate must be positive")
    expected = 0.7 * bicarbonate + 21
    return (round(expected - 2, 1), round(expected + 2, 1))


def delta_ratio(sodium: float, chloride: float, bicarbonate: float) -> float:
    """Delta ratio = (AG - 12) / (24 - HCO3); <1 mixed NAGMA, >2 concurrent met. alkalosis"""
    if bicarbonate >= 24:
        raise ValueError("Bicarbonate must be below 24 for a delta ratio")
    return round((anion_gap(sodium, chloride, bicarbonate) - 12) / (24 - bicarbonate), 2)


def corrected_sodium(sodium: float, glucose: float) -> float:
    """Katz-corrected Na = Na + 1.6 * (glucose - 100) / 100, glucose in mg/dL"""
    if sodium <= 0 or glucose <= 0:
        raise ValueError("Sodium and glucose must be positive")
    return round(sodium + 1.6 * (glucose - 100) / 100, 1)


def free_water_deficit(sodium: float, weight: float, sex: str) -> float:
    """FWD (L) = TBW * (Na / 140 - 1); TBW = 0.6 * kg (male) or 0.5 * kg (female)"""
    if sodium <= 0 or weight <= 0:
        raise ValueError("Sodium and weight must be positive")
    return round(_total_body_water(weight, sex) * (sodium / 140 - 1), 1)


def sodium_deficit(sodium: float, weight: float, sex: str, target: float = 135.0) -> float:
    """Na deficit (mEq) = TBW * (target Na - Na); TBW = 0.6 * kg (male) or 0.5 * kg (female)"""
    if sodium <= 0 or weight <= 0:
        raise ValueError("Sodium and weight must be positive")
    if sodium >= target:
        raise ValueError("Sodium must be below target")
    return round(_total_body_water(weight, sex) * (target - sodium), 1)


def corrected_calcium(calcium: float, albumin: float) -> float:
    """Payne-corrected Ca = Ca + 0.8 * (4.0 - albumin); Ca mg/dL, albumin g/dL"""
    if calcium <= 0 or albumin <= 0:
        raise ValueError("Calcium and albumin must be positive")
    return round(calcium + 0.8 * (4.0 - albumin), 1)


def alveolar_oxygen(paco2: float, fio2: float) -> float:
    """Alveolar gas equation PAO2 (mmHg) = FiO2 * (760 - 47) - PaCO2 / 0.8, at sea level"""
    if paco2 <= 0:
        raise ValueError("PaCO2 must be positive")
    _check_fio2(fio2)
    return round(fio2 * (760 - 47) - paco2 / 0.8, 1)


def aa_gradient(pao2: float, paco2: float, fio2: float) -> float:
    """A-a gradient (mmHg) = alveolar PAO2 - PaO2, at sea level"""
    if pao2 <= 0:
        raise ValueError("PaO2 must be positive")
    return round(alveolar_oxygen(paco2, fio2) - pao2, 1)


def expected_aa_gradient(age: float) -> float:
    """Age-adjusted upper normal A-a gradient (mmHg, room air) = (age + 10) / 4"""
    if age <= 0:
        raise ValueError("Age must be positive")
    return round((age + 10) / 4, 1)


def serum_osmolality(sodium: float, glucose: float, bun: float) -> float:
    """Calculated Osm = 2 * Na + glucose / 18 + BUN / 2.8; glucose, BUN in mg/dL"""
    if sodium <= 0 or glucose <= 0 or bun <= 0:
        raise ValueError("Sodium, glucose and BUN must be positive")
    return round(2 * sodium + glucose / 18 + bun / 2.8, 1)


def osmolar_gap(measured: float, sodium: float, glucose: float, bun: float) -> float:
    """Osmolar gap = measured Osm - calculated Osm; > 10 suggests toxic alcohols"""
    if measured <= 0:
        raise ValueError("Measured osmolality must be positive")
    return round(measured - serum_osmolality(sodium, glucose, bun), 1)


def predicted_body_weight(height_cm: float, sex: str) -> float:
    """ARDSNet PBW (kg) = 50 (male) or 45.5 (female) + 0.91 * (height_cm - 152.4)"""
    if height_cm <= 0:
        raise ValueError("Height must be positive")
    base = 45.5 if _is_female(sex) else 50.0
    return round(base + 0.91 * (height_cm - 152.4), 1)


def tidal_volume(height_cm: float, sex: str, ml_per_kg: float = 6.0) -> float:
    """Lung-protective Vt (mL) = ml_per_kg * PBW; ARDSNet target 4-8 mL/kg"""
    if not (4 <= ml_per_kg <= 8):
        raise ValueError("mL/kg must be between 4 and 8")
    return round(ml_per_kg * predicted_body_weight(height_cm, sex))


def driving_pressure(plateau: float, peep: float) -> float:
    """Driving pressure (cmH2O) = Pplat - PEEP; target < 15 in ARDS"""
    if plateau <= 0 or peep < 0:
        raise ValueError("Plateau must be positive and PEEP non-negative")
    if plateau < peep:
        raise ValueError("Plateau must be >= PEEP")
    return round(plateau - peep, 1)


def static_compliance(tidal_volume_ml: float, plateau: float, peep: float) -> float:
    """Static compliance (mL/cmH2O) = Vt / (Pplat - PEEP); normal ~50-100"""
    if tidal_volume_ml <= 0:
        raise ValueError("Tidal volume must be positive")
    dp = driving_pressure(plateau, peep)
    if dp == 0:
        raise ValueError("Plateau must exceed PEEP")
    return round(tidal_volume_ml / dp, 1)


def dynamic_compliance(tidal_volume_ml: float, peak: float, peep: float) -> float:
    """Dynamic compliance (mL/cmH2O) = Vt / (PIP - PEEP); falls with both airway resistance and stiff lungs"""
    if tidal_volume_ml <= 0 or peep < 0 or peak <= peep:
        raise ValueError("Tidal volume must be positive, PEEP non-negative and peak > PEEP")
    return round(tidal_volume_ml / (peak - peep), 1)


def airway_resistance(peak: float, plateau: float, flow_lpm: float) -> float:
    """Raw (cmH2O/L/s) = (PIP - Pplat) / inspiratory flow (L/s); > 15 in intubated suggests obstruction"""
    if flow_lpm <= 0 or plateau <= 0:
        raise ValueError("Flow and plateau must be positive")
    if peak < plateau:
        raise ValueError("Peak pressure must be >= plateau")
    return round((peak - plateau) / (flow_lpm / 60), 1)


def oxygenation_index(pao2: float, fio2: float, mean_airway_pressure: float) -> float:
    """OI = FiO2 * 100 * mean airway pressure / PaO2; > 25 suggests severe hypoxaemia"""
    if mean_airway_pressure <= 0:
        raise ValueError("Mean airway pressure must be positive")
    pf_ratio(pao2, fio2)  # validates PaO2 and FiO2
    return round(fio2 * 100 * mean_airway_pressure / pao2, 1)


def rox_index(spo2: float, fio2: float, respiratory_rate: float) -> float:
    """ROX = (SpO2 / FiO2) / RR; >= 4.88 at 12 h predicts HFNC success"""
    if not (0 < spo2 <= 100) or respiratory_rate <= 0:
        raise ValueError("SpO2 must be 0-100 and respiratory rate positive")
    _check_fio2(fio2)
    return round(spo2 / fio2 / respiratory_rate, 2)


def qsofa_score(respiratory_rate: float, systolic: float, altered_mentation: bool) -> int:
    """qSOFA: 1 point each for RR >= 22, SBP <= 100, altered mentation; >= 2 flags sepsis risk"""
    if respiratory_rate <= 0 or systolic <= 0:
        raise ValueError("Respiratory rate and systolic pressure must be positive")
    return int(respiratory_rate >= 22) + int(systolic <= 100) + int(bool(altered_mentation))


def rsbi(respiratory_rate: float, tidal_volume_ml: float) -> float:
    """Rapid shallow breathing index = RR / Vt (L); < 105 predicts weaning success"""
    if respiratory_rate <= 0 or tidal_volume_ml <= 0:
        raise ValueError("Respiratory rate and tidal volume must be positive")
    return round(respiratory_rate / (tidal_volume_ml / 1000), 1)


def bicarbonate_deficit(bicarbonate: float, weight: float, target: float = 24.0) -> float:
    """HCO3 deficit (mEq) = 0.5 * kg * (target - HCO3); target default 24 mEq/L"""
    if bicarbonate <= 0 or weight <= 0:
        raise ValueError("Bicarbonate and weight must be positive")
    if bicarbonate >= target:
        raise ValueError("Bicarbonate must be below target")
    return round(0.5 * weight * (target - bicarbonate), 1)


def _fractional_excretion(
    urine_x: float, plasma_x: float, urine_cr: float, plasma_cr: float, name: str
) -> float:
    """FEx (%) = (Ux * PCr) / (Px * UCr) * 100"""
    if min(urine_x, plasma_x, urine_cr, plasma_cr) <= 0:
        raise ValueError(f"Urine and plasma {name} and creatinine must be positive")
    return round(urine_x * plasma_cr / (plasma_x * urine_cr) * 100, 2)


def fractional_excretion_sodium(
    urine_na: float, plasma_na: float, urine_cr: float, plasma_cr: float
) -> float:
    """FENa (%) = (UNa * PCr) / (PNa * UCr) * 100; < 1% prerenal, > 2% intrinsic AKI"""
    return _fractional_excretion(urine_na, plasma_na, urine_cr, plasma_cr, "sodium")


def fractional_excretion_urea(
    urine_urea: float, plasma_urea: float, urine_cr: float, plasma_cr: float
) -> float:
    """FEUrea (%) = (UUrea * PCr) / (PUrea * UCr) * 100; < 35% prerenal, useful on diuretics"""
    return _fractional_excretion(urine_urea, plasma_urea, urine_cr, plasma_cr, "urea")


def _rr_interval(qt_ms: float, heart_rate: float) -> float:
    """Validate QT and HR, return RR interval in seconds (60 / HR)."""
    if qt_ms <= 0 or heart_rate <= 0:
        raise ValueError("QT interval and heart rate must be positive")
    return 60 / heart_rate


def corrected_qt(qt_ms: float, heart_rate: float) -> float:
    """Bazett QTc (ms) = QT / sqrt(RR), RR = 60 / HR in s; > 500 ms raises torsades risk"""
    return round(qt_ms / _rr_interval(qt_ms, heart_rate) ** 0.5)


def corrected_qt_fridericia(qt_ms: float, heart_rate: float) -> float:
    """Fridericia QTc (ms) = QT / cbrt(RR), RR = 60 / HR in s; less HR-biased than Bazett in tachycardia"""
    return round(qt_ms / _rr_interval(qt_ms, heart_rate) ** (1 / 3))


def corrected_qt_framingham(qt_ms: float, heart_rate: float) -> float:
    """Framingham QTc (ms) = QT + 154 * (1 - RR), RR = 60 / HR in s; linear correction, robust at HR extremes"""
    return round(qt_ms + 154 * (1 - _rr_interval(qt_ms, heart_rate)))


def corrected_qt_hodges(qt_ms: float, heart_rate: float) -> float:
    """Hodges QTc (ms) = QT + 1.75 * (HR - 60); linear in HR, least rate-dependent of the common corrections"""
    _rr_interval(qt_ms, heart_rate)  # validates QT and HR
    return round(qt_ms + 1.75 * (heart_rate - 60))


def glasgow_coma_scale(eye: int, verbal: int, motor: int) -> int:
    """GCS = E (1-4) + V (1-5) + M (1-6); <= 8 suggests need for airway protection"""
    if not (1 <= eye <= 4 and 1 <= verbal <= 5 and 1 <= motor <= 6):
        raise ValueError("GCS components must be E 1-4, V 1-5, M 1-6")
    return int(eye + verbal + motor)


def parkland_formula(weight: float, tbsa_percent: float) -> float:
    """Parkland burn resuscitation (mL/24 h) = 4 * kg * %TBSA; half in first 8 h"""
    if weight <= 0 or not (0 < tbsa_percent <= 100):
        raise ValueError("Weight must be positive and %TBSA 0-100")
    return round(4 * weight * tbsa_percent)


def maintenance_fluid_rate(weight: float) -> float:
    """Holliday-Segar 4-2-1 rule (mL/h): 4 for first 10 kg, 2 for next 10, 1 per kg beyond"""
    if weight <= 0:
        raise ValueError("Weight must be positive")
    return round(4 * min(weight, 10) + 2 * min(max(weight - 10, 0), 10) + max(weight - 20, 0), 1)


def cerebral_perfusion_pressure(systolic: float, diastolic: float, icp: float) -> float:
    """CPP (mmHg) = MAP - ICP; target 60-70 mmHg in traumatic brain injury"""
    return mean_perfusion_pressure(systolic, diastolic, icp)


def arterial_oxygen_content(hemoglobin: float, sao2: float, pao2: float) -> float:
    """CaO2 (mL O2/dL) = 1.34 * Hb * SaO2 / 100 + 0.003 * PaO2; Hb g/dL, SaO2 %"""
    if hemoglobin <= 0 or pao2 <= 0 or not (0 < sao2 <= 100):
        raise ValueError("Hb and PaO2 must be positive and SaO2 0-100")
    return round(1.34 * hemoglobin * sao2 / 100 + 0.003 * pao2, 1)


def oxygen_delivery(hemoglobin: float, sao2: float, pao2: float, cardiac_output: float) -> float:
    """DO2 (mL O2/min) = CaO2 * CO (L/min) * 10; normal ~1000 mL/min"""
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    return round(arterial_oxygen_content(hemoglobin, sao2, pao2) * cardiac_output * 10)


def urine_output_rate(volume_ml: float, weight: float, hours: float) -> float:
    """Urine output (mL/kg/h) = volume / kg / hours; < 0.5 for >= 6 h meets KDIGO AKI"""
    if volume_ml < 0 or weight <= 0 or hours <= 0:
        raise ValueError("Volume must be non-negative and weight and hours positive")
    return round(volume_ml / weight / hours, 2)


def adrogue_madias(sodium: float, infusate_sodium: float, weight: float, sex: str) -> float:
    """Change in serum Na (mEq/L) per 1 L infusate = (infusate Na - Na) / (TBW + 1)"""
    if sodium <= 0 or infusate_sodium < 0 or weight <= 0:
        raise ValueError("Sodium and weight must be positive and infusate Na non-negative")
    return round((infusate_sodium - sodium) / (_total_body_water(weight, sex) + 1), 1)


def oxygen_extraction_ratio(sao2: float, svo2: float) -> float:
    """O2ER (%) = (SaO2 - SvO2) / SaO2 * 100; normal ~25%, > 30% suggests inadequate DO2"""
    if not (0 < svo2 <= sao2 <= 100):
        raise ValueError("Saturations must satisfy 0 < SvO2 <= SaO2 <= 100")
    return round((sao2 - svo2) / sao2 * 100, 1)


def body_surface_area(height_cm: float, weight: float) -> float:
    """Mosteller BSA (m^2) = sqrt(height_cm * kg / 3600); used to index cardiac output"""
    if height_cm <= 0 or weight <= 0:
        raise ValueError("Height and weight must be positive")
    return round((height_cm * weight / 3600) ** 0.5, 2)


def cardiac_index(cardiac_output: float, height_cm: float, weight: float) -> float:
    """CI (L/min/m^2) = CO / Mosteller BSA; normal 2.5-4.0, < 2.2 suggests cardiogenic shock"""
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    return round(cardiac_output / body_surface_area(height_cm, weight), 2)


def systemic_vascular_resistance(
    systolic: float, diastolic: float, cvp: float, cardiac_output: float
) -> float:
    """SVR (dyn·s/cm^5) = 80 * (MAP - CVP) / CO; normal 800-1200, low in vasodilatory shock"""
    if cvp < 0 or cardiac_output <= 0:
        raise ValueError("CVP must be non-negative and cardiac output positive")
    return round(80 * (mean_arterial_pressure(systolic, diastolic) - cvp) / cardiac_output)


def pulmonary_vascular_resistance(mpap: float, pcwp: float, cardiac_output: float) -> float:
    """PVR (dyn·s/cm^5) = 80 * (mPAP - PCWP) / CO; normal < 250, raised in pulmonary hypertension"""
    if mpap <= 0 or pcwp < 0 or cardiac_output <= 0:
        raise ValueError("mPAP and cardiac output must be positive and PCWP non-negative")
    if mpap < pcwp:
        raise ValueError("mPAP must be >= PCWP")
    return round(80 * (mpap - pcwp) / cardiac_output)


def stroke_volume(cardiac_output: float, heart_rate: float) -> float:
    """SV (mL/beat) = CO (L/min) * 1000 / HR; normal 60-100 mL, low in cardiogenic shock"""
    if cardiac_output <= 0 or heart_rate <= 0:
        raise ValueError("Cardiac output and heart rate must be positive")
    return round(cardiac_output * 1000 / heart_rate, 1)


def cardiac_power_output(systolic: float, diastolic: float, cardiac_output: float) -> float:
    """CPO (W) = MAP * CO / 451; < 0.6 W predicts mortality in cardiogenic shock"""
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    return round(mean_arterial_pressure(systolic, diastolic) * cardiac_output / 451, 2)


def lactate_clearance(initial: float, repeat: float) -> float:
    """Lactate clearance (%) = (initial - repeat) / initial * 100; >= 10% targets sepsis resuscitation"""
    if initial <= 0 or repeat < 0:
        raise ValueError("Initial lactate must be positive and repeat non-negative")
    return round((initial - repeat) / initial * 100, 1)


def pulse_pressure_variation(pp_max: float, pp_min: float) -> float:
    """PPV (%) = (PPmax - PPmin) / ((PPmax + PPmin) / 2) * 100; > 13% predicts fluid responsiveness"""
    if not (0 < pp_min <= pp_max):
        raise ValueError("Pulse pressures must satisfy 0 < PPmin <= PPmax")
    return round((pp_max - pp_min) / ((pp_max + pp_min) / 2) * 100, 1)


def urine_anion_gap(urine_na: float, urine_k: float, urine_cl: float) -> float:
    """UAG (mEq/L) = UNa + UK - UCl; negative in GI HCO3 loss, positive in distal RTA"""
    if urine_na < 0 or urine_k < 0 or urine_cl < 0:
        raise ValueError("Urine electrolytes must be non-negative")
    return round(urine_na + urine_k - urine_cl, 1)


def sf_ratio(spo2: float, fio2: float) -> float:
    """S/F ratio = SpO2 / FiO2; non-invasive P/F surrogate, < 315 suggests ARDS (SpO2 <= 97%)"""
    if not (0 < spo2 <= 100):
        raise ValueError("SpO2 must be 0-100")
    _check_fio2(fio2)
    return round(spo2 / fio2)


def ventilatory_ratio(minute_ventilation_ml: float, paco2: float, height_cm: float, sex: str) -> float:
    """VR = (VE mL/min * PaCO2) / (PBW * 100 * 37.5); > 2 suggests high dead space in ARDS"""
    if minute_ventilation_ml <= 0 or paco2 <= 0:
        raise ValueError("Minute ventilation and PaCO2 must be positive")
    pbw = predicted_body_weight(height_cm, sex)
    if pbw <= 0:
        raise ValueError("Predicted body weight must be positive")
    return round(minute_ventilation_ml * paco2 / (pbw * 100 * 37.5), 2)


def dead_space_fraction(paco2: float, peco2: float) -> float:
    """Bohr-Enghoff Vd/Vt = (PaCO2 - PECO2) / PaCO2; normal 0.2-0.35, > 0.6 predicts ARDS mortality"""
    if not (0 <= peco2 <= paco2) or paco2 <= 0:
        raise ValueError("Pressures must satisfy 0 <= PECO2 <= PaCO2 and PaCO2 positive")
    return round((paco2 - peco2) / paco2, 2)


def mean_perfusion_pressure(systolic: float, diastolic: float, cvp: float) -> float:
    """MPP (mmHg) = MAP - CVP; < 65 associated with AKI in septic shock"""
    if cvp < 0:
        raise ValueError("CVP/ICP must be non-negative")
    return round(mean_arterial_pressure(systolic, diastolic) - cvp, 1)


def bun_creatinine_ratio(bun: float, creatinine: float) -> float:
    """BUN:Cr ratio (mg/dL each); > 20 suggests prerenal AKI or upper GI bleeding"""
    if bun <= 0 or creatinine <= 0:
        raise ValueError("BUN and creatinine must be positive")
    return round(bun / creatinine, 1)


def henderson_hydrogen_ion(paco2: float, bicarbonate: float) -> float:
    """Henderson [H+] (nmol/L) = 24 * PaCO2 / HCO3; ~40 at pH 7.40, checks ABG internal consistency"""
    if paco2 <= 0 or bicarbonate <= 0:
        raise ValueError("PaCO2 and bicarbonate must be positive")
    return round(24 * paco2 / bicarbonate, 1)


def corrected_phenytoin(phenytoin: float, albumin: float) -> float:
    """Sheiner-Tozer corrected phenytoin (mg/L) = measured / (0.2 * albumin g/dL + 0.1)"""
    if phenytoin < 0 or albumin <= 0:
        raise ValueError("Phenytoin must be non-negative and albumin positive")
    return round(phenytoin / (0.2 * albumin + 0.1), 1)


def electrolyte_free_water_clearance(
    urine_volume_ml: float, urine_na: float, urine_k: float, plasma_na: float
) -> float:
    """EFWC (mL) = V * (1 - (UNa + UK) / PNa); positive means net free water loss (raises Na)"""
    if urine_volume_ml < 0 or urine_na < 0 or urine_k < 0 or plasma_na <= 0:
        raise ValueError("Urine values must be non-negative and plasma sodium positive")
    return round(urine_volume_ml * (1 - (urine_na + urine_k) / plasma_na), 1)


def transtubular_potassium_gradient(urine_k: float, plasma_k: float, urine_osm: float, plasma_osm: float) -> float:
    """TTKG = (UK / PK) / (Uosm / Posm); < 3 in hypokalaemia suggests non-renal loss (valid if Uosm > Posm)"""
    if urine_k < 0 or min(plasma_k, urine_osm, plasma_osm) <= 0:
        raise ValueError("Urine K must be non-negative; plasma K and osmolalities positive")
    return round((urine_k / plasma_k) / (urine_osm / plasma_osm), 1)


def vasoactive_inotropic_score(
    dopamine: float = 0, dobutamine: float = 0, epinephrine: float = 0,
    norepinephrine: float = 0, milrinone: float = 0, vasopressin: float = 0,
) -> float:
    """VIS = dopa + dobu + 100*epi + 100*norepi + 10*milrinone + 10000*vaso (mcg/kg/min; vaso U/kg/min)"""
    doses = (dopamine, dobutamine, epinephrine, norepinephrine, milrinone, vasopressin)
    if min(doses) < 0:
        raise ValueError("Doses must be non-negative")
    return round(dopamine + dobutamine + 100 * (epinephrine + norepinephrine)
                 + 10 * milrinone + 10000 * vasopressin, 1)


def serum_ascites_albumin_gradient(serum_albumin: float, ascites_albumin: float) -> float:
    """SAAG (g/dL) = serum albumin - ascitic albumin; >= 1.1 suggests portal hypertension"""
    if serum_albumin <= 0 or ascites_albumin < 0:
        raise ValueError("Serum albumin must be positive and ascitic albumin non-negative")
    return round(serum_albumin - ascites_albumin, 1)


def adjusted_body_weight(weight: float, height_cm: float, sex: str) -> float:
    """AdjBW (kg) = IBW + 0.4 * (actual - IBW), IBW = ARDSNet PBW; for dosing in obesity"""
    if weight <= 0:
        raise ValueError("Weight must be positive")
    ibw = predicted_body_weight(height_cm, sex)
    return round(ibw + 0.4 * (weight - ibw), 1)


def modified_shock_index(heart_rate: float, systolic: float, diastolic: float) -> float:
    """Modified shock index = HR / MAP; > 1.3 associated with higher mortality"""
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return round(heart_rate / mean_arterial_pressure(systolic, diastolic), 2)


def body_mass_index(weight: float, height_cm: float) -> float:
    """BMI (kg/m^2) = kg / m^2; >= 30 obese (consider adjusted_body_weight for dosing)"""
    if weight <= 0 or height_cm <= 0:
        raise ValueError("Weight and height must be positive")
    return round(weight / (height_cm / 100) ** 2, 1)


def mechanical_power(
    resp_rate: float, tidal_volume_ml: float, peak: float, plateau: float, peep: float
) -> float:
    """Simplified MP (J/min) = 0.098 * RR * VT(L) * (Ppeak - 0.5 * (Pplat - PEEP)); > 17 harmful"""
    if resp_rate <= 0 or tidal_volume_ml <= 0 or peak < plateau:
        raise ValueError("RR and VT must be positive and peak >= plateau")
    dp = driving_pressure(plateau, peep)
    return round(0.098 * resp_rate * tidal_volume_ml / 1000 * (peak - 0.5 * dp), 1)


def oxygen_consumption(cardiac_output: float, hemoglobin: float, sao2: float, svo2: float) -> float:
    """Fick VO2 (mL O2/min) = CO * 10 * 1.34 * Hb * (SaO2 - SvO2) / 100; normal ~250 mL/min"""
    if cardiac_output <= 0 or hemoglobin <= 0 or not (0 < svo2 <= sao2 <= 100):
        raise ValueError("CO and Hb must be positive and 0 < SvO2 <= SaO2 <= 100")
    return round(cardiac_output * 10 * 1.34 * hemoglobin * (sao2 - svo2) / 100)


def oxygen_saturation_index(spo2: float, fio2: float, mean_airway_pressure: float) -> float:
    """OSI = FiO2 * 100 * mean airway pressure / SpO2; non-invasive OI surrogate"""
    if mean_airway_pressure <= 0:
        raise ValueError("Mean airway pressure must be positive")
    sf_ratio(spo2, fio2)  # validates SpO2 and FiO2
    return round(fio2 * 100 * mean_airway_pressure / spo2, 1)


def kdigo_aki_stage(baseline_cr: float, current_cr: float) -> int:
    """KDIGO AKI creatinine stage: 3 if >= 3x or >= 4.0 mg/dL, 2 if >= 2x, 1 if >= 1.5x or +0.3"""
    if baseline_cr <= 0 or current_cr <= 0:
        raise ValueError("Creatinine values must be positive")
    ratio = current_cr / baseline_cr
    if ratio >= 3 or current_cr >= 4.0:
        return 3
    if ratio >= 2:
        return 2
    return int(ratio >= 1.5 or current_cr - baseline_cr >= 0.3)


def estimated_blood_volume(weight: float, sex: str) -> float:
    """EBV (mL) = 70 mL/kg male, 65 mL/kg female; basis for blood-loss and transfusion estimates"""
    if weight <= 0:
        raise ValueError("Weight must be positive")
    return weight * (65 if _is_female(sex) else 70)


def allowable_blood_loss(weight: float, sex: str, initial_hct: float, target_hct: float) -> float:
    """ABL (mL) = EBV * (Hct_i - Hct_t) / Hct_i; EBV from estimated_blood_volume"""
    if not (0 < target_hct < initial_hct):
        raise ValueError("Target Hct must satisfy 0 < target Hct < initial Hct")
    return round(estimated_blood_volume(weight, sex) * (initial_hct - target_hct) / initial_hct)


def meld_score(bilirubin: float, inr: float, creatinine: float) -> int:
    """MELD = 3.78 ln(bili) + 11.2 ln(INR) + 9.57 ln(Cr) + 6.43; values < 1 set to 1, Cr capped at 4"""
    if bilirubin <= 0 or inr <= 0 or creatinine <= 0:
        raise ValueError("Bilirubin, INR and creatinine must be positive")
    from math import log
    bili, inr, cr = max(bilirubin, 1.0), max(inr, 1.0), min(max(creatinine, 1.0), 4.0)
    return round(3.78 * log(bili) + 11.2 * log(inr) + 9.57 * log(cr) + 6.43)


def meld_na_score(bilirubin: float, inr: float, creatinine: float, sodium: float) -> int:
    """MELD-Na = MELD + 1.32*(137-Na) - 0.033*MELD*(137-Na) if MELD > 11; Na bounded 125-137"""
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    meld = meld_score(bilirubin, inr, creatinine)
    if meld <= 11:
        return meld
    na = min(max(sodium, 125.0), 137.0)
    return round(meld + 1.32 * (137 - na) - 0.033 * meld * (137 - na))


def child_pugh_score(bilirubin: float, albumin: float, inr: float, ascites: int, encephalopathy: int) -> int:
    """Child-Pugh (5-15): bili <2/2-3/>3, albumin >3.5/2.8-3.5/<2.8, INR <1.7/1.7-2.3/>2.3,
    ascites and encephalopathy 0 none, 1 mild/grade 1-2, 2 moderate/grade 3-4; A 5-6, B 7-9, C 10-15"""
    if bilirubin <= 0 or albumin <= 0 or inr <= 0 or ascites not in (0, 1, 2) or encephalopathy not in (0, 1, 2):
        raise ValueError("Labs must be positive; ascites and encephalopathy must be 0, 1 or 2")
    bili = 1 + (bilirubin >= 2) + (bilirubin > 3)
    alb = 1 + (albumin <= 3.5) + (albumin < 2.8)
    inr_pts = 1 + (inr >= 1.7) + (inr > 2.3)
    return int(bili + alb + inr_pts + ascites + encephalopathy + 2)


def ckd_epi_egfr(creatinine: float, age: float, sex: str) -> float:
    """CKD-EPI 2021 (race-free) eGFR (mL/min/1.73m^2) = 142 * min(Cr/k,1)^a * max(Cr/k,1)^-1.2
    * 0.9938^age * 1.012 if female; k 0.7 F / 0.9 M, a -0.241 F / -0.302 M"""
    if creatinine <= 0 or age <= 0:
        raise ValueError("Creatinine and age must be positive")
    female = _is_female(sex)
    scr = creatinine / (0.7 if female else 0.9)
    egfr = 142 * min(scr, 1) ** (-0.241 if female else -0.302) * max(scr, 1) ** -1.2 * 0.9938 ** age
    return round(egfr * (1.012 if female else 1))


def glucose_infusion_rate(dextrose_percent: float, rate_ml_h: float, weight: float) -> float:
    """GIR (mg/kg/min) = dextrose % * 10 (mg/mL) * rate (mL/h) / (60 * kg); hepatic output ~2-3 mg/kg/min"""
    if not (0 < dextrose_percent <= 100) or rate_ml_h < 0 or weight <= 0:
        raise ValueError("Dextrose must be 0-100%, rate non-negative and weight positive")
    return round(dextrose_percent * 10 * rate_ml_h / (60 * weight), 1)


def lights_criteria(pleural_protein: float, serum_protein: float, pleural_ldh: float,
                    serum_ldh: float, ldh_uln: float = 222) -> bool:
    """Light's criteria: exudate if pleural/serum protein > 0.5, pleural/serum LDH > 0.6,
    or pleural LDH > 2/3 of serum LDH upper limit of normal"""
    if min(pleural_protein, pleural_ldh) < 0 or min(serum_protein, serum_ldh, ldh_uln) <= 0:
        raise ValueError("Pleural values must be non-negative and serum values positive")
    return (pleural_protein / serum_protein > 0.5 or pleural_ldh / serum_ldh > 0.6
            or pleural_ldh > 2 / 3 * ldh_uln)


def strong_ion_difference(sodium: float, potassium: float, chloride: float, lactate: float = 0) -> float:
    """Simplified apparent SID (mEq/L) = Na + K - Cl - lactate; normal ~40, < 38 suggests SID acidosis"""
    if min(sodium, potassium, chloride) <= 0 or lactate < 0:
        raise ValueError("Na, K and Cl must be positive and lactate non-negative")
    return round(sodium + potassium - chloride - lactate, 1)


def respiratory_acidosis_hco3(paco2: float, chronic: bool = False) -> float:
    """Expected HCO3 (mEq/L) in respiratory acidosis = 24 + k * (PaCO2 - 40); k 0.1 acute, 0.35 chronic"""
    if paco2 < 40:
        raise ValueError("PaCO2 must be >= 40 mmHg for respiratory acidosis")
    return round(24 + (0.35 if chronic else 0.1) * (paco2 - 40), 1)


def respiratory_alkalosis_hco3(paco2: float, chronic: bool = False) -> float:
    """Expected HCO3 (mEq/L) in respiratory alkalosis = 24 - k * (40 - PaCO2); k 0.2 acute, 0.4 chronic"""
    if not (0 < paco2 <= 40):
        raise ValueError("PaCO2 must be > 0 and <= 40 mmHg for respiratory alkalosis")
    return round(24 - (0.4 if chronic else 0.2) * (40 - paco2), 1)


def gcs_pupils_score(eye: int, verbal: int, motor: int, unreactive_pupils: int) -> int:
    """GCS-P (1-15) = GCS - pupil reactivity score (number of unreactive pupils, 0-2)"""
    if unreactive_pupils not in (0, 1, 2):
        raise ValueError("Unreactive pupils must be 0, 1 or 2")
    return glasgow_coma_scale(eye, verbal, motor) - unreactive_pupils


def henderson_hasselbalch_ph(paco2: float, bicarbonate: float) -> float:
    """pH = 6.1 + log10(HCO3 / (0.03 * PaCO2)); ~7.40 at PaCO2 40, HCO3 24"""
    henderson_hydrogen_ion(paco2, bicarbonate)  # validates PaCO2 and HCO3
    from math import log10
    return round(6.1 + log10(bicarbonate / (0.03 * paco2)), 2)


def fick_cardiac_output(vo2: float, hemoglobin: float, sao2: float, svo2: float) -> float:
    """Fick CO (L/min) = VO2 (mL/min) / (10 * 1.34 * Hb * (SaO2 - SvO2) / 100); inverse of oxygen_consumption"""
    if vo2 <= 0 or hemoglobin <= 0 or not (0 < svo2 < sao2 <= 100):
        raise ValueError("VO2 and Hb must be positive and 0 < SvO2 < SaO2 <= 100")
    return round(vo2 / (10 * 1.34 * hemoglobin * (sao2 - svo2) / 100), 1)


def curb65_score(
    confused: bool, urea_mmol: float, respiratory_rate: float,
    systolic: float, diastolic: float, age: float,
) -> int:
    """CURB-65 (0-5): confusion, urea > 7 mmol/L, RR >= 30, SBP < 90 or DBP <= 60, age >= 65"""
    if urea_mmol < 0 or min(respiratory_rate, systolic, diastolic, age) <= 0:
        raise ValueError("Urea must be non-negative; RR, pressures and age positive")
    return (int(bool(confused)) + int(urea_mmol > 7) + int(respiratory_rate >= 30)
            + int(systolic < 90 or diastolic <= 60) + int(age >= 65))


def sirs_criteria(temp_c: float, heart_rate: float, respiratory_rate: float, wbc: float, paco2: float = None) -> int:
    """SIRS (0-4): T > 38 or < 36 °C, HR > 90, RR > 20 or PaCO2 < 32, WBC > 12 or < 4 (x10^9/L)"""
    if min(temp_c, heart_rate, respiratory_rate, wbc) <= 0 or (paco2 is not None and paco2 <= 0):
        raise ValueError("All inputs must be positive")
    return (int(temp_c > 38 or temp_c < 36) + int(heart_rate > 90)
            + int(respiratory_rate > 20 or (paco2 is not None and paco2 < 32)) + int(wbc > 12 or wbc < 4))


def cha2ds2_vasc_score(age: float, sex: str, chf: bool, hypertension: bool, diabetes: bool,
                       stroke_tia: bool, vascular: bool) -> int:
    """CHA2DS2-VASc (0-9): CHF 1, HTN 1, age >= 75 2 / 65-74 1, DM 1, stroke/TIA 2, vascular 1, female 1"""
    if age <= 0:
        raise ValueError("Age must be positive")
    return (int(bool(chf)) + int(bool(hypertension)) + (2 if age >= 75 else int(age >= 65))
            + int(bool(diabetes)) + 2 * int(bool(stroke_tia)) + int(bool(vascular)) + int(_is_female(sex)))


def has_bled_score(age: float, hypertension: bool, renal: bool, liver: bool, stroke: bool,
                   bleeding: bool, labile_inr: bool, drugs: bool, alcohol: bool) -> int:
    """HAS-BLED (0-9): uncontrolled HTN, abnormal renal, abnormal liver, stroke, bleeding,
    labile INR, age > 65, antiplatelet/NSAID drugs, alcohol — 1 point each; >= 3 high risk"""
    if age <= 0:
        raise ValueError("Age must be positive")
    return int(age > 65) + sum(int(bool(x)) for x in
                               (hypertension, renal, liver, stroke, bleeding, labile_inr, drugs, alcohol))


def wells_pe_score(heart_rate: float, dvt_signs: bool, pe_most_likely: bool, immobilised: bool,
                   prior_vte: bool, haemoptysis: bool, malignancy: bool) -> float:
    """Wells PE (0-12.5): DVT signs 3, PE most likely 3, HR > 100 1.5, immobilisation/surgery 1.5,
    prior DVT/PE 1.5, haemoptysis 1, malignancy 1; > 4 PE likely"""
    if heart_rate <= 0:
        raise ValueError("Heart rate must be positive")
    return (3.0 * (bool(dvt_signs) + bool(pe_most_likely)) + 1.5 * (int(heart_rate > 100)
            + bool(immobilised) + bool(prior_vte)) + bool(haemoptysis) + bool(malignancy))


def neutrophil_lymphocyte_ratio(neutrophils: float, lymphocytes: float) -> float:
    """NLR = absolute neutrophils / absolute lymphocytes (x10^9/L); normal ~1-3, > 10 suggests severe sepsis"""
    if neutrophils < 0 or lymphocytes <= 0:
        raise ValueError("Neutrophils must be non-negative and lymphocytes positive")
    return round(neutrophils / lymphocytes, 1)


def corrected_reticulocyte_count(reticulocyte_percent: float, hematocrit: float, normal_hct: float = 45.0) -> float:
    """Corrected retic (%) = retic % * (Hct / normal Hct); < 2 % with anaemia suggests hypoproliferation"""
    if reticulocyte_percent < 0 or hematocrit <= 0 or normal_hct <= 0:
        raise ValueError("Reticulocyte % must be non-negative and haematocrit values positive")
    return round(reticulocyte_percent * hematocrit / normal_hct, 2)


def sofa_score(pf: float, platelets: float, bilirubin: float, map_mmhg: float, gcs: int, creatinine: float,
               ventilated: bool = False, dopamine: float = 0, dobutamine: float = 0,
               epinephrine: float = 0, norepinephrine: float = 0) -> int:
    """SOFA (0-24): resp P/F <400/<300/<200+vent/<100+vent; platelets <150/<100/<50/<20 x10^9/L;
    bili 1.2/2/6/12 mg/dL; CV MAP<70, dopa<=5|dobu, dopa>5|epi/norepi<=0.1, dopa>15|epi/norepi>0.1
    (mcg/kg/min); GCS 13-14/10-12/6-9/<6; Cr 1.2/2/3.5/5 mg/dL"""
    if min(pf, platelets, bilirubin, map_mmhg, creatinine) <= 0 or min(dopamine, dobutamine, epinephrine,
                                                                        norepinephrine) < 0:
        raise ValueError("Physiological values must be positive and doses non-negative")
    if not (3 <= gcs <= 15):
        raise ValueError("GCS must be 3-15")
    resp = min(sum(pf < t for t in (400, 300, 200, 100)), 4 if ventilated else 2)
    coag = sum(platelets < t for t in (150, 100, 50, 20))
    liver = sum(bilirubin >= t for t in (1.2, 2.0, 6.0, 12.0))
    catechol = max(epinephrine, norepinephrine)
    if dopamine > 15 or catechol > 0.1:
        cv = 4
    elif dopamine > 5 or catechol > 0:
        cv = 3
    elif dopamine > 0 or dobutamine > 0:
        cv = 2
    else:
        cv = int(map_mmhg < 70)
    cns = sum(gcs < t for t in (15, 13, 10, 6))
    renal = sum(creatinine >= t for t in (1.2, 2.0, 3.5, 5.0))
    return int(resp + coag + liver + cv + cns + renal)


def tidal_volume_per_kg(tidal_volume_ml: float, height_cm: float, sex: str) -> float:
    """Vt (mL/kg PBW) = set Vt / ARDSNet PBW; > 8 mL/kg exceeds lung-protective range"""
    if tidal_volume_ml <= 0:
        raise ValueError("Tidal volume must be positive")
    pbw = predicted_body_weight(height_cm, sex)
    if pbw <= 0:
        raise ValueError("Predicted body weight must be positive")
    return round(tidal_volume_ml / pbw, 1)


def harris_benedict_bee(weight: float, height_cm: float, age: float, sex: str) -> int:
    """Basal energy expenditure (kcal/day), original Harris-Benedict equations"""
    if weight <= 0 or height_cm <= 0 or age <= 0:
        raise ValueError("Weight, height, and age must be positive")
    if _is_female(sex):
        return round(655.1 + 9.563 * weight + 1.850 * height_cm - 4.676 * age)
    return round(66.5 + 13.75 * weight + 5.003 * height_cm - 6.755 * age)


def mifflin_st_jeor(weight: float, height_cm: float, age: float, sex: str) -> int:
    """Resting energy expenditure (kcal/day), Mifflin-St Jeor equation"""
    if weight <= 0 or height_cm <= 0 or age <= 0:
        raise ValueError("Weight, height, and age must be positive")
    offset = -161 if _is_female(sex) else 5
    return round(10 * weight + 6.25 * height_cm - 5 * age + offset)


def measured_creatinine_clearance(urine_cr: float, urine_volume_ml: float, plasma_cr: float,
                                  hours: float = 24) -> float:
    """Measured CrCl (mL/min) = UCr * V (mL) / (PCr * minutes); > 130 suggests augmented renal clearance"""
    if min(urine_cr, urine_volume_ml, plasma_cr, hours) <= 0:
        raise ValueError("Urine and plasma creatinine, volume and hours must be positive")
    return round(urine_cr * urine_volume_ml / (plasma_cr * hours * 60), 1)


def fluid_overload_percent(fluid_in_ml: float, fluid_out_ml: float, weight: float) -> float:
    """Fluid overload (%) = (intake - output) L / admission kg * 100; > 10% associated with higher ICU mortality"""
    if fluid_in_ml < 0 or fluid_out_ml < 0 or weight <= 0:
        raise ValueError("Fluid volumes must be non-negative and weight positive")
    return round((fluid_in_ml - fluid_out_ml) / 1000 / weight * 100, 1)


def mean_airway_pressure(peak: float, peep: float, insp_time_s: float, resp_rate: float) -> float:
    """mPaw (cmH2O) = (PIP - PEEP) * Ti / Ttot + PEEP, Ttot = 60 / RR; square-wave (pressure control) approximation"""
    if peep < 0 or peak < peep or insp_time_s <= 0 or resp_rate <= 0 or insp_time_s >= 60 / resp_rate:
        raise ValueError("Need PEEP >= 0, peak >= PEEP, and 0 < Ti < 60 / RR")
    return round((peak - peep) * insp_time_s * resp_rate / 60 + peep, 1)


def absolute_neutrophil_count(wbc: float, segs_percent: float, bands_percent: float = 0) -> float:
    """ANC (x10^9/L) = WBC * (segs % + bands %) / 100; < 0.5 defines severe neutropenia"""
    if wbc < 0 or segs_percent < 0 or bands_percent < 0 or segs_percent + bands_percent > 100:
        raise ValueError("WBC and percentages must be non-negative, with segs + bands <= 100")
    return round(wbc * (segs_percent + bands_percent) / 100, 2)


def lean_body_weight(weight: float, height_cm: float, sex: str) -> float:
    """Janmahasatian LBW (kg) = 9270 * kg / (6680 + 216 * BMI) male or (8780 + 244 * BMI) female; drug dosing"""
    body_mass_index(weight, height_cm)  # validates weight and height
    a, b = (8780, 244) if _is_female(sex) else (6680, 216)
    return round(9270 * weight / (a + b * weight / (height_cm / 100) ** 2), 1)
