"""
Regression tests — clinical correctness is the selection pressure.
Known inputs must always produce known outputs.
A generation that breaks any test is rejected entirely.
"""

import pytest
from calculator import (
    lactate_clearance, dead_space_fraction, henderson_hasselbalch_ph, strong_ion_difference,
    systemic_vascular_resistance, pulmonary_vascular_resistance, adrogue_madias, cardiac_index,
    oxygen_extraction_ratio, urine_output_rate, total_body_water, mechanical_power, oxygen_delivery,
    fractional_excretion_sodium, fractional_excretion_urea, mean_arterial_pressure, pf_ratio, anion_gap,
    corrected_anion_gap, corrected_sodium, creatinine_clearance, winters_formula, alkalosis_expected_paco2,
    delta_ratio, aa_gradient, serum_osmolality, corrected_calcium, predicted_body_weight, shock_index,
    free_water_deficit, rox_index, qsofa_score, driving_pressure, oxygenation_index, sf_ratio, static_compliance,
    rsbi, qtc_bazett, qtc_fridericia, ventilatory_ratio, parkland_formula, bicarbonate_deficit,
    cerebral_perfusion_pressure, glasgow_coma_scale, co2_gap, DISCLAIMER,
)


# Known inputs and the exact output each formula must return: (case name, formula, arguments, expected).
KNOWN_VALUES = [
    ("map_typical", mean_arterial_pressure, (120, 80), 93.3),
    ("map_hypotension", mean_arterial_pressure, (90, 60), 70.0),
    ("pf_ratio_normal", pf_ratio, (100, 1.0), 100.0),
    ("pf_ratio_ards", pf_ratio, (60, 0.8), 75.0),  # PaO2 60, FiO2 0.8 → 75 (severe ARDS)
    ("anion_gap_normal", anion_gap, (140, 104, 24), 12.0),  # Na 140, Cl 104, HCO3 24 → 12
    ("anion_gap_elevated", anion_gap, (138, 98, 10), 30.0),  # DKA-like: Na 138, Cl 98, HCO3 10 → 30
    ("corrected_ag_normal_albumin", corrected_anion_gap, (140, 104, 24, 4.0), 12.0),  # Albumin 4.0 → no correction: 140 - (104 + 24) = 12
    ("corrected_ag_hypoalbuminaemia", corrected_anion_gap, (140, 104, 24, 2.0), 17.0),  # Albumin 2.0: 12 + 2.5 * (4.0 - 2.0) = 17
    ("crcl_male", creatinine_clearance, (50, 70, 1.0, "male"), 87.5),  # 50yo, 70kg, Cr 1.0 → 87.5  (Cockcroft-Gault: (90×70)/72)
    ("crcl_female", creatinine_clearance, (50, 70, 1.0, "female"), 74.4),  # Same but female → 74.4  (87.5 × 0.85)
    ("corrected_sodium_normoglycaemia", corrected_sodium, (140, 100), 140.0),  # Glucose = 100 → no correction
    ("corrected_sodium_hyperglycaemia", corrected_sodium, (140, 500), 146.4),  # Glucose 500: 140 + 1.6 * (500-100)/100 = 140 + 6.4 = 146.4
    ("corrected_sodium_hillier", corrected_sodium, (140, 500, 2.4), 149.6),  # Hillier factor 2.4, glucose 500: 140 + 2.4 * 4 = 149.6
    ("winters_dka", winters_formula, (10,), 23.0),  # HCO3 10: 1.5 * 10 + 8 = 23
    ("winters_fractional", winters_formula, (15.5,), 31.2),  # HCO3 15.5: 1.5 * 15.5 + 8 = 31.25 → 31.2
    ("alkalosis_expected_paco2", alkalosis_expected_paco2, (34,), 44.8),  # HCO3 34: 0.7 * 34 + 21 = 44.8
    ("alkalosis_expected_paco2_fractional", alkalosis_expected_paco2, (30.5,), round(0.7 * 30.5 + 21, 1)),  # HCO3 30.5: 0.7 * 30.5 + 21 = 42.35 → 42.4 (float rounding)
    ("delta_ratio_pure_hagma", delta_ratio, (138, 98, 10), 1.29),  # Na 138, Cl 98, HCO3 10 → AG 30; (30-12)/(24-10) = 1.29
    ("delta_ratio_mixed_nagma", delta_ratio, (140, 110, 12), 0.5),  # Na 140, Cl 110, HCO3 12 → AG 18; (18-12)/(24-12) = 0.5
    ("aa_gradient_room_air", aa_gradient, (90, 40, 0.21), 9.7),  # FiO2 0.21, PaCO2 40, PaO2 90: 0.21*713 - 50 = 99.73 → 9.7
    ("aa_gradient_high_fio2", aa_gradient, (100, 40, 1.0), 563.0),  # FiO2 1.0, PaCO2 40, PaO2 100: 713 - 50 - 100 = 563
    ("osmolality_normal", serum_osmolality, (140, 90, 14), 290.0),  # 2*140 + 90/18 + 14/2.8 = 280 + 5 + 5 = 290
    ("osmolality_hyperglycaemia", serum_osmolality, (130, 600, 28), 303.3),  # 2*130 + 600/18 + 28/2.8 = 260 + 33.33 + 10 = 303.3
    ("corrected_calcium_normal_albumin", corrected_calcium, (9.0, 4.0), 9.0),  # Albumin 4.0 → no correction
    ("corrected_calcium_hypoalbuminaemia", corrected_calcium, (7.6, 2.0), 9.2),  # Ca 7.6, albumin 2.0: 7.6 + 0.8 * 2.0 = 9.2
    ("pbw_male", predicted_body_weight, (175, "male"), 70.6),  # 175 cm male: 50 + 0.91 * 22.6 = 70.566 → 70.6
    ("pbw_female", predicted_body_weight, (160, "female"), 52.4),  # 160 cm female: 45.5 + 0.91 * 7.6 = 52.416 → 52.4
    ("shock_index_normal", shock_index, (70, 120), 0.58),  # HR 70, SBP 120 → 0.58
    ("shock_index_shock", shock_index, (120, 90), 1.33),  # HR 120, SBP 90 → 1.33
    ("fwd_male", free_water_deficit, (160, 70, "male"), 6.0),  # 70 kg male, Na 160: 42 * (160/140 - 1) = 6.0
    ("fwd_female", free_water_deficit, (154, 60, "female"), 3.0),  # 60 kg female, Na 154: 30 * 0.1 = 3.0
    ("rox_typical", rox_index, (95, 0.5, 20), 9.5),  # SpO2 95, FiO2 0.5, RR 20 → 190 / 20 = 9.5
    ("rox_failure_range", rox_index, (88, 0.8, 30), 3.67),  # SpO2 88, FiO2 0.8, RR 30 → 110 / 30 = 3.67
    ("qsofa_zero", qsofa_score, (16, 120, False), 0),
    ("qsofa_full", qsofa_score, (22, 100, True), 3),  # RR 22, SBP 100, altered → 3 (thresholds inclusive)
    ("dp_typical", driving_pressure, (25, 10), 15.0),  # Pplat 25, PEEP 10 → 15
    ("dp_high", driving_pressure, (32.5, 8), 24.5),
    ("oi_typical", oxygenation_index, (0.6, 15, 75), 12.0),  # FiO2 0.6, mPaw 15, PaO2 75 → 900 / 75 = 12
    ("oi_severe", oxygenation_index, (1.0, 25, 55), 45.5),  # FiO2 1.0, mPaw 25, PaO2 55 → 2500 / 55 = 45.45 → 45.5
    ("sf_typical", sf_ratio, (92, 0.4), 230.0),  # SpO2 92 %, FiO2 0.4 → 230
    ("sf_room_air", sf_ratio, (97, 0.21), 461.9),
    ("cstat_typical", static_compliance, (450, 25, 10), 30.0),  # VT 450 mL, Pplat 25, PEEP 10 → 30
    ("cstat_normal", static_compliance, (500, 15, 5), 50.0),  # VT 500, Pplat 15, PEEP 5 → 50
    ("rsbi_typical", rsbi, (20, 400), 50.0),  # RR 20, VT 400 mL → 20 / 0.4 = 50
    ("rsbi_failure_range", rsbi, (35, 250), 140.0),  # RR 35, VT 250 mL → 35 / 0.25 = 140
    ("qtc_hr60_unchanged", qtc_bazett, (400, 60), 400.0),  # HR 60 → RR 1 s → QTc = QT
    ("qtc_tachycardia", qtc_bazett, (360, 100), 464.8),  # QT 360, HR 100 → RR 0.6 → 360 / sqrt(0.6) = 464.8
    ("fena_prerenal", fractional_excretion_sodium, (10, 140, 100, 2), 0.14),  # UNa 10, PNa 140, UCr 100, PCr 2 → 10×2/(140×100)×100 = 0.14
    ("fena_atn", fractional_excretion_sodium, (60, 135, 40, 3), 3.33),  # UNa 60, PNa 135, UCr 40, PCr 3 → 60×3/(135×40)×100 = 3.33
    ("feurea_prerenal", fractional_excretion_urea, (500, 50, 100, 2), 20.0),  # UUrea 500, PUrea 50, UCr 100, PCr 2 → 500×2/(50×100)×100 = 20.0
    ("feurea_atn", fractional_excretion_urea, (300, 60, 40, 5), 62.5),  # UUrea 300, PUrea 60, UCr 40, PCr 5 → 300×5/(60×40)×100 = 62.5
    ("vr_normal", ventilatory_ratio, (7.5, 37.5, 75), 1.0),  # VE 7.5 L/min, PaCO2 37.5, PBW 75 → 281250 / 281250 = 1.0
    ("vr_high_dead_space", ventilatory_ratio, (12, 50, 60), 2.67),  # VE 12, PaCO2 50, PBW 60 → 600000 / 225000 = 2.67
    ("parkland_typical", parkland_formula, (70, 30), 8400.0),  # 70 kg, 30% TBSA → 4 × 70 × 30 = 8400 mL / 24 h
    ("parkland_small_burn", parkland_formula, (80, 10), 3200.0),  # 80 kg, 10% TBSA → 3200 mL
    ("bcd_typical", bicarbonate_deficit, (10, 70), 490.0),  # HCO3 10, 70 kg → 0.5 × 70 × 14 = 490 mEq
    ("bcd_no_deficit", bicarbonate_deficit, (28, 60), -120.0),  # HCO3 28, 60 kg → 0.5 × 60 × −4 = −120
    ("cpp_typical", cerebral_perfusion_pressure, (85, 15), 70.0),  # MAP 85, ICP 15 → 70 mmHg
    ("cpp_low", cerebral_perfusion_pressure, (70.5, 25), 45.5),  # MAP 70.5, ICP 25 → 45.5 mmHg
    ("gcs_normal", glasgow_coma_scale, (4, 5, 6), 15),
    ("gcs_severe", glasgow_coma_scale, (2, 2, 4), 8),  # E2 V2 M4 → 8
    ("do2_typical", oxygen_delivery, (5, 15, 98, 100), 999.9),  # CO 5, Hb 15, SaO2 98, PaO2 100 → 5 × (19.698 + 0.3) × 10 = 999.9
    ("do2_anaemia", oxygen_delivery, (4, 7, 90, 60), 344.9),  # CO 4, Hb 7, SaO2 90, PaO2 60 → 4 × (8.442 + 0.18) × 10 = 344.9
    ("mp_typical", mechanical_power, (20, 450, 30, 25, 10), 19.8),  # 0.098 × 20 × 0.45 × (30 − 15/2) = 19.845 → 19.8
    ("mp_low", mechanical_power, (14, 400, 20, 15, 5), 8.2),  # 0.098 × 14 × 0.4 × (20 − 10/2) = 8.232 → 8.2
    ("am_normal_saline", adrogue_madias, (120, 154, 70, "male"), 0.8),  # Na 120, 0.9% saline (154), 70 kg male: (154 − 120) / (42 + 1) = 0.79 → 0.8
    ("am_d5w_female", adrogue_madias, (160, 0, 60, "female"), -5.2),  # Na 160, D5W (0), 60 kg female: (0 − 160) / (30 + 1) = −5.16 → −5.2
    ("total_body_water_male", total_body_water, (70, "male"), pytest.approx(42.0)),
    ("total_body_water_female", total_body_water, (60, "F"), pytest.approx(30.0)),
    ("ci_typical", cardiac_index, (5, 170, 70), 2.75),  # BSA = sqrt(170 × 70 / 3600) ≈ 1.818 m²; CI = 5 / 1.818 ≈ 2.75
    ("ci_low_output", cardiac_index, (3.5, 180, 90), 1.65),  # BSA = sqrt(180 × 90 / 3600) = 2.121 m²; CI = 3.5 / 2.121 ≈ 1.65
    ("o2er_normal", oxygen_extraction_ratio, (98, 70), 28.6),  # (98 − 70) / 98 × 100 = 28.57 → 28.6
    ("o2er_high", oxygen_extraction_ratio, (95, 50), 47.4),  # (95 − 50) / 95 × 100 = 47.37 → 47.4
    ("qtc_fridericia_hr60_equals_qt", qtc_fridericia, (400, 60), 400.0),  # RR = 1 s at HR 60, so QTc = QT
    ("qtc_fridericia_tachycardia", qtc_fridericia, (320, 120), 403.2),  # HR 120: RR 0.5 s, cbrt(0.5) = 0.7937; 320 / 0.7937 = 403.2 (Bazett would give 452.5)
    ("uo_adequate", urine_output_rate, (420, 70, 6), 1.0),  # 420 / (70 × 6) = 1.0
    ("uo_oliguria", urine_output_rate, (180, 80, 6), 0.38),  # 180 / (80 × 6) = 0.375 → 0.38
    ("lactate_clearance_adequate", lactate_clearance, (4.0, 3.0), 25.0),  # (4.0 − 3.0) / 4.0 × 100 = 25.0
    ("lactate_clearance_rising", lactate_clearance, (2.0, 3.0), -50.0),  # (2.0 − 3.0) / 2.0 × 100 = −50.0
    ("dead_space_fraction_normal", dead_space_fraction, (40, 28), 0.3),  # (40 − 28) / 40 = 0.3
    ("dead_space_fraction_high", dead_space_fraction, (50, 20), 0.6),  # (50 − 20) / 50 = 0.6
    ("henderson_hasselbalch_normal", henderson_hasselbalch_ph, (24, 40), 7.4),  # 6.1 + log10(24 / (0.03 × 40)) = 6.1 + log10(20) = 7.40
    ("henderson_hasselbalch_acidosis", henderson_hasselbalch_ph, (12, 26), 7.29),  # 6.1 + log10(12 / (0.03 × 26)) = 6.1 + log10(15.385) = 7.29
    ("strong_ion_difference_normal", strong_ion_difference, (140, 4, 104), 40.0),  # 140 + 4 − 104 − 0 = 40
    ("strong_ion_difference_low", strong_ion_difference, (138, 4.2, 112, 3.5), 26.7),  # 138 + 4.2 − 112 − 3.5 = 26.7
    ("svr_normal", systemic_vascular_resistance, (85, 8, 5), 1232),  # 80 × (85 − 8) / 5 = 1232
    ("svr_low_septic", systemic_vascular_resistance, (60, 10, 8), 500),  # 80 × (60 − 10) / 8 = 500
    ("pvr_normal", pulmonary_vascular_resistance, (18, 10, 5), 128),  # 80 × (18 − 10) / 5 = 128
    ("pvr_raised", pulmonary_vascular_resistance, (40, 10, 4), 600),  # 80 × (40 − 10) / 4 = 600
    ("co2_gap_values_1", co2_gap, (45, 40), 5.0),
    ("co2_gap_values_2", co2_gap, (49.5, 40.2), 9.3),
]


