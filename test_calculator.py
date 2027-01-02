"""
Regression tests — clinical correctness is the selection pressure.
Known inputs must always produce known outputs.
A generation that breaks any test is rejected entirely.
"""

import pytest
from calculator import (
    arterial_alveolar_ratio,
    lean_body_weight,
    mean_airway_pressure,
    fluid_overload_percent,
    expected_aa_gradient,
    airway_resistance,
    dynamic_compliance,
    measured_creatinine_clearance,
    sodium_deficit,
    mifflin_st_jeor,
    harris_benedict_bee,
    tidal_volume_per_kg,
    estimated_blood_volume,
    sofa_score,
    alveolar_oxygen,
    neutrophil_lymphocyte_ratio,
    absolute_neutrophil_count,
    corrected_reticulocyte_count,
    cha2ds2_vasc_score,
    has_bled_score,
    wells_pe_score,
    corrected_qt_fridericia,
    corrected_qt_framingham,
    corrected_qt_hodges,
    curb65_score,
    sirs_criteria,
    fick_cardiac_output,
    henderson_hasselbalch_ph,
    gcs_pupils_score,
    respiratory_alkalosis_hco3,
    respiratory_acidosis_hco3,
    strong_ion_difference,
    lights_criteria,
    metabolic_alkalosis_paco2,
    glucose_infusion_rate,
    ckd_epi_egfr,
    child_pugh_score,
    meld_na_score,
    meld_score,
    allowable_blood_loss,
    kdigo_aki_stage,
    oxygen_saturation_index,
    mechanical_power,
    oxygen_consumption,
    body_mass_index,
    adjusted_body_weight,
    modified_shock_index,
    serum_ascites_albumin_gradient,
    vasoactive_inotropic_score,
    transtubular_potassium_gradient,
    electrolyte_free_water_clearance,
    corrected_phenytoin,
    henderson_hydrogen_ion,
    mean_perfusion_pressure,
    bun_creatinine_ratio,
    dead_space_fraction,
    body_surface_area,
    cardiac_index,
    systemic_vascular_resistance,
    pulmonary_vascular_resistance,
    stroke_volume,
    cardiac_power_output,
    lactate_clearance,
    pulse_pressure_variation,
    urine_anion_gap,
    sf_ratio,
    ventilatory_ratio,
    mean_arterial_pressure,
    pf_ratio,
    anion_gap,
    corrected_anion_gap,
    creatinine_clearance,
    shock_index,
    bicarbonate_deficit,
    fractional_excretion_sodium,
    fractional_excretion_urea,
    corrected_qt,
    glasgow_coma_scale,
    parkland_formula,
    maintenance_fluid_rate,
    cerebral_perfusion_pressure,
    arterial_oxygen_content,
    oxygen_delivery,
    urine_output_rate,
    adrogue_madias,
    oxygen_extraction_ratio,
    ards_severity,
    winters_formula,
    delta_ratio,
    corrected_sodium,
    free_water_deficit,
    corrected_calcium,
    aa_gradient,
    serum_osmolality,
    osmolar_gap,
    predicted_body_weight,
    tidal_volume,
    driving_pressure,
    static_compliance,
    oxygenation_index,
    rox_index,
    qsofa_score,
    rsbi,
    DISCLAIMER,
)


def test_map_typical():
    assert mean_arterial_pressure(120, 80) == 93.3


def test_map_hypotension():
    assert mean_arterial_pressure(90, 60) == 70.0


def test_pf_ratio_normal():
    assert pf_ratio(100, 1.0) == 100.0


def test_pf_ratio_ards():
    # PaO2 60, FiO2 0.8 → 75 (severe ARDS)
    assert pf_ratio(60, 0.8) == 75.0


def test_pf_ratio_bad_fio2():
    with pytest.raises(ValueError):
        pf_ratio(100, 0)


def test_pf_ratio_bad_pao2():
    with pytest.raises(ValueError):
        pf_ratio(0, 0.5)


def test_anion_gap_normal():
    # Na 140, Cl 104, HCO3 24 → 12
    assert anion_gap(140, 104, 24) == 12.0


def test_anion_gap_elevated():
    # DKA-like: Na 138, Cl 98, HCO3 10 → 30
    assert anion_gap(138, 98, 10) == 30.0


def test_anion_gap_bad_electrolytes():
    with pytest.raises(ValueError):
        anion_gap(140, 0, 24)


def test_corrected_anion_gap_low_albumin():
    # AG 12, albumin 2.0 → 12 + 2.5 × 2 = 17
    assert corrected_anion_gap(140, 104, 24, 2.0) == 17.0


def test_corrected_anion_gap_bad_albumin():
    with pytest.raises(ValueError):
        corrected_anion_gap(140, 104, 24, 0)


def test_crcl_male():
    # 50yo, 70kg, Cr 1.0 → 87.5  (Cockcroft-Gault: (90×70)/72)
    assert creatinine_clearance(50, 70, 1.0, "male") == 87.5


def test_crcl_female():
    # Same but female → 74.4  (87.5 × 0.85)
    assert creatinine_clearance(50, 70, 1.0, "female") == 74.4


def test_crcl_bad_creatinine():
    with pytest.raises(ValueError):
        creatinine_clearance(50, 70, 0, "male")


def test_disclaimer_present():
    assert "NOT FOR CLINICAL USE" in DISCLAIMER


def test_shock_index_elevated():
    # HR 120, SBP 100 → 1.2
    assert shock_index(120, 100) == 1.2


def test_shock_index_bad_input():
    with pytest.raises(ValueError):
        shock_index(80, 0)


def test_ards_severity_bands():
    assert ards_severity(60, 0.8) == "severe"      # P/F 75
    assert ards_severity(150, 1.0) == "moderate"   # P/F 150
    assert ards_severity(125, 0.5) == "mild"       # P/F 250
    assert ards_severity(95, 0.21) == "none"       # P/F 452.4


def test_winters_formula_dka():
    # HCO3 10 → 1.5×10 + 8 = 23, range 21–25
    assert winters_formula(10) == (21.0, 25.0)


def test_winters_formula_bad_input():
    with pytest.raises(ValueError):
        winters_formula(0)


def test_delta_ratio_pure_hagma():
    # Na 138, Cl 98, HCO3 10 → AG 30; (30-12)/(24-10) = 1.29
    assert delta_ratio(138, 98, 10) == 1.29
    # Albumin 2.0: AG 16 → corrected 21; (21-12)/(24-18) = 1.5 (0.67 uncorrected wrongly suggests mixed NAGMA)
    assert delta_ratio(138, 104, 18, albumin=2.0) == 1.5


