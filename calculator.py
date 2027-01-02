"""
ICU Calculator — generation 0 seed.
Four formulas: MAP, P/F ratio, anion gap, creatinine clearance (Cockcroft-Gault).
"""

from math import log, log10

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
    if not (0 < diastolic <= systolic):
        raise ValueError("Pressures must be positive with systolic >= diastolic")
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
    if creatinine <= 0 or age <= 0 or weight <= 0:
        raise ValueError("Creatinine, age and weight must be positive")
    return round(((140 - age) * weight) / (72 * creatinine) * (0.85 if _is_female(sex) else 1), 1)


def shock_index(heart_rate: float, systolic: float) -> float:
    """Shock index = HR / SBP; > 1.0 suggests haemodynamic instability"""
    if heart_rate <= 0 or systolic <= 0:
        raise ValueError("Heart rate and systolic pressure must be positive")
    return round(heart_rate / systolic, 2)


def ards_severity(pao2: float, fio2: float) -> str:
    """Berlin ARDS severity by P/F: severe <=100, moderate <=200, mild <=300"""
    ratio = pf_ratio(pao2, fio2)
    bands = ((100, "severe"), (200, "moderate"), (300, "mild"))
    return next((name for limit, name in bands if ratio <= limit), "none")


def winters_formula(bicarbonate: float) -> tuple:
    """Expected PaCO2 in metabolic acidosis = 1.5 * HCO3 + 8 (± 2), mmHg"""
    if bicarbonate <= 0:
        raise ValueError("Bicarbonate must be positive")
    return tuple(round(1.5 * bicarbonate + 8 + margin, 1) for margin in (-2, 2))


def metabolic_alkalosis_paco2(bicarbonate: float) -> tuple:
    """Expected PaCO2 in metabolic alkalosis = 0.7 * HCO3 + 21 (± 2), mmHg"""
    winters_formula(bicarbonate)  # validates HCO3
    return tuple(round(0.7 * bicarbonate + 21 + margin, 1) for margin in (-2, 2))


def delta_ratio(sodium: float, chloride: float, bicarbonate: float, albumin: float = 4.0) -> float:
    """Delta ratio = (albumin-corrected AG - 12) / (24 - HCO3); <1 mixed NAGMA, >2 concurrent met. alkalosis"""
    delta_gap = corrected_anion_gap(sodium, chloride, bicarbonate, albumin) - 12
    if bicarbonate >= 24 or delta_gap < 0:
        raise ValueError("Need bicarbonate below 24 and anion gap >= 12 for a delta ratio")
    return round(delta_gap / (24 - bicarbonate), 2)


def corrected_sodium(sodium: float, glucose: float) -> float:
    """Katz-corrected Na = Na + 1.6 * (glucose - 100) / 100, glucose in mg/dL; unchanged if glucose <= 100"""
    if sodium <= 0 or glucose <= 0:
        raise ValueError("Sodium and glucose must be positive")
    return round(sodium + 1.6 * max(glucose - 100, 0) / 100, 1)


def free_water_deficit(sodium: float, weight: float, sex: str, target: float = 140.0) -> float:
    """FWD (L) = TBW * (Na / target Na - 1); TBW = 0.6 * kg (male) or 0.5 * kg (female)"""
    if target <= 0 or sodium < target or weight <= 0:
        raise ValueError("Target and weight must be positive and sodium >= target for a water deficit")
    return round(_total_body_water(weight, sex) * (sodium / target - 1), 1)


def sodium_deficit(sodium: float, weight: float, sex: str, target: float = 135.0) -> float:
    """Na deficit (mEq) = TBW * (target Na - Na); TBW = 0.6 * kg (male) or 0.5 * kg (female)"""
    if sodium <= 0 or weight <= 0 or sodium >= target:
        raise ValueError("Sodium and weight must be positive and sodium below target")
    return round(_total_body_water(weight, sex) * (target - sodium), 1)


def corrected_calcium(calcium: float, albumin: float) -> float:
    """Payne-corrected Ca = Ca + 0.8 * (4.0 - albumin); Ca mg/dL, albumin g/dL"""
    if calcium <= 0 or albumin <= 0:
        raise ValueError("Calcium and albumin must be positive")
    return round(calcium + 0.8 * (4.0 - albumin), 1)


