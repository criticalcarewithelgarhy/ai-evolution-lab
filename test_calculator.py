"""
Regression tests — clinical correctness is the selection pressure.
Known inputs must always produce known outputs.
A generation that breaks any test is rejected entirely.
"""

import re
from pathlib import Path

import pytest
from calculator import (
    cerebral_perfusion_pressure,
    mean_perfusion_pressure,
    body_surface_area,
    mean_arterial_pressure,
    pf_ratio,
    anion_gap,
    albumin_corrected_anion_gap,
    osmolar_gap,
    effective_osmolality,
    urine_anion_gap,
    urine_osmolal_gap,
    corrected_calcium,
    winters_formula,
    expected_paco2_alkalosis,
    respiratory_acidosis_compensation,
    respiratory_alkalosis_compensation,
    delta_ratio,
    aa_gradient,
    arterial_alveolar_ratio,
    corrected_sodium,
    free_water_deficit,
    total_body_water,
    adrogue_madias,
    sodium_deficit,
    ideal_body_weight,
    adjusted_body_weight,
    shock_index,
    abc_score,
    revised_trauma_score,
    injury_severity_score,
    triss_probability,
    mgap_score,
    gap_score,
    rox_index,
    sf_ratio,
    driving_pressure,
    static_compliance,
    oxygenation_index,
    oxygen_saturation_index,
    mechanical_power,
    fractional_excretion_sodium,
    fractional_excretion_urea,
    qtc_bazett,
    rapid_shallow_breathing_index,
    target_respiratory_rate,
    venous_arterial_co2_gap,
    qtc_fridericia,
    qtc_framingham,
    ventilatory_ratio,
    dead_space_fraction,
    arterial_oxygen_content,
    oxygen_delivery,
    oxygen_extraction_ratio,
    oxygen_consumption,
    fick_cardiac_output,
    shunt_fraction,
    cardiac_index,
    systemic_vascular_resistance,
    pulmonary_vascular_resistance,
    cardiac_power_output,
    stroke_volume,
    pulse_pressure_variation,
    lactate_clearance,
    bicarbonate_deficit,
    urine_output_rate,
    strong_ion_difference,
    strong_ion_gap,
    transtubular_potassium_gradient,
    electrolyte_free_water_clearance,
    parkland_formula,
    maintenance_fluid_rate,
    nitrogen_balance,
    henderson_hydrogen,
    allowable_blood_loss,
    serum_ascites_albumin_gradient,
    meld_na,
    child_pugh,
    albi_score,
    maddrey_discriminant_function,
    lille_score,
    qsofa_score,
    curb65_score,
    wells_pe_score,
    wells_dvt_score,
    perc_rule,
    geneva_score,
    spesi_score,
    four_ts_score,
    isth_dic_score,
    sic_score,
    cha2ds2_vasc,
    has_bled,
    padua_score,
    sirs_criteria,
    cpis_score,
    murray_lis,
    bisap_score,
    ranson_score,
    glasgow_imrie_score,
    balthazar_ctsi,
    modified_ctsi,
    haps_score,
    hacor_score,
    glasgow_blatchford_score,
    aims65_score,
    clinical_rockall_score,
    full_rockall_score,
    news2_score,
    glasgow_coma_scale,
    four_score,
    gcs_pupils_score,
    cam_icu,
    ich_score,
    wfns_grade,
    hunt_hess_grade,
    modified_fisher_grade,
    nutric_score,
    sofa_score,
    lights_criteria,
    serum_effusion_albumin_gradient,
    corrected_phenytoin,
    vasoactive_inotropic_score,
    ckd_epi_egfr,
    crrt_effluent_dose,
    fluid_overload_percent,
    aki_creatinine_ratio,
    sodium_correction_rate,
    urea_reduction_ratio,
    daugirdas_kt_v,
    creatinine_clearance,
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


def test_anion_gap_normal():
    # Na 140, Cl 104, HCO3 24 → 12
    assert anion_gap(140, 104, 24) == 12.0


def test_anion_gap_elevated():
    # DKA-like: Na 138, Cl 98, HCO3 10 → 30
    assert anion_gap(138, 98, 10) == 30.0


def test_albumin_corrected_ag_normal_albumin():
    # albumin = 4.0 (normal) → correction = 0, same as standard AG
    assert albumin_corrected_anion_gap(140, 104, 24, 4.0) == 12.0


def test_albumin_corrected_ag_low_albumin():
    # albumin = 2.0 → correction = 2.5 × (4-2) = 5.0, corrected AG = 17.0
    assert albumin_corrected_anion_gap(140, 104, 24, 2.0) == 17.0


def test_albumin_corrected_ag_bad_albumin():
    with pytest.raises(ValueError):
        albumin_corrected_anion_gap(140, 104, 24, -1)


def test_osmolar_gap_normal():
    # Na=140, glucose=90, BUN=14 → calc=280+5+5=290; measured=295 → OG=5.0
    assert osmolar_gap(295, 140, 90, 14) == 5.0


def test_osmolar_gap_elevated():
    # Same electrolytes, measured=330 → OG=40.0 (toxic alcohol pattern)
    assert osmolar_gap(330, 140, 90, 14) == 40.0


def test_osmolar_gap_negative_glucose():
    with pytest.raises(ValueError):
        osmolar_gap(295, 140, -1, 14)


def test_osmolar_gap_negative_bun():
    with pytest.raises(ValueError):
        osmolar_gap(295, 140, 90, -1)


def test_corrected_calcium_normal_albumin():
    # albumin = 4.0 (normal) → no correction, Ca stays same
    assert corrected_calcium(8.5, 4.0) == 8.5


def test_corrected_calcium_low_albumin():
    # albumin = 2.0 → correction = 0.8 × (4-2) = 1.6, corrected Ca = 10.1
    assert corrected_calcium(8.5, 2.0) == 10.1


def test_corrected_calcium_bad_albumin():
    with pytest.raises(ValueError):
        corrected_calcium(8.5, -1)


def test_corrected_calcium_bad_calcium():
    with pytest.raises(ValueError):
        corrected_calcium(-1, 4.0)


def test_winters_formula_typical():
    # HCO3 12 → 1.5×12+8 = 26 → range 24–28
    assert winters_formula(12) == (24.0, 28.0)


def test_winters_formula_bad_bicarbonate():
    with pytest.raises(ValueError):
        winters_formula(0)


def test_expected_paco2_alkalosis_typical():
    # HCO3 40 → 0.7×40+21 = 49 → range 47–51
    assert expected_paco2_alkalosis(40) == (47.0, 51.0)


def test_expected_paco2_alkalosis_mild():
    # HCO3 30 → 0.7×30+21 = 42 → range 40–44
    assert expected_paco2_alkalosis(30) == (40.0, 44.0)


def test_expected_paco2_alkalosis_bad_bicarbonate():
    with pytest.raises(ValueError):
        expected_paco2_alkalosis(0)


def test_resp_acidosis_compensation_typical():
    # PaCO2 60 → acute 24 + 2 = 26.0; chronic 24 + 7 = 31.0
    assert respiratory_acidosis_compensation(60) == (26.0, 31.0)


def test_resp_acidosis_compensation_mild():
    # PaCO2 50 → acute 25.0; chronic 24 + 3.5 = 27.5
    assert respiratory_acidosis_compensation(50) == (25.0, 27.5)


def test_resp_acidosis_compensation_bad_paco2():
    with pytest.raises(ValueError):
        respiratory_acidosis_compensation(40)


def test_resp_alkalosis_compensation_typical():
    # PaCO2 30 → acute 24 − 2 = 22.0; chronic 24 − 4 = 20.0
    assert respiratory_alkalosis_compensation(30) == (22.0, 20.0)


def test_resp_alkalosis_compensation_severe():
    # PaCO2 25 → acute 24 − 3 = 21.0; chronic 24 − 6 = 18.0
    assert respiratory_alkalosis_compensation(25) == (21.0, 18.0)


def test_resp_alkalosis_compensation_bad_paco2():
    with pytest.raises(ValueError):
        respiratory_alkalosis_compensation(40)


def test_delta_ratio_pure_hagma():
    # Na 138, Cl 98, HCO3 10 → AG 30; (30-12)/(24-10) = 18/14 = 1.29
    assert delta_ratio(138, 98, 10) == 1.29


def test_delta_ratio_mixed():
    # Na 140, Cl 110, HCO3 12 → AG 18; (18-12)/(24-12) = 0.5
    assert delta_ratio(140, 110, 12) == 0.5


def test_delta_ratio_bad_bicarbonate():
    with pytest.raises(ValueError):
        delta_ratio(140, 104, 24)


def test_aa_gradient_room_air():
    # FiO2 0.21, PaCO2 40, PaO2 90 → PAO2 = 0.21×713 − 50 = 99.73 → 9.7
    assert aa_gradient(90, 40, 0.21) == 9.7


def test_aa_gradient_elevated():
    # FiO2 0.5, PaCO2 40, PaO2 80 → PAO2 = 356.5 − 50 = 306.5 → 226.5
    assert aa_gradient(80, 40, 0.5) == 226.5


def test_aa_gradient_bad_fio2():
    with pytest.raises(ValueError):
        aa_gradient(90, 40, 1.5)


def test_corrected_sodium_normal_glucose():
    # glucose 100 → no correction
    assert corrected_sodium(140, 100) == 140.0


def test_corrected_sodium_hyperglycaemia():
    # Na 130, glucose 600 → 130 + 1.6×5 = 138.0
    assert corrected_sodium(130, 600) == 138.0


def test_corrected_sodium_bad_glucose():
    with pytest.raises(ValueError):
        corrected_sodium(140, -1)


def test_free_water_deficit_male():
    # 70kg male, Na 160 → 42 × (160/140 − 1) = 6.0 L
    assert free_water_deficit(160, 70, "male") == 6.0


def test_free_water_deficit_female():
    # 70kg female, Na 154 → 35 × 0.1 = 3.5 L
    assert free_water_deficit(154, 70, "female") == 3.5


def test_free_water_deficit_bad_weight():
    with pytest.raises(ValueError):
        free_water_deficit(160, 0, "male")


def test_adrogue_madias_d5w_hypernatraemia():
    # 70 kg male, Na 160, D5W (Na 0) → TBW 42; (0 − 160) / 43 = −3.72 → −3.7
    assert adrogue_madias(160, 0, 70, "male") == -3.7


def test_adrogue_madias_hypertonic_saline_female():
    # 60 kg female, Na 120, 3% saline (Na 513) → TBW 30; 393 / 31 = 12.68 → 12.7
    assert adrogue_madias(120, 513, 60, "female") == 12.7


def test_adrogue_madias_with_potassium():
    # 70 kg male, Na 125, 0.9% saline (154) + 20 KCl → 49 / 43 = 1.14 → 1.1
    assert adrogue_madias(125, 154, 70, "male", 20) == 1.1


def test_adrogue_madias_bad_weight():
    with pytest.raises(ValueError):
        adrogue_madias(140, 154, 0, "male")


def test_ibw_male():
    # 152.4 cm = 60 in → 50.0 kg; 177.8 cm = 70 in → 50 + 23 = 73.0
    assert ideal_body_weight(177.8, "male") == 73.0


def test_ibw_female():
    # 165.1 cm = 65 in → 45.5 + 11.5 = 57.0
    assert ideal_body_weight(165.1, "female") == 57.0


def test_ibw_bad_height():
    with pytest.raises(ValueError):
        ideal_body_weight(0, "male")


def test_shock_index_normal():
    # HR 72, SBP 120 → 0.6
    assert shock_index(72, 120) == 0.6


def test_shock_index_shock():
    # HR 130, SBP 90 → 1.44
    assert shock_index(130, 90) == 1.44


def test_shock_index_bad_sbp():
    with pytest.raises(ValueError):
        shock_index(80, 0)


def test_rox_index_success():
    # SpO2 95, FiO2 0.4, RR 20 → 237.5 / 20 = 11.88
    assert rox_index(95, 0.4, 20) == 11.88


def test_rox_index_high_risk():
    # SpO2 88, FiO2 0.8, RR 32 → 110 / 32 = 3.44
    assert rox_index(88, 0.8, 32) == 3.44


def test_rox_index_bad_fio2():
    with pytest.raises(ValueError):
        rox_index(95, 0, 20)


def test_rox_index_bad_rr():
    with pytest.raises(ValueError):
        rox_index(95, 0.4, 0)


def test_driving_pressure_protective():
    # Pplat 25, PEEP 12 → 13
    assert driving_pressure(25, 12) == 13.0


def test_driving_pressure_high():
    # Pplat 30, PEEP 8 → 22
    assert driving_pressure(30, 8) == 22.0


def test_driving_pressure_bad_plateau():
    with pytest.raises(ValueError):
        driving_pressure(5, 10)


def test_static_compliance_normal():
    # Vt 500, Pplat 20, PEEP 10 → 50.0
    assert static_compliance(500, 20, 10) == 50.0


def test_static_compliance_ards():
    # Vt 420, Pplat 30, PEEP 12 → 23.3
    assert static_compliance(420, 30, 12) == 23.3


def test_static_compliance_bad_plateau():
    with pytest.raises(ValueError):
        static_compliance(500, 10, 10)


def test_oxygenation_index_mild():
    # FiO2 0.4, MAWP 10, PaO2 100 → 4.0
    assert oxygenation_index(0.4, 10, 100) == 4.0


def test_oxygenation_index_severe():
    # FiO2 1.0, MAWP 20, PaO2 60 → 33.3
    assert oxygenation_index(1.0, 20, 60) == 33.3


def test_oxygenation_index_bad_pao2():
    with pytest.raises(ValueError):
        oxygenation_index(0.5, 15, 0)


def test_mechanical_power_typical():
    # 0.098 × 20 × 0.45 × (28 − 6) = 19.404 → 19.4
    assert mechanical_power(20, 450, 28, 22, 10) == 19.4


def test_mechanical_power_low():
    # 0.098 × 14 × 0.4 × (20 − 4) = 8.7808 → 8.8
    assert mechanical_power(14, 400, 20, 16, 8) == 8.8


def test_mechanical_power_bad_peak():
    with pytest.raises(ValueError):
        mechanical_power(20, 450, 20, 25, 10)


def test_sf_ratio_typical():
    # SpO2 92 / FiO2 0.4 → 230.0
    assert sf_ratio(92, 0.4) == 230.0


def test_sf_ratio_room_air():
    # SpO2 96 / FiO2 0.21 → 457.142… → 457.1
    assert sf_ratio(96, 0.21) == 457.1


def test_sf_ratio_bad_fio2():
    with pytest.raises(ValueError):
        sf_ratio(95, 0)


def test_fena_prerenal():
    # UNa 10, PNa 140, UCr 100, PCr 2.0 → 20 / 14000 × 100 = 0.14
    assert fractional_excretion_sodium(10, 140, 100, 2.0) == 0.14


def test_fena_atn():
    # UNa 60, PNa 135, UCr 40, PCr 3.0 → 180 / 5400 × 100 = 3.33
    assert fractional_excretion_sodium(60, 135, 40, 3.0) == 3.33


def test_fena_bad_creatinine():
    with pytest.raises(ValueError):
        fractional_excretion_sodium(20, 140, 0, 1.0)


def test_feurea_prerenal():
    # UUrea 300, PUrea 40, UCr 100, PCr 2.0 → 600 / 4000 × 100 = 15.0
    assert fractional_excretion_urea(300, 40, 100, 2.0) == 15.0


def test_feurea_atn():
    # UUrea 200, PUrea 60, UCr 30, PCr 3.0 → 600 / 1800 × 100 = 33.3
    assert fractional_excretion_urea(200, 60, 30, 3.0) == 33.3


def test_feurea_bad_plasma_urea():
    with pytest.raises(ValueError):
        fractional_excretion_urea(300, 0, 100, 2.0)


def test_qtc_bazett_hr60():
    # HR 60 → RR 1 s → QTc = QT
    assert qtc_bazett(400, 60) == 400.0


def test_qtc_bazett_tachycardia():
    # QT 360, HR 100 → RR 0.6 s → 360 / 0.7746 = 464.8
    assert qtc_bazett(360, 100) == 464.8


def test_qtc_bazett_bad_hr():
    with pytest.raises(ValueError):
        qtc_bazett(400, 0)


def test_qtc_fridericia_hr60():
    # HR 60 → RR 1 s → QTcF = QT
    assert qtc_fridericia(400, 60) == 400.0


def test_qtc_fridericia_tachycardia():
    # QT 360, HR 100 → RR 0.6 s → 360 / 0.8434 = 426.8
    assert qtc_fridericia(360, 100) == 426.8


def test_qtc_fridericia_bad_qt():
    with pytest.raises(ValueError):
        qtc_fridericia(0, 80)


def test_rsbi_weanable():
    # RR 20, Vt 400 mL → 20 / 0.4 = 50
    assert rapid_shallow_breathing_index(20, 400) == 50.0


def test_rsbi_rapid_shallow():
    # RR 35, Vt 250 mL → 35 / 0.25 = 140
    assert rapid_shallow_breathing_index(35, 250) == 140.0


def test_rsbi_bad_vt():
    with pytest.raises(ValueError):
        rapid_shallow_breathing_index(20, 0)


def test_ventilatory_ratio_normal():
    # VE 7500 mL/min, PaCO2 37.5, PBW 75 → 281250 / 281250 = 1.0
    assert ventilatory_ratio(7500, 37.5, 75) == 1.0


def test_ventilatory_ratio_high_dead_space():
    # VE 12000 mL/min, PaCO2 55, PBW 70 → 660000 / 262500 = 2.51
    assert ventilatory_ratio(12000, 55, 70) == 2.51


def test_ventilatory_ratio_bad_pbw():
    with pytest.raises(ValueError):
        ventilatory_ratio(7500, 40, 0)


def test_dead_space_normal():
    # PaCO2 40, PECO2 30 → 10 / 40 = 0.25
    assert dead_space_fraction(40, 30) == 0.25


def test_dead_space_ards():
    # PaCO2 50, PECO2 15 → 35 / 50 = 0.7
    assert dead_space_fraction(50, 15) == 0.7


def test_dead_space_bad_peco2():
    with pytest.raises(ValueError):
        dead_space_fraction(40, 45)


def test_cao2_normal():
    # Hb 15, SaO2 98, PaO2 100 → 1.34×15×0.98 + 0.3 = 19.698 + 0.3 = 20.0
    assert arterial_oxygen_content(15, 98, 100) == 20.0


def test_cao2_anaemia():
    # Hb 7, SaO2 90, PaO2 60 → 8.442 + 0.18 = 8.622 → 8.6
    assert arterial_oxygen_content(7, 90, 60) == 8.6


def test_cao2_bad_sao2():
    with pytest.raises(ValueError):
        arterial_oxygen_content(15, 101, 100)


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


def test_oxygen_delivery_normal():
    # CO 5 L/min, CaO2 20 mL/dL → 5 × 20 × 10 = 1000
    assert oxygen_delivery(5, 20) == 1000.0


def test_oxygen_delivery_low():
    # CO 3.2 L/min, CaO2 11.5 mL/dL → 368.0
    assert oxygen_delivery(3.2, 11.5) == 368.0


def test_oxygen_delivery_bad_co():
    with pytest.raises(ValueError):
        oxygen_delivery(-1, 20)


def test_o2er_normal():
    # SaO2 98, SvO2 73 → 25 / 98 × 100 = 25.5
    assert oxygen_extraction_ratio(98, 73) == 25.5


def test_o2er_high():
    # SaO2 95, SvO2 50 → 45 / 95 × 100 = 47.4
    assert oxygen_extraction_ratio(95, 50) == 47.4


def test_o2er_bad_svo2():
    with pytest.raises(ValueError):
        oxygen_extraction_ratio(90, 95)


def test_vo2_normal():
    # CO 5, CaO2 20, CvO2 15 → 5 × 5 × 10 = 250
    assert oxygen_consumption(5, 20, 15) == 250.0


def test_vo2_low_output():
    # CO 3.5, CaO2 18.2, CvO2 11.4 → 3.5 × 6.8 × 10 = 238.0
    assert oxygen_consumption(3.5, 18.2, 11.4) == 238.0


def test_vo2_bad_cvo2():
    with pytest.raises(ValueError):
        oxygen_consumption(5, 15, 20)


def test_cardiac_index_normal():
    # CO 5, 180 cm, 80 kg → BSA √(14400/3600) = 2.0 → 2.5
    assert cardiac_index(5, 180, 80) == 2.5


def test_cardiac_index_low():
    # CO 3, 160 cm, 60 kg → BSA 1.633 → 1.84
    assert cardiac_index(3, 160, 60) == 1.84


def test_cardiac_index_bad_height():
    with pytest.raises(ValueError):
        cardiac_index(5, 0, 80)


def test_svr_normal():
    # MAP 90, CVP 10, CO 5 → 80 × 80 / 5 = 1280
    assert systemic_vascular_resistance(90, 10, 5) == 1280


def test_svr_septic():
    # MAP 60, CVP 8, CO 8 → 80 × 52 / 8 = 520
    assert systemic_vascular_resistance(60, 8, 8) == 520


def test_svr_bad_co():
    with pytest.raises(ValueError):
        systemic_vascular_resistance(90, 10, 0)


def test_pvr_normal():
    # mPAP 18, PAWP 10, CO 5 → 8 / 5 = 1.6 WU
    assert pulmonary_vascular_resistance(18, 10, 5) == 1.6


def test_pvr_pulmonary_hypertension():
    # mPAP 40, PAWP 12, CO 4 → 28 / 4 = 7.0 WU
    assert pulmonary_vascular_resistance(40, 12, 4) == 7.0


def test_pvr_bad_pawp():
    with pytest.raises(ValueError):
        pulmonary_vascular_resistance(10, 15, 5)


def test_cpo_normal():
    # MAP 90, CO 5 → 450 / 451 = 0.998 → 1.0
    assert cardiac_power_output(90, 5) == 1.0


def test_cpo_cardiogenic_shock():
    # MAP 60, CO 3 → 180 / 451 = 0.399 → 0.4
    assert cardiac_power_output(60, 3) == 0.4


def test_cpo_bad_co():
    with pytest.raises(ValueError):
        cardiac_power_output(80, -1)


def test_sv_normal():
    # CO 5 L/min, HR 70 → 5000 / 70 = 71.43 → 71.4
    assert stroke_volume(5, 70) == 71.4


def test_sv_low_output():
    assert stroke_volume(3, 120) == 25.0


def test_sv_bad_hr():
    with pytest.raises(ValueError):
        stroke_volume(5, 0)


def test_ppv_responsive():
    # PPmax 50, PPmin 40 → 10 / 45 × 100 = 22.2
    assert pulse_pressure_variation(50, 40) == 22.2


def test_ppv_unresponsive():
    # PPmax 42, PPmin 40 → 2 / 41 × 100 = 4.88 → 4.9
    assert pulse_pressure_variation(42, 40) == 4.9


def test_ppv_bad_order():
    with pytest.raises(ValueError):
        pulse_pressure_variation(30, 40)


def test_lactate_clearance_adequate():
    # 4.0 → 3.0 mmol/L: 1 / 4 × 100 = 25.0%
    assert lactate_clearance(4.0, 3.0) == 25.0


def test_lactate_clearance_rising():
    # 2.0 → 3.0 mmol/L: −1 / 2 × 100 = −50.0%
    assert lactate_clearance(2.0, 3.0) == -50.0


def test_lactate_clearance_bad_initial():
    with pytest.raises(ValueError):
        lactate_clearance(0, 2.0)


def test_bicarbonate_deficit_acidosis():
    # 70 kg, HCO3 10 → 0.5 × 70 × 14 = 490.0 mEq
    assert bicarbonate_deficit(10, 70) == 490.0


def test_bicarbonate_deficit_custom_target():
    # 80 kg, HCO3 8, target 15 → 0.5 × 80 × 7 = 280.0 mEq
    assert bicarbonate_deficit(8, 80, 15) == 280.0


def test_bicarbonate_deficit_bad_weight():
    with pytest.raises(ValueError):
        bicarbonate_deficit(10, 0)


def test_urine_output_oliguria():
    # 180 mL over 6 h in 70 kg → 180 / 420 = 0.4286 → 0.43 mL/kg/h
    assert urine_output_rate(180, 70, 6) == 0.43


def test_urine_output_normal():
    # 420 mL over 6 h in 70 kg → 1.0 mL/kg/h
    assert urine_output_rate(420, 70, 6) == 1.0


def test_urine_output_bad_hours():
    with pytest.raises(ValueError):
        urine_output_rate(100, 70, 0)


def test_sid_normal():
    # Na 140, K 4, iCa 1.2, Mg 0.9, Cl 104, lactate 1 → 144 + 2.4 + 1.8 − 105 = 43.2
    assert strong_ion_difference(140, 4, 104, 1.2, 0.9, 1) == 43.2


def test_sid_hyperchloraemic():
    # Na 140, K 4, Cl 118, no divalents/lactate → 26.0
    assert strong_ion_difference(140, 4, 118) == 26.0


def test_sid_bad_input():
    with pytest.raises(ValueError):
        strong_ion_difference(140, -1, 104)


def test_sig_unmeasured_anions():
    # SIDe = 24 + 40 × (0.123×7.4 − 0.631) + 1 × (0.309×7.4 − 0.469)
    #      = 24 + 11.168 + 1.8176 = 36.9856 → SIG = 43.2 − 36.9856 = 6.2
    assert strong_ion_gap(43.2, 24, 4.0, 1.0, 7.4) == 6.2


def test_sig_normal():
    # SIDa 38, same SIDe 36.9856 → 1.0
    assert strong_ion_gap(38, 24, 4.0, 1.0, 7.4) == 1.0


def test_sig_bad_ph():
    with pytest.raises(ValueError):
        strong_ion_gap(40, 24, 4.0, 1.0, 9.0)


def test_effective_osm_normal():
    # Na 140, glucose 90 → 280 + 5 = 285.0
    assert effective_osmolality(140, 90) == 285.0


def test_effective_osm_hhs():
    # Na 145, glucose 900 → 290 + 50 = 340.0 (HHS range)
    assert effective_osmolality(145, 900) == 340.0


def test_effective_osm_bad_glucose():
    with pytest.raises(ValueError):
        effective_osmolality(140, -1)


def test_uag_negative_gi_loss():
    # UNa 40 + UK 20 − UCl 90 → −30.0 (appropriate NH4+ excretion, e.g. diarrhoea)
    assert urine_anion_gap(40, 20, 90) == -30.0


def test_uag_positive_rta():
    # UNa 60 + UK 30 − UCl 70 → 20.0 (impaired acidification, distal RTA)
    assert urine_anion_gap(60, 30, 70) == 20.0


def test_uag_bad_input():
    with pytest.raises(ValueError):
        urine_anion_gap(40, -1, 90)


def test_ttkg_renal_wasting():
    # UK 40, PK 3.0, Uosm 600, Posm 290 → 13.33 / 2.069 = 6.44 → 6.4
    assert transtubular_potassium_gradient(40, 3.0, 600, 290) == 6.4


def test_ttkg_hypoaldosteronism():
    # UK 20, PK 6.5, Uosm 450, Posm 300 → 3.077 / 1.5 = 2.05 → 2.1
    assert transtubular_potassium_gradient(20, 6.5, 450, 300) == 2.1


def test_ttkg_bad_plasma_k():
    with pytest.raises(ValueError):
        transtubular_potassium_gradient(40, 0, 600, 290)


def test_efwc_free_water_loss():
    # V 2 L, UNa 50 + UK 30 = 80, PNa 160 → 2 × (1 − 0.5) = 1.0 L lost (Na will rise)
    assert electrolyte_free_water_clearance(2, 50, 30, 160) == 1.0


def test_efwc_free_water_retention():
    # V 1.5 L, UNa 120 + UK 60 = 180, PNa 120 → 1.5 × (1 − 1.5) = −0.75 L retained (Na will fall)
    assert electrolyte_free_water_clearance(1.5, 120, 60, 120) == -0.75


def test_efwc_bad_plasma_na():
    with pytest.raises(ValueError):
        electrolyte_free_water_clearance(2, 50, 30, 0)


def test_uog_appropriate_nh4():
    # Uosm 600, UNa 40, UK 30, UUN 560, no glucose → 600 − (140 + 200) = 260.0 (NH4+ ≈ 130)
    assert urine_osmolal_gap(600, 40, 30, 560) == 260.0


def test_uog_impaired_nh4_rta():
    # Uosm 400, UNa 60, UK 30, UUN 504, glucose 90 → 400 − (180 + 180 + 5) = 35.0
    assert urine_osmolal_gap(400, 60, 30, 504, 90) == 35.0


def test_uog_bad_osmolality():
    with pytest.raises(ValueError):
        urine_osmolal_gap(0, 40, 30, 560)


def test_osi_mild():
    # FiO2 0.4, MAWP 12, SpO2 92 → 480 / 92 = 5.22 → 5.2
    assert oxygen_saturation_index(0.4, 12, 92) == 5.2


def test_osi_severe():
    # FiO2 1.0, MAWP 20, SpO2 88 → 2000 / 88 = 22.73 → 22.7
    assert oxygen_saturation_index(1.0, 20, 88) == 22.7


def test_osi_bad_spo2():
    with pytest.raises(ValueError):
        oxygen_saturation_index(0.5, 15, 0)


def test_sodium_deficit_male():
    # 70 kg male, Na 120, target 135 → TBW 42 × 15 = 630.0 mEq
    assert sodium_deficit(120, 70, "male") == 630.0


def test_sodium_deficit_female_custom_target():
    # 60 kg female, Na 118, target 126 → TBW 30 × 8 = 240.0 mEq
    assert sodium_deficit(118, 60, "female", 126) == 240.0


def test_sodium_deficit_bad_weight():
    with pytest.raises(ValueError):
        sodium_deficit(120, 0, "male")


def test_parkland_typical():
    # 70 kg, 30% TBSA → 4 × 70 × 30 = 8400.0 mL / 24 h (4200 in first 8 h)
    assert parkland_formula(70, 30) == 8400.0


def test_parkland_small_burn():
    # 55 kg, 18% TBSA → 4 × 55 × 18 = 3960.0 mL
    assert parkland_formula(55, 18) == 3960.0


def test_parkland_bad_tbsa():
    with pytest.raises(ValueError):
        parkland_formula(70, 120)


def test_maintenance_fluid_adult():
    # 70 kg → 40 + 20 + 50 = 110.0 mL/h
    assert maintenance_fluid_rate(70) == 110.0


def test_maintenance_fluid_child_tiers():
    # 8 kg → 32.0; 15 kg → 40 + 10 = 50.0 mL/h
    assert maintenance_fluid_rate(8) == 32.0
    assert maintenance_fluid_rate(15) == 50.0


def test_maintenance_fluid_bad_weight():
    with pytest.raises(ValueError):
        maintenance_fluid_rate(0)


def test_henderson_normal():
    # PaCO2 40, HCO3 24 → 24 × 40 / 24 = 40.0 nmol/L (pH 7.40)
    assert henderson_hydrogen(40, 24) == 40.0


def test_henderson_acidosis():
    # PaCO2 60, HCO3 20 → 24 × 60 / 20 = 72.0 nmol/L (pH ≈ 7.14)
    assert henderson_hydrogen(60, 20) == 72.0


def test_henderson_bad_hco3():
    with pytest.raises(ValueError):
        henderson_hydrogen(40, 0)


def test_abl_male():
    # 70 kg male → EBV 4900 mL; Hct 40 → 30: 4900 × 10 / 40 = 1225
    assert allowable_blood_loss(70, "male", 40, 30) == 1225


def test_abl_female():
    # 60 kg female → EBV 3900 mL; Hct 36 → 24: 3900 × 12 / 36 = 1300
    assert allowable_blood_loss(60, "female", 36, 24) == 1300


def test_abl_bad_hct():
    with pytest.raises(ValueError):
        allowable_blood_loss(70, "male", 0, 30)


def test_cpp_normal():
    # MAP 85, ICP 15 → CPP 70.0 mmHg
    assert cerebral_perfusion_pressure(85, 15) == 70.0


def test_cpp_low():
    # MAP 72.5, ICP 30 → CPP 42.5 mmHg
    assert cerebral_perfusion_pressure(72.5, 30) == 42.5


def test_cpp_bad_icp():
    with pytest.raises(ValueError):
        cerebral_perfusion_pressure(80, -5)


def test_tbw_male():
    # 70 kg male → 70 × 0.6 = 42.0 L
    assert total_body_water(70, "male") == pytest.approx(42.0)


def test_tbw_female():
    # 60 kg female → 60 × 0.5 = 30.0 L
    assert total_body_water(60, "F") == pytest.approx(30.0)


def test_tbw_bad_weight():
    with pytest.raises(ValueError):
        total_body_water(0, "male")


def test_phenytoin_low_albumin():
    # measured 8 mg/L, albumin 2.0 → 8 / (0.4 + 0.1) = 16.0 mg/L
    assert corrected_phenytoin(8, 2.0) == 16.0


def test_phenytoin_renal_failure():
    # measured 6 mg/L, albumin 2.5, CrCl < 20 → 6 / (0.25 + 0.1) = 17.14 → 17.1
    assert corrected_phenytoin(6, 2.5, renal_failure=True) == 17.1


def test_phenytoin_bad_albumin():
    with pytest.raises(ValueError):
        corrected_phenytoin(8, 0)


def test_adjbw_obese_male():
    # 177.8 cm male → IBW 73.0; actual 110 → 73 + 0.4 × 37 = 87.8
    assert adjusted_body_weight(177.8, 110, "male") == 87.8


def test_adjbw_obese_female():
    # 165.1 cm female → IBW 57.0; actual 90 → 57 + 0.4 × 33 = 70.2
    assert adjusted_body_weight(165.1, 90, "female") == 70.2


def test_adjbw_bad_weight():
    with pytest.raises(ValueError):
        adjusted_body_weight(170, 0, "male")


def test_mpp_adequate():
    # MAP 75, CVP 8 → MPP 67.0 mmHg
    assert mean_perfusion_pressure(75, 8) == 67.0


def test_mpp_low():
    # MAP 65.5, CVP 14 → MPP 51.5 mmHg (AKI risk in septic shock)
    assert mean_perfusion_pressure(65.5, 14) == 51.5


def test_mpp_bad_cvp():
    with pytest.raises(ValueError):
        mean_perfusion_pressure(75, -2)


def test_bsa_adult():
    # 180 cm, 80 kg → √(14400 / 3600) = √4 = 2.0 m²
    assert body_surface_area(180, 80) == 2.0


def test_bsa_small():
    # 160 cm, 50 kg → √(8000 / 3600) = 1.4907 → 1.49 m²
    assert body_surface_area(160, 50) == 1.49


def test_bsa_bad_weight():
    with pytest.raises(ValueError):
        body_surface_area(170, 0)


def test_qtc_framingham_hr60():
    # HR 60 → RR 1 s → QTcFra = QT
    assert qtc_framingham(400, 60) == 400.0


def test_qtc_framingham_tachycardia():
    # QT 360, HR 100 → RR 0.6 s → 360 + 154 × 0.4 = 421.6
    assert qtc_framingham(360, 100) == 421.6


def test_qtc_framingham_bad_hr():
    with pytest.raises(ValueError):
        qtc_framingham(400, 0)


def test_vis_norepinephrine_only():
    # NE 0.1 µg/kg/min → 100 × 0.1 = 10.0
    assert vasoactive_inotropic_score(norepinephrine=0.1) == 10.0


def test_vis_combined_support():
    # dobutamine 5 + 100 × (epi 0.05 + NE 0.2) + 10 × milrinone 0.5 + 10000 × vaso 0.0005
    # = 5 + 25 + 5 + 5 = 40.0
    assert vasoactive_inotropic_score(
        dobutamine=5, epinephrine=0.05, norepinephrine=0.2, milrinone=0.5, vasopressin=0.0005,
    ) == 40.0


def test_vis_bad_dose():
    with pytest.raises(ValueError):
        vasoactive_inotropic_score(dopamine=-1)


def test_egfr_male_normal_cr():
    # 50 y male, Cr 0.9 → ratio 1 → 142 × 0.9938^50 = 142 × 0.7326 = 104.0
    assert ckd_epi_egfr(0.9, 50, "male") == 104.0


def test_egfr_female_elevated_cr():
    # 70 y female, Cr 1.4 → ratio 2 → 142 × 2^−1.2 × 0.9938^70 × 1.012 = 40.5
    assert ckd_epi_egfr(1.4, 70, "female") == 40.5


def test_egfr_bad_age():
    with pytest.raises(ValueError):
        ckd_epi_egfr(1.0, 16, "male")


def test_fick_co_normal():
    # VO2 250, CaO2 20, CvO2 15 → 250 / 50 = 5.0
    assert fick_cardiac_output(250, 20, 15) == 5.0


def test_fick_co_inverts_vo2():
    assert fick_cardiac_output(oxygen_consumption(3.5, 18.2, 11.4), 18.2, 11.4) == 3.5


def test_fick_co_bad_contents():
    with pytest.raises(ValueError):
        fick_cardiac_output(250, 15, 15)


def test_nitrogen_balance_negative():
    # 75 g protein → 12 g N; UUN 14 + 4 insensible → 12 − 18 = −6.0
    assert nitrogen_balance(75, 14) == -6.0


def test_nitrogen_balance_positive():
    # 125 g protein → 20 g N; UUN 12 + 4 → +4.0
    assert nitrogen_balance(125, 12) == 4.0


def test_nitrogen_balance_bad_input():
    with pytest.raises(ValueError):
        nitrogen_balance(-1, 10)


def test_saag_portal_hypertension():
    # serum albumin 3.0, ascitic albumin 0.8 → 2.2 g/dL (≥ 1.1, portal hypertension)
    assert serum_ascites_albumin_gradient(3.0, 0.8) == 2.2


def test_saag_non_portal():
    # serum albumin 3.2, ascitic albumin 2.5 → 0.7 g/dL (< 1.1, e.g. carcinomatosis)
    assert serum_ascites_albumin_gradient(3.2, 2.5) == 0.7


def test_saag_bad_serum_albumin():
    with pytest.raises(ValueError):
        serum_ascites_albumin_gradient(0, 1.0)


def test_shunt_fraction_normal():
    # CcO2 20, CaO2 19, CvO2 15 → 1 / 5 = 20.0%
    assert shunt_fraction(20, 19, 15) == 20.0


def test_shunt_fraction_no_shunt():
    assert shunt_fraction(20, 20, 15) == 0.0


def test_shunt_fraction_bad_contents():
    with pytest.raises(ValueError):
        shunt_fraction(20, 21, 15)
    with pytest.raises(ValueError):
        shunt_fraction(20, 18, 20)


def test_lights_exudate_by_protein():
    # 4.0 / 6.0 = 0.67 > 0.5 → exudate
    assert lights_criteria(4.0, 6.0, 100, 200) == (0.67, 0.5, True)


def test_lights_transudate():
    # 2.0/7.0 = 0.29, 80/200 = 0.4, 80 < 148 (⅔ × 222) → transudate
    assert lights_criteria(2.0, 7.0, 80, 200) == (0.29, 0.4, False)


def test_lights_exudate_by_ldh_uln_only():
    # ratios 0.43 / 0.5 but fluid LDH 160 > ⅔ × 222 = 148 → exudate
    assert lights_criteria(3.0, 7.0, 160, 320)[2] is True


def test_lights_bad_input():
    with pytest.raises(ValueError):
        lights_criteria(3.0, 0, 100, 200)
    with pytest.raises(ValueError):
        lights_criteria(-1, 7.0, 100, 200)


def test_crrt_dose_post_dilution():
    # 2000 mL/h effluent, 80 kg, no predilution → 25.0 mL/kg/h
    assert crrt_effluent_dose(2000, 80) == 25.0


def test_crrt_dose_predilution_correction():
    # Qb 200, Hct 30 → Qp 8400 mL/h; pre 1000 → factor 0.8936; 25 × 0.8936 = 22.3
    assert crrt_effluent_dose(2000, 80, 1000, 200, 30) == 22.3


def test_crrt_dose_bad_weight():
    with pytest.raises(ValueError):
        crrt_effluent_dose(2000, 0)


def test_fluid_overload_positive():
    # 12 L in, 4 L out, 80 kg → 8 / 80 × 100 = 10.0%
    assert fluid_overload_percent(12, 4, 80) == 10.0


def test_fluid_overload_negative_balance():
    # 3 L in, 5 L out, 70 kg → −2 / 70 × 100 = −2.9%
    assert fluid_overload_percent(3, 5, 70) == -2.9


def test_fluid_overload_bad_input():
    with pytest.raises(ValueError):
        fluid_overload_percent(5, 2, 0)
    with pytest.raises(ValueError):
        fluid_overload_percent(-1, 2, 70)


def test_aki_ratio_stage2():
    # baseline 1.0, current 2.4 → 2.4 × baseline (KDIGO stage 2)
    assert aki_creatinine_ratio(1.0, 2.4) == 2.4


def test_aki_ratio_rounding():
    # baseline 0.9, current 1.4 → 1.556 → 1.56 (stage 1)
    assert aki_creatinine_ratio(0.9, 1.4) == 1.56


def test_aki_ratio_bad_baseline():
    with pytest.raises(ValueError):
        aki_creatinine_ratio(0, 1.5)


def test_aa_ratio_room_air():
    # FiO2 0.21, PaCO2 40 → PAO2 = 149.73 − 50 = 99.73; PaO2 90 → 0.90
    assert arterial_alveolar_ratio(90, 40, 0.21) == 0.9


def test_aa_ratio_high_fio2():
    # FiO2 1.0, PaCO2 40 → PAO2 = 713 − 50 = 663; PaO2 200 → 0.30
    assert arterial_alveolar_ratio(200, 40, 1.0) == 0.3


def test_aa_ratio_bad_input():
    with pytest.raises(ValueError):
        arterial_alveolar_ratio(90, 40, 0)
    with pytest.raises(ValueError):
        arterial_alveolar_ratio(50, 200, 0.21)


def test_pleural_albumin_gradient_transudate():
    # serum 3.2, pleural 1.5 → 1.7 g/dL (> 1.2 → transudate)
    assert serum_effusion_albumin_gradient(3.2, 1.5) == 1.7


def test_pleural_albumin_gradient_exudate():
    # serum 3.0, pleural 2.4 → 0.6 g/dL (≤ 1.2 → true exudate)
    assert serum_effusion_albumin_gradient(3.0, 2.4) == 0.6


def test_pleural_albumin_gradient_bad_input():
    with pytest.raises(ValueError):
        serum_effusion_albumin_gradient(0, 1.0)
    with pytest.raises(ValueError):
        serum_effusion_albumin_gradient(3.0, -0.1)


def test_sodium_rate_rising():
    # 118 → 124 over 12 h → +12.0 mmol/L/24 h
    assert sodium_correction_rate(118, 124, 12) == 12.0


def test_sodium_rate_falling():
    # 160 → 155 over 24 h → −5.0 mmol/L/24 h
    assert sodium_correction_rate(160, 155, 24) == -5.0


def test_sodium_rate_bad_input():
    with pytest.raises(ValueError):
        sodium_correction_rate(120, 126, 0)
    with pytest.raises(ValueError):
        sodium_correction_rate(0, 126, 6)


def test_urr_adequate():
    # BUN 80 → 24 → 56 / 80 = 70.0%
    assert urea_reduction_ratio(80, 24) == 70.0


def test_urr_inadequate():
    # BUN 90 → 40 → 50 / 90 = 55.6%
    assert urea_reduction_ratio(90, 40) == 55.6


def test_urr_bad_input():
    with pytest.raises(ValueError):
        urea_reduction_ratio(0, 20)
    with pytest.raises(ValueError):
        urea_reduction_ratio(80, -1)


def test_ktv_daugirdas():
    # R = 0.3; −ln(0.3 − 0.032) + (4 − 1.05) × 3 / 70 = 1.3168 + 0.1264 = 1.44
    assert daugirdas_kt_v(80, 24, 4, 3, 70) == 1.44


def test_ktv_no_uf():
    # R = 0.5, t = 3 → −ln(0.476) = 0.74
    assert daugirdas_kt_v(60, 30, 3, 0, 70) == 0.74


def test_ktv_bad_input():
    with pytest.raises(ValueError):
        daugirdas_kt_v(80, 24, 0, 3, 70)
    with pytest.raises(ValueError):
        daugirdas_kt_v(80, 2, 4, 3, 70)
    with pytest.raises(ValueError):
        daugirdas_kt_v(80, 24, 4, -1, 70)


def test_target_rr_lower_paco2():
    # 16 × 55 / 40 = 22
    assert target_respiratory_rate(16, 55, 40) == 22.0


def test_target_rr_raise_paco2():
    # 20 × 30 / 40 = 15
    assert target_respiratory_rate(20, 30, 40) == 15.0


def test_target_rr_bad_input():
    with pytest.raises(ValueError):
        target_respiratory_rate(0, 55, 40)
    with pytest.raises(ValueError):
        target_respiratory_rate(16, 55, 0)


def test_co2_gap_normal():
    # 45 − 40 = 5
    assert venous_arterial_co2_gap(45, 40) == 5.0


def test_co2_gap_high():
    # 52.5 − 41 = 11.5
    assert venous_arterial_co2_gap(52.5, 41) == 11.5


def test_co2_gap_bad_input():
    with pytest.raises(ValueError):
        venous_arterial_co2_gap(0, 40)
    with pytest.raises(ValueError):
        venous_arterial_co2_gap(45, -1)


def test_meld_na_floor():
    # all values < 1 floored to 1 → MELD(i) 0.643 → 6; Na ignored when MELD ≤ 11
    assert meld_na(0.5, 0.9, 0.6, 130) == 6


def test_meld_na_sodium_adjusted():
    # MELD(i) = 2.18 → 22; 22 + 1.32×7 − 0.033×22×7 = 26.16 → 26
    assert meld_na(3.0, 1.5, 2.0, 130) == 26


def test_meld_na_dialysis_and_cap():
    assert meld_na(1.0, 1.0, 1.0, 140, dialysis=True) == 20
    assert meld_na(40, 8, 6, 120) == 40


def test_meld_na_bad_input():
    with pytest.raises(ValueError):
        meld_na(0, 1.5, 1.0, 135)
    with pytest.raises(ValueError):
        meld_na(2, 1.5, 1.0, 0)


def test_child_pugh_class_a():
    assert child_pugh(1.0, 4.0, 1.1, 0, 0) == 5


def test_child_pugh_class_b_and_c():
    # bili 2.5 → 2, alb 3.0 → 2, INR 1.8 → 2, mild ascites → 2, no HE → 1
    assert child_pugh(2.5, 3.0, 1.8, 1, 0) == 9
    assert child_pugh(4.0, 2.5, 2.5, 2, 2) == 15


def test_child_pugh_boundaries():
    assert child_pugh(2.0, 3.5, 1.7, 0, 0) == 8
    assert child_pugh(3.0, 2.8, 2.3, 0, 0) == 8


def test_child_pugh_bad_input():
    with pytest.raises(ValueError):
        child_pugh(0, 3.0, 1.2, 0, 0)
    with pytest.raises(ValueError):
        child_pugh(1.0, 3.0, 1.2, 3, 0)


def test_albi_score_values():
    # bili 1.0 mg/dL = 17.1 µmol/L, alb 4.0 g/dL = 40 g/L → 0.66·1.233 − 3.4 = −2.59
    assert albi_score(1.0, 4.0) == -2.59
    assert albi_score(0.5, 4.5) <= -2.60  # grade 1
    assert albi_score(3.0, 2.5) > -1.39   # grade 3


def test_albi_score_bad_input():
    with pytest.raises(ValueError):
        albi_score(0, 3.5)
    with pytest.raises(ValueError):
        albi_score(1.0, -1)


def test_maddrey_discriminant_function_values():
    # 4.6 × (18 − 12) + 8 = 35.6 → severe
    assert maddrey_discriminant_function(18, 12, 8) == 35.6
    assert maddrey_discriminant_function(13, 12, 2) == 6.6


def test_maddrey_discriminant_function_bad_input():
    with pytest.raises(ValueError):
        maddrey_discriminant_function(0, 12, 2)
    with pytest.raises(ValueError):
        maddrey_discriminant_function(15, 12, -1)


def test_lille_score_values():
    # Good responder: bilirubin falling 15 → 10 mg/dL
    assert lille_score(50, 2.5, 15, 10, 1.0, 20) == 0.203
    # Non-responder: older, rising bilirubin, renal failure
    assert lille_score(60, 2.5, 20, 22, 2.0, 25) >= 0.45


def test_lille_score_bad_input():
    with pytest.raises(ValueError):
        lille_score(50, 0, 15, 10, 1.0, 20)
    with pytest.raises(ValueError):
        lille_score(50, 2.5, 15, 10, 1.0, 0)


def test_qsofa_score_values():
    assert qsofa_score(16, 120, False) == 0
    assert qsofa_score(22, 101, False) == 1   # RR boundary
    assert qsofa_score(20, 100, True) == 2    # SBP boundary + mentation
    assert qsofa_score(30, 85, True) == 3


def test_qsofa_score_bad_input():
    with pytest.raises(ValueError):
        qsofa_score(-1, 120, False)
    with pytest.raises(ValueError):
        qsofa_score(20, -5, False)


def test_glasgow_coma_scale_values():
    assert glasgow_coma_scale(4, 5, 6) == 15
    assert glasgow_coma_scale(1, 1, 1) == 3
    assert glasgow_coma_scale(2, 2, 4) == 8


def test_glasgow_coma_scale_bad_input():
    for args in ((0, 5, 6), (5, 5, 6), (4, 6, 6), (4, 5, 7), (4, 5, 0), (3.5, 5, 6)):
        with pytest.raises(ValueError):
            glasgow_coma_scale(*args)


def test_sofa_score_normal():
    assert sofa_score(450, False, 250, 0.8, 85, 0, 15, 0.9) == (0, (0, 0, 0, 0, 0, 0))


def test_sofa_score_maximal():
    assert sofa_score(80, True, 10, 13.0, 55, 3, 3, 5.5, 100) == (24, (4, 4, 4, 4, 4, 4))


def test_sofa_score_boundaries():
    # P/F 150 unventilated capped at 2; ventilated → 3
    assert sofa_score(150, False, 150, 1.2, 70, 0, 14, 2.0)[1] == (2, 0, 1, 0, 1, 2)
    assert sofa_score(150, True, 99, 6.0, 69, 0, 12, 3.5)[1] == (3, 2, 3, 1, 2, 3)
    # vasopressor overrides MAP; urine output worse than creatinine
    assert sofa_score(399, False, 49, 1.9, 90, 2, 9, 1.0, 450)[1] == (1, 3, 1, 3, 3, 3)
    assert sofa_score(400, False, 20, 11.9, 90, 1, 5, 4.9, 199)[1] == (0, 3, 3, 2, 4, 4)


def test_sofa_score_bad_input():
    for args in ((0, False, 150, 1, 80, 0, 15, 1), (300, False, 150, 1, 80, 4, 15, 1),
                 (300, False, 150, 1, 80, 0, 16, 1), (300, False, 150, 1, 80, 0, 14.5, 1),
                 (300, False, -1, 1, 80, 0, 15, 1)):
        with pytest.raises(ValueError):
            sofa_score(*args)
    with pytest.raises(ValueError):
        sofa_score(300, False, 150, 1, 80, 0, 15, 1, -5)


def test_curb65_score_values():
    assert curb65_score(False, 15, 20, 120, 80, 50) == 0
    assert curb65_score(False, 19, 29, 90, 61, 64) == 0   # all just below thresholds
    assert curb65_score(False, 20, 30, 120, 60, 65) == 4  # BUN, RR, DBP, age boundaries
    assert curb65_score(True, 30, 32, 85, 50, 80) == 5


def test_curb65_score_bad_input():
    with pytest.raises(ValueError):
        curb65_score(False, -1, 20, 120, 80, 50)
    with pytest.raises(ValueError):
        curb65_score(False, 15, 20, 120, 80, -5)


def test_spesi_score_values():
    assert spesi_score(80, False, False, 109, 100, 90) == 0   # all at non-scoring boundaries
    assert spesi_score(81, False, False, 110, 99, 89) == 4    # age, HR, SBP, SpO2 boundaries
    assert spesi_score(85, True, True, 120, 85, 85) == 6
    assert spesi_score(50, True, False, 80, 130, 97) == 1


def test_spesi_score_bad_input():
    with pytest.raises(ValueError):
        spesi_score(-1, False, False, 80, 120, 95)
    with pytest.raises(ValueError):
        spesi_score(60, False, False, 80, 120, 101)


def test_wells_pe_score_values():
    assert wells_pe_score(False, False, 100, False, False, False, False) == 0   # HR boundary
    assert wells_pe_score(False, False, 101, False, False, False, False) == 1.5
    assert wells_pe_score(True, True, 120, True, True, True, True) == 12.5
    assert wells_pe_score(False, True, 80, False, True, False, False) == 4.5


def test_wells_pe_score_bad_input():
    with pytest.raises(ValueError):
        wells_pe_score(False, False, -1, False, False, False, False)


def test_wells_dvt_score_values():
    assert wells_dvt_score(*[False] * 10) == 0
    assert wells_dvt_score(*[True] * 9, False) == 9
    assert wells_dvt_score(*[False] * 9, True) == -2
    assert wells_dvt_score(True, False, True, True, False, False, False, False, False, True) == 1
    assert wells_dvt_score(False, False, False, True, True, True, False, False, False, False) == 3


def test_perc_rule_values():
    assert perc_rule(49, 99, 95, False, False, False, False, False) == 0   # all boundaries negative
    assert perc_rule(50, 100, 94, False, False, False, False, False) == 3
    assert perc_rule(70, 120, 88, True, True, True, True, True) == 8
    assert perc_rule(30, 80, 98, False, True, False, False, False) == 1


def test_perc_rule_bad_input():
    with pytest.raises(ValueError):
        perc_rule(-1, 80, 98, False, False, False, False, False)
    with pytest.raises(ValueError):
        perc_rule(30, 80, 101, False, False, False, False, False)


def test_geneva_score_values():
    assert geneva_score(65, False, False, False, False, False, 74, False) == 0   # all boundaries negative
    assert geneva_score(66, False, False, False, False, False, 75, False) == 2
    assert geneva_score(40, False, False, False, False, False, 95, False) == 2
    assert geneva_score(80, True, True, True, True, True, 120, True) == 9
    assert geneva_score(50, True, False, True, False, False, 80, False) == 3


def test_geneva_score_bad_input():
    with pytest.raises(ValueError):
        geneva_score(-1, False, False, False, False, False, 80, False)
    with pytest.raises(ValueError):
        geneva_score(50, False, False, False, False, False, -5, False)


def test_four_ts_score_values():
    assert four_ts_score(0, 0, 0, 0) == 0
    assert four_ts_score(2, 2, 2, 2) == 8
    assert four_ts_score(2, 2, 0, 1) == 5
    assert four_ts_score(1, 1, 1, 0) == 3


def test_four_ts_score_bad_input():
    with pytest.raises(ValueError):
        four_ts_score(3, 0, 0, 0)
    with pytest.raises(ValueError):
        four_ts_score(0, -1, 0, 0)
    with pytest.raises(ValueError):
        four_ts_score(0, 0, 0, 1.5)


def test_isth_dic_score_values():
    assert isth_dic_score(150, 0, 1, 3.0) == 0
    assert isth_dic_score(40, 3, 7, 0.8) == 8
    assert isth_dic_score(100, 2, 3, 1.0) == 4
    assert isth_dic_score(50, 2, 6, 1.5) == 4
    assert isth_dic_score(49.9, 2, 6.1, 1.5) == 6


def test_isth_dic_score_bad_input():
    with pytest.raises(ValueError):
        isth_dic_score(-1, 0, 0, 2)
    with pytest.raises(ValueError):
        isth_dic_score(100, 1, 0, 2)


def test_sic_score_values():
    assert sic_score(200, 1.0, 0) == 0
    assert sic_score(90, 1.5, 5) == 6
    assert sic_score(149, 1.4, 1) == 3
    assert sic_score(150, 1.2, 2) == 2
    assert sic_score(99.9, 1.21, 1) == 4


def test_sic_score_bad_input():
    with pytest.raises(ValueError):
        sic_score(-1, 1.0, 0)
    with pytest.raises(ValueError):
        sic_score(100, 1.0, 17)
    with pytest.raises(ValueError):
        sic_score(100, 1.0, 1.5)


def test_cha2ds2_vasc_values():
    assert cha2ds2_vasc(50, False, False, False, False, False, False) == 0
    assert cha2ds2_vasc(50, True, False, False, False, False, False) == 1
    assert cha2ds2_vasc(65, False, False, False, False, False, False) == 1
    assert cha2ds2_vasc(75, False, False, False, False, False, False) == 2
    assert cha2ds2_vasc(80, True, True, True, True, True, True) == 9
    assert cha2ds2_vasc(70, False, False, True, False, True, False) == 4


def test_cha2ds2_vasc_bad_input():
    with pytest.raises(ValueError):
        cha2ds2_vasc(-1, False, False, False, False, False, False)


def test_has_bled_values():
    assert has_bled(50, False, False, False, False, False, False, False, False) == 0
    assert has_bled(65, False, False, False, False, False, False, False, False) == 0
    assert has_bled(66, False, False, False, False, False, False, False, False) == 1
    assert has_bled(80, True, True, True, True, True, True, True, True) == 9
    assert has_bled(70, True, False, False, False, False, False, True, False) == 3


def test_has_bled_bad_input():
    with pytest.raises(ValueError):
        has_bled(-1, False, False, False, False, False, False, False, False)


def test_news2_score_values():
    assert news2_score(16, 98, False, 120, 70, False, 37.0) == (0, False)
    assert news2_score(16, 98, False, 120, 70, True, 37.0) == (3, True)
    assert news2_score(22, 94, True, 105, 112, False, 38.4) == (9, False)
    assert news2_score(8, 91, True, 90, 40, True, 35.0) == (20, True)
    assert news2_score(25, 99, False, 220, 131, False, 39.1) == (11, True)
    assert news2_score(11, 96, False, 111, 51, False, 36.1) == (1, False)


def test_news2_score_bad_input():
    with pytest.raises(ValueError):
        news2_score(16, 101, False, 120, 70, False, 37.0)
    with pytest.raises(ValueError):
        news2_score(-1, 98, False, 120, 70, False, 37.0)


def test_bisap_score_values():
    assert bisap_score(20, False, False, 50, False) == 0
    assert bisap_score(25, False, False, 60, False) == 0
    assert bisap_score(26, False, False, 61, False) == 2
    assert bisap_score(40, True, True, 70, True) == 5
    assert bisap_score(10, True, False, 30, True) == 2


def test_bisap_score_bad_input():
    with pytest.raises(ValueError):
        bisap_score(-1, False, False, 50, False)
    with pytest.raises(ValueError):
        bisap_score(20, False, False, -1, False)


def test_glasgow_blatchford_score_values():
    assert glasgow_blatchford_score(15, 14, "male", 120, 80, False, False, False, False) == 0
    assert glasgow_blatchford_score(18.2, 12.5, "male", 105, 100, True, False, False, False) == 6
    assert glasgow_blatchford_score(25, 11, "female", 95, 90, False, True, False, False) == 8
    assert glasgow_blatchford_score(80, 8, "male", 85, 120, True, True, True, True) == 23
    assert glasgow_blatchford_score(28, 12.5, "female", 110, 99, False, False, False, False) == 4


def test_glasgow_blatchford_score_bad_input():
    with pytest.raises(ValueError):
        glasgow_blatchford_score(-1, 12, "male", 120, 80, False, False, False, False)
    with pytest.raises(ValueError):
        glasgow_blatchford_score(20, 12, "x", 120, 80, False, False, False, False)


def test_aims65_score_values():
    assert aims65_score(3.5, 1.0, False, 120, 50) == 0
    assert aims65_score(3.0, 1.5, False, 91, 64) == 0
    assert aims65_score(2.9, 1.6, False, 90, 65) == 4
    assert aims65_score(2.5, 2.0, True, 80, 80) == 5
    assert aims65_score(3.2, 1.2, True, 100, 70) == 2


def test_aims65_score_bad_input():
    with pytest.raises(ValueError):
        aims65_score(-1, 1.0, False, 120, 50)


def test_clinical_rockall_score_values():
    assert clinical_rockall_score(50, 80, 120, 0) == 0
    assert clinical_rockall_score(60, 100, 100, 0) == 2
    assert clinical_rockall_score(79, 120, 99, 2) == 5
    assert clinical_rockall_score(85, 130, 80, 3) == 7
    assert clinical_rockall_score(59.9, 99, 140, 3) == 3


def test_clinical_rockall_score_bad_input():
    with pytest.raises(ValueError):
        clinical_rockall_score(-1, 80, 120, 0)
    with pytest.raises(ValueError):
        clinical_rockall_score(50, 80, 120, 1)


def test_full_rockall_score_values():
    assert full_rockall_score(50, 80, 120, 0, 0, 0) == 0
    assert full_rockall_score(65, 105, 110, 0, 1, 0) == 3
    assert full_rockall_score(85, 130, 80, 3, 2, 2) == 11
    assert full_rockall_score(70, 90, 95, 2, 1, 2) == 8


def test_full_rockall_score_bad_input():
    with pytest.raises(ValueError):
        full_rockall_score(50, 80, 120, 0, 3, 0)
    with pytest.raises(ValueError):
        full_rockall_score(50, 80, 120, 0, 0, 1)
    with pytest.raises(ValueError):
        full_rockall_score(50, 80, 120, 1, 0, 0)


def test_ranson_score_values():
    assert ranson_score(40, 10, 120, 200, 40, 5, 2, 9, 90, 0, 2) == 0
    assert ranson_score(55, 16, 200, 350, 250, 10, 5, 8, 60, 4, 6) == 0
    assert ranson_score(56, 17, 201, 351, 251, 0, 0, 9, 90, 0, 0) == 5
    assert ranson_score(70, 20, 250, 400, 300, 12, 6, 7.5, 55, 5, 7) == 11
    assert ranson_score(60, 10, 120, 200, 40, 11, 0, 7.9, 90, 0, 0) == 3


def test_ranson_score_bad_input():
    with pytest.raises(ValueError):
        ranson_score(-1, 10, 120, 200, 40, 5, 2, 9, 90, 0, 2)


def test_glasgow_imrie_score_values():
    assert glasgow_imrie_score(90, 40, 10, 9, 20, 300, 4.0, 120) == 0
    assert glasgow_imrie_score(60, 55, 15, 8, 45, 600, 3.2, 180) == 0
    assert glasgow_imrie_score(59, 56, 16, 7.9, 46, 601, 3.1, 181) == 8
    assert glasgow_imrie_score(58, 62, 17, 9, 30, 650, 3.5, 160) == 4


def test_glasgow_imrie_score_bad_input():
    with pytest.raises(ValueError):
        glasgow_imrie_score(90, -1, 10, 9, 20, 300, 4.0, 120)


def test_balthazar_ctsi_values():
    assert balthazar_ctsi("A", 0) == 0
    assert balthazar_ctsi("c", 0) == 2
    assert balthazar_ctsi("D", 30) == 5
    assert balthazar_ctsi("D", 31) == 7
    assert balthazar_ctsi("B", 50) == 5
    assert balthazar_ctsi("E", 51) == 10


def test_balthazar_ctsi_bad_input():
    with pytest.raises(ValueError):
        balthazar_ctsi("F", 0)
    with pytest.raises(ValueError):
        balthazar_ctsi("A", -1)
    with pytest.raises(ValueError):
        balthazar_ctsi("A", 101)


def test_hacor_score_values():
    assert hacor_score(90, 7.40, 15, 120, 0.5, 24) == 0
    assert hacor_score(121, 7.32, 14, 90, 0.5, 33) == 1 + 2 + 2 + 2 + 1
    assert hacor_score(130, 7.20, 8, 40, 0.5, 50) == 1 + 4 + 10 + 6 + 4
    assert hacor_score(100, 7.27, 12, 70, 0.5, 38) == 0 + 3 + 5 + 4 + 2
    assert hacor_score(100, 7.35, 15, 50, 0.4, 30) == 5


def test_hacor_score_bad_input():
    with pytest.raises(ValueError):
        hacor_score(90, 7.40, 16, 120, 0.5, 24)
    with pytest.raises(ValueError):
        hacor_score(90, 7.40, 15, 120, 0.1, 24)
    with pytest.raises(ValueError):
        hacor_score(-1, 7.40, 15, 120, 0.5, 24)


def test_padua_score_values():
    assert padua_score(50, False, False, False, False, False, False, False, False, 25, False) == 0
    assert padua_score(70, False, False, False, False, False, False, False, False, 30, False) == 2
    assert padua_score(80, True, True, True, True, True, True, True, True, 35, True) == 20
    assert padua_score(60, False, False, True, False, False, True, False, False, 22, False) == 4


def test_padua_score_bad_input():
    with pytest.raises(ValueError):
        padua_score(-1, False, False, False, False, False, False, False, False, 25, False)
    with pytest.raises(ValueError):
        padua_score(50, False, False, False, False, False, False, False, False, 0, False)


def test_sirs_criteria_values():
    assert sirs_criteria(37, 80, 16, 8) == 0
    assert sirs_criteria(38.5, 95, 16, 8) == 2
    assert sirs_criteria(35.5, 120, 24, 15) == 4
    assert sirs_criteria(37, 80, 16, 8, paco2=30) == 1
    assert sirs_criteria(37, 80, 16, 8, bands_pct=12) == 1
    assert sirs_criteria(38, 90, 20, 12, paco2=32, bands_pct=10) == 0
    assert sirs_criteria(37, 80, 16, 3) == 1


def test_sirs_criteria_bad_input():
    with pytest.raises(ValueError):
        sirs_criteria(0, 80, 16, 8)
    with pytest.raises(ValueError):
        sirs_criteria(37, -1, 16, 8)
    with pytest.raises(ValueError):
        sirs_criteria(37, 80, 16, 8, paco2=0)
    with pytest.raises(ValueError):
        sirs_criteria(37, 80, 16, 8, bands_pct=101)


def test_cpis_score_values():
    assert cpis_score(37, 8, False, 0, 400, False, 0) == 0
    assert cpis_score(38.5, 12, False, 1, 300, False, 1) == 4
    assert cpis_score(39, 15, True, 2, 200, False, 2, 2) == 12
    assert cpis_score(36, 3, False, 2, 180, True, 2, 1) == 8
    assert cpis_score(38.4, 11, False, 0, 240, False, 0) == 2
    assert cpis_score(36.5, 4, True, 0, 241, False, 0) == 1


def test_cpis_score_bad_input():
    with pytest.raises(ValueError):
        cpis_score(0, 8, False, 0, 400, False, 0)
    with pytest.raises(ValueError):
        cpis_score(37, 8, False, 3, 400, False, 0)
    with pytest.raises(ValueError):
        cpis_score(37, 8, False, 0, 0, False, 0)
    with pytest.raises(ValueError):
        cpis_score(37, 8, False, 0, 400, False, 0, culture=-1)


def test_murray_lis_values():
    assert murray_lis(0, 100, 0.21, 5) == 0
    assert murray_lis(0, 100, 0.21, 5, 80) == 0
    assert murray_lis(4, 50, 1.0, 15, 19) == 4
    assert murray_lis(2, 120, 0.5, 10) == 1.67
    assert murray_lis(3, 90, 0.6, 10, 35) == 2.75
    assert murray_lis(3, 60, 0.6, 12, 30) == 3.0
    assert murray_lis(1, 67.5, 0.3, 8) == 1.0


def test_murray_lis_bad_input():
    with pytest.raises(ValueError):
        murray_lis(5, 100, 0.5, 5)
    with pytest.raises(ValueError):
        murray_lis(2, 100, 0.1, 5)
    with pytest.raises(ValueError):
        murray_lis(2, 100, 0.5, 5, 0)


def test_four_score_values():
    assert four_score(4, 4, 4, 4) == 16
    assert four_score(0, 0, 0, 0) == 0
    assert four_score(3, 2, 4, 1) == 10
    assert four_score(1, 1, 2, 0) == 4


def test_four_score_bad_input():
    with pytest.raises(ValueError):
        four_score(5, 4, 4, 4)
    with pytest.raises(ValueError):
        four_score(4, -1, 4, 4)
    with pytest.raises(ValueError):
        four_score(4, 4, 2.5, 4)


def test_nutric_score_values():
    assert nutric_score(40, 10, 3, 0, 0) == 0
    assert nutric_score(80, 30, 12, 3, 2) == 9
    assert nutric_score(50, 15, 6, 2, 1) == 5
    assert nutric_score(74, 27, 9, 1, 0.5) == 4
    assert nutric_score(75, 20, 10, 0, 0) == 6


def test_nutric_score_bad_input():
    with pytest.raises(ValueError):
        nutric_score(60, 20, 8, 1.5, 0)
    with pytest.raises(ValueError):
        nutric_score(60, -1, 8, 1, 0)
    with pytest.raises(ValueError):
        nutric_score(60, 20, 25, 1, 0)


def test_ich_score_values():
    assert ich_score(15, 10, False, False, 60) == 0
    assert ich_score(3, 30, True, True, 80) == 6
    assert ich_score(12, 29.9, False, False, 79) == 1
    assert ich_score(5, 40, True, False, 70) == 3
    assert ich_score(4, 0, False, True, 85) == 4


def test_ich_score_bad_input():
    with pytest.raises(ValueError):
        ich_score(2, 10, False, False, 60)
    with pytest.raises(ValueError):
        ich_score(10.5, 10, False, False, 60)
    with pytest.raises(ValueError):
        ich_score(10, -1, False, False, 60)


def test_wfns_grade_values():
    assert wfns_grade(15, False) == 1
    assert wfns_grade(15, True) == 1
    assert wfns_grade(14, False) == 2
    assert wfns_grade(13, True) == 3
    assert wfns_grade(12, True) == 4
    assert wfns_grade(7, False) == 4
    assert wfns_grade(6, False) == 5
    assert wfns_grade(3, True) == 5


def test_wfns_grade_bad_input():
    with pytest.raises(ValueError):
        wfns_grade(2, False)
    with pytest.raises(ValueError):
        wfns_grade(13.5, False)


def test_modified_fisher_grade_values():
    assert modified_fisher_grade(False, False, any_sah=False) == 0
    assert modified_fisher_grade(False, True, any_sah=False) == 0
    assert modified_fisher_grade(False, False) == 1
    assert modified_fisher_grade(False, True) == 2
    assert modified_fisher_grade(True, False) == 3
    assert modified_fisher_grade(True, True) == 4
    with pytest.raises(ValueError):
        modified_fisher_grade(True, False, any_sah=False)


def test_hunt_hess_grade_values():
    assert hunt_hess_grade("minimal") == 1
    assert hunt_hess_grade("headache") == 2
    assert hunt_hess_grade("drowsy") == 3
    assert hunt_hess_grade("stupor") == 4
    assert hunt_hess_grade("coma") == 5
    assert hunt_hess_grade("minimal", systemic_disease=True) == 2
    assert hunt_hess_grade("coma", systemic_disease=True) == 5
    with pytest.raises(ValueError):
        hunt_hess_grade("alert")


def test_gcs_pupils_score_values():
    assert gcs_pupils_score(15, 0) == 15
    assert gcs_pupils_score(7, 1) == 6
    assert gcs_pupils_score(3, 2) == 1
    assert gcs_pupils_score(4, 2) == 2


def test_gcs_pupils_score_bad_input():
    with pytest.raises(ValueError):
        gcs_pupils_score(2, 0)
    with pytest.raises(ValueError):
        gcs_pupils_score(10, 3)
    with pytest.raises(ValueError):
        gcs_pupils_score(10.5, 0)


def test_cam_icu_values():
    assert cam_icu(True, 3, 0, 2) is True
    assert cam_icu(True, 3, -2, 0) is True
    assert cam_icu(True, 3, 0, 1) is False
    assert cam_icu(True, 2, 2, 3) is False
    assert cam_icu(False, 8, -3, 5) is False


def test_cam_icu_bad_input():
    with pytest.raises(ValueError):
        cam_icu(True, 3, -4, 0)
    with pytest.raises(ValueError):
        cam_icu(True, 11, 0, 0)
    with pytest.raises(ValueError):
        cam_icu(True, 3, 5, 0)
    with pytest.raises(ValueError):
        cam_icu(True, 3, 0, 1.5)


def test_abc_score_values():
    assert abc_score(False, 120, 80, False) == 0
    assert abc_score(True, 90, 120, True) == 4
    assert abc_score(False, 91, 119, True) == 1
    assert abc_score(True, 85, 100, False) == 2


def test_abc_score_bad_input():
    with pytest.raises(ValueError):
        abc_score(False, -1, 80, False)
    with pytest.raises(ValueError):
        abc_score(False, 100, -5, False)


def test_revised_trauma_score_values():
    assert revised_trauma_score(15, 120, 16) == 7.8408
    assert revised_trauma_score(3, 0, 0) == 0
    assert revised_trauma_score(10, 80, 32) == 5.8806
    assert revised_trauma_score(5, 45, 5) == 1.9602


def test_revised_trauma_score_bad_input():
    with pytest.raises(ValueError):
        revised_trauma_score(2, 120, 16)
    with pytest.raises(ValueError):
        revised_trauma_score(15, -1, 16)
    with pytest.raises(ValueError):
        revised_trauma_score(15, 120, -1)


def test_injury_severity_score_values():
    assert injury_severity_score(4, 1, 3, 2, 3, 1) == 34
    assert injury_severity_score(0, 0, 0, 0, 0, 0) == 0
    assert injury_severity_score(2, 0, 0, 0, 0, 1) == 5
    assert injury_severity_score(6, 0, 0, 0, 0, 0) == 75
    assert injury_severity_score(5, 5, 5, 5, 5, 5) == 75


def test_injury_severity_score_bad_input():
    with pytest.raises(ValueError):
        injury_severity_score(7, 0, 0, 0, 0, 0)
    with pytest.raises(ValueError):
        injury_severity_score(0, -1, 0, 0, 0, 0)
    with pytest.raises(ValueError):
        injury_severity_score(0, 0, 2.5, 0, 0, 0)


def test_triss_probability_values():
    # blunt, age < 55: b = -0.4499 + 0.8085*7.8408 - 0.0835*9 = 5.1379
    assert triss_probability(7.8408, 9, 30, False) == pytest.approx(0.9942, abs=1e-4)
    # blunt, age >= 55: b = -0.4499 + 0.8085*5.9672 - 0.0835*25 - 1.7430 = 0.5441
    assert triss_probability(5.9672, 25, 70, False) == pytest.approx(0.6328, abs=1e-4)
    # penetrating, age < 55: b = -2.5355 + 0.9934*4.0936 - 0.0651*34 = -0.6823
    assert triss_probability(4.0936, 34, 40, True) == pytest.approx(0.3357, abs=1e-4)
    # child penetrating uses blunt coefficients
    assert triss_probability(7.8408, 9, 10, True) == triss_probability(7.8408, 9, 10, False)


def test_triss_probability_bad_input():
    with pytest.raises(ValueError):
        triss_probability(8, 9, 30, False)
    with pytest.raises(ValueError):
        triss_probability(7, 76, 30, False)
    with pytest.raises(ValueError):
        triss_probability(7, 9.5, 30, False)
    with pytest.raises(ValueError):
        triss_probability(7, 9, -1, False)


def test_mgap_score_values():
    assert mgap_score(15, 30, 130, False) == 29
    assert mgap_score(3, 70, 50, True) == 3
    assert mgap_score(12, 45, 100, False) == 24
    assert mgap_score(10, 65, 120, True) == 13
    assert mgap_score(14, 59, 60, True) == 22


def test_mgap_score_bad_input():
    with pytest.raises(ValueError):
        mgap_score(2, 30, 120, False)
    with pytest.raises(ValueError):
        mgap_score(12.5, 30, 120, False)
    with pytest.raises(ValueError):
        mgap_score(15, -1, 120, False)
    with pytest.raises(ValueError):
        mgap_score(15, 30, -1, False)


def test_gap_score_values():
    assert gap_score(15, 30, 130) == 24
    assert gap_score(3, 70, 50) == 3
    assert gap_score(12, 45, 100) == 19
    assert gap_score(10, 65, 120) == 14
    assert gap_score(7, 59, 59) == 10


def test_gap_score_bad_input():
    with pytest.raises(ValueError):
        gap_score(16, 30, 120)
    with pytest.raises(ValueError):
        gap_score(12.5, 30, 120)
    with pytest.raises(ValueError):
        gap_score(15, -1, 120)
    with pytest.raises(ValueError):
        gap_score(15, 30, -1)


def test_modified_ctsi_values():
    assert modified_ctsi(0, 0, False) == 0
    assert modified_ctsi(2, 0, False) == 2
    assert modified_ctsi(4, 30, False) == 6
    assert modified_ctsi(4, 31, True) == 10
    assert modified_ctsi(2, 0, True) == 4


def test_modified_ctsi_bad_input():
    with pytest.raises(ValueError):
        modified_ctsi(1, 0, False)
    with pytest.raises(ValueError):
        modified_ctsi(2, -1, False)
    with pytest.raises(ValueError):
        modified_ctsi(2, 101, False)


def test_haps_score_values():
    assert haps_score(False, 40, "male", 1.0) is True
    assert haps_score(True, 40, "male", 1.0) is False
    assert haps_score(False, 43, "male", 1.0) is False
    assert haps_score(False, 40, "female", 1.0) is False
    assert haps_score(False, 39.5, "Female", 1.9) is True
    assert haps_score(False, 40, "male", 2.0) is False


def test_haps_score_bad_input():
    with pytest.raises(ValueError):
        haps_score(False, 40, "other", 1.0)
    with pytest.raises(ValueError):
        haps_score(False, 0, "male", 1.0)
    with pytest.raises(ValueError):
        haps_score(False, 40, "male", 0)


def test_number_inputs_declare_step():
    # Without an explicit step, browsers reject decimals (e.g. weight 72.5 kg)
    html = Path(__file__).with_name("app.py").read_text(encoding="utf-8")
    inputs = re.findall(r'<input type="number"[^\n]*', html)
    assert inputs
    assert [i for i in inputs if "step=" not in i] == []


def test_error_messages_carry_form_anchor():
    # Forms post to /#<card>; without the id on the error the browser stays at the page top
    html = Path(__file__).with_name("app.py").read_text(encoding="utf-8")
    anchors = re.findall(r'action="/#(\w+)"', html)
    assert anchors
    assert [a for a in anchors if f'<div class="error" id="{a}">' not in html] == []


def test_only_integer_inputs_restrict_step():
    # A step such as 0.1 makes browsers reject valid values (e.g. creatinine 1.25 mg/dL)
    html = Path(__file__).with_name("app.py").read_text(encoding="utf-8")
    inputs = re.findall(r'<input type="number"[^\n]*', html)
    restricted = {re.search(r'name="(\w+)"', i)[1] for i in inputs if 'step="any"' not in i}
    assert restricted == {
        "rts_gcs", "iss_head", "iss_face", "iss_chest", "iss_abd", "iss_ext", "iss_skin", "triss_iss",
        "mgap_gcs", "gap_gcs", "sic_sofa", "sofa_gcs", "nutric_comorb", "gcsp_gcs", "cam_letters",
        "cam_rass", "cam_think", "ich_gcs", "wfns_gcs", "hacor_gcs", "lis_cxr",
    }


def test_blank_or_bad_inputs_give_readable_errors():
    pytest.importorskip("flask")
    from app import app
    client = app.test_client()

    def error(card, **data):
        page = client.post("/", data={"calc": card, **data}).get_data(as_text=True)
        return re.search(rf'<div class="error" id="{card}">(.*?)</div>', page)[1]

    assert error("map", sbp="", dbp="80") == "Please fill in all required fields"
    assert error("map", dbp="80") == "Please fill in all required fields"
    assert error("map", sbp="abc", dbp="80") == "Please enter numbers only"
    assert error("mgap", mgap_gcs="", mgap_age="40", mgap_sbp="120") == "Please fill in all required fields"
    assert error("mgap", mgap_gcs="12.5", mgap_age="40", mgap_sbp="120") == "Please enter whole numbers for score fields"
    # Range errors from calculator.py still reach the user unchanged
    assert error("pf", pao2="80", fio2="2") == "FiO2 must be between 0 and 1"


def test_every_card_reports_blank_form_readably(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    # Skip rendering: compiling the large template once per card would take ~30 s
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()
    for block in web.TEMPLATE.split('name="calc" value="')[1:]:
        card, body = block.split('"', 1)
        fields = re.findall(r'<input type="number"[^\n]*?name="(\w+)"', body.split("</form>")[0])
        results = client.post("/", data={"calc": card, **dict.fromkeys(fields, "")}).get_json()
        errors = [v for k, v in results.items() if k.endswith("_error")]
        assert set(errors) <= {"Please fill in all required fields"}, card
        assert errors or results, card


def test_aki_stage1_at_exact_threshold_rise():
    pytest.importorskip("flask")
    from app import _aki_interp
    # Every baseline from 0.7 to 3.6 mg/dL: a rise of exactly 0.3 is stage 1 or higher, 0.29 alone is not
    for tenths in range(7, 37):
        base, cur = tenths / 10, (tenths + 3) / 10
        assert "No AKI" not in _aki_interp(aki_creatinine_ratio(base, cur), base, cur, False)[0], base
    assert "stage 1" in _aki_interp(1.33, 0.9, 1.2, False)[0]
    assert "No AKI" in _aki_interp(1.32, 0.9, 1.19, False)[0]


def test_camicu_blank_feature4_is_not_negative(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def camicu(f1="yes", letters="3", rass="0", think=""):
        data = dict(calc="camicu", cam_f1=f1, cam_letters=letters, cam_rass=rass, cam_think=think)
        return client.post("/", data=data).get_json()

    # Features 1 and 2 present, RASS 0: the result hinges on Feature 4, so blank is an error
    assert "Feature 4 is needed" in camicu()["camicu_error"]
    assert "camicu" not in camicu()
    assert camicu(think="0")["camicu"] == "Negative"
    assert camicu(think="2")["camicu"] == "Positive"
    # Feature 4 cannot change these results, so blank stays allowed
    assert camicu(rass="-2")["camicu"] == "Positive"
    assert camicu(letters="2")["camicu"] == "Negative"
    assert camicu(f1="")["camicu"] == "Negative"


def test_aki_high_creatinine_needs_a_rise_for_stage3():
    pytest.importorskip("flask")
    from app import _aki_interp

    def stage(base, cur, rrt=False):
        return _aki_interp(aki_creatinine_ratio(base, cur), base, cur, rrt)[0]

    # Stable or falling creatinine >= 4.0 mg/dL (chronic kidney disease) is not AKI
    assert "No AKI" in stage(4.2, 4.2)
    assert "No AKI" in stage(4.0, 4.2)
    assert "No AKI" in stage(6.0, 4.5)
    # Reaching >= 4.0 with a rise of >= 0.3 or >= 1.5x is stage 3
    assert "stage 3" in stage(3.7, 4.0)
    assert "stage 3" in stage(2.5, 4.0)
    # RRT and >= 3x baseline are stage 3 regardless
    assert "stage 3" in stage(4.2, 4.2, rrt=True)
    assert "stage 3" in stage(1.0, 3.0)


def test_negative_aa_gradient_is_not_normal(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def aa(pao2, fio2, age=""):
        data = dict(calc="aa", aa_pao2=pao2, aa_paco2="40", aa_fio2=fio2, aa_age=age)
        return client.post("/", data=data).get_json()

    # PaO2 150 on "room air" exceeds alveolar PO2 (99.7): usually the wrong FiO2 was entered
    for age in ("", "60"):
        wrong = aa("150", "0.21", age)
        assert wrong["aa"] == -50.3
        assert "implausible" in wrong["aa_interp"] and wrong["aa_cls"] == "warn"
        assert "aar" not in wrong
    # Plausible gradients keep their interpretation and a/A ratio
    ok = aa("90", "0.21")
    assert ok["aa"] == 9.7 and ok["aa_cls"] == "normal" and ok["aar"] == 0.9


def test_pf_grades_follow_berlin_boundaries():
    pytest.importorskip("flask")
    from app import _pf_interp
    # Berlin: severe <= 100, moderate > 100 to <= 200, mild > 200 to <= 300
    assert _pf_interp(pf_ratio(60, 0.6))[0].startswith("Severe")
    assert _pf_interp(100.1)[0].startswith("Moderate")
    assert _pf_interp(pf_ratio(80, 0.4))[0].startswith("Moderate")
    assert _pf_interp(200.1)[0].startswith("Mild")
    assert _pf_interp(pf_ratio(90, 0.3))[0].startswith("Mild")
    assert _pf_interp(300.1)[0].startswith("Normal")


def test_swapped_blood_pressures_are_refused(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def bp_map(sbp, dbp):
        return client.post("/", data=dict(calc="map", sbp=sbp, dbp=dbp)).get_json()

    def curb(sbp, dbp):
        data = dict(calc="curb65", curb_bun="15", curb_rr="20", curb_sbp=sbp, curb_dbp=dbp, curb_age="50")
        return client.post("/", data=data).get_json()

    # 80/120 entered for 120/80 gave MAP 106.7 "Elevated" and a CURB-65 hypotension point
    assert "swapped" in bp_map("80", "120")["map_error"] and "map" not in bp_map("80", "120")
    assert "swapped" in curb("80", "120")["curb65_error"] and "curb65" not in curb("80", "120")
    # Correct order is unchanged; equal values stay allowed (non-pulsatile flow, e.g. LVAD or ECMO)
    assert bp_map("120", "80")["map"] == 93.3
    assert bp_map("70", "70")["map"] == 70.0
    assert curb("120", "80")["curb65"] == 0


def test_worsening_dysnatraemia_is_flagged():
    pytest.importorskip("flask")
    from app import _nar_interp
    # 125 to 118 and 150 to 157 over 24 h were both shown in green as "within usual limits"
    for start, end, word in ((125, 118, "hyponatraemia"), (150, 157, "hypernatraemia")):
        interp, cls = _nar_interp(sodium_correction_rate(start, end, 24), start)
        assert f"{word} is worsening" in interp and cls == "warn"
    assert _nar_interp(-12, 125)[1] == "crit" and _nar_interp(12, 150)[1] == "crit"
    # Correction towards normal and changes from a normal sodium keep their grading
    assert _nar_interp(6, 120)[1] == "normal" and _nar_interp(-8, 155)[1] == "normal"
    assert _nar_interp(-3, 140) == ("Sodium change within usual limits", "normal")


def test_lactate_clearance_considers_repeat_level(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def lc(initial, repeat):
        return client.post("/", data=dict(calc="lc", lc_initial=initial, lc_repeat=repeat)).get_json()

    # 10 to 8 was shown in green as adequate; 0.8 to 1.0 was shown in red as rising lactate
    high = lc("10", "8")
    assert high["lc"] == 20.0 and high["lc_cls"] == "warn" and "still ≥ 4" in high["lc_interp"]
    assert lc("0.8", "1.0")["lc"] == -25.0 and lc("0.8", "1.0")["lc_cls"] == "normal"
    assert lc("6", "2")["lc_cls"] == "normal"
    # Other results keep their grading
    assert lc("4", "3")["lc_cls"] == "normal" and "adequate clearance" in lc("4", "3")["lc_interp"]
    assert lc("4", "3.8")["lc_cls"] == "warn"
    assert lc("1.8", "2.5")["lc_cls"] == "crit" and lc("5", "7")["lc_cls"] == "crit"


def test_metabolic_compensation_needs_a_metabolic_disorder(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def comp(card, hco3, paco2=""):
        return client.post("/", data={"calc": card, f"{card}_hco3": hco3, f"{card}_paco2": paco2}).get_json()

    # A normal ABG (24 / 40) was called respiratory alkalosis by one card and respiratory acidosis by the other
    for paco2 in ("40", ""):
        assert "only to metabolic acidosis" in comp("wf", "24", paco2)["wf_interp"]
        assert "only to metabolic alkalosis" in comp("mac", "24", paco2)["mac_interp"]
    assert "applies only" in comp("wf", "22", "40")["wf_interp"]
    assert "applies only" in comp("mac", "26", "40")["mac_interp"]
    # Real metabolic disorders keep their expected range and interpretation
    assert comp("wf", "12", "26") == {"wf": "24.0–28.0", "wf_interp": "Appropriate respiratory compensation", "wf_cls": "normal"}
    assert "respiratory acidosis" in comp("wf", "21.9", "50")["wf_interp"]
    assert comp("mac", "40", "49")["mac_cls"] == "normal"
    assert "wf_interp" not in comp("wf", "12") and "mac_interp" not in comp("mac", "40")


def test_rsbi_low_rate_is_not_favourable(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def rsbi(rr, vt):
        return client.post("/", data=dict(calc="rsbi", rsbi_rr=rr, rsbi_vt=vt)).get_json()

    # Apnoea (index 0) and RR 4 (index 8) were both shown in green as "favourable for extubation"
    assert rsbi("0", "400")["rsbi_cls"] == "crit" and "No spontaneous breaths" in rsbi("0", "400")["rsbi_interp"]
    assert rsbi("4", "500")["rsbi"] == 8.0 and rsbi("4", "500")["rsbi_cls"] == "warn"
    # A failing index stays failing at a low rate, and normal rates keep their grading
    assert rsbi("7", "50")["rsbi_cls"] == "crit"
    assert rsbi("8", "500")["rsbi_cls"] == "normal" and rsbi("20", "400")["rsbi_cls"] == "normal"
    assert rsbi("30", "330")["rsbi_cls"] == "warn" and rsbi("35", "250")["rsbi_cls"] == "crit"


def test_ttkg_is_not_graded_in_dilute_urine(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def ttkg(uk, pk, uosm):
        return client.post("/", data=dict(calc="ttkg", ttkg_uk=uk, ttkg_pk=pk, ttkg_uosm=uosm, ttkg_posm="290")).get_json()

    # U_osm 150 with K 6.0 gave TTKG 9.7, shown in green as "appropriate renal K⁺ excretion"
    for uk, pk in (("30", "6.0"), ("5", "3.0"), ("30", "3.0"), ("20", "4.0")):
        dilute = ttkg(uk, pk, "150")
        assert "not valid" in dilute["ttkg_interp"] and dilute["ttkg_cls"] == "warn"
    assert ttkg("30", "6.0", "150")["ttkg"] == 9.7
    assert "not valid" in ttkg("30", "6.0", "290")["ttkg_interp"]
    # Concentrated urine keeps its grading
    assert ttkg("100", "6.0", "600")["ttkg_cls"] == "normal"
    assert ttkg("20", "6.0", "600")["ttkg_cls"] == "crit"
    assert ttkg("10", "3.0", "600")["ttkg_cls"] == "normal"


def test_infusate_that_worsens_dysnatraemia_is_flagged(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def am(na, inf_na):
        return client.post("/", data=dict(calc="am", am_na=na, am_inf_na=inf_na, am_weight="70", am_sex="male")).get_json()

    # 0.45% saline at Na 120 (-1.0 per litre) and 0.9% saline at Na 150 (+0.1) were both shown in green
    low, high = am("120", "77"), am("150", "154")
    assert low["am"] == -1.0 and low["am_cls"] == "warn" and "worsen hyponatraemia" in low["am_interp"]
    assert high["am"] == 0.1 and high["am_cls"] == "warn" and "worsen hypernatraemia" in high["am_interp"]
    assert am("150", "513")["am_cls"] == "crit"
    # Correction towards normal, changes from a normal sodium and no change keep their grading
    assert am("120", "154")["am_cls"] == "normal" and am("160", "0")["am_cls"] == "normal"
    assert am("120", "513")["am_cls"] == "crit"
    assert am("140", "77")["am_cls"] == "normal" and "worsen" not in am("140", "77")["am_interp"]
    assert "No expected change" in am("120", "120")["am_interp"]


def test_urine_output_is_staged_by_collection_period(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def uo(rate, hours):
        r = client.post("/", data=dict(calc="uo", uo_vol=str(rate * 100 * hours), uo_weight="100", uo_hours=str(hours))).get_json()
        return r["uo_interp"], r["uo_cls"]

    # 0.4 mL/kg/h over 14 h was only a warning naming both stage 1 and stage 2
    assert "stage 2" in uo(0.4, 14)[0] and uo(0.4, 14)[1] == "crit"
    assert "stage 1" in uo(0.4, 6)[0] and uo(0.4, 6)[1] == "warn"
    assert "too short" in uo(0.4, 2)[0] and uo(0.4, 2)[1] == "warn"
    # Below 0.3 is stage 3 only from 24 h, but stays red before that
    assert "stage 3" in uo(0.2, 24)[0] and "stage 2" in uo(0.2, 12)[0]
    assert "stage 1" in uo(0.2, 6)[0] and uo(0.2, 6)[1] == "crit"
    assert "too short" in uo(0, 2)[0] and uo(0, 2)[1] == "crit"
    assert "Anuria" in uo(0, 12)[0]
    assert "stage 2" in uo(0.4, 30)[0] and uo(0.5, 24)[1] == "normal"


def test_strongly_negative_osmolar_gap_is_not_normal(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def og(osm):
        return client.post("/", data=dict(calc="og", osm=osm, og_na="140", og_glucose="90", og_bun="14")).get_json()

    # Calculated osmolality is 290: a measured 240 (gap -50) was shown in green as "Normal"
    assert og("240")["og"] == -50.0
    assert "implausible" in og("240")["og_interp"] and og("240")["og_cls"] == "warn"
    # Mildly negative gaps are common, and the other grades are unchanged
    assert og("276")["og_cls"] == "normal" and og("285")["og_cls"] == "normal"
    assert og("299")["og_cls"] == "normal" and og("300")["og_cls"] == "warn" and og("310")["og_cls"] == "crit"


def test_deficit_cards_flag_the_opposite_sodium_disorder(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def deficit(card, na):
        r = client.post("/", data={"calc": card, f"{card}_na": na, f"{card}_weight": "70", f"{card}_sex": "male"}).get_json()
        return r[card], r[f"{card}_interp"], r[f"{card}_cls"]

    # Na 110 was green "No free water deficit" and Na 165 was green "No sodium deficit"
    assert deficit("fwd", "110")[0] == -9.0
    assert "hyponatraemia" in deficit("fwd", "110")[1] and deficit("fwd", "110")[2] == "crit"
    assert deficit("fwd", "134")[2] == "warn"
    assert "hypernatraemia" in deficit("nad", "165")[1] and deficit("nad", "165")[2] == "crit"
    assert deficit("nad", "146")[2] == "warn"
    # A normal sodium and the disorder each formula is meant for keep their grading
    assert deficit("fwd", "135")[2] == "normal" and deficit("nad", "145")[2] == "normal"
    assert deficit("fwd", "160")[2] == "crit" and deficit("fwd", "150")[2] == "warn"
    assert deficit("nad", "118")[2] == "crit" and deficit("nad", "128")[2] == "warn"


def test_short_qtc_is_not_normal(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def qtc(qt, sex="male"):
        # HR 60 makes RR 1 s, so QTc equals the QT entered
        return client.post("/", data=dict(calc="qtc", qtc_qt=qt, qtc_hr="60", qtc_sex=sex)).get_json()

    # QT 280 at HR 60 was shown in green as "normal"
    for sex in ("male", "female"):
        assert qtc("280", sex)["qtc"] == 280.0
        assert "short QTc" in qtc("280", sex)["qtc_interp"] and qtc("280", sex)["qtc_cls"] == "warn"
    assert qtc("349")["qtc_cls"] == "warn" and qtc("350")["qtc_cls"] == "normal"
    # The upper limits are unchanged
    assert qtc("450")["qtc_cls"] == "normal" and qtc("451")["qtc_cls"] == "warn"
    assert qtc("470", "female")["qtc_cls"] == "normal" and qtc("501")["qtc_cls"] == "crit"


def test_delta_ratio_is_not_graded_without_acidosis(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def dr(na, cl, hco3):
        return client.post("/", data=dict(calc="dr", dr_na=na, dr_cl=cl, dr_hco3=hco3)).get_json()

    # Near-normal results were graded: AG 12 as hyperchloraemic acidosis, AG 15 (in red) as metabolic alkalosis
    for cl, ratio in (("105", 0.0), ("104", 1.0), ("102", 3.0)):
        near = dr("140", cl, "23")
        assert near["dr"] == ratio
        assert "not meaningful" in near["dr_interp"] and near["dr_cls"] == "warn"
    # A clearly raised gap with a near-normal bicarbonate is a real mixed disorder and stays graded
    assert "metabolic alkalosis" in dr("140", "92", "23")["dr_interp"] and dr("140", "92", "23")["dr_cls"] == "crit"
    # Low bicarbonate keeps its grading, whatever the gap
    assert "hyperchloraemic" in dr("140", "112", "16")["dr_interp"]
    assert dr("138", "98", "10")["dr_cls"] == "normal"
    assert "mixed" in dr("140", "110", "12")["dr_interp"]


def test_rox_bradypnoea_is_not_low_risk(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def rox(rr, spo2="92", fio2="0.8"):
        return client.post("/", data=dict(calc="rox", rox_spo2=spo2, rox_fio2=fio2, rox_rr=rr)).get_json()

    # RR 4 gave ROX 28.75, shown in green as "low risk of HFNC failure"
    for rr in ("4", "7"):
        assert "bradypnoea" in rox(rr)["rox_interp"] and rox(rr)["rox_cls"] == "crit"
    assert rox("4")["rox"] == 28.75
    # Grading at RR >= 8 is unchanged
    assert rox("8")["rox_cls"] == "normal" and rox("20")["rox_cls"] == "normal"
    assert rox("28")["rox_cls"] == "warn"
    assert "high risk" in rox("32")["rox_interp"] and rox("32")["rox_cls"] == "crit"


def test_high_plateau_is_not_lung_protective(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def dp(pplat, peep):
        return client.post("/", data=dict(calc="dp", dp_pplat=pplat, dp_peep=peep)).get_json()

    # Pplat 35 with PEEP 22 (difference 13) was shown in green as "within lung-protective target"
    high = dp("35", "22")
    assert high["dp"] == 13.0 and high["dp_cls"] == "warn" and "plateau pressure > 30" in high["dp_interp"]
    # A plateau of exactly 30 is within the limit, and the driving pressure grades are unchanged
    assert dp("30", "16")["dp_cls"] == "normal" and dp("25", "12")["dp_cls"] == "normal"
    assert dp("25", "10")["dp_cls"] == "crit" and dp("40", "20")["dp_cls"] == "crit"


def test_normal_pvr_does_not_hide_pulmonary_hypertension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def pvr(mpap, pawp, co="5"):
        return client.post("/", data=dict(calc="pvr", pvr_mpap=mpap, pvr_pawp=pawp, pvr_co=co)).get_json()

    # mPAP 40 with PAWP 35 (PVR 1.0) was shown in green as "normal"
    post = pvr("40", "35")
    assert post["pvr"] == 1.0 and post["pvr_cls"] == "warn" and "post-capillary" in post["pvr_interp"]
    assert "unclassified" in pvr("25", "15")["pvr_interp"] and pvr("25", "15")["pvr_cls"] == "warn"
    # mPAP of exactly 20 is not pulmonary hypertension, and grades above 2 WU are unchanged
    assert pvr("20", "10")["pvr_cls"] == "normal" and pvr("18", "10")["pvr_cls"] == "normal"
    assert pvr("25", "12")["pvr_cls"] == "warn" and "2–3 WU" in pvr("25", "12")["pvr_interp"]
    assert pvr("40", "12", "4")["pvr_cls"] == "crit"


def test_shock_index_does_not_hide_hypotension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def si(hr, sbp):
        return client.post("/", data=dict(calc="si", si_hr=hr, si_sbp=sbp)).get_json()

    # HR 40 with SBP 70 (index 0.57) was shown in green as "Normal"
    slow = si("40", "70")
    assert slow["si"] == 0.57 and slow["si_cls"] == "crit" and "SBP < 90" in slow["si_interp"]
    assert si("85", "89")["si_cls"] == "crit"
    # An SBP of 90 or more keeps its grading, and so does an index above 1.0
    assert si("54", "90")["si_cls"] == "normal" and si("72", "120")["si_cls"] == "normal"
    assert si("50", "120")["si_cls"] == "warn" and si("90", "100")["si_cls"] == "warn"
    assert "> 1.0" in si("130", "80")["si_interp"] and si("130", "80")["si_cls"] == "crit"


def test_normal_svr_does_not_hide_hypotension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def svr(map_mmhg, cvp, co):
        return client.post("/", data=dict(calc="svr", svr_map=map_mmhg, svr_cvp=cvp, svr_co=co)).get_json()

    # MAP 50 with CVP 10 and CO 4 (SVR 800) was shown in green as "normal"
    low = svr("50", "10", "4")
    assert low["svr"] == 800 and low["svr_cls"] == "crit" and "MAP < 65" in low["svr_interp"]
    # A MAP of 65 or more keeps its grading, and so does a resistance outside the normal range
    assert svr("65", "5", "5")["svr_cls"] == "normal" and svr("85", "8", "6.5")["svr_cls"] == "normal"
    assert "low; vasodilatory" in svr("50", "10", "8")["svr_interp"]
    assert "high; vasoconstriction" in svr("60", "15", "2")["svr_interp"]


def test_normal_o2er_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def o2er(sao2, svo2):
        return client.post("/", data=dict(calc="o2er", o2er_sao2=sao2, o2er_svo2=svo2)).get_json()

    # SaO2 70 with SvO2 52 (25.7%) was shown in green as "normal O2 extraction"
    low = o2er("70", "52")
    assert low["o2er"] == 25.7 and low["o2er_cls"] == "warn" and "SaO₂ < 90%" in low["o2er_interp"]
    # An SaO2 of 90 or more keeps its grading, and so does a ratio outside 20-30%
    assert o2er("90", "68")["o2er_cls"] == "normal" and o2er("98", "73")["o2er_cls"] == "normal"
    assert "low extraction" in o2er("80", "70")["o2er_interp"]
    assert "increased extraction" in o2er("80", "52")["o2er_interp"]
    assert o2er("80", "40")["o2er_cls"] == "crit"


def test_adequate_cpo_does_not_hide_hypotension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def cpo(map_mmhg, co):
        return client.post("/", data=dict(calc="cpo", cpo_map=map_mmhg, cpo_co=co)).get_json()

    # MAP 50 with CO 8 (0.89 W) was shown in green as "adequate cardiac power"
    low = cpo("50", "8")
    assert low["cpo"] == 0.89 and low["cpo_cls"] == "crit" and "MAP < 65" in low["cpo_interp"]
    # A MAP of 65 or more keeps its grading, and so does a power below 0.8 W
    assert cpo("65", "6")["cpo_cls"] == "normal" and cpo("90", "5")["cpo_cls"] == "normal"
    assert "reduced cardiac power" in cpo("60", "5")["cpo_interp"]
    assert "critically low" in cpo("60", "3")["cpo_interp"]


def test_normal_stroke_volume_does_not_hide_low_output(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def sv(co, hr):
        return client.post("/", data=dict(calc="sv", sv_co=co, sv_hr=hr)).get_json()

    # CO 2.5 at HR 30 (83.3 mL) was shown in green as "normal stroke volume"
    low = sv("2.5", "30")
    assert low["sv"] == 83.3 and low["sv_cls"] == "warn" and "cardiac output < 4" in low["sv_interp"]
    # An output of 4 L/min or more keeps its grading, and so does a volume outside 60-100 mL
    assert sv("4", "50")["sv_cls"] == "normal" and sv("5", "70")["sv_cls"] == "normal"
    assert "severely reduced" in sv("3", "120")["sv_interp"]
    assert "reduced stroke volume" in sv("3", "60")["sv_interp"]
    assert "high stroke volume" in sv("3.5", "30")["sv_interp"]


def test_low_oxygenation_index_does_not_hide_severe_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def oi(fio2, mawp, pao2):
        return client.post("/", data=dict(calc="oi", oi_fio2=fio2, oi_mawp=mawp, oi_pao2=pao2)).get_json()

    # PaO2 50 on FiO2 1.0 with MAWP 5 (OI 10) was shown in green as "mild hypoxaemia"
    low = oi("1.0", "5", "50")
    assert low["oi"] == 10.0 and low["oi_cls"] == "crit" and "P/F ≤ 100" in low["oi_interp"]
    assert oi("0.6", "10", "60")["oi_cls"] == "crit"
    # A P/F above 100 keeps its grading, and so does an index of 15 or more
    assert oi("0.6", "10", "61")["oi_cls"] == "normal" and oi("0.4", "10", "100")["oi_cls"] == "normal"
    assert "moderate" in oi("1.0", "10", "60")["oi_interp"]
    assert "> 25" in oi("1.0", "20", "60")["oi_interp"]


def test_high_sf_ratio_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def sf(spo2, fio2):
        return client.post("/", data=dict(calc="sf", sf_spo2=spo2, sf_fio2=fio2)).get_json()

    # SpO2 80 on room air (S/F 381) was shown in green as "P/F > 300"
    low = sf("80", "0.21")
    assert low["sf"] == 381.0 and low["sf_cls"] == "warn" and "SpO₂ < 90%" in low["sf_interp"]
    assert sf("89", "0.21")["sf_cls"] == "warn"
    # An SpO2 of 90 or more keeps its grading, and so does a ratio of 315 or less
    assert sf("90", "0.21")["sf_cls"] == "normal" and sf("96", "0.21")["sf_cls"] == "normal"
    assert "236–315" in sf("88", "0.3")["sf_interp"]
    assert sf("85", "0.5")["sf_cls"] == "crit"


def test_normal_aa_gradient_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def aa(pao2, paco2, fio2="0.21", age=""):
        data = dict(calc="aa", aa_pao2=pao2, aa_paco2=paco2, aa_fio2=fio2, aa_age=age)
        return client.post("/", data=data).get_json()

    # PaO2 50 with PaCO2 75 on room air (gradient 6.0) was shown in green as "Normal"
    low = aa("50", "75")
    assert low["aa"] == 6.0 and low["aa_cls"] == "crit" and "hypoventilation" in low["aa_interp"]
    # Without a raised PaCO2 the inspired oxygen must be low, so the FiO2 entry is questioned
    thin = aa("45", "40", "0.14")
    assert thin["aa_cls"] == "crit" and "check the FiO₂" in thin["aa_interp"]
    # A PaO2 of 60 or more keeps its grading, and so does a raised gradient
    assert aa("60", "65")["aa_cls"] == "normal" and aa("90", "40")["aa_cls"] == "normal"
    assert aa("50", "60")["aa_cls"] == "warn" and "Elevated" in aa("50", "60")["aa_interp"]


def test_low_osi_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def osi(fio2, mawp, spo2):
        return client.post("/", data=dict(calc="osi", osi_fio2=fio2, osi_mawp=mawp, osi_spo2=spo2)).get_json()

    # SpO2 75 on FiO2 0.6 with MAWP 6 (OSI 4.8) was shown in green as "below PARDS threshold"
    low = osi("0.6", "6", "75")
    assert low["osi"] == 4.8 and low["osi_cls"] == "warn" and "SpO₂ < 90%" in low["osi_interp"]
    assert osi("0.4", "10", "89")["osi_cls"] == "warn"
    # An SpO2 of 90 or more keeps its grading, and so does an index of 5 or more
    assert osi("0.4", "10", "90")["osi_cls"] == "normal" and osi("0.3", "8", "96")["osi_cls"] == "normal"
    assert "mild PARDS" in osi("0.6", "8", "85")["osi_interp"]
    assert osi("1.0", "20", "80")["osi_cls"] == "crit"


def test_normal_do2_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def do2(co, sao2, hb="12", pao2="60"):
        return client.post("/", data=dict(calc="do2", do2_co=co, do2_hb=hb, do2_sao2=sao2, do2_pao2=pao2)).get_json()

    # SaO2 70 with Hb 12 and CO 8 (912 mL/min) was shown in green as "normal resting O2 delivery"
    low = do2("8", "70", pao2="38")
    assert low["do2"] == 912.0 and low["do2_cls"] == "warn" and "SaO₂ < 90%" in low["do2_interp"]
    # An SaO2 of 90 or more keeps its grading, and so does a delivery below 900 mL/min
    assert do2("8", "90")["do2_cls"] == "normal" and do2("5", "98", "15", "100")["do2_cls"] == "normal"
    assert "reduced O₂ delivery" in do2("6", "80")["do2_interp"]
    assert do2("4", "80")["do2_cls"] == "crit"


def test_card_finder_can_search_every_card():
    pytest.importorskip("flask")
    from app import app
    page = app.test_client().get("/").get_data(as_text=True)
    # The box starts hidden, since it does nothing until its script runs
    assert '<div class="finder" id="finder" hidden>' in page
    assert 'id="find"' in page and 'id="find_count"' in page
    # The script reads the title and formula of each card: one without either would stop it for all cards
    cards = page.split('<div class="card">')[1:]
    assert len(cards) > 100
    assert [c[:80] for c in cards if "<h2>" not in c or '<div class="formula">' not in c] == []


def test_normal_cao2_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def cao2(hb, sao2, pao2="60"):
        return client.post("/", data=dict(calc="cao2", cao2_hb=hb, cao2_sao2=sao2, cao2_pao2=pao2)).get_json()

    # SaO2 75 with Hb 18 (18.2 mL/dL) was shown in green as "normal"
    low = cao2("18", "75", "40")
    assert low["cao2"] == 18.2 and low["cao2_cls"] == "warn" and "SaO₂ < 90%" in low["cao2_interp"]
    # An SaO2 of 90 or more keeps its grading, and so does a content below 16 mL/dL
    assert cao2("15", "90")["cao2_cls"] == "normal" and cao2("15", "98", "100")["cao2_cls"] == "normal"
    assert "reduced O₂ content" in cao2("14", "80")["cao2_interp"]
    assert cao2("8", "80")["cao2_cls"] == "crit"


def test_normal_ventilatory_ratio_does_not_hide_hypercapnia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def vr(ve, paco2, pbw="70"):
        return client.post("/", data=dict(calc="vr", vr_ve=ve, vr_paco2=paco2, vr_pbw=pbw)).get_json()

    # PaCO2 80 with VE 4 L/min (1.22) was shown in green as "near-normal ventilatory efficiency"
    low = vr("4", "80")
    assert low["vr"] == 1.22 and low["vr_cls"] == "warn" and "PaCO₂ > 45" in low["vr_interp"]
    # A PaCO2 of 45 or less keeps its grading, and so does a ratio above 1.5
    assert vr("7", "45")["vr_cls"] == "normal" and vr("7", "38")["vr_cls"] == "normal"
    assert "increased dead space" in vr("9", "50")["vr_interp"]
    assert vr("12", "60")["vr_cls"] == "crit"


def test_mild_gcs_pupils_score_does_not_hide_unreactive_pupils(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def gcsp(gcs, pupils):
        return client.post("/", data=dict(calc="gcsp", gcsp_gcs=gcs, gcsp_pupils=pupils)).get_json()

    # GCS 14 with one fixed pupil (13) was shown in green as "mild"
    low = gcsp("14", "1")
    assert low["gcsp"] == 13 and low["gcsp_cls"] == "warn" and "one pupil unreactive" in low["gcsp_interp"]
    assert gcsp("15", "2")["gcsp_cls"] == "warn" and "both pupils" in gcsp("15", "2")["gcsp_interp"]
    # Reactive pupils keep their grading, and so does a score of 12 or less
    assert gcsp("13", "0")["gcsp_cls"] == "normal" and gcsp("15", "0")["gcsp_cls"] == "normal"
    assert gcsp("13", "1")["gcsp_cls"] == "warn" and "moderate" in gcsp("13", "1")["gcsp_interp"]
    assert gcsp("9", "1")["gcsp_cls"] == "crit"


def test_normal_arterial_alveolar_ratio_does_not_hide_hypoxaemia(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def aar(pao2, paco2, fio2="0.21"):
        return client.post("/", data=dict(calc="aa", aa_pao2=pao2, aa_paco2=paco2, aa_fio2=fio2)).get_json()

    # PaO2 50 with PaCO2 75 on room air (0.89) was shown in green as "normal"
    low = aar("50", "75")
    assert low["aar"] == 0.89 and low["aar_cls"] == "crit" and "hypoventilation" in low["aar_interp"]
    # Without hypercapnia the cause is a low inspired O2
    assert "low inspired O₂" in aar("50", "30", "0.13")["aar_interp"]
    # A PaO2 of 60 or more keeps its grading, and so does a ratio below 0.75
    assert aar("90", "40")["aar_cls"] == "normal" and aar("60", "65")["aar_cls"] == "normal"
    assert aar("50", "40")["aar_cls"] == "warn" and aar("50", "40", "1.0")["aar_cls"] == "crit"


def test_low_risk_trauma_scores_do_not_hide_hypotension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def score(card, gcs, age, sbp):
        data = {"calc": card, f"{card}_gcs": gcs, f"{card}_age": age, f"{card}_sbp": sbp}
        return client.post("/", data=data).get_json()

    # GCS 15, blunt, age 30: MGAP 24 at SBP 50 and GAP 22 at SBP 80 were shown in green as "low risk"
    for card, sbp, total in (("mgap", "50", 24), ("gap", "80", 22)):
        low = score(card, "15", "30", sbp)
        assert low[card] == total and low[f"{card}_cls"] == "crit" and "SBP < 90" in low[f"{card}_interp"]
        assert score(card, "15", "30", "89")[f"{card}_cls"] == "crit"
        # An SBP of 90 or more keeps its grading, and so do the higher-risk ranges
        assert score(card, "15", "30", "90")[f"{card}_cls"] == "normal"
        assert score(card, "15", "30", "130")[f"{card}_cls"] == "normal"
    assert "intermediate" in score("mgap", "10", "30", "80")["mgap_interp"]
    assert "moderate" in score("gap", "11", "30", "80")["gap_interp"]


def test_low_curb65_does_not_hide_hypotension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def curb(sbp, dbp, age="40", rr="20"):
        data = dict(calc="curb65", curb_bun="15", curb_rr=rr, curb_sbp=sbp, curb_dbp=dbp, curb_age=age)
        return client.post("/", data=data).get_json()

    # Age 40 with BP 70/40 (score 1) was shown in green as "may be suitable for outpatient care"
    low = curb("70", "40")
    assert low["curb65"] == 1 and low["curb65_cls"] == "crit" and "SBP < 90" in low["curb65_interp"]
    assert curb("89", "65")["curb65_cls"] == "crit"
    # An SBP of 90 or more keeps its grading, and so does a score of 2 or more
    assert curb("90", "65")["curb65_cls"] == "normal" and curb("120", "80")["curb65_cls"] == "normal"
    assert "intermediate" in curb("80", "50", age="70")["curb65_interp"]
    assert "severe" in curb("80", "50", age="70", rr="32")["curb65_interp"]


def test_severe_corrected_sodium_is_critical(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def cna(na, glucose="100"):
        return client.post("/", data=dict(calc="cna", cna_na=na, cna_glucose=glucose)).get_json()

    # 108 and 175 were shown in yellow, the same as 134 and 146
    assert cna("108")["cna_cls"] == "crit" and "severe true hyponatraemia" in cna("108")["cna_interp"]
    assert cna("175")["cna_cls"] == "crit" and "severe hypernatraemia" in cna("175")["cna_interp"]
    # The corrected value is graded, not the measured one: Na 155 with glucose 600 is 163
    assert cna("155", "600")["cna"] == 163.0 and cna("155", "600")["cna_cls"] == "crit"
    assert cna("115", "600")["cna_cls"] == "warn"
    # Milder values keep their grading
    assert cna("120")["cna_cls"] == "warn" and cna("160")["cna_cls"] == "warn"
    assert cna("135")["cna_cls"] == "normal" and cna("145")["cna_cls"] == "normal"


def test_severe_corrected_calcium_is_critical(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def ca(calcium, albumin="4.0"):
        return client.post("/", data=dict(calc="ca", calcium=calcium, ca_albumin=albumin)).get_json()

    # 5.5 and 16 were shown in yellow, the same as 8.4 and 10.6
    assert ca("5.5")["ca_cls"] == "crit" and "severe hypocalcaemia" in ca("5.5")["ca_interp"]
    assert ca("16")["ca_cls"] == "crit" and "severe hypercalcaemia" in ca("16")["ca_interp"]
    # The corrected value is graded, not the measured one: 7.0 with albumin 2.0 is 8.6, 13 is 14.6
    assert ca("7.0", "2.0")["ca"] == 8.6 and ca("7.0", "2.0")["ca_cls"] == "normal"
    assert ca("13", "2.0")["ca"] == 14.6 and ca("13", "2.0")["ca_cls"] == "crit"
    # Milder values keep their grading
    assert ca("7.6")["ca_cls"] == "warn" and ca("14")["ca_cls"] == "warn"
    assert ca("8.5")["ca_cls"] == "normal" and ca("10.5")["ca_cls"] == "normal"


def test_low_aims65_does_not_hide_hypotension(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def aims(sbp, age="40", albumin="4.0"):
        data = dict(calc="aims65", aims_alb=albumin, aims_inr="1.0", aims_sbp=sbp, aims_age=age)
        return client.post("/", data=data).get_json()

    # Age 40 with SBP 60 (score 1) was shown in green as "low risk"
    low = aims("60")
    assert low["aims65"] == 1 and low["aims65_cls"] == "crit" and "SBP < 90" in low["aims65_interp"]
    assert aims("89")["aims65_cls"] == "crit"
    # An SBP of 90 or more keeps its grading, and so does a score of 2 or more
    assert aims("90")["aims65_cls"] == "normal" and aims("120")["aims65_cls"] == "normal"
    assert aims("80", age="70")["aims65_cls"] == "warn"
    assert "urgent endoscopy" in aims("80", age="70", albumin="2.5")["aims65_interp"]


def test_low_hacor_does_not_hide_bradypnoea(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def hacor(rr, gcs="15"):
        data = dict(calc="hacor", hacor_hr="90", hacor_ph="7.36", hacor_gcs=gcs, hacor_pao2="110",
                    hacor_fio2="0.5", hacor_rr=rr)
        return client.post("/", data=data).get_json()

    # RR 4 (score 0) was shown in green as "low risk of NIV failure"
    low = hacor("4")
    assert low["hacor"] == 0 and low["hacor_cls"] == "crit" and "RR < 8" in low["hacor_interp"]
    assert hacor("7")["hacor_cls"] == "crit"
    # A rate of 8 or more keeps its grading, and so does a score above 5
    assert hacor("8")["hacor_cls"] == "normal" and hacor("24")["hacor_cls"] == "normal"
    assert "high risk" in hacor("4", gcs="8")["hacor_interp"]


def test_severe_hypertension_map_is_critical(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def mean(sbp, dbp):
        return client.post("/", data=dict(calc="map", sbp=sbp, dbp=dbp)).get_json()

    # 240/150 (MAP 180) was shown in yellow, the same as 101
    high = mean("240", "150")
    assert high["map"] == 180.0 and high["map_cls"] == "crit" and "severe hypertension" in high["map_interp"]
    assert mean("180", "120")["map"] == 140.0 and mean("180", "120")["map_cls"] == "crit"
    # Other values keep their grading
    assert mean("179", "120")["map_cls"] == "warn" and mean("141", "81")["map_cls"] == "warn"
    assert mean("140", "80")["map_cls"] == "normal" and mean("90", "50")["map_cls"] == "crit"


def test_consistent_abg_does_not_hide_abnormal_ph(monkeypatch):
    pytest.importorskip("flask")
    import app as web
    monkeypatch.setattr(web, "render_template_string", lambda _, results, **kw: results)
    client = web.app.test_client()

    def hh(paco2, hco3, ph=""):
        return client.post("/", data=dict(calc="hh", hh_paco2=paco2, hh_hco3=hco3, hh_ph=ph)).get_json()

    # PaCO2 80 with HCO3 10 (pH 6.72) was shown in green, with or without the measured pH
    for ph in ("", "6.72"):
        low = hh("80", "10", ph)
        assert low["hh"] == 192.0 and low["hh_cls"] == "crit" and "severe acidaemia" in low["hh_interp"]
    assert hh("20", "24", "7.70")["hh_cls"] == "crit" and "severe alkalaemia" in hh("20", "24")["hh_interp"]
    # Milder changes are a warning, and a normal pH keeps its grading
    assert hh("60", "26")["hh_cls"] == "warn" and hh("30", "24", "7.52")["hh_cls"] == "warn"
    assert hh("40", "24")["hh_cls"] == "normal" and hh("40", "24", "7.40")["hh_cls"] == "normal"
    # Values that do not agree are still reported as inconsistent
    assert "Inconsistent" in hh("80", "10", "7.40")["hh_interp"] and hh("80", "10", "7.40")["hh_cls"] == "crit"