def test_delta_ratio_bad_bicarbonate():
    with pytest.raises(ValueError):
        delta_ratio(140, 104, 24)
    # AG 10 is not raised: would give a meaningless negative ratio of -0.5
    with pytest.raises(ValueError):
        delta_ratio(140, 110, 20)


def test_corrected_sodium_hyperglycaemia():
    # Na 130, glucose 600 → 130 + 1.6 × 5 = 138
    assert corrected_sodium(130, 600) == 138.0
    # No hyperglycaemia, nothing to correct: glucose 50 wrongly lowered Na 140 to 139.2
    assert corrected_sodium(140, 50) == 140.0


def test_corrected_sodium_bad_input():
    with pytest.raises(ValueError):
        corrected_sodium(130, 0)


def test_free_water_deficit_hypernatraemia():
    # Na 160, 70 kg male → 0.6 × 70 × (160/140 − 1) = 6.0 L
    assert free_water_deficit(160, 70, "male") == 6.0
    # Staged correction to Na 150 → 42 × (160/150 − 1) = 2.8 L, not the full 6.0 L
    assert free_water_deficit(160, 70, "male", target=150) == 2.8


def test_free_water_deficit_bad_sex():
    with pytest.raises(ValueError):
        free_water_deficit(160, 70, "x")


def test_free_water_deficit_needs_high_sodium():
    # Na 130 would give a meaningless −3.0 L "deficit"; Na 140 is exactly no deficit
    assert free_water_deficit(140, 70, "male") == 0.0
    with pytest.raises(ValueError):
        free_water_deficit(130, 70, "male")
    with pytest.raises(ValueError):
        free_water_deficit(150, 70, "male", target=0)


def test_corrected_calcium_low_albumin():
    # Ca 7.6, albumin 2.0 → 7.6 + 0.8 × 2 = 9.2
    assert corrected_calcium(7.6, 2.0) == 9.2


def test_corrected_calcium_bad_input():
    with pytest.raises(ValueError):
        corrected_calcium(8.0, 0)


def test_aa_gradient_room_air():
    # FiO2 0.21, PaCO2 40, PaO2 90 → 0.21 × 713 − 50 − 90 = 9.7
    assert aa_gradient(90, 40, 0.21) == 9.7
    # Altitude, Pb 630: 0.21 × 583 − 50 − 60 = 12.4 (39.7 if sea level is assumed)
    assert aa_gradient(60, 40, 0.21, barometric=630) == 12.4


def test_aa_gradient_bad_fio2():
    with pytest.raises(ValueError):
        aa_gradient(90, 40, 0)


def test_serum_osmolality_normal():
    # Na 140, glucose 90, BUN 14 → 280 + 5 + 5 = 290
    assert serum_osmolality(140, 90, 14) == 290.0


def test_serum_osmolality_bad_input():
    with pytest.raises(ValueError):
        serum_osmolality(140, 90, 0)


def test_osmolar_gap_elevated():
    # Measured 320, calculated 290 → gap 30
    assert osmolar_gap(320, 140, 90, 14) == 30.0
    # Ethanol 200 mg/dL adds 43.5 mOsm: 340 - 290 - 43.5 = 6.5 (50 if ignored, falsely suggesting toxic alcohol)
    assert osmolar_gap(340, 140, 90, 14, ethanol=200) == 6.5


def test_osmolar_gap_bad_measured():
    with pytest.raises(ValueError):
        osmolar_gap(0, 140, 90, 14)


def test_predicted_body_weight_male():
    # 175 cm male → 50 + 0.91 × 22.6 = 70.6
    assert predicted_body_weight(175, "male") == 70.6


def test_predicted_body_weight_female():
    # 160 cm female → 45.5 + 0.91 × 7.6 = 52.4
    assert predicted_body_weight(160, "f") == 52.4


def test_predicted_body_weight_too_short():
    # 90 cm male → 50 − 56.8 = −6.8 kg: must be rejected, including by dependent formulas
    with pytest.raises(ValueError):
        predicted_body_weight(90, "male")
    with pytest.raises(ValueError):
        tidal_volume(90, "male")
    with pytest.raises(ValueError):
        adjusted_body_weight(20, 90, "male")


def test_tidal_volume_male():
    # 175 cm male → PBW 70.6 × 6 = 423.6 → 424 mL
    assert tidal_volume(175, "male") == 424


def test_tidal_volume_bad_ml_per_kg():
    with pytest.raises(ValueError):
        tidal_volume(175, "male", 10)


def test_driving_pressure_typical():
    # Pplat 28, PEEP 10 → 18 cmH2O
    assert driving_pressure(28, 10) == 18.0


def test_driving_pressure_bad_input():
    with pytest.raises(ValueError):
        driving_pressure(8, 10)


def test_static_compliance_ards():
    # Vt 420, Pplat 28, PEEP 10 → 420 / 18 = 23.3 mL/cmH2O
    assert static_compliance(420, 28, 10) == 23.3


def test_static_compliance_zero_driving_pressure():
    with pytest.raises(ValueError):
        static_compliance(420, 10, 10)


def test_oxygenation_index_ards():
    # FiO2 0.8, mPaw 20, PaO2 80 → 0.8 × 100 × 20 / 80 = 20.0
    assert oxygenation_index(80, 0.8, 20) == 20.0


def test_oxygenation_index_bad_fio2():
    with pytest.raises(ValueError):
        oxygenation_index(80, 1.5, 20)


def test_rox_index_hfnc():
    # SpO2 92, FiO2 0.5, RR 25 → 184 / 25 = 7.36
    assert rox_index(92, 0.5, 25) == 7.36


def test_rox_index_bad_spo2():
    with pytest.raises(ValueError):
        rox_index(0, 0.5, 25)


def test_qsofa_score_high_risk():
    # RR 24, SBP 95, alert → 2
    assert qsofa_score(24, 95, False) == 2
    assert qsofa_score(16, 120, True) == 1


def test_qsofa_score_bad_input():
    with pytest.raises(ValueError):
        qsofa_score(0, 120, False)


def test_rsbi_weaning():
    # RR 30, Vt 300 mL → 30 / 0.3 = 100.0
    assert rsbi(30, 300) == 100.0


def test_rsbi_bad_input():
    with pytest.raises(ValueError):
        rsbi(20, 0)