def alveolar_oxygen(paco2: float, fio2: float, barometric: float = 760) -> float:
    """Alveolar gas equation PAO2 (mmHg) = FiO2 * (Pb - 47) - PaCO2 / 0.8; barometric Pb 760 at sea level"""
    _check_fio2(fio2)
    alveolar = round(fio2 * (barometric - 47) - paco2 / 0.8, 1)
    if paco2 <= 0 or alveolar <= 0:
        raise ValueError("PaCO2 must be positive and, with barometric pressure, give a positive alveolar PO2")
    return alveolar


def aa_gradient(pao2: float, paco2: float, fio2: float, barometric: float = 760) -> float:
    """A-a gradient (mmHg) = alveolar PAO2 - PaO2; barometric pressure 760 mmHg at sea level"""
    pf_ratio(pao2, fio2)  # validates PaO2 and FiO2
    return round(alveolar_oxygen(paco2, fio2, barometric) - pao2, 1)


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


def osmolar_gap(measured: float, sodium: float, glucose: float, bun: float, ethanol: float = 0) -> float:
    """Osmolar gap = measured Osm - calculated Osm - ethanol (mg/dL) / 4.6; > 10 suggests toxic alcohols"""
    if measured <= 0 or ethanol < 0:
        raise ValueError("Measured osmolality must be positive and ethanol non-negative")
    return round(measured - serum_osmolality(sodium, glucose, bun) - ethanol / 4.6, 1)


def predicted_body_weight(height_cm: float, sex: str) -> float:
    """ARDSNet PBW (kg) = 50 (male) or 45.5 (female) + 0.91 * (height_cm - 152.4)"""
    pbw = round((45.5 if _is_female(sex) else 50.0) + 0.91 * (height_cm - 152.4), 1)
    if pbw <= 0:
        raise ValueError("Height is too low for a positive predicted body weight")
    return pbw


def tidal_volume(height_cm: float, sex: str, ml_per_kg: float = 6.0) -> float:
    """Lung-protective Vt (mL) = ml_per_kg * PBW; ARDSNet target 4-8 mL/kg"""
    if not (4 <= ml_per_kg <= 8):
        raise ValueError("mL/kg must be between 4 and 8")
    return round(ml_per_kg * predicted_body_weight(height_cm, sex))


def driving_pressure(plateau: float, peep: float) -> float:
    """Driving pressure (cmH2O) = Pplat - PEEP; target < 15 in ARDS"""
    if peep < 0 or plateau <= 0 or plateau < peep:
        raise ValueError("Need PEEP >= 0, plateau positive and plateau >= PEEP")
    return round(plateau - peep, 1)


def static_compliance(tidal_volume_ml: float, plateau: float, peep: float) -> float:
    """Static compliance (mL/cmH2O) = Vt / (Pplat - PEEP); normal ~50-100"""
    return dynamic_compliance(tidal_volume_ml, plateau, peep)


def dynamic_compliance(tidal_volume_ml: float, peak: float, peep: float) -> float:
    """Dynamic compliance (mL/cmH2O) = Vt / (PIP - PEEP); falls with both airway resistance and stiff lungs"""
    if tidal_volume_ml <= 0 or peep < 0 or peak <= peep:
        raise ValueError("Tidal volume must be positive, PEEP non-negative and peak/plateau > PEEP")
    return round(tidal_volume_ml / (peak - peep), 1)


def airway_resistance(peak: float, plateau: float, flow_lpm: float) -> float:
    """Raw (cmH2O/L/s) = (PIP - Pplat) / inspiratory flow (L/s); > 15 in intubated suggests obstruction"""
    if flow_lpm <= 0 or plateau <= 0 or peak < plateau:
        raise ValueError("Flow and plateau must be positive and peak >= plateau")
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
    if bicarbonate <= 0 or weight <= 0 or bicarbonate >= target:
        raise ValueError("Bicarbonate and weight must be positive and bicarbonate below target")
    return round(0.5 * weight * (target - bicarbonate), 1)


def fractional_excretion_sodium(
    urine_na: float, plasma_na: float, urine_cr: float, plasma_cr: float
) -> float:
    """FENa (%) = (UNa * PCr) / (PNa * UCr) * 100; < 1% prerenal, > 2% intrinsic AKI"""
    if min(urine_na, plasma_na, urine_cr, plasma_cr) <= 0:
        raise ValueError("Urine and plasma solute (sodium/urea) and creatinine must be positive")
    return round(urine_na * plasma_cr / (plasma_na * urine_cr) * 100, 2)