@pytest.mark.parametrize("formula, args, expected", [pytest.param(*c[1:], id=c[0]) for c in KNOWN_VALUES])
def test_known_values(formula, args, expected):
    assert formula(*args) == expected


def test_disclaimer_present():
    assert "NOT FOR CLINICAL USE" in DISCLAIMER


# Out-of-range inputs every formula must reject with ValueError: (formula, arguments).
INVALID_INPUTS = [
    (pf_ratio, (100, 0)),
    (corrected_anion_gap, (140, 104, 24, -1)),
    (creatinine_clearance, (50, 70, 0, "male")),
    (corrected_sodium, (140, -1)),
    (winters_formula, (-1,)),
    (alkalosis_expected_paco2, (-1,)),
    (delta_ratio, (140, 104, 24)),
    (aa_gradient, (90, 40, 1.5)),
    (serum_osmolality, (140, 90, -1)),
    (corrected_calcium, (9.0, -1)),
    (predicted_body_weight, (0, "male")),
    (shock_index, (80, 0)),
    (free_water_deficit, (150, 0, "male")),
    (rox_index, (95, 0, 20)),
    (rox_index, (95, 0.5, 0)),
    (qsofa_score, (-1, 120, False)),
    (driving_pressure, (8, 10)),
    (driving_pressure, (20, -1)),
    (oxygenation_index, (0, 15, 75)),
    (oxygenation_index, (0.6, 15, 0)),
    (sf_ratio, (92, 0)),
    (sf_ratio, (120, 0.5)),
    (static_compliance, (450, 10, 10)),
    (static_compliance, (0, 25, 10)),
    (rsbi, (20, 0)),
    (rsbi, (-1, 400)),
    (qtc_bazett, (400, 0)),
    (qtc_bazett, (0, 60)),
    (fractional_excretion_sodium, (20, 140, 0, 2)),
    (fractional_excretion_sodium, (20, 0, 50, 2)),
    (fractional_excretion_urea, (300, 40, 0, 2)),
    (fractional_excretion_urea, (300, 0, 80, 2)),
    (ventilatory_ratio, (0, 40, 70)),
    (ventilatory_ratio, (8, 40, 0)),
    (parkland_formula, (0, 20)),
    (parkland_formula, (70, 120)),
    (bicarbonate_deficit, (10, 0)),
    (bicarbonate_deficit, (-1, 70)),
    (cerebral_perfusion_pressure, (80, -1)),
    (cerebral_perfusion_pressure, (-5, 10)),
    (glasgow_coma_scale, (0, 5, 6)),
    (glasgow_coma_scale, (4, 5, 7)),
    (oxygen_delivery, (0, 15, 98, 100)),
    (oxygen_delivery, (5, 15, 101, 100)),
    (mechanical_power, (20, 0, 30, 25, 10)),
    (mechanical_power, (20, 450, 20, 25, 10)),
    (adrogue_madias, (140, 154, 0, "male")),
    (adrogue_madias, (140, -1, 70, "male")),
    (cardiac_index, (5, 0, 70)),
    (cardiac_index, (-1, 170, 70)),
    (oxygen_extraction_ratio, (0, 0)),
    (oxygen_extraction_ratio, (90, 95)),
    (qtc_fridericia, (0, 60)),
    (qtc_fridericia, (400, 0)),
    (urine_output_rate, (100, 0, 6)),
    (urine_output_rate, (100, 70, 0)),
    (lactate_clearance, (0, 1.0)),
    (lactate_clearance, (2.0, -1)),
    (dead_space_fraction, (0, 0)),
    (dead_space_fraction, (40, 45)),
    (henderson_hasselbalch_ph, (0, 40)),
    (henderson_hasselbalch_ph, (24, 0)),
    (strong_ion_difference, (0, 4, 104)),
    (strong_ion_difference, (140, 4, 104, -1)),
    (systemic_vascular_resistance, (85, 8, 0)),
    (systemic_vascular_resistance, (5, 8, 5)),
    (pulmonary_vascular_resistance, (25, 12, 0)),
    (pulmonary_vascular_resistance, (10, 12, 5)),
    (co2_gap, (0, 40)),
    (co2_gap, (46, -1)),
]