def test_bicarbonate_deficit_acidosis():
    # HCO3 12, 70 kg → 0.5 × 70 × (24 − 12) = 420.0 mEq
    assert bicarbonate_deficit(12, 70) == 420.0


def test_bicarbonate_deficit_bad_input():
    with pytest.raises(ValueError):
        bicarbonate_deficit(26, 70)


def test_fena_prerenal():
    # UNa 10, PNa 140, UCr 100, PCr 2.0 → (10 × 2) / (140 × 100) × 100 = 0.14 %
    assert fractional_excretion_sodium(10, 140, 100, 2.0) == 0.14


def test_fena_bad_input():
    with pytest.raises(ValueError):
        fractional_excretion_sodium(10, 140, 0, 2.0)


def test_feurea_prerenal():
    # UUrea 300, PUrea 30, UCr 100, PCr 2.0 → (300 × 2) / (30 × 100) × 100 = 20.0 %
    assert fractional_excretion_urea(300, 30, 100, 2.0) == 20.0


def test_feurea_bad_input():
    with pytest.raises(ValueError):
        fractional_excretion_urea(300, 0, 100, 2.0)


def test_corrected_qt_bazett():
    # QT 400 ms, HR 60 → RR 1.0 s → QTc 400; HR 100 → RR 0.6 s → 400 / 0.7746 = 516
    assert corrected_qt(400, 60) == 400
    assert corrected_qt(400, 100) == 516


def test_corrected_qt_bad_input():
    with pytest.raises(ValueError):
        corrected_qt(400, 0)


def test_glasgow_coma_scale():
    # E4 V5 M6 → 15 (normal); E1 V1 M1 → 3 (minimum)
    assert glasgow_coma_scale(4, 5, 6) == 15
    assert glasgow_coma_scale(1, 1, 1) == 3


def test_glasgow_coma_scale_bad_input():
    with pytest.raises(ValueError):
        glasgow_coma_scale(5, 5, 6)
    # A fractional component (total 8.5) was silently truncated to GCS 8
    with pytest.raises(ValueError):
        glasgow_coma_scale(2.5, 2, 4)


def test_parkland_formula_burn():
    # 70 kg, 40 % TBSA → 4 × 70 × 40 = 11200 mL / 24 h
    assert parkland_formula(70, 40) == 11200


def test_parkland_formula_bad_tbsa():
    with pytest.raises(ValueError):
        parkland_formula(70, 0)


def test_maintenance_fluid_rate():
    # 70 kg → 40 + 20 + 50 = 110 mL/h; 15 kg → 40 + 10 = 50 mL/h
    assert maintenance_fluid_rate(70) == 110.0
    assert maintenance_fluid_rate(15) == 50.0


def test_maintenance_fluid_rate_bad_input():
    with pytest.raises(ValueError):
        maintenance_fluid_rate(0)


def test_cerebral_perfusion_pressure():
    # 120/60 → MAP 80; ICP 15 → CPP 65 mmHg
    assert cerebral_perfusion_pressure(120, 60, 15) == 65.0


def test_cerebral_perfusion_pressure_bad_icp():
    with pytest.raises(ValueError):
        cerebral_perfusion_pressure(120, 60, -1)


def test_arterial_oxygen_content():
    # Hb 15, SaO2 98 %, PaO2 100 → 1.34 × 15 × 0.98 + 0.3 = 19.998 → 20.0 mL/dL
    assert arterial_oxygen_content(15, 98, 100) == 20.0


def test_arterial_oxygen_content_bad_sao2():
    with pytest.raises(ValueError):
        arterial_oxygen_content(15, 110, 100)


def test_oxygen_delivery():
    # CaO2 20.0 (Hb 15, SaO2 98, PaO2 100), CO 5 L/min → 20.0 × 5 × 10 = 1000 mL/min
    assert oxygen_delivery(15, 98, 100, 5) == 1000
    # Hb 7, SaO2 95, PaO2 80 → CaO2 9.151; × 8 × 10 = 732 (CaO2 rounded to 9.2 gave 736)
    assert oxygen_delivery(7, 95, 80, 8) == 732


def test_oxygen_delivery_bad_cardiac_output():
    with pytest.raises(ValueError):
        oxygen_delivery(15, 98, 100, 0)


def test_urine_output_rate_oliguria():
    # 180 mL over 6 h in 70 kg → 180 / 70 / 6 = 0.43 mL/kg/h (KDIGO stage 1)
    assert urine_output_rate(180, 70, 6) == 0.43


def test_urine_output_rate_bad_hours():
    with pytest.raises(ValueError):
        urine_output_rate(180, 70, 0)


def test_adrogue_madias_hypernatraemia():
    # Na 160, 70 kg male, 1 L D5W (Na 0) → TBW 42; (0 − 160) / 43 = −3.7 mEq/L
    assert adrogue_madias(160, 0, 70, "male") == -3.7
    # Na 110, 1 L 0.9 % saline (Na 154) + 40 mEq KCl → (154 + 40 − 110) / 43 = 2.0, vs 1.0 if K is ignored
    assert adrogue_madias(110, 154, 70, "male", infusate_potassium=40) == 2.0


def test_adrogue_madias_bad_weight():
    with pytest.raises(ValueError):
        adrogue_madias(160, 0, 0, "male")
    with pytest.raises(ValueError):
        adrogue_madias(160, 0, 70, "male", infusate_potassium=-1)


def test_oxygen_extraction_ratio():
    # SaO2 98 %, SvO2 70 % → (98 − 70) / 98 × 100 = 28.6 %
    assert oxygen_extraction_ratio(98, 70) == 28.6


def test_oxygen_extraction_ratio_bad_input():
    with pytest.raises(ValueError):
        oxygen_extraction_ratio(70, 98)


def test_body_surface_area():
    # 180 cm, 80 kg → sqrt(180 × 80 / 3600) = sqrt(4) = 2.0 m²
    assert body_surface_area(180, 80) == 2.0


def test_body_surface_area_bad_height():
    with pytest.raises(ValueError):
        body_surface_area(0, 80)


def test_cardiac_index():
    # CO 5 L/min, 180 cm, 80 kg → BSA 2.0 m²; 5 / 2.0 = 2.5 L/min/m²
    assert cardiac_index(5, 180, 80) == 2.5
    # 180 cm, 60 kg → BSA 1.732 m²; 3.8 / 1.732 = 2.19 (BSA rounded to 1.73 gave 2.20, missing < 2.2)
    assert cardiac_index(3.8, 180, 60) == 2.19