def fractional_excretion_urea(
    urine_urea: float, plasma_urea: float, urine_cr: float, plasma_cr: float
) -> float:
    """FEUrea (%) = (UUrea * PCr) / (PUrea * UCr) * 100; < 35% prerenal, useful on diuretics"""
    return fractional_excretion_sodium(urine_urea, plasma_urea, urine_cr, plasma_cr)  # same formula, urea as solute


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
    if eye not in range(1, 5) or verbal not in range(1, 6) or motor not in range(1, 7):
        raise ValueError("GCS components must be whole numbers E 1-4, V 1-5, M 1-6")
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
    arterial_oxygen_content(hemoglobin, sao2, pao2)  # validates Hb, SaO2 and PaO2
    return round((1.34 * hemoglobin * sao2 / 100 + 0.003 * pao2) * cardiac_output * 10)  # unrounded CaO2


def urine_output_rate(volume_ml: float, weight: float, hours: float) -> float:
    """Urine output (mL/kg/h) = volume / kg / hours; < 0.5 for >= 6 h meets KDIGO AKI"""
    if volume_ml < 0 or weight <= 0 or hours <= 0:
        raise ValueError("Volume must be non-negative and weight and hours positive")
    return round(volume_ml / weight / hours, 2)


def adrogue_madias(sodium: float, infusate_sodium: float, weight: float, sex: str, infusate_potassium: float = 0) -> float:
    """Change in serum Na (mEq/L) per 1 L infusate = (infusate Na + infusate K - Na) / (TBW + 1)"""
    if sodium <= 0 or min(infusate_sodium, infusate_potassium) < 0 or weight <= 0:
        raise ValueError("Sodium and weight must be positive and infusate Na and K non-negative")
    return round((infusate_sodium + infusate_potassium - sodium) / (_total_body_water(weight, sex) + 1), 1)


def oxygen_extraction_ratio(sao2: float, svo2: float) -> float:
    """O2ER (%) = (SaO2 - SvO2) / SaO2 * 100; normal ~25%, > 30% suggests inadequate DO2"""
    if not (0 < svo2 <= sao2 <= 100):
        raise ValueError("Saturations must satisfy 0 < SvO2 <= SaO2 <= 100")
    return round((sao2 - svo2) / sao2 * 100, 1)


def body_surface_area(height_cm: float, weight: float) -> float:
    """Mosteller BSA (m^2) = sqrt(height_cm * kg / 3600); used to index cardiac output"""
    body_mass_index(weight, height_cm)  # validates height and weight
    return round((height_cm * weight / 3600) ** 0.5, 2)


def cardiac_index(cardiac_output: float, height_cm: float, weight: float) -> float:
    """CI (L/min/m^2) = CO / Mosteller BSA; normal 2.5-4.0, < 2.2 suggests cardiogenic shock"""
    if cardiac_output <= 0:
        raise ValueError("Cardiac output must be positive")
    body_surface_area(height_cm, weight)  # validates height and weight
    return round(cardiac_output / (height_cm * weight / 3600) ** 0.5, 2)  # unrounded BSA


def systemic_vascular_resistance(
    systolic: float, diastolic: float, cvp: float, cardiac_output: float
) -> float:
    """SVR (dyn·s/cm^5) = 80 * (MAP - CVP) / CO; normal 800-1200, low in vasodilatory shock"""
    return pulmonary_vascular_resistance(mean_arterial_pressure(systolic, diastolic), cvp, cardiac_output)  # same formula


def pulmonary_vascular_resistance(mpap: float, pcwp: float, cardiac_output: float) -> float:
    """PVR (dyn·s/cm^5) = 80 * (mPAP - PCWP) / CO; normal < 250, raised in pulmonary hypertension"""
    if mpap <= 0 or pcwp < 0 or cardiac_output <= 0 or mpap < pcwp:
        raise ValueError("mPAP/MAP and CO must be positive, PCWP/CVP non-negative and mPAP/MAP >= PCWP/CVP")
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
    return round(minute_ventilation_ml * paco2 / (predicted_body_weight(height_cm, sex) * 100 * 37.5), 2)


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


def corrected_phenytoin(phenytoin: float, albumin: float, renal_failure: bool = False) -> float:
    """Sheiner-Tozer corrected phenytoin (mg/L) = measured / (k * albumin g/dL + 0.1); k 0.2, or 0.1 if CrCl < 10"""
    if phenytoin < 0 or albumin <= 0:
        raise ValueError("Phenytoin must be non-negative and albumin positive")
    return round(phenytoin / ((0.1 if renal_failure else 0.2) * albumin + 0.1), 1)