@pytest.mark.parametrize("formula, args", INVALID_INPUTS)
def test_invalid_inputs_raise(formula, args):
    with pytest.raises(ValueError):
        formula(*args)


def test_app_every_card_computes_its_placeholder_example():
    # Smoke test for app.py: POST each card's placeholder values; every card must render a result, not an error.
    import re
    from app import app, CALCS
    client = app.test_client()
    html = client.get("/").get_data(as_text=True)
    example = dict(re.findall(r'name="(\w+)"[^>]*placeholder="([^"]+)"', html))
    assert 'name="weight" step="any"' in html  # whole-number default step would make browsers reject 70.5 kg
    for key in CALCS:
        body = client.post("/", data={**example, "calc": key}).get_data(as_text=True)
        assert f'<div class="result" id="{key}">' in body, key
        assert "NOT FOR CLINICAL USE" in body
    assert "Missing or invalid number for field &#39;sbp&#39;" in client.post("/", data={"calc": "map", "sbp": ""}).get_data(as_text=True)
    assert '<span class="val">34.9</span>' in client.post("/", data={**example, "calc": "aa", "aa_fio2": "0.3", "aa_patm": "630"}).get_data(as_text=True)
    assert "Missing or invalid number for field &#39;pf_peep&#39;" in client.post("/", data={**example, "calc": "pf", "pf_peep": "x"}).get_data(as_text=True)
    high_bicarb = client.post("/", data={"calc": "dr", "dr_na": "140", "dr_cl": "92", "dr_hco3": "28"}).get_data(as_text=True)
    assert "concurrent metabolic alkalosis" in high_bicarb and "hyperchloraemic normal-AG" not in high_bicarb  # AG 20, ratio -2
    swapped_bp = client.post("/", data={"calc": "map", "sbp": "80", "dbp": "120"}).get_data(as_text=True)
    assert "Systolic must exceed diastolic" in swapped_bp and "Normal (65–100 mmHg)" not in swapped_bp
    negative_aa = client.post("/", data={**example, "calc": "aa", "aa_pao2": "300"}).get_data(as_text=True)
    assert "Negative — PaO₂ exceeds" in negative_aa and "Normal (≤" not in negative_aa  # PaO2 300 cannot occur on room air
    low_osm = client.post("/", data={"calc": "osm", "osm_na": "120", "osm_glu": "90", "osm_bun": "14", "osm_meas": "252"}).get_data(as_text=True)
    assert '<div class="interp warn">Low (&lt; 275 mOsm/kg) · osmolar gap 2.0 — normal' in low_osm  # a normal gap must not hide the band
    assert '<div class="interp crit">Profound hyponatraemia' in client.post("/", data={"calc": "cna", "cna_na": "112", "glucose": "100"}).get_data(as_text=True)
    for pao2, grade in (("100", "Severe ARDS"), ("200", "Moderate ARDS"), ("300", "Mild ARDS")):  # Berlin upper limits are inclusive
        assert grade in client.post("/", data={"calc": "pf", "pao2": pao2, "fio2": "1.0"}).get_data(as_text=True)
    for measured, flagged in (("7.35", False), ("7.45", False), ("7.34", True)):  # calculated pH 7.40; a gap of exactly 0.05 is allowed
        body = client.post("/", data={"calc": "hh", "hh_hco3": "24", "hh_paco2": "40", "hh_ph": measured}).get_data(as_text=True)
        assert ("ABG internally inconsistent" in body) == flagged, measured
    for na, plan in (("160", "replace over ~48 h (~125 mL/h"), ("180", "replace over ~96 h (~125 mL/h")):  # 48 h from Na 180 would be 20 mEq/L per 24 h
        assert plan in client.post("/", data={"calc": "fwd", "fwd_na": na, "fwd_wt": "70", "fwd_sex": "male"}).get_data(as_text=True)
    for initial, repeat, text in (("1.2", "1.1", "Both lactates &lt; 2"), ("0.8", "1.0", "Both lactates &lt; 2"), ("1.5", "3.0", "Lactate rising")):  # clearance bands need a raised lactate
        assert text in client.post("/", data={"calc": "lac", "lac_init": initial, "lac_rep": repeat}).get_data(as_text=True)
    for key, hco3, paco2, applies in (("win", "24", "40", False), ("malk", "24", "40", False), ("win", "12", "40", True), ("malk", "34", "60", True)):  # a normal gas has nothing to compensate
        body = client.post("/", data={"calc": key, f"{key}_hco3": hco3, f"{key}_paco2": paco2}).get_data(as_text=True)
        assert ("compensation formula does not apply" not in body) == applies and ("concomitant respiratory" in body) == applies, (key, hco3)
    negative_gap = client.post("/", data={"calc": "pco2", "pco2_v": "38", "pco2_a": "45"}).get_data(as_text=True)
    assert "Negative — arterial PCO₂ exceeds" in negative_gap and "cardiac output adequate" not in negative_gap  # swapped samples must not reassure
    for hco3, paco2, cls in (("36", "60", "warn"), ("15", "25", "warn"), ("24", "40", "normal")):  # a normal pH with abnormal PaCO2 is not a normal gas
        assert f'<div class="interp {cls}">7.35–7.45 — normal pH' in client.post("/", data={"calc": "hh", "hh_hco3": hco3, "hh_paco2": paco2}).get_data(as_text=True), paco2
    for na, measured, cls, text in (("140", "270", "warn", "measured well below"), ("140", "280", "normal", "normal (≤ 10)"), ("165", "300", "crit", "measured well below")):  # a gap below -10 is an error, and must not hide the band
        body = client.post("/", data={**example, "calc": "osm", "osm_na": na, "osm_meas": measured}).get_data(as_text=True)
        assert re.search(f'<div class="interp {cls}">[^<]*{re.escape(text)}', body), (na, measured)
    for hco3, acidosis in (("14", True), ("24", False)):  # AG 6 either way; a low gap must not hide a low bicarbonate
        body = client.post("/", data={"calc": "ag", "na": "135", "cl": str(129 - int(hco3)), "hco3": hco3}).get_data(as_text=True)
        assert "Low (&lt; 8) — check albumin" in body and ("normal-AG (hyperchloraemic) metabolic acidosis" in body) == acidosis, hco3
    apnoea = client.post("/", data={"calc": "rsbi", "rsbi_rr": "0", "rsbi_vt": "400"}).get_data(as_text=True)
    assert '<div class="interp crit">No spontaneous breaths' in apnoea and "success likely" not in apnoea  # RSBI 0 must not read as weanable
    for vol, cls, text in (("1260", "normal", "adequate urine output"), ("1800", "warn", "polyuria")):  # 70 kg over 6 h: 3.0 and 4.29 mL/kg/h
        assert re.search(f'<div class="interp {cls}">[^<]*{text}', client.post("/", data={"calc": "uo", "uo_vol": vol, "uo_wt": "70", "uo_hr": "6"}).get_data(as_text=True)), vol
    for hr, sbp, cls, flagged in (("35", "120", "warn", True), ("35", "80", "crit", True), ("70", "120", "normal", False)):  # a slow rate lowers SI without meaning perfusion is good
        body = client.post("/", data={"calc": "si", "si_hr": hr, "si_sbp": sbp}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("bradycardia" in body) == flagged, (hr, sbp)
    for qt, hr, cls, short in (("280", "60", "warn", True), ("400", "75", "normal", False), ("400", "40", "normal", False)):  # HR 40: Bazett 326 but Fridericia 349, so not short
        body = client.post("/", data={"calc": "qtc", "qtc_qt": qt, "qtc_hr": hr}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("short QT" in body) == short, (qt, hr)
    for mpaw, pao2, cls, grade in (("10", "75", "crit", "severe"), ("10", "150", "warn", "moderate"), ("10", "350", "normal", "")):  # OI < 15 throughout; low mPaw must not hide a low P/F
        body = client.post("/", data={"calc": "oi", "oi_fio2": "1.0", "oi_mpaw": mpaw, "oi_pao2": pao2}).get_data(as_text=True)
        assert f'<div class="interp {cls}">&lt; 15' in body and ("hypoxaemia despite low OI" in body) == bool(grade) and grade in body, pao2
    for co, hb, cls in (("12", "6.5", "warn"), ("5", "15", "normal")):  # a high CO can mask severe anaemia: DO2 is >= 900 in both
        body = client.post("/", data={"calc": "do2", "do2_co": co, "do2_hb": hb, "do2_sao2": "98", "do2_pao2": "100"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">≥ 900 mL/min' in body and ("anaemia limiting" in body) == (cls == "warn"), hb
    for ht, cls, valid in (("1.7", "crit", False), ("67", "crit", False), ("150", "warn", True), ("170", "normal", True)):  # metres or inches typed as cm give a negative PBW
        body = client.post("/", data={"calc": "pbw", "pbw_ht": ht, "pbw_sex": "male"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("Lung-protective VT" in body) == valid, ht
    for spo2, fio2, cls, flagged in (("80", "0.4", "crit", True), ("88", "0.4", "normal", False), ("95", "0.5", "normal", False)):  # ROX >= 4.88 throughout; a low SpO2 must not read as success
        body = client.post("/", data={"calc": "rox", "rox_spo2": spo2, "rox_fio2": fio2, "rox_rr": "19"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">≥ 4.88' in body and ("hypoxaemia despite" in body) == flagged and ("success likely" in body) != flagged, spo2
    for spo2, fio2, cls, flagged in (("80", "0.21", "crit", True), ("88", "0.21", "normal", False), ("99", "0.21", "warn", False)):  # S/F >= 315 throughout; a low SpO2 on room air must not read as normal
        body = client.post("/", data={"calc": "sf", "sf_spo2": spo2, "sf_fio2": fio2}).get_data(as_text=True)
        assert f'<div class="interp {cls}">≥ 315' in body and ("hypoxaemia despite" in body) == flagged, spo2
    for qt, hr, cls in (("540", "40", "warn"), ("600", "40", "crit"), ("440", "50", "normal"), ("400", "75", "normal")):  # Bazett 441 and 490 at HR 40 under-read; Fridericia 472 and 524 set the band
        body = client.post("/", data={"calc": "qtc", "qtc_qt": qt, "qtc_hr": hr}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("band graded on Fridericia" in body) == (hr != "75"), (qt, hr)
    for na, glucose, cls, flagged in (("140", "40", "crit", True), ("132", "60", "crit", True), ("140", "70", "normal", False), ("132", "90", "warn", False)):  # a normal sodium must not hide a dangerous glucose
        body = client.post("/", data={"calc": "cna", "cna_na": na, "glucose": glucose}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("hypoglycaemia" in body) == flagged, (na, glucose)
    for co, sao2, cls, flagged in (("8", "75", "warn", True), ("8", "88", "normal", False), ("3", "75", "crit", True)):  # a high CO must not hide arterial hypoxaemia; DO2 is >= 900 in the first two
        body = client.post("/", data={"calc": "do2", "do2_co": co, "do2_hb": "15", "do2_sao2": sao2, "do2_pao2": "45"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("arterial hypoxaemia limiting" in body) == flagged, (co, sao2)
    for age, weight, cls, valid in (("1960", "70", "crit", False), ("50", "0", "crit", False), ("85", "20", "crit", True), ("30", "75", "normal", True)):  # a birth year or zero weight gives CrCl <= 0, which is not kidney failure
        body = client.post("/", data={"calc": "crcl", "age": age, "weight": weight, "creatinine": "1.2", "sex": "male"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("CrCl ≤ 0" in body) != valid and ("CKD — dialysis range" in body) == (age == "85"), (age, weight)
    for pao2, paco2, cls, flagged in (("50", "75", "crit", True), ("60", "65", "normal", False), ("90", "40", "normal", False), ("50", "40", "warn", False)):  # opioid-type hypoventilation: normal gradient, dangerous PaO2
        body = client.post("/", data={"calc": "aa", "aa_pao2": pao2, "aa_paco2": paco2, "aa_fio2": "0.21"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("hypoxaemia without a gas-exchange defect" in body) == flagged, (pao2, paco2)
    for peco2, cls, flagged in (("38", "warn", True), ("32", "normal", False), ("28", "normal", False)):  # VD/VT 0.05, 0.20, 0.30: end-tidal CO2 typed as mixed expired must not read as normal
        body = client.post("/", data={"calc": "vdvt", "vdvt_paco2": "40", "vdvt_peco2": peco2}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("end-tidal" in body) == flagged and ("normal dead space" in body) != flagged, peco2
    for pplat, peep, cls, flagged in (("32", "20", "crit", True), ("30", "18", "normal", False), ("25", "13", "normal", False)):  # power <= 12 J/min and driving pressure 12 throughout; low power must not hide a plateau above 30
        body = client.post("/", data={"calc": "mp", "mp_rr": "12", "mp_vt": "300", "mp_ppeak": "35", "mp_pplat": pplat, "mp_peep": peep}).get_data(as_text=True)
        assert f'<div class="interp {cls}">≤ 12 J/min' in body and ("exceeds ARDSNet plateau limit" in body) == flagged, pplat
    for hco3, cls, flagged in (("40", "warn", True), ("26", "normal", False), ("24", "normal", False), ("15", "warn", False)):  # no deficit is not the same as a normal bicarbonate
        body = client.post("/", data={"calc": "bcd", "bcd_hco3": hco3, "bcd_wt": "70"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("metabolic alkalosis or" in body) == flagged, hco3
    for rr, sbp, cls, flagged in (("6", "120", "crit", True), ("8", "90", "crit", True), ("9", "120", "normal", False), ("22", "90", "crit", False)):  # qSOFA scores only fast breathing; a dangerously slow rate must not read as low risk
        body = client.post("/", data={"calc": "qsofa", "qs_rr": rr, "qs_sbp": sbp, "qs_ams": "no"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("bradypnoea" in body) == flagged, (rr, sbp)
    for vt, pplat, peep, cls, flagged in (("600", "35", "22", "crit", True), ("600", "30", "17", "normal", False), ("400", "32", "20", "crit", True)):  # driving pressure <= 13 throughout; good compliance must not hide a plateau above 30
        body = client.post("/", data={"calc": "cst", "cst_vt": vt, "cst_pplat": pplat, "cst_peep": peep}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("exceeds ARDSNet plateau limit" in body) == flagged, pplat
    for rr, cls, flagged in (("6", "crit", True), ("8", "crit", True), ("9", "normal", False), ("36", "crit", False)):  # RSBI < 105 throughout; a dangerously slow rate must not read as weanable
        body = client.post("/", data={"calc": "rsbi", "rsbi_rr": rr, "rsbi_vt": "400"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("bradypnoea" in body) == flagged and ("success likely" in body) != flagged, rr
    for na, lactate, cls, flagged in (("148", "8", "warn", True), ("142", "2", "normal", False), ("140", "", "normal", False)):  # SID 40 throughout; a high sodium must not hide a raised lactate
        body = client.post("/", data={"calc": "sid", "sid_na": na, "sid_k": "4", "sid_cl": "104", "sid_lac": lactate}).get_data(as_text=True)
        assert f'<div class="interp {cls}">38–44' in body and ("hyperlactataemia" in body) == flagged, (na, lactate)
    for sbp, dbp, cls, flagged in (("88", "75", "warn", True), ("85", "40", "crit", True), ("90", "75", "normal", False), ("120", "80", "normal", False)):  # MAP 79, 55, 80, 93: a normal MAP must not hide systolic hypotension
        body = client.post("/", data={"calc": "map", "sbp": sbp, "dbp": dbp}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("systolic hypotension" in body) == flagged, (sbp, dbp)
    for ht, cls, valid in (("1700", "crit", False), ("251", "crit", False), ("250", "normal", True)):  # millimetres or an extra digit typed as cm give a huge VT
        body = client.post("/", data={"calc": "pbw", "pbw_ht": ht, "pbw_sex": "male"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("Lung-protective VT" in body) == valid, ht
    for rr, sbp, cls, flagged in (("18", "70", "crit", True), ("18", "90", "normal", False), ("24", "70", "crit", True)):  # severe hypotension alone scores only 1; it must not read as low risk in green
        body = client.post("/", data={"calc": "qsofa", "qs_rr": rr, "qs_sbp": sbp, "qs_ams": "no"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("overt hypotension" in body) == flagged, (rr, sbp)
    for key, hco3, cls, flagged in (("ag", "40", "warn", True), ("cag", "40", "warn", True), ("ag", "26", "normal", False), ("ag", "15", "warn", False)):  # AG 10 throughout; a normal gap must not hide a metabolic alkalosis
        body = client.post("/", data={"calc": key, **{("" if key == "ag" else "cag_") + k: v for k, v in (("na", "140"), ("cl", str(130 - int(hco3))), ("hco3", hco3))}, "albumin": "4"}).get_data(as_text=True)
        assert f'<div class="interp {cls}">Normal' in body and ("metabolic alkalosis or" in body) == flagged, (key, hco3)
    for hco3, paco2, cls, flagged in (("4", "14", "crit", True), ("4", "", "crit", True), ("10", "23", "normal", False), ("4", "8", "crit", True)):  # appropriate compensation must not hide a severe acidosis
        body = client.post("/", data={"calc": "win", "win_hco3": hco3, "win_paco2": paco2}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("severe metabolic acidosis" in body) == flagged, (hco3, paco2)
    for hco3, paco2, cls, flagged in (("50", "56", "crit", True), ("50", "", "crit", True), ("45", "52.5", "normal", False), ("34", "45", "normal", False)):  # appropriate compensation must not hide a severe alkalosis
        body = client.post("/", data={"calc": "malk", "malk_hco3": hco3, "malk_paco2": paco2}).get_data(as_text=True)
        assert f'<div class="interp {cls}">' in body and ("severe metabolic alkalosis" in body) == flagged, (hco3, paco2)