def test_cardiac_index_bad_cardiac_output():
    with pytest.raises(ValueError):
        cardiac_index(0, 180, 80)


def test_systemic_vascular_resistance():
    # BP 120/60 → MAP 80; CVP 8, CO 5 → 80 × (80 − 8) / 5 = 1152 dyn·s/cm⁵
    assert systemic_vascular_resistance(120, 60, 8, 5) == 1152


def test_systemic_vascular_resistance_bad_cardiac_output():
    with pytest.raises(ValueError):
        systemic_vascular_resistance(120, 60, 8, 0)
    # CVP 75 above MAP 70 would give a meaningless negative SVR
    with pytest.raises(ValueError):
        systemic_vascular_resistance(90, 60, 75, 5)


def test_pulmonary_vascular_resistance():
    # mPAP 25, PCWP 10, CO 5 → 80 × 15 / 5 = 240 dyn·s/cm⁵
    assert pulmonary_vascular_resistance(25, 10, 5) == 240


def test_pulmonary_vascular_resistance_bad_input():
    with pytest.raises(ValueError):
        pulmonary_vascular_resistance(10, 15, 5)


def test_stroke_volume():
    # CO 5 L/min, HR 80 → 5000 / 80 = 62.5 mL/beat
    assert stroke_volume(5, 80) == 62.5


def test_stroke_volume_bad_heart_rate():
    with pytest.raises(ValueError):
        stroke_volume(5, 0)


def test_cardiac_power_output():
    # BP 120/60 → MAP 80; CO 5 → 80 × 5 / 451 = 0.89 W
    assert cardiac_power_output(120, 60, 5) == 0.89


def test_cardiac_power_output_bad_cardiac_output():
    with pytest.raises(ValueError):
        cardiac_power_output(120, 60, 0)


def test_lactate_clearance():
    # Lactate 4.0 → 3.0 mmol/L → (4.0 − 3.0) / 4.0 × 100 = 25.0 %
    assert lactate_clearance(4.0, 3.0) == 25.0


def test_lactate_clearance_bad_initial():
    with pytest.raises(ValueError):
        lactate_clearance(0, 2.0)


def test_pulse_pressure_variation():
    # PPmax 50, PPmin 40 mmHg → 10 / 45 × 100 = 22.2 % (fluid responsive)
    assert pulse_pressure_variation(50, 40) == 22.2


def test_pulse_pressure_variation_bad_input():
    with pytest.raises(ValueError):
        pulse_pressure_variation(40, 50)


def test_urine_anion_gap():
    # UNa 40 + UK 30 - UCl 90 = -20 mEq/L (GI bicarbonate loss)
    assert urine_anion_gap(40, 30, 90) == -20.0


def test_urine_anion_gap_bad_input():
    with pytest.raises(ValueError):
        urine_anion_gap(-1, 30, 90)


def test_sf_ratio():
    # SpO2 94 % on FiO2 0.4 → 235 (meets ARDS S/F threshold < 315)
    assert sf_ratio(94, 0.4) == 235


def test_sf_ratio_bad_input():
    with pytest.raises(ValueError):
        sf_ratio(94, 0)


def test_ventilatory_ratio():
    # VE 9000 mL/min, PaCO2 50, 170 cm male (PBW 66.0) → 450000 / 247500 = 1.82
    assert ventilatory_ratio(9000, 50, 170, "m") == 1.82


def test_ventilatory_ratio_bad_input():
    with pytest.raises(ValueError):
        ventilatory_ratio(0, 50, 170, "m")


def test_dead_space_fraction():
    # PaCO2 50, mixed expired CO2 20 → (50 - 20) / 50 = 0.6 (high dead space)
    assert dead_space_fraction(50, 20) == 0.6


def test_dead_space_fraction_bad_input():
    with pytest.raises(ValueError):
        dead_space_fraction(40, 45)


def test_mean_perfusion_pressure():
    # MAP(120, 60) = 80, CVP 12 → 68
    assert mean_perfusion_pressure(120, 60, 12) == 68.0


def test_mean_perfusion_pressure_bad_cvp():
    with pytest.raises(ValueError):
        mean_perfusion_pressure(120, 60, -1)


def test_bun_creatinine_ratio_prerenal():
    # BUN 40, Cr 1.5 → 26.7
    assert bun_creatinine_ratio(40, 1.5) == 26.7


def test_bun_creatinine_ratio_bad_input():
    with pytest.raises(ValueError):
        bun_creatinine_ratio(20, 0)


def test_henderson_hydrogen_ion():
    # PaCO2 40, HCO3 24 → 24 * 40 / 24 = 40 nmol/L (pH 7.40)
    assert henderson_hydrogen_ion(40, 24) == 40.0


def test_henderson_hydrogen_ion_bad_input():
    with pytest.raises(ValueError):
        henderson_hydrogen_ion(40, 0)


def test_corrected_phenytoin():
    # Measured 10 mg/L, albumin 2.0 g/dL → 10 / 0.5 = 20.0
    assert corrected_phenytoin(10, 2.0) == 20.0
    # End-stage renal failure (CrCl < 10) lowers binding further: 10 / (0.1 * 2.0 + 0.1) = 33.3
    assert corrected_phenytoin(10, 2.0, renal_failure=True) == 33.3


def test_corrected_phenytoin_bad_albumin():
    with pytest.raises(ValueError):
        corrected_phenytoin(10, 0)


def test_electrolyte_free_water_clearance():
    # 2000 mL urine, UNa 50, UK 20, PNa 140 → 2000 * (1 - 70/140) = 1000 mL
    assert electrolyte_free_water_clearance(2000, 50, 20, 140) == 1000.0


def test_electrolyte_free_water_clearance_bad_input():
    with pytest.raises(ValueError):
        electrolyte_free_water_clearance(2000, 50, 20, 0)


def test_transtubular_potassium_gradient():
    # UK 40, PK 4, Uosm 600, Posm 300 → (40/4) / (600/300) = 5.0
    assert transtubular_potassium_gradient(40, 4, 600, 300) == 5.0


def test_transtubular_potassium_gradient_bad_input():
    with pytest.raises(ValueError):
        transtubular_potassium_gradient(40, 0, 600, 300)
    # Dilute urine (Uosm 150 < Posm 300) would give a falsely high 20.0
    with pytest.raises(ValueError):
        transtubular_potassium_gradient(40, 4, 150, 300)