def electrolyte_free_water_clearance(
    urine_volume_ml: float, urine_na: float, urine_k: float, plasma_na: float
) -> float:
    """EFWC (mL) = V * (1 - (UNa + UK) / PNa); positive means net free water loss (raises Na)"""
    if urine_volume_ml < 0 or urine_na < 0 or urine_k < 0 or plasma_na <= 0:
        raise ValueError("Urine values must be non-negative and plasma sodium positive")
    return round(urine_volume_ml * (1 - (urine_na + urine_k) / plasma_na), 1)


def transtubular_potassium_gradient(urine_k: float, plasma_k: float, urine_osm: float, plasma_osm: float) -> float:
    """TTKG = (UK / PK) / (Uosm / Posm); < 3 in hypokalaemia suggests non-renal loss (valid if Uosm > Posm)"""
    if urine_k < 0 or min(plasma_k, plasma_osm) <= 0 or urine_osm <= plasma_osm:
        raise ValueError("Need urine K >= 0, positive plasma K and osmolality, and Uosm > Posm")
    return round((urine_k / plasma_k) / (urine_osm / plasma_osm), 1)


def vasoactive_inotropic_score(
    dopamine: float = 0, dobutamine: float = 0, epinephrine: float = 0,
    norepinephrine: float = 0, milrinone: float = 0, vasopressin: float = 0,
) -> float:
    """VIS = dopa + dobu + 100*epi + 100*norepi + 10*milrinone + 10000*vaso (mcg/kg/min; vaso U/kg/min)"""
    if min(dopamine, dobutamine, epinephrine, norepinephrine, milrinone, vasopressin) < 0:
        raise ValueError("Doses must be non-negative")
    return round(dopamine + dobutamine + 100 * (epinephrine + norepinephrine) + 10 * milrinone + 10000 * vasopressin, 1)


def serum_ascites_albumin_gradient(serum_albumin: float, ascites_albumin: float) -> float:
    """SAAG (g/dL) = serum albumin - ascitic albumin; >= 1.1 suggests portal hypertension"""
    if serum_albumin <= 0 or ascites_albumin < 0:
        raise ValueError("Serum albumin must be positive and ascitic albumin non-negative")
    return round(serum_albumin - ascites_albumin, 1)


def adjusted_body_weight(weight: float, height_cm: float, sex: str) -> float:
    """AdjBW (kg) = IBW + 0.4 * (actual - IBW), IBW = ARDSNet PBW; actual weight if not above IBW"""
    body_mass_index(weight, height_cm)  # validates weight and height
    ibw = predicted_body_weight(height_cm, sex)
    return round(min(weight, ibw + 0.4 * (weight - ibw)), 1)  # min keeps actual weight when below IBW


def modified_shock_index(heart_rate: float, systolic: float, diastolic: float) -> float:
    """Modified shock index = HR / MAP; > 1.3 associated with higher mortality"""
    return shock_index(heart_rate, mean_arterial_pressure(systolic, diastolic))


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
    return round(0.098 * resp_rate * tidal_volume_ml / 1000 * (peak - 0.5 * driving_pressure(plateau, peep)), 1)


def oxygen_consumption(cardiac_output: float, hemoglobin: float, sao2: float, svo2: float) -> float:
    """Fick VO2 (mL O2/min) = CO * 10 * 1.34 * Hb * (SaO2 - SvO2) / 100; normal ~250 mL/min"""
    if cardiac_output <= 0 or hemoglobin <= 0 or not (0 < svo2 <= sao2 <= 100):
        raise ValueError("CO and Hb must be positive and 0 < SvO2 <= SaO2 <= 100")
    return round(cardiac_output * 10 * 1.34 * hemoglobin * (sao2 - svo2) / 100)


def oxygen_saturation_index(spo2: float, fio2: float, mean_airway_pressure: float) -> float:
    """OSI = FiO2 * 100 * mean airway pressure / SpO2; non-invasive OI surrogate"""
    sf_ratio(spo2, fio2)  # validates SpO2 and FiO2
    return oxygenation_index(spo2, fio2, mean_airway_pressure)