def test_vasoactive_inotropic_score():
    # Norepi 0.1, dobutamine 5, vasopressin 0.0004 U/kg/min → 10 + 5 + 4 = 19.0
    assert vasoactive_inotropic_score(dobutamine=5, norepinephrine=0.1, vasopressin=0.0004) == 19.0


def test_vasoactive_inotropic_score_bad_input():
    with pytest.raises(ValueError):
        vasoactive_inotropic_score(dopamine=-1)


def test_serum_ascites_albumin_gradient():
    # Serum albumin 3.0, ascitic albumin 1.2 g/dL → 1.8 (portal hypertension)
    assert serum_ascites_albumin_gradient(3.0, 1.2) == 1.8


def test_serum_ascites_albumin_gradient_bad_input():
    with pytest.raises(ValueError):
        serum_ascites_albumin_gradient(0, 1.2)


def test_adjusted_body_weight():
    # Male 175 cm, 120 kg: IBW 70.6 → 70.6 + 0.4 * 49.4 = 90.4
    assert adjusted_body_weight(120, 175, "m") == 90.4
    # 45 kg is below IBW: use actual weight, not an upward-adjusted 60.4 kg that would overdose
    assert adjusted_body_weight(45, 175, "m") == 45


def test_adjusted_body_weight_bad_input():
    with pytest.raises(ValueError):
        adjusted_body_weight(0, 175, "m")


def test_modified_shock_index():
    # HR 120, BP 90/60 → MAP 70.0 → 120 / 70 = 1.71
    assert modified_shock_index(120, 90, 60) == 1.71


def test_modified_shock_index_bad_input():
    with pytest.raises(ValueError):
        modified_shock_index(0, 90, 60)


def test_body_mass_index():
    # 120 kg, 175 cm → 120 / 1.75^2 = 39.18 → 39.2
    assert body_mass_index(120, 175) == 39.2


def test_body_mass_index_bad_input():
    with pytest.raises(ValueError):
        body_mass_index(120, 0)


def test_mechanical_power():
    # RR 20, VT 500 mL, Ppeak 30, Pplat 25, PEEP 10 → 0.098*20*0.5*(30-7.5) = 22.05 → 22.1
    assert mechanical_power(20, 500, 30, 25, 10) == 22.1


def test_mechanical_power_bad_input():
    with pytest.raises(ValueError):
        mechanical_power(20, 500, 20, 25, 10)


def test_oxygen_consumption():
    # CO 5, Hb 10, SaO2 98, SvO2 70 → 5*10*1.34*10*0.28 = 187.6 → 188
    assert oxygen_consumption(5, 10, 98, 70) == 188


def test_oxygen_consumption_bad_input():
    with pytest.raises(ValueError):
        oxygen_consumption(5, 10, 70, 98)


def test_oxygen_saturation_index():
    # FiO2 0.6, MAwP 15, SpO2 90 → 0.6*100*15/90 = 10.0
    assert oxygen_saturation_index(90, 0.6, 15) == 10.0


def test_oxygen_saturation_index_bad_input():
    with pytest.raises(ValueError):
        oxygen_saturation_index(0, 0.6, 15)


def test_kdigo_aki_stage():
    # 1.0 → 2.2 = 2.2x → stage 2; 1.0 → 1.3 (+0.3) → stage 1; 1.5 → 4.0 → stage 3
    assert kdigo_aki_stage(1.0, 2.2) == 2
    assert kdigo_aki_stage(1.0, 1.3) == 1
    assert kdigo_aki_stage(1.5, 4.0) == 3
    assert kdigo_aki_stage(1.0, 1.1) == 0
    # Exact thresholds that float arithmetic lands just below: 1.1 → 1.4 (+0.3), 1.1 → 3.3 (3x)
    assert kdigo_aki_stage(1.1, 1.4) == 1
    assert kdigo_aki_stage(1.1, 3.3) == 3
    # Stable or falling CKD creatinine >= 4.0 is not AKI; a +0.3 rise to >= 4.0 is stage 3
    assert kdigo_aki_stage(4.2, 4.2) == 0
    assert kdigo_aki_stage(5.0, 4.5) == 0
    assert kdigo_aki_stage(3.9, 4.2) == 3
    # Starting RRT for AKI is stage 3 whatever the creatinine, which dialysis itself lowers (1.0 → 1.6 alone is stage 1)
    assert kdigo_aki_stage(1.0, 1.6, rrt=True) == 3


def test_kdigo_aki_stage_bad_input():
    with pytest.raises(ValueError):
        kdigo_aki_stage(0, 1.0)


def test_allowable_blood_loss():
    # 70 kg male, Hct 40 → 30: EBV 4900 * 10/40 = 1225; female EBV 4550 → 1137.5 → 1138
    assert allowable_blood_loss(70, "m", 40, 30) == 1225
    assert allowable_blood_loss(70, "f", 40, 30) == 1138


def test_allowable_blood_loss_bad_input():
    with pytest.raises(ValueError):
        allowable_blood_loss(70, "m", 30, 40)


def test_meld_score():
    # Bili 2, INR 1.5, Cr 1.0 → 2.62 + 4.54 + 0 + 6.43 = 13.59 → 14; floors at 1, Cr cap 4 → 6 and 20
    assert meld_score(2.0, 1.5, 1.0) == 14
    assert meld_score(0.5, 0.9, 0.8) == 6
    assert meld_score(1.0, 1.0, 6.0) == 20
    # Bili 30, INR 5, Cr 4 → raw 50.6, capped at the UNOS maximum of 40
    assert meld_score(30, 5, 4) == 40
    # Dialysis sets Cr to 4 whatever the measured value: 2.62 + 4.54 + 13.27 + 6.43 = 26.86 → 27 (14 without)
    assert meld_score(2.0, 1.5, 1.0, dialysis=True) == 27


def test_meld_score_bad_input():
    with pytest.raises(ValueError):
        meld_score(0, 1.5, 1.0)


def test_meld_na_score():
    # MELD 14, Na 130 → 14 + 9.24 - 3.234 = 20.006 → 20; Na > 137 bounded → 14; MELD <= 11 unchanged
    assert meld_na_score(2.0, 1.5, 1.0, 130) == 20
    assert meld_na_score(2.0, 1.5, 1.0, 145) == 14
    assert meld_na_score(0.5, 0.9, 0.8, 120) == 6
    # At the MELD cap, low sodium must not lower the score (uncapped MELD 51 gave 47 at Na 125)
    assert meld_na_score(30, 5, 4, 125) == 40
    # Dialysis, Na 130 → 27 + 9.24 - 6.237 = 30.003 → 30
    assert meld_na_score(2.0, 1.5, 1.0, 130, dialysis=True) == 30


def test_meld_na_score_bad_input():
    with pytest.raises(ValueError):
        meld_na_score(2.0, 1.5, 1.0, 0)


def test_child_pugh_score():
    # Bili 2.5 (2), alb 3.0 (2), INR 1.5 (1), mild ascites (2), no HE (1) → 8 (class B); best case 5, worst 15
    assert child_pugh_score(2.5, 3.0, 1.5, 1, 0) == 8
    assert child_pugh_score(1.0, 4.0, 1.0, 0, 0) == 5
    assert child_pugh_score(4.0, 2.5, 2.5, 2, 2) == 15


def test_child_pugh_score_bad_input():
    with pytest.raises(ValueError):
        child_pugh_score(1.0, 4.0, 1.0, 3, 0)


def test_ckd_epi_egfr():
    # Male 60 y Cr 1.0 → 86; female 40 y Cr 0.6 (below kappa) → 116; female 70 y Cr 2.0 → 26
    assert ckd_epi_egfr(1.0, 60, "m") == 86
    assert ckd_epi_egfr(0.6, 40, "f") == 116
    assert ckd_epi_egfr(2.0, 70, "female") == 26


def test_ckd_epi_egfr_bad_input():
    with pytest.raises(ValueError):
        ckd_epi_egfr(0, 60, "m")
    # CKD-EPI is adult-only: a 5-year-old with Cr 0.5 was given an eGFR of 164
    with pytest.raises(ValueError):
        ckd_epi_egfr(0.5, 5, "m")


def test_glucose_infusion_rate():
    # D10 at 100 mL/h, 70 kg → 10000/4200 = 2.38 → 2.4; D50 at 20 mL/h, 80 kg → 2.08 → 2.1; rate 0 → 0
    assert glucose_infusion_rate(10, 100, 70) == 2.4
    assert glucose_infusion_rate(50, 20, 80) == 2.1
    assert glucose_infusion_rate(5, 0, 70) == 0


def test_glucose_infusion_rate_bad_input():
    with pytest.raises(ValueError):
        glucose_infusion_rate(10, 100, 0)


def test_metabolic_alkalosis_paco2():
    # HCO3 40 → 0.7×40 + 21 = 49, range 47–51; HCO3 30 → 42, range 40–44
    assert metabolic_alkalosis_paco2(40) == (47.0, 51.0)
    assert metabolic_alkalosis_paco2(30) == (40.0, 44.0)


def test_metabolic_alkalosis_paco2_bad_input():
    with pytest.raises(ValueError):
        metabolic_alkalosis_paco2(-5)


def test_lights_criteria():
    # Protein 4/7 = 0.57 → exudate; transudate 1.5/7, LDH 80/200 = 0.4, 80 < 148; LDH ratio 150/200 → exudate
    assert lights_criteria(4.0, 7.0, 100, 200) is True
    assert lights_criteria(1.5, 7.0, 80, 200) is False
    assert lights_criteria(1.5, 7.0, 150, 200) is True


def test_lights_criteria_bad_input():
    with pytest.raises(ValueError):
        lights_criteria(3.0, 0, 100, 200)


def test_strong_ion_difference():
    # Na 140, K 4, Cl 104 → 40.0; hyperchloraemia Cl 115, lactate 3 → 26.0
    assert strong_ion_difference(140, 4, 104) == 40.0
    assert strong_ion_difference(140, 4, 115, 3) == 26.0


def test_strong_ion_difference_bad_input():
    with pytest.raises(ValueError):
        strong_ion_difference(140, 4, 104, -1)


def test_respiratory_acidosis_hco3():
    # PaCO2 60: acute 24 + 0.1*20 = 26.0; chronic 24 + 0.35*20 = 31.0
    assert respiratory_acidosis_hco3(60) == 26.0
    assert respiratory_acidosis_hco3(60, chronic=True) == 31.0


def test_respiratory_acidosis_hco3_bad_input():
    with pytest.raises(ValueError):
        respiratory_acidosis_hco3(30)


def test_respiratory_alkalosis_hco3():
    # PaCO2 30: acute 24 - 0.2*10 = 22.0; chronic 24 - 0.4*10 = 20.0
    assert respiratory_alkalosis_hco3(30) == 22.0
    assert respiratory_alkalosis_hco3(30, chronic=True) == 20.0


def test_respiratory_alkalosis_hco3_bad_input():
    with pytest.raises(ValueError):
        respiratory_alkalosis_hco3(50)


def test_gcs_pupils_score():
    # GCS 3 with both pupils fixed → 1; GCS 15 reactive pupils → 15
    assert gcs_pupils_score(1, 1, 1, 2) == 1
    assert gcs_pupils_score(4, 5, 6, 0) == 15


def test_gcs_pupils_score_bad_input():
    with pytest.raises(ValueError):
        gcs_pupils_score(4, 5, 6, 3)


def test_henderson_hasselbalch_ph():
    # PaCO2 40, HCO3 24 → 6.1 + log10(20) = 7.40; PaCO2 80, HCO3 24 → 7.10
    assert henderson_hasselbalch_ph(40, 24) == 7.40
    assert henderson_hasselbalch_ph(80, 24) == 7.10


def test_henderson_hasselbalch_ph_bad_input():
    with pytest.raises(ValueError):
        henderson_hasselbalch_ph(0, 24)


def test_fick_cardiac_output():
    # VO2 250, Hb 10, SaO2 98, SvO2 70 → 250 / 37.52 = 6.7; VO2 188 → 5.0
    assert fick_cardiac_output(250, 10, 98, 70) == 6.7
    assert fick_cardiac_output(188, 10, 98, 70) == 5.0


def test_fick_cardiac_output_bad_input():
    with pytest.raises(ValueError):
        fick_cardiac_output(250, 10, 98, 98)


def test_curb65_score():
    # All five criteria → 5; none (urea 7 is not > 7, DBP 61) → 0
    assert curb65_score(True, 8, 30, 85, 50, 70) == 5
    assert curb65_score(False, 7, 20, 120, 61, 40) == 0


def test_curb65_score_bad_input():
    with pytest.raises(ValueError):
        curb65_score(False, -1, 20, 120, 80, 40)