def kdigo_aki_stage(baseline_cr: float, current_cr: float, rrt: bool = False) -> int:
    """KDIGO AKI creatinine stage: 1 if >= 1.5x or +0.3, 2 if >= 2x, 3 if >= 3x, AKI at >= 4.0 mg/dL or RRT for AKI"""
    if baseline_cr <= 0 or current_cr <= 0:
        raise ValueError("Creatinine values must be positive")
    ratio = round(current_cr / baseline_cr, 6)  # rounding keeps float error from missing exact thresholds
    has_aki = ratio >= 1.5 or round(current_cr - baseline_cr, 6) >= 0.3
    if rrt or ratio >= 3 or (has_aki and current_cr >= 4.0):
        return 3
    return 2 if ratio >= 2 else int(has_aki)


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


def meld_score(bilirubin: float, inr: float, creatinine: float, dialysis: bool = False) -> int:
    """MELD = 3.78 ln(bili) + 11.2 ln(INR) + 9.57 ln(Cr) + 6.43; values < 1 set to 1, Cr capped at 4
    (set to 4 if dialysed >= 2x in the past week), score capped at 40"""
    if bilirubin <= 0 or inr <= 0 or creatinine <= 0:
        raise ValueError("Bilirubin, INR and creatinine must be positive")
    bili, inr, cr = max(bilirubin, 1.0), max(inr, 1.0), 4.0 if dialysis else min(max(creatinine, 1.0), 4.0)
    return min(round(3.78 * log(bili) + 11.2 * log(inr) + 9.57 * log(cr) + 6.43), 40)


def meld_na_score(bilirubin: float, inr: float, creatinine: float, sodium: float, dialysis: bool = False) -> int:
    """MELD-Na = MELD + 1.32*(137-Na) - 0.033*MELD*(137-Na) if MELD > 11; Na bounded 125-137"""
    if sodium <= 0:
        raise ValueError("Sodium must be positive")
    meld = meld_score(bilirubin, inr, creatinine, dialysis)
    na_gap = 137 - min(max(sodium, 125.0), 137.0)
    return round(meld + 1.32 * na_gap - 0.033 * meld * na_gap) if meld > 11 else meld


def child_pugh_score(bilirubin: float, albumin: float, inr: float, ascites: int, encephalopathy: int) -> int:
    """Child-Pugh (5-15): bili <2/2-3/>3, albumin >3.5/2.8-3.5/<2.8, INR <1.7/1.7-2.3/>2.3,
    ascites and encephalopathy 0 none, 1 mild/grade 1-2, 2 moderate/grade 3-4; A 5-6, B 7-9, C 10-15"""
    if bilirubin <= 0 or albumin <= 0 or inr <= 0 or ascites not in (0, 1, 2) or encephalopathy not in (0, 1, 2):
        raise ValueError("Labs must be positive; ascites and encephalopathy must be 0, 1 or 2")
    points = sum((bilirubin >= 2, bilirubin > 3, albumin <= 3.5, albumin < 2.8, inr >= 1.7, inr > 2.3))
    return int(5 + points + ascites + encephalopathy)


def ckd_epi_egfr(creatinine: float, age: float, sex: str) -> float:
    """CKD-EPI 2021 (race-free) eGFR (mL/min/1.73m^2) = 142 * min(Cr/k,1)^a * max(Cr/k,1)^-1.2
    * 0.9938^age * 1.012 if female; k 0.7 F / 0.9 M, a -0.241 F / -0.302 M; adults only"""
    if creatinine <= 0 or age < 18:
        raise ValueError("Creatinine must be positive and age >= 18 (CKD-EPI is not valid in children)")
    kappa, alpha, factor = (0.7, -0.241, 1.012) if _is_female(sex) else (0.9, -0.302, 1)
    scr = creatinine / kappa
    return round(142 * min(scr, 1) ** alpha * max(scr, 1) ** -1.2 * 0.9938 ** age * factor)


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
    return sum(map(bool, (confused, urea_mmol > 7, respiratory_rate >= 30, systolic < 90 or diastolic <= 60, age >= 65)))


def sirs_criteria(temp_c: float, heart_rate: float, respiratory_rate: float, wbc: float, paco2: float = None,
                  bands_percent: float = 0) -> int:
    """SIRS (0-4): T > 38 or < 36 °C, HR > 90, RR > 20 or PaCO2 < 32, WBC > 12 or < 4 (x10^9/L) or bands > 10%"""
    if min(temp_c, heart_rate, respiratory_rate, wbc) <= 0 or (paco2 is not None and paco2 <= 0) or not (0 <= bands_percent <= 100):
        raise ValueError("All inputs must be positive and bands 0-100%")
    return sum((temp_c > 38 or temp_c < 36, heart_rate > 90, respiratory_rate > 20 or (paco2 is not None and paco2 < 32), wbc > 12 or wbc < 4 or bands_percent > 10))