def test_corrected_qt_fridericia():
    # HR 60 → RR 1 s → QTc = QT; HR 120 → RR 0.5 s → 400 / 0.7937 = 504
    assert corrected_qt_fridericia(400, 60) == 400
    assert corrected_qt_fridericia(400, 120) == 504


def test_corrected_qt_fridericia_bad_input():
    with pytest.raises(ValueError):
        corrected_qt_fridericia(400, 0)


def test_sirs_criteria():
    # All four met (PaCO2 30 satisfies respiratory criterion) → 4; normal values → 0
    assert sirs_criteria(38.5, 110, 16, 15, paco2=30) == 4
    assert sirs_criteria(37, 80, 16, 8) == 0
    # Normal WBC 8 with > 10 % bands still meets the white-cell criterion: HR 110 + bands 15 % → 2; 10 % is not > 10 %
    assert sirs_criteria(37, 110, 16, 8, bands_percent=15) == 2
    assert sirs_criteria(37, 110, 16, 8, bands_percent=10) == 1


def test_sirs_criteria_bad_input():
    with pytest.raises(ValueError):
        sirs_criteria(37, 80, 16, 0)
    with pytest.raises(ValueError):
        sirs_criteria(37, 80, 16, 8, bands_percent=101)


def test_alveolar_oxygen():
    # Room air, PaCO2 40: 0.21 * 713 - 50 = 99.7; FiO2 1.0: 713 - 50 = 663
    assert alveolar_oxygen(40, 0.21) == 99.7
    assert alveolar_oxygen(40, 1.0) == 663.0


def test_alveolar_oxygen_bad_input():
    with pytest.raises(ValueError):
        alveolar_oxygen(0, 0.21)
    # PaCO2 130 on room air → PAO2 −12.8 mmHg, physically impossible; A-a gradient must reject it too
    with pytest.raises(ValueError):
        aa_gradient(50, 130, 0.21)


def test_cha2ds2_vasc_score():
    # 78 F with every risk factor: 1+1+2+1+2+1+1 = 9; 50 M with none → 0
    assert cha2ds2_vasc_score(78, "f", True, True, True, True, True) == 9
    assert cha2ds2_vasc_score(50, "m", False, False, False, False, False) == 0
    assert cha2ds2_vasc_score(70, "m", False, True, False, False, False) == 2


def test_cha2ds2_vasc_score_bad_input():
    with pytest.raises(ValueError):
        cha2ds2_vasc_score(70, "x", False, False, False, False, False)


def test_has_bled_score():
    # 70 y with every risk factor → 9; 60 y with none → 0; 66 y + drugs → 2
    assert has_bled_score(70, True, True, True, True, True, True, True, True) == 9
    assert has_bled_score(60, False, False, False, False, False, False, False, False) == 0
    assert has_bled_score(66, False, False, False, False, False, False, True, False) == 2


def test_has_bled_score_bad_input():
    with pytest.raises(ValueError):
        has_bled_score(0, False, False, False, False, False, False, False, False)


def test_wells_pe_score():
    # Every criterion, HR 110 → 3+3+1.5+1.5+1.5+1+1 = 12.5; none, HR 100 (not > 100) → 0; HR 120 + cancer → 2.5
    assert wells_pe_score(110, True, True, True, True, True, True) == 12.5
    assert wells_pe_score(100, False, False, False, False, False, False) == 0
    assert wells_pe_score(120, False, False, False, False, False, True) == 2.5


def test_wells_pe_score_bad_input():
    with pytest.raises(ValueError):
        wells_pe_score(0, False, False, False, False, False, False)


def test_neutrophil_lymphocyte_ratio():
    # Neutrophils 12, lymphocytes 0.8 → 15.0; 4.0 / 2.0 → 2.0
    assert neutrophil_lymphocyte_ratio(12, 0.8) == 15.0
    assert neutrophil_lymphocyte_ratio(4.0, 2.0) == 2.0


def test_neutrophil_lymphocyte_ratio_bad_input():
    with pytest.raises(ValueError):
        neutrophil_lymphocyte_ratio(5, 0)


def test_corrected_reticulocyte_count():
    # Retic 3 %, Hct 30 → 3 × 30/45 = 2.0; Hct 45 → unchanged 3.0
    assert corrected_reticulocyte_count(3, 30) == 2.0
    assert corrected_reticulocyte_count(3, 45) == 3.0


def test_corrected_reticulocyte_count_bad_input():
    with pytest.raises(ValueError):
        corrected_reticulocyte_count(3, 0)


def test_sofa_score():
    # Normal → 0; ventilated P/F 90 (4), plt 40 (3), bili 3 (2), norepi 0.2 (4), GCS 8 (3), Cr 4 (3) → 19
    assert sofa_score(450, 200, 0.8, 85, 15, 0.9) == 0
    assert sofa_score(90, 40, 3.0, 65, 8, 4.0, ventilated=True, norepinephrine=0.2) == 19
    # Unventilated P/F 90 capped at 2; MAP 65 without pressors → 1
    assert sofa_score(90, 200, 0.8, 65, 15, 0.9) == 3


def test_sofa_score_bad_input():
    with pytest.raises(ValueError):
        sofa_score(300, 200, 0.8, 85, 16, 0.9)
    # A fractional GCS (12.5) silently scored 2 CNS points instead of being rejected
    with pytest.raises(ValueError):
        sofa_score(450, 200, 0.8, 85, 12.5, 0.9)


def test_estimated_blood_volume():
    # 70 kg male → 4900 mL; 60 kg female → 3900 mL
    assert estimated_blood_volume(70, "m") == 4900
    assert estimated_blood_volume(60, "female") == 3900


def test_estimated_blood_volume_bad_input():
    with pytest.raises(ValueError):
        estimated_blood_volume(0, "m")


def test_tidal_volume_per_kg():
    # 170 cm male PBW 66.0 → 396 mL = 6.0 mL/kg; 160 cm female PBW 52.4 → 500 mL = 9.5 mL/kg
    assert tidal_volume_per_kg(396, 170, "m") == 6.0
    assert tidal_volume_per_kg(500, 160, "f") == 9.5


def test_tidal_volume_per_kg_bad_input():
    with pytest.raises(ValueError):
        tidal_volume_per_kg(0, 170, "m")


def test_harris_benedict_bee():
    # 70 kg, 175 cm, 40 y male → 1634 kcal; 60 kg, 165 cm, 30 y female → 1394 kcal
    assert harris_benedict_bee(70, 175, 40, "m") == 1634
    assert harris_benedict_bee(60, 165, 30, "f") == 1394


def test_harris_benedict_bee_bad_input():
    with pytest.raises(ValueError):
        harris_benedict_bee(0, 175, 40, "m")


def test_mifflin_st_jeor():
    # 70 kg, 175 cm, 40 y male → 1599 kcal; 60 kg, 165 cm, 30 y female → 1320 kcal
    assert mifflin_st_jeor(70, 175, 40, "m") == 1599
    assert mifflin_st_jeor(60, 165, 30, "f") == 1320


def test_mifflin_st_jeor_bad_input():
    with pytest.raises(ValueError):
        mifflin_st_jeor(70, 0, 40, "m")


def test_sodium_deficit():
    # 70 kg male Na 120 → 42 L * 15 = 630 mEq; 60 kg female Na 125, target 130 → 30 L * 5 = 150 mEq
    assert sodium_deficit(120, 70, "m") == 630.0
    assert sodium_deficit(125, 60, "f", target=130) == 150.0


def test_sodium_deficit_bad_input():
    with pytest.raises(ValueError):
        sodium_deficit(140, 70, "m")


def test_measured_creatinine_clearance():
    # UCr 100 mg/dL, 1440 mL/24 h, PCr 1.0 → 100.0 mL/min; UCr 60, 1200 mL over 12 h, PCr 0.5 → 200.0
    assert measured_creatinine_clearance(100, 1440, 1.0) == 100.0
    assert measured_creatinine_clearance(60, 1200, 0.5, hours=12) == 200.0


def test_measured_creatinine_clearance_bad_input():
    with pytest.raises(ValueError):
        measured_creatinine_clearance(100, 1440, 0)


def test_corrected_qt_framingham():
    # HR 60 → RR 1 s → QTc = QT; HR 100 → RR 0.6 s → 400 + 154 × 0.4 = 461.6 → 462
    assert corrected_qt_framingham(400, 60) == 400
    assert corrected_qt_framingham(400, 100) == 462


def test_corrected_qt_framingham_bad_input():
    with pytest.raises(ValueError):
        corrected_qt_framingham(0, 60)


def test_airway_resistance():
    # PIP 30, Pplat 20, flow 60 L/min (1 L/s) → 10.0; PIP 35, Pplat 20, flow 45 L/min (0.75 L/s) → 20.0
    assert airway_resistance(30, 20, 60) == 10.0
    assert airway_resistance(35, 20, 45) == 20.0


def test_airway_resistance_bad_input():
    with pytest.raises(ValueError):
        airway_resistance(18, 20, 60)


def test_dynamic_compliance():
    # Vt 500, PIP 30, PEEP 5 → 500 / 25 = 20.0; Vt 420, PIP 25, PEEP 10 → 420 / 15 = 28.0
    assert dynamic_compliance(500, 30, 5) == 20.0
    assert dynamic_compliance(420, 25, 10) == 28.0


def test_dynamic_compliance_bad_input():
    with pytest.raises(ValueError):
        dynamic_compliance(500, 10, 10)


def test_expected_aa_gradient():
    # age 30 → 40 / 4 = 10.0; age 70 → 80 / 4 = 20.0
    assert expected_aa_gradient(30) == 10.0
    assert expected_aa_gradient(70) == 20.0


def test_expected_aa_gradient_bad_input():
    with pytest.raises(ValueError):
        expected_aa_gradient(0)


def test_corrected_qt_hodges():
    # HR 60 → QTc = QT; HR 100 → 400 + 1.75 × 40 = 470
    assert corrected_qt_hodges(400, 60) == 400
    assert corrected_qt_hodges(400, 100) == 470


def test_corrected_qt_hodges_bad_input():
    with pytest.raises(ValueError):
        corrected_qt_hodges(400, 0)


def test_fluid_overload_percent():
    # In 12000 mL, out 5000 mL, 70 kg → 7 L / 70 × 100 = 10.0 %; out > in → -2.5 %
    assert fluid_overload_percent(12000, 5000, 70) == 10.0
    assert fluid_overload_percent(3000, 5000, 80) == -2.5


def test_fluid_overload_percent_bad_input():
    with pytest.raises(ValueError):
        fluid_overload_percent(3000, 1000, 0)


def test_mean_airway_pressure():
    # PIP 30, PEEP 10, Ti 1 s, RR 20 (Ttot 3 s) → 20 / 3 + 10 = 16.7; PIP 25, PEEP 5, Ti 1 s, RR 15 → 20 × 0.25 + 5 = 10.0
    assert mean_airway_pressure(30, 10, 1, 20) == 16.7
    assert mean_airway_pressure(25, 5, 1, 15) == 10.0


def test_mean_airway_pressure_bad_input():
    with pytest.raises(ValueError):
        mean_airway_pressure(30, 10, 3, 20)


def test_absolute_neutrophil_count():
    # WBC 10, segs 60 %, bands 10 % → 7.0; WBC 1.2, segs 30 % → 0.36
    assert absolute_neutrophil_count(10, 60, 10) == 7.0
    assert absolute_neutrophil_count(1.2, 30) == 0.36


def test_absolute_neutrophil_count_bad_input():
    with pytest.raises(ValueError):
        absolute_neutrophil_count(5, 80, 30)


def test_lean_body_weight():
    # 70 kg, 175 cm male (BMI 22.9) → 648900 / 11617 = 55.9; 60 kg, 165 cm female (BMI 22.0) → 39.3
    assert lean_body_weight(70, 175, "m") == 55.9
    assert lean_body_weight(60, 165, "f") == 39.3


def test_lean_body_weight_bad_input():
    with pytest.raises(ValueError):
        lean_body_weight(70, 0, "m")


def test_arterial_alveolar_ratio():
    # PaO2 90, PaCO2 40, FiO2 0.21 → PAO2 99.7 → 0.9; PaO2 60, PaCO2 40, FiO2 0.5 → PAO2 306.5 → 0.2
    assert arterial_alveolar_ratio(90, 40, 0.21) == 0.9
    assert arterial_alveolar_ratio(60, 40, 0.5) == 0.2
    assert arterial_alveolar_ratio(60, 40, 0.21, barometric=630) == 0.83


def test_arterial_alveolar_ratio_bad_input():
    with pytest.raises(ValueError):
        arterial_alveolar_ratio(90, 200, 0.21)