def cha2ds2_vasc_score(age: float, sex: str, chf: bool, hypertension: bool, diabetes: bool,
                       stroke_tia: bool, vascular: bool) -> int:
    """CHA2DS2-VASc (0-9): CHF 1, HTN 1, age >= 75 2 / 65-74 1, DM 1, stroke/TIA 2, vascular 1, female 1"""
    if age <= 0:
        raise ValueError("Age must be positive")
    return sum(map(bool, (chf, hypertension, age >= 65, age >= 75, diabetes, stroke_tia, stroke_tia, vascular, _is_female(sex))))


def has_bled_score(age: float, hypertension: bool, renal: bool, liver: bool, stroke: bool,
                   bleeding: bool, labile_inr: bool, drugs: bool, alcohol: bool) -> int:
    """HAS-BLED (0-9): uncontrolled HTN, abnormal renal, abnormal liver, stroke, bleeding,
    labile INR, age > 65, antiplatelet/NSAID drugs, alcohol — 1 point each; >= 3 high risk"""
    if age <= 0:
        raise ValueError("Age must be positive")
    return sum(map(bool, (age > 65, hypertension, renal, liver, stroke, bleeding, labile_inr, drugs, alcohol)))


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
    if (min(pf, platelets, bilirubin, map_mmhg, creatinine) <= 0 or gcs not in range(3, 16)
            or min(dopamine, dobutamine, epinephrine, norepinephrine) < 0):
        raise ValueError("Physiological values must be positive, GCS a whole number 3-15 and doses non-negative")
    resp = min(sum(pf < t for t in (400, 300, 200, 100)), 4 if ventilated else 2)
    coag = sum(platelets < t for t in (150, 100, 50, 20))
    liver = sum(bilirubin >= t for t in (1.2, 2.0, 6.0, 12.0))
    catechol = max(epinephrine, norepinephrine)
    cv = max(4 * (dopamine > 15 or catechol > 0.1), 3 * (dopamine > 5 or catechol > 0),
             2 * (dopamine > 0 or dobutamine > 0), map_mmhg < 70)
    cns = sum(gcs < t for t in (15, 13, 10, 6))
    renal = sum(creatinine >= t for t in (1.2, 2.0, 3.5, 5.0))
    return int(resp + coag + liver + cv + cns + renal)


def tidal_volume_per_kg(tidal_volume_ml: float, height_cm: float, sex: str) -> float:
    """Vt (mL/kg PBW) = set Vt / ARDSNet PBW; > 8 mL/kg exceeds lung-protective range"""
    if tidal_volume_ml <= 0:
        raise ValueError("Tidal volume must be positive")
    return round(tidal_volume_ml / predicted_body_weight(height_cm, sex), 1)


def harris_benedict_bee(weight: float, height_cm: float, age: float, sex: str) -> int:
    """Basal energy expenditure (kcal/day), original Harris-Benedict equations"""
    if weight <= 0 or height_cm <= 0 or age <= 0:
        raise ValueError("Weight, height, and age must be positive")
    base, kg, cm, yr = (655.1, 9.563, 1.850, 4.676) if _is_female(sex) else (66.5, 13.75, 5.003, 6.755)
    return round(base + kg * weight + cm * height_cm - yr * age)


def mifflin_st_jeor(weight: float, height_cm: float, age: float, sex: str) -> int:
    """Resting energy expenditure (kcal/day), Mifflin-St Jeor equation"""
    harris_benedict_bee(weight, height_cm, age, sex)  # validates all inputs
    return round(10 * weight + 6.25 * height_cm - 5 * age + (-161 if _is_female(sex) else 5))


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


def arterial_alveolar_ratio(pao2: float, paco2: float, fio2: float, barometric: float = 760) -> float:
    """a/A ratio = PaO2 / PAO2 (Pb 760 mmHg at sea level); normal > 0.75, less FiO2-dependent than the A-a gradient"""
    pf_ratio(pao2, fio2)  # validates PaO2 and FiO2
    return round(pao2 / alveolar_oxygen(paco2, fio2, barometric), 2)
