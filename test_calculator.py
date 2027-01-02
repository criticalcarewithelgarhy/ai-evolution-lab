"""
Regression tests — clinical correctness is the selection pressure.
Known inputs must always produce known outputs.
A generation that breaks any test is rejected entirely.
"""

import pytest
from calculator import (
    padua_score, PADUA_ITEMS, improve_vte_score, IMPROVE_VTE_ITEMS,
    four_ts_hit, isth_dic_score, plasmic_score, reticulocyte_production_index, mentzer_index,
    absolute_neutrophil_count, corrected_count_increment, khorana_score, heart_score, timi_ua_nstemi, timi_stemi,
    sgarbossa, smith_modified_sgarbossa, smith_sgarbossa_positive, revised_cardiac_risk_index, stop_bang,
    ariscat_score, apfel_score, surgical_apgar_score, aldrete_score, simplified_pesi, revised_geneva,
    bova_score, hestia_criteria, HESTIA_ITEMS,
    sofa_score,
    news2,
    ranson_criteria,
    glasgow_imrie,
    sirs_criteria,
    bisap,
    rockall_pre_endoscopy,
    aims65,
    glasgow_blatchford,
    lille_model,
    maddrey_discriminant_function,
    apri_score,
    fib4_index,
    stroke_volume_index,
    cardiac_index,
    cardiac_power_output,
    pulmonary_vascular_resistance,
    systemic_vascular_resistance,
    pulse_pressure_variation,
    oxygen_consumption,
    oxygen_extraction_ratio,
    oxygen_delivery,
    arterial_oxygen_content,
    has_bled,
    meld_na,
    child_pugh,
    fena,
    feurea,
    urine_anion_gap,
    lights_criteria,
    saag,
    ttkg,
    adrogue_madias,
    qtc_fridericia,
    dead_space_fraction,
    perc_rule,
    bicarbonate_deficit,
    static_compliance,
    mechanical_power,
    cerebral_perfusion_pressure,
    sodium_deficit,
    mean_arterial_pressure,
    pf_ratio,
    anion_gap,
    creatinine_clearance,
    glasgow_coma_scale,
    curb65,
    ideal_body_weight,
    oxygenation_index,
    corrected_sodium,
    corrected_calcium,
    serum_osmolality,
    qsofa,
    shock_index,
    aa_gradient,
    winters_formula,
    delta_ratio,
    free_water_deficit,
    rsbi,
    driving_pressure,
    rox_index,
    qtc_bazett,
    osmolal_gap,
    body_surface_area,
    parkland_formula,
    albumin_corrected_anion_gap,
    egfr_ckd_epi_2021,
    wells_pe,
    cha2ds2_vasc,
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


def test_gcs_max():
    assert glasgow_coma_scale(4, 5, 6) == 15


def test_gcs_min():
    assert glasgow_coma_scale(1, 1, 1) == 3


def test_gcs_typical_coma():
    # E2V2M4 = 8, severe TBI threshold
    assert glasgow_coma_scale(2, 2, 4) == 8


def test_gcs_bad_eye():
    with pytest.raises(ValueError):
        glasgow_coma_scale(5, 5, 6)


def test_gcs_bad_motor():
    with pytest.raises(ValueError):
        glasgow_coma_scale(4, 5, 7)


def test_curb65_zero():
    # No risk factors → 0
    assert curb65(0, 0, 18, 120, 80, 50) == 0


def test_curb65_max():
    # All five criteria met → 5
    assert curb65(1, 1, 32, 85, 55, 70) == 5


def test_curb65_resp_threshold():
    # Resp rate exactly 30 scores a point
    assert curb65(0, 0, 30, 120, 80, 50) == 1


def test_curb65_age_threshold():
    # Age exactly 65 scores a point
    assert curb65(0, 0, 18, 120, 80, 65) == 1


def test_curb65_bp_criterion():
    # SBP < 90 triggers BP criterion
    assert curb65(0, 0, 18, 89, 80, 50) == 1


def test_corrected_na_normal_glucose():
    # At glucose 100, no correction needed
    assert corrected_sodium(135, 100) == 135.0


def test_corrected_na_hyperglycemia():
    # glucose 300 → (300-100)/100 = 2.0 → 1.6 * 2.0 = 3.2 → 140 + 3.2 = 143.2
    assert corrected_sodium(140, 300) == 143.2


def test_corrected_na_severe():
    # glucose 600 → (600-100)/100 = 5.0 → 1.6 * 5.0 = 8.0 → 130 + 8.0 = 138.0
    assert corrected_sodium(130, 600) == 138.0


def test_corrected_na_negative_glucose():
    with pytest.raises(ValueError):
        corrected_sodium(135, -1)


def test_corrected_ca_normal_albumin():
    # Albumin 4.0 → no correction
    assert corrected_calcium(9.5, 4.0) == 9.5


def test_corrected_ca_hypoalbuminaemia():
    # Ca 7.6, albumin 2.0 → 7.6 + 0.8 × 2.0 = 9.2
    assert corrected_calcium(7.6, 2.0) == 9.2


def test_corrected_ca_high_albumin():
    # Ca 10.0, albumin 5.0 → 10.0 − 0.8 = 9.2
    assert corrected_calcium(10.0, 5.0) == 9.2


def test_corrected_ca_negative_albumin():
    with pytest.raises(ValueError):
        corrected_calcium(9.0, -1)


def test_osm_normal():
    # Na 140, glucose 90, BUN 14 → 280 + 5 + 5 = 290
    assert serum_osmolality(140, 90, 14) == 290.0


def test_osm_hyperglycaemia():
    # Na 130, glucose 900, BUN 28 → 260 + 50 + 10 = 320
    assert serum_osmolality(130, 900, 28) == 320.0


def test_osm_negative_input():
    with pytest.raises(ValueError):
        serum_osmolality(140, -5, 14)


def test_qsofa_zero():
    assert qsofa(16, 120, 0) == 0


def test_qsofa_max():
    assert qsofa(24, 90, 1) == 3


def test_qsofa_thresholds():
    # RR exactly 22 and SBP exactly 100 each score a point
    assert qsofa(22, 100, 0) == 2


def test_qsofa_negative_input():
    with pytest.raises(ValueError):
        qsofa(-1, 120, 0)


def test_shock_index_normal():
    # HR 70, SBP 120 → 0.583 → 0.58
    assert shock_index(70, 120) == 0.58


def test_shock_index_shock():
    # HR 120, SBP 80 → 1.5
    assert shock_index(120, 80) == 1.5


def test_shock_index_zero_sbp():
    with pytest.raises(ValueError):
        shock_index(80, 0)


def test_shock_index_negative_hr():
    with pytest.raises(ValueError):
        shock_index(-1, 120)


def test_aa_gradient_room_air():
    # FiO2 0.21: PAO2 = 0.21×713 − 40/0.8 = 149.73 − 50 = 99.73; minus PaO2 90 → 9.7
    assert aa_gradient(90, 40, 0.21) == 9.7


def test_aa_gradient_high_fio2():
    # FiO2 1.0: PAO2 = 713 − 50 = 663; minus PaO2 100 → 563.0
    assert aa_gradient(100, 40, 1.0) == 563.0


def test_aa_gradient_altitude():
    # Patm 630: PAO2 = 0.21×583 − 40/0.8 = 122.43 − 50 = 72.43; minus 60 → 12.4
    assert aa_gradient(60, 40, 0.21, patm=630) == 12.4


def test_aa_gradient_bad_fio2():
    with pytest.raises(ValueError):
        aa_gradient(90, 40, 0)


def test_winters_typical():
    # HCO3 12 → 1.5×12 + 8 = 26.0
    assert winters_formula(12) == 26.0


def test_winters_severe():
    # HCO3 5 → 7.5 + 8 = 15.5
    assert winters_formula(5) == 15.5


def test_winters_negative():
    with pytest.raises(ValueError):
        winters_formula(-1)


def test_delta_ratio_pure_hagma():
    # Na 140, Cl 100, HCO3 12 → AG 28; (28−12)/(24−12) = 1.33
    assert delta_ratio(140, 100, 12) == 1.33


def test_delta_ratio_mixed_nagma():
    # Na 140, Cl 110, HCO3 12 → AG 18; 6/12 = 0.5
    assert delta_ratio(140, 110, 12) == 0.5


def test_delta_ratio_metabolic_alkalosis():
    # Na 140, Cl 90, HCO3 18 → AG 32; 20/6 = 3.33
    assert delta_ratio(140, 90, 18) == 3.33


def test_delta_ratio_bad_hco3():
    with pytest.raises(ValueError):
        delta_ratio(140, 100, 24)


def test_fwd_male():
    # 70 kg male, Na 160: 42 × (160/140 − 1) = 6.0
    assert free_water_deficit(160, 70, "male") == 6.0


def test_fwd_elderly_female():
    # 60 kg female ≥65, Na 154: 27 × 0.1 = 2.7
    assert free_water_deficit(154, 60, "female", age=80) == 2.7


def test_fwd_normal_sodium():
    assert free_water_deficit(140, 70, "male") == 0.0


def test_fwd_bad_weight():
    with pytest.raises(ValueError):
        free_water_deficit(150, 0, "male")


def test_ibw_male():
    # 175 cm male: 50 + 0.91 × 22.6 = 70.566 → 70.6
    assert ideal_body_weight(175, "male") == 70.6


def test_ibw_female():
    # 160 cm female: 45.5 + 0.91 × 7.6 = 52.416 → 52.4
    assert ideal_body_weight(160, "female") == 52.4


def test_ibw_bad_height():
    with pytest.raises(ValueError):
        ideal_body_weight(0, "male")


def test_rsbi_typical():
    # RR 25, VT 500 mL: 25 / 0.5 = 50.0
    assert rsbi(25, 500) == 50.0


def test_rsbi_failure_range():
    # RR 35, VT 250 mL: 35 / 0.25 = 140.0
    assert rsbi(35, 250) == 140.0


def test_rsbi_bad_volume():
    with pytest.raises(ValueError):
        rsbi(20, 0)


def test_oi_typical():
    # FiO2 0.6, MAP 15, PaO2 90: 0.6 × 15 × 100 / 90 = 10.0
    assert oxygenation_index(0.6, 15, 90) == 10.0


def test_oi_severe():
    # FiO2 1.0, MAP 25, PaO2 60: 2500 / 60 = 41.67 → 41.7
    assert oxygenation_index(1.0, 25, 60) == 41.7


def test_oi_bad_pao2():
    with pytest.raises(ValueError):
        oxygenation_index(0.5, 15, 0)


def test_dp_typical():
    # Pplat 25, PEEP 10 → 15.0
    assert driving_pressure(25, 10) == 15.0


def test_dp_protective():
    # Pplat 22.5, PEEP 8 → 14.5
    assert driving_pressure(22.5, 8) == 14.5


def test_dp_bad_inputs():
    with pytest.raises(ValueError):
        driving_pressure(5, 10)


def test_rox_typical():
    # SpO2 95, FiO2 0.5, RR 20: 190 / 20 = 9.5
    assert rox_index(95, 0.5, 20) == 9.5


def test_rox_high_risk():
    # SpO2 88, FiO2 0.8, RR 32: 110 / 32 = 3.4375 → 3.44
    assert rox_index(88, 0.8, 32) == 3.44


def test_rox_bad_rr():
    with pytest.raises(ValueError):
        rox_index(95, 0.5, 0)


def test_qtc_hr60():
    # HR 60 → RR 1 s: QTc = QT = 400.0
    assert qtc_bazett(400, 60) == 400.0


def test_qtc_tachycardia():
    # QT 360, HR 100 → RR 0.6 s: 360 / sqrt(0.6) = 464.76 → 464.8
    assert qtc_bazett(360, 100) == 464.8


def test_qtc_bad_hr():
    with pytest.raises(ValueError):
        qtc_bazett(400, 0)



def test_osm_gap_normal():
    # measured 295, calc 290 (Na 140, glu 90, BUN 14) → 5.0
    assert osmolal_gap(295, 140, 90, 14) == 5.0


def test_osm_gap_toxic_alcohol():
    # measured 330, calc 290 → 40.0
    assert osmolal_gap(330, 140, 90, 14) == 40.0


def test_osm_gap_bad_measured():
    with pytest.raises(ValueError):
        osmolal_gap(0, 140, 90, 14)


def test_corrected_ag_normal_albumin():
    assert albumin_corrected_anion_gap(140, 104, 24, 4.0) == 12.0


def test_corrected_ag_hypoalbuminaemia():
    assert albumin_corrected_anion_gap(140, 104, 24, 2.0) == 17.0


def test_corrected_ag_negative_albumin():
    with pytest.raises(ValueError):
        albumin_corrected_anion_gap(140, 104, 24, -1)


def test_parkland_typical():
    # 70 kg, 30 % TBSA: 4 × 70 × 30 = 8400 mL
    assert parkland_formula(70, 30) == 8400.0


def test_parkland_zero_tbsa():
    assert parkland_formula(70, 0) == 0.0


def test_parkland_bad_tbsa():
    with pytest.raises(ValueError):
        parkland_formula(70, 120)


def test_bsa_typical():
    # 180 cm, 80 kg: sqrt(14400 / 3600) = 2.0
    assert body_surface_area(180, 80) == 2.0


def test_bsa_small_adult():
    # 160 cm, 60 kg: sqrt(9600 / 3600) = 1.633 → 1.63
    assert body_surface_area(160, 60) == 1.63


def test_bsa_bad_weight():
    with pytest.raises(ValueError):
        body_surface_area(170, 0)


def test_egfr_male_typical():
    # 50 y male, Scr 1.0: 142 × (1.0/0.9)^-1.2 × 0.9938^50 = 91.7
    assert egfr_ckd_epi_2021(1.0, 50, "M") == 91.7


def test_egfr_female_low_creatinine():
    # 40 y female, Scr 0.6: 142 × (0.6/0.7)^-0.241 × 0.9938^40 × 1.012 = 116.3
    assert egfr_ckd_epi_2021(0.6, 40, "F") == 116.3


def test_egfr_bad_creatinine():
    with pytest.raises(ValueError):
        egfr_ckd_epi_2021(0, 50, "M")


def test_wells_pe_zero():
    assert wells_pe(0, 0, 80, 0, 0, 0, 0) == 0.0


def test_wells_pe_likely():
    # DVT signs 3 + PE most likely 3 + HR 110 1.5 = 7.5
    assert wells_pe(1, 1, 110, 0, 0, 0, 0) == 7.5


def test_wells_pe_max():
    assert wells_pe(1, 1, 120, 1, 1, 1, 1) == 12.5


def test_wells_pe_bad_hr():
    with pytest.raises(ValueError):
        wells_pe(0, 0, -1, 0, 0, 0, 0)


def test_cha2ds2_vasc_zero():
    assert cha2ds2_vasc(0, 0, 50, 0, 0, 0, "M") == 0


def test_cha2ds2_vasc_age_bands():
    # age 65–74 scores 1, age ≥ 75 scores 2
    assert cha2ds2_vasc(0, 0, 70, 0, 0, 0, "M") == 1
    assert cha2ds2_vasc(0, 0, 75, 0, 0, 0, "M") == 2


def test_cha2ds2_vasc_max():
    # CHF 1 + HTN 1 + age ≥75 2 + DM 1 + stroke 2 + vascular 1 + female 1 = 9
    assert cha2ds2_vasc(1, 1, 80, 1, 1, 1, "F") == 9


def test_cha2ds2_vasc_bad_age():
    with pytest.raises(ValueError):
        cha2ds2_vasc(0, 0, -1, 0, 0, 0, "M")


def test_has_bled_zero():
    assert has_bled(0, 0, 0, 0, 0, 0, 50, 0, 0) == 0


def test_has_bled_age_threshold():
    # elderly point requires age > 65 (65 itself scores 0)
    assert has_bled(0, 0, 0, 0, 0, 0, 65, 0, 0) == 0
    assert has_bled(0, 0, 0, 0, 0, 0, 66, 0, 0) == 1


def test_has_bled_max():
    assert has_bled(1, 1, 1, 1, 1, 1, 80, 1, 1) == 9


def test_has_bled_bad_age():
    with pytest.raises(ValueError):
        has_bled(0, 0, 0, 0, 0, 0, -1, 0, 0)


def test_meld_na_floor():
    # all values at lower bounds: 6.43 -> 6; MELD <= 11 so no sodium adjustment
    assert meld_na(0.5, 0.5, 0.9, 140) == 6


def test_meld_na_sodium_adjusted():
    # MELD = 25; Na 130 -> 25 + 1.32*7 - 0.033*25*7 = 28.465 -> 28
    assert meld_na(2, 3, 2, 130) == 28


def test_meld_na_dialysis_and_cap():
    # dialysis forces Cr to 4.0; very high bilirubin/INR capped at 40
    assert meld_na(1.0, 1, 1, 137, dialysis=1) == meld_na(4.0, 1, 1, 137)
    assert meld_na(10, 40, 8, 120) == 40


def test_meld_na_bad_input():
    with pytest.raises(ValueError):
        meld_na(0, 1, 1, 137)


def test_child_pugh_class_a_minimum():
    assert child_pugh(1.0, 4.0, 1.1, 1, 1) == 5


def test_child_pugh_boundaries():
    # bilirubin 2 and 3 -> 2 points; albumin 3.5 and 2.8 -> 2; INR 1.7 and 2.3 -> 2
    assert child_pugh(2.0, 3.5, 1.7, 1, 1) == 8
    assert child_pugh(3.0, 2.8, 2.3, 1, 1) == 8


def test_child_pugh_class_c_maximum():
    assert child_pugh(5.0, 2.0, 3.0, 3, 3) == 15


def test_child_pugh_bad_grade():
    with pytest.raises(ValueError):
        child_pugh(1.0, 4.0, 1.1, 0, 1)


def test_fena_prerenal():
    # (10 × 2) / (140 × 100) × 100 = 0.14 %
    assert fena(10, 140, 100, 2) == 0.14


def test_fena_intrinsic():
    # (60 × 3) / (135 × 40) × 100 = 3.33 %
    assert fena(60, 135, 40, 3) == 3.33


def test_fena_bad_input():
    with pytest.raises(ValueError):
        fena(20, 140, 0, 1)


def test_feurea_prerenal():
    # (200 × 2) / (40 × 100) × 100 = 10.0
    assert feurea(200, 40, 100, 2) == 10.0


def test_feurea_intrinsic():
    # (300 × 3) / (30 × 50) × 100 = 60.0
    assert feurea(300, 30, 50, 3) == 60.0


def test_feurea_bad_input():
    with pytest.raises(ValueError):
        feurea(200, 0, 100, 2)


def test_urine_anion_gap_negative():
    # 40 + 20 − 100 = −40 (GI bicarbonate loss)
    assert urine_anion_gap(40, 20, 100) == -40.0


def test_urine_anion_gap_positive():
    # 60 + 30 − 70 = 20 (renal tubular acidosis)
    assert urine_anion_gap(60, 30, 70) == 20.0


def test_urine_anion_gap_bad_input():
    with pytest.raises(ValueError):
        urine_anion_gap(40, -1, 100)


def test_lights_criteria_exudate():
    # protein ratio 4.0/7.0 = 0.57 > 0.5 -> exudate
    assert lights_criteria(4.0, 7.0, 100, 200) is True


def test_lights_criteria_transudate():
    # 2.0/7.0 = 0.29; 80/200 = 0.4; 80 < 148 -> transudate
    assert lights_criteria(2.0, 7.0, 80, 200) is False


def test_lights_criteria_ldh_uln_only():
    # ratios normal but pleural LDH 160 > 2/3 × 222 = 148 -> exudate
    assert lights_criteria(2.0, 7.0, 160, 300) is True


def test_lights_criteria_bad_input():
    with pytest.raises(ValueError):
        lights_criteria(2.0, 0, 80, 200)


def test_saag_portal_hypertension():
    # 3.0 − 1.0 = 2.0 g/dL (≥ 1.1 portal hypertension)
    assert saag(3.0, 1.0) == 2.0


def test_saag_non_portal():
    # 3.2 − 2.5 = 0.7 g/dL (< 1.1 non-portal)
    assert saag(3.2, 2.5) == 0.7


def test_saag_bad_input():
    with pytest.raises(ValueError):
        saag(0, 1.0)


def test_ttkg_renal_wasting():
    # (40 × 290) / (3.0 × 580) = 6.67 -> 6.7
    assert ttkg(40, 3.0, 580, 290) == 6.7


def test_ttkg_hypoaldosteronism():
    # (20 × 300) / (6.0 × 500) = 2.0
    assert ttkg(20, 6.0, 500, 300) == 2.0


def test_ttkg_invalid_when_urine_dilute():
    with pytest.raises(ValueError):
        ttkg(20, 4.0, 250, 290)


def test_adrogue_madias_normal_saline():
    # (154 − 120) / (70 × 0.6 + 1) = 34 / 43 = 0.79
    assert adrogue_madias(154, 120, 70, "M") == 0.79


def test_adrogue_madias_hypertonic_elderly_female():
    # (513 − 115) / (60 × 0.45 + 1) = 398 / 28 = 14.21
    assert adrogue_madias(513, 115, 60, "F", age=70) == 14.21


def test_adrogue_madias_d5w_lowers_sodium():
    # (0 − 160) / (80 × 0.6 + 1) = −160 / 49 = −3.27
    assert adrogue_madias(0, 160, 80, "M") == -3.27


def test_adrogue_madias_bad_input():
    with pytest.raises(ValueError):
        adrogue_madias(154, 120, 0, "M")


def test_qtc_fridericia_hr60():
    # RR = 1 s -> QTcF = QT
    assert qtc_fridericia(400, 60) == 400.0


def test_qtc_fridericia_tachycardia():
    # 360 / cbrt(0.6) = 360 / 0.8434 = 426.8 (Bazett gives 464.8)
    assert qtc_fridericia(360, 100) == 426.8


def test_qtc_fridericia_bad_input():
    with pytest.raises(ValueError):
        qtc_fridericia(400, 0)


def test_dead_space_normal():
    # (40 − 28) / 40 = 0.3
    assert dead_space_fraction(40, 28) == 0.3


def test_dead_space_ards_high():
    # (60 − 24) / 60 = 0.6 (≥ 0.57 high mortality)
    assert dead_space_fraction(60, 24) == 0.6


def test_dead_space_bad_input():
    with pytest.raises(ValueError):
        dead_space_fraction(40, 45)


def test_perc_negative():
    assert perc_rule(35, 80, 98, 0, 0, 0, 0, 0) == 0


def test_perc_thresholds_and_flags():
    # age 50, HR 100, SpO2 94 all count; plus hormone use
    assert perc_rule(50, 100, 94, 0, 0, 0, 0, 1) == 4


def test_perc_bad_input():
    with pytest.raises(ValueError):
        perc_rule(40, 80, 98, 2, 0, 0, 0, 0)


def test_bicarb_deficit_typical():
    # 0.5 × 70 × (24 − 10) = 490.0 mEq
    assert bicarbonate_deficit(10, 70) == 490.0


def test_bicarb_deficit_custom_target():
    # 0.5 × 80 × (15 − 6) = 360.0 mEq
    assert bicarbonate_deficit(6, 80, target=15) == 360.0


def test_bicarb_deficit_bad_weight():
    with pytest.raises(ValueError):
        bicarbonate_deficit(10, 0)


def test_static_compliance_normal():
    # 500 / (15 − 5) = 50.0 mL/cmH2O
    assert static_compliance(500, 15, 5) == 50.0


def test_static_compliance_ards():
    # 420 / (30 − 12) = 23.3 mL/cmH2O
    assert static_compliance(420, 30, 12) == 23.3


def test_static_compliance_bad_input():
    with pytest.raises(ValueError):
        static_compliance(500, 5, 5)


def test_mechanical_power_typical():
    # 0.098 × 20 × 0.5 × (25 − 0.5 × (20 − 5)) = 0.98 × 17.5 = 17.15 -> 17.1 (float rounding)
    assert mechanical_power(20, 500, 25, 20, 5) == 17.1


def test_mechanical_power_protective():
    # 0.098 × 15 × 0.4 × (20 − 0.5 × (15 − 5)) = 0.588 × 15 = 8.82 -> 8.8
    assert mechanical_power(15, 400, 20, 15, 5) == 8.8


def test_mechanical_power_bad_pressures():
    with pytest.raises(ValueError):
        mechanical_power(20, 500, 18, 20, 5)


def test_cpp_normal():
    # 85 − 15 = 70.0 mmHg
    assert cerebral_perfusion_pressure(85, 15) == 70.0


def test_cpp_raised_icp():
    # 75.5 − 30 = 45.5 mmHg (ischaemia risk)
    assert cerebral_perfusion_pressure(75.5, 30) == 45.5


def test_cpp_bad_input():
    with pytest.raises(ValueError):
        cerebral_perfusion_pressure(80, -1)


def test_sodium_deficit_male():
    # 0.6 × 70 × (130 − 120) = 420.0 mEq
    assert sodium_deficit(120, 70, "M") == 420.0


def test_sodium_deficit_elderly_female():
    # 0.45 × 60 × (130 − 118) = 324.0 mEq
    assert sodium_deficit(118, 60, "F", age=70) == 324.0


def test_sodium_deficit_bad_input():
    with pytest.raises(ValueError):
        sodium_deficit(120, 0, "M")


def test_cao2_normal():
    # 1.34 × 15 × 0.98 + 0.003 × 100 = 19.698 + 0.3 = 19.998 -> 20.0 mL/dL
    assert arterial_oxygen_content(15, 98, 100) == 20.0


def test_cao2_anaemia():
    # 1.34 × 7 × 0.95 + 0.003 × 80 = 8.911 + 0.24 = 9.151 -> 9.2 mL/dL
    assert arterial_oxygen_content(7, 95, 80) == 9.2


def test_cao2_bad_input():
    with pytest.raises(ValueError):
        arterial_oxygen_content(12, 101, 90)


def test_do2_normal():
    # CaO2 19.998 × 5 L/min × 10 = 999.9 mL/min
    assert oxygen_delivery(15, 98, 100, 5) == 999.9


def test_do2_anaemia_low_output():
    # CaO2 (1.34 × 8 × 0.95 + 0.24) = 10.424 × 4 × 10 = 416.96 -> 417.0 mL/min
    assert oxygen_delivery(8, 95, 80, 4) == 417.0


def test_do2_bad_input():
    with pytest.raises(ValueError):
        oxygen_delivery(12, 98, 90, 0)


def test_o2er_normal():
    # (98 − 73) / 98 × 100 = 25.51 -> 25.5 %
    assert oxygen_extraction_ratio(98, 73) == 25.5


def test_o2er_high_extraction():
    # (95 − 50) / 95 × 100 = 47.37 -> 47.4 %
    assert oxygen_extraction_ratio(95, 50) == 47.4


def test_o2er_bad_input():
    with pytest.raises(ValueError):
        oxygen_extraction_ratio(90, 95)


def test_vo2_normal():
    # 1.34 × 15 × (98 − 73) / 100 × 5 × 10 = 251.25 -> 251.2 mL/min
    assert oxygen_consumption(15, 98, 73, 5) == 251.2


def test_vo2_low_output_high_extraction():
    # 1.34 × 10 × (95 − 50) / 100 × 3 × 10 = 180.9 mL/min
    assert oxygen_consumption(10, 95, 50, 3) == 180.9


def test_vo2_bad_input():
    with pytest.raises(ValueError):
        oxygen_consumption(12, 90, 95, 5)


def test_ppv_responsive():
    # (50 − 40) / 45 × 100 = 22.2 %
    assert pulse_pressure_variation(50, 40) == 22.2


def test_ppv_non_responsive():
    # (42 − 40) / 41 × 100 = 4.88 -> 4.9 %
    assert pulse_pressure_variation(42, 40) == 4.9


def test_ppv_bad_input():
    with pytest.raises(ValueError):
        pulse_pressure_variation(30, 40)


def test_svr_normal():
    # 80 × (85 − 5) / 5 = 1280 dyn·s·cm⁻⁵
    assert systemic_vascular_resistance(85, 5, 5) == 1280


def test_svr_distributive():
    # 80 × (60 − 8) / 8 = 520 dyn·s·cm⁻⁵
    assert systemic_vascular_resistance(60, 8, 8) == 520


def test_svr_bad_input():
    with pytest.raises(ValueError):
        systemic_vascular_resistance(80, 5, 0)


def test_pvr_normal():
    # 80 × (15 − 10) / 5 = 80 dyn·s·cm⁻⁵ (1 WU)
    assert pulmonary_vascular_resistance(15, 10, 5) == 80


def test_pvr_precapillary_ph():
    # 80 × (40 − 10) / 4 = 600 dyn·s·cm⁻⁵ (7.5 WU)
    assert pulmonary_vascular_resistance(40, 10, 4) == 600


def test_pvr_bad_input():
    with pytest.raises(ValueError):
        pulmonary_vascular_resistance(20, 25, 5)


def test_cpo_normal():
    # 90 × 5 / 451 = 0.998 -> 1.0 W
    assert cardiac_power_output(90, 5) == 1.0


def test_cpo_cardiogenic_shock():
    # 60 × 3 / 451 = 0.399 -> 0.4 W
    assert cardiac_power_output(60, 3) == 0.4


def test_cpo_bad_input():
    with pytest.raises(ValueError):
        cardiac_power_output(80, 0)


def test_ci_normal():
    # 5 / 1.9 = 2.63 L/min/m²
    assert cardiac_index(5, 1.9) == 2.63


def test_ci_low():
    # 3.2 / 2.0 = 1.6 L/min/m²
    assert cardiac_index(3.2, 2.0) == 1.6


def test_ci_bad_input():
    with pytest.raises(ValueError):
        cardiac_index(5, 0)


def test_svi_normal():
    # 5000 / 70 = 71.43 mL; / 1.9 = 37.6 mL/beat/m²
    assert stroke_volume_index(5, 70, 1.9) == 37.6


def test_svi_low():
    # 3000 / 120 = 25 mL; / 2.0 = 12.5 mL/beat/m²
    assert stroke_volume_index(3, 120, 2.0) == 12.5


def test_svi_bad_input():
    with pytest.raises(ValueError):
        stroke_volume_index(5, 0, 1.9)


def test_fib4_low():
    # 40 × 30 / (250 × √36) = 1200 / 1500 = 0.8
    assert fib4_index(40, 30, 36, 250) == 0.8


def test_fib4_high():
    # 60 × 80 / (100 × √64) = 4800 / 800 = 6.0
    assert fib4_index(60, 80, 64, 100) == 6.0


def test_fib4_bad_input():
    with pytest.raises(ValueError):
        fib4_index(50, 40, 40, 0)


def test_apri_low():
    # (30 / 40) / 250 × 100 = 0.3
    assert apri_score(30, 250) == 0.3


def test_apri_cirrhosis():
    # (120 / 40) / 100 × 100 = 3.0
    assert apri_score(120, 100) == 3.0


def test_apri_bad_input():
    with pytest.raises(ValueError):
        apri_score(40, 0)


def test_maddrey_mild():
    # 4.6 × (14 − 12) + 3 = 12.2
    assert maddrey_discriminant_function(14, 12, 3) == 12.2


def test_maddrey_severe():
    # 4.6 × (20 − 12) + 10 = 46.8
    assert maddrey_discriminant_function(20, 12, 10) == 46.8


def test_maddrey_bad_input():
    with pytest.raises(ValueError):
        maddrey_discriminant_function(15, 0, 5)


def test_lille_responder():
    # R = 3.19 − 5.05 + 4.41 + 2.475 − 0 − 1.95 − 0.192 = 2.883 → 0.053
    assert lille_model(50, 30, 300, 150, 20, 0) == 0.053


def test_lille_non_responder():
    # R = 3.19 − 6.06 + 3.675 − 0.33 − 0.206 − 2.6 − 0.24 = −2.571 → 0.929
    assert lille_model(60, 25, 400, 420, 25, 1) == 0.929


def test_lille_bad_input():
    with pytest.raises(ValueError):
        lille_model(50, 0, 300, 150, 20, 0)


def test_gbs_zero():
    assert glasgow_blatchford(5, 14, 130, 80, "male") == 0


def test_gbs_high():
    # urea 4 + Hb(f < 10) 6 + SBP < 90 3 + HR 1 + melaena 1 + syncope 2 + liver 2 + HF 2 = 21
    assert glasgow_blatchford(12, 9, 85, 110, "female", 1, 1, 1, 1) == 21


def test_gbs_bad_input():
    with pytest.raises(ValueError):
        glasgow_blatchford(8, 12, 120, 90, "x")


def test_aims65_zero():
    assert aims65(3.5, 1.1, 0, 120, 50) == 0


def test_aims65_max():
    # albumin < 3.0, INR > 1.5, altered mentation, SBP ≤ 90, age ≥ 65
    assert aims65(2.5, 2.0, 1, 90, 65) == 5


def test_aims65_bad_input():
    with pytest.raises(ValueError):
        aims65(0, 1.2, 0, 120, 50)


def test_rockall_zero():
    assert rockall_pre_endoscopy(45, 80, 130, 0) == 0


def test_rockall_max():
    # age ≥ 80 2 + SBP < 100 2 + renal/liver failure or malignancy 3 = 7
    assert rockall_pre_endoscopy(85, 120, 85, 3) == 7


def test_rockall_tachycardia_only():
    # age 60–79 1 + HR > 100 with SBP ≥ 100 1 + major comorbidity 2 = 4
    assert rockall_pre_endoscopy(70, 110, 120, 2) == 4


def test_rockall_bad_input():
    with pytest.raises(ValueError):
        rockall_pre_endoscopy(50, 80, 120, 1)


def test_bisap_zero():
    assert bisap(15, 0, 0, 45, 0) == 0


def test_bisap_max():
    # BUN > 25, impaired mentation, SIRS, age > 60, pleural effusion
    assert bisap(30, 1, 1, 70, 1) == 5


def test_bisap_thresholds_exclusive():
    # BUN exactly 25 and age exactly 60 do not score
    assert bisap(25, 0, 0, 60, 0) == 0


def test_bisap_bad_input():
    with pytest.raises(ValueError):
        bisap(-1, 0, 0, 50, 0)



def test_sirs_zero():
    assert sirs_criteria(37.0, 80, 16, 8) == 0


def test_sirs_max():
    # fever, tachycardia, tachypnoea, leucocytosis
    assert sirs_criteria(38.5, 110, 24, 15) == 4


def test_sirs_alternate_criteria():
    # hypothermia; PaCO2 < 32 with normal RR; bands > 10 % with normal WBC
    assert sirs_criteria(35.5, 80, 16, 8, paco2=30, bands_percent=12) == 3


def test_sirs_thresholds_exclusive():
    # exactly 38 °C, HR 90, RR 20, WBC 12 do not score
    assert sirs_criteria(38.0, 90, 20, 12) == 0


def test_sirs_bad_input():
    with pytest.raises(ValueError):
        sirs_criteria(37.0, 80, 16, -1)


def test_glasgow_imrie_zero():
    assert glasgow_imrie(90, 40, 10, 2.3, 6, 300, 40, 6) == 0


def test_glasgow_imrie_max():
    # hypoxaemia, age > 55, WBC > 15, hypocalcaemia, urea > 16, LDH > 600, low albumin, hyperglycaemia
    assert glasgow_imrie(55, 70, 18, 1.8, 20, 800, 28, 14) == 8


def test_glasgow_imrie_thresholds():
    # boundary values do not score: PaO2 60, age 55, WBC 15, Ca 2.0, urea 16, LDH 600, albumin 32, glucose 10
    assert glasgow_imrie(60, 55, 15, 2.0, 16, 600, 32, 10) == 0


def test_glasgow_imrie_bad_input():
    with pytest.raises(ValueError):
        glasgow_imrie(90, 40, 10, 0, 6, 300, 40, 6)


def test_ranson_zero():
    assert ranson_criteria(40, 10, 120, 200, 40, 2, 1, 9.0, 90, 0, 2) == 0


def test_ranson_max():
    assert ranson_criteria(70, 20, 250, 500, 300, 12, 8, 7.0, 55, 6, 8) == 11


def test_ranson_admission_only():
    # admission criteria all present, 48 h criteria normal
    assert ranson_criteria(70, 20, 250, 500, 300, 2, 1, 9.0, 90, 0, 2) == 5


def test_ranson_thresholds():
    # boundary values do not score
    assert ranson_criteria(55, 16, 200, 350, 250, 10, 5, 8.0, 60, 4, 6) == 0


def test_ranson_bad_input():
    with pytest.raises(ValueError):
        ranson_criteria(40, 10, 0, 200, 40, 2, 1, 9.0, 90, 0, 2)


def test_news2_normal():
    assert news2(16, 98, 0, 120, 70, 0, 37.0) == 0


def test_news2_max():
    assert news2(30, 88, 1, 85, 140, 1, 34.5) == 20


def test_news2_medium():
    # RR 22 (2) + SpO2 94 (1) + HR 105 (1) + temp 38.5 (1) = 5
    assert news2(22, 94, 0, 120, 105, 0, 38.5) == 5


def test_news2_high_sbp_and_bradycardia():
    # SBP 225 (3) + HR 45 (1) = 4
    assert news2(16, 97, 0, 225, 45, 0, 37.0) == 4


def test_news2_bad_input():
    with pytest.raises(ValueError):
        news2(16, 120, 0, 120, 70, 0, 37.0)


def test_sofa_normal():
    assert sofa_score(450, 0, 250, 0.8, 85, 15, 0.9) == 0


def test_sofa_max():
    assert sofa_score(80, 1, 10, 13, 55, 4, 5.5, 100, norepinephrine=0.3) == 24


def test_sofa_mixed():
    # P/F 250 (2) + plt 120 (1) + bili 2.5 (2) + norepi 0.05 (3) + GCS 13 (1) + Cr 1.5 (1) = 10
    assert sofa_score(250, 1, 120, 2.5, 65, 13, 1.5, norepinephrine=0.05) == 10


def test_sofa_resp_capped_without_support_and_urine_output():
    # P/F 150 unventilated caps at 2; UO 400 mL/d lifts renal to 3
    assert sofa_score(150, 0, 200, 1.0, 80, 15, 1.0, 400) == 5


def test_sofa_bad_input():
    with pytest.raises(ValueError):
        sofa_score(300, 0, 200, 1.0, 80, 16, 1.0)


def test_four_ts_low():
    assert four_ts_hit(1, 0, 0, 1) == 2


def test_four_ts_intermediate():
    assert four_ts_hit(2, 1, 0, 1) == 4


def test_four_ts_high():
    assert four_ts_hit(2, 2, 2, 2) == 8


def test_four_ts_bad_input():
    with pytest.raises(ValueError):
        four_ts_hit(3, 0, 0, 0)


def test_isth_dic_normal():
    assert isth_dic_score(250, 0, 1, 3.0) == 0


def test_isth_dic_max():
    assert isth_dic_score(30, 3, 8, 0.8) == 8


def test_isth_dic_boundaries():
    # plt 50 (1) + moderate D-dimer (2) + PT +3 s (1) + fibrinogen 1.0 (0) = 4
    assert isth_dic_score(50, 2, 3, 1.0) == 4


def test_isth_dic_overt():
    # plt 99 (1) + strong D-dimer (3) + PT +6 s (1) = 5
    assert isth_dic_score(99, 3, 6, 1.5) == 5


def test_isth_dic_bad_input():
    with pytest.raises(ValueError):
        isth_dic_score(150, 1, 1, 2.0)


def test_plasmic_high():
    # classic TTP: plt 12, haemolysis, no cancer, no transplant, MCV 85, INR 1.1, Cr 1.2 = 7
    assert plasmic_score(12, 1, 0, 0, 85, 1.1, 1.2) == 7


def test_plasmic_low():
    # plt 80, no haemolysis, cancer, transplant, MCV 95, INR 2.0, Cr 3.0 = 0
    assert plasmic_score(80, 0, 1, 1, 95, 2.0, 3.0) == 0


def test_plasmic_boundaries():
    # plt 30 (0), MCV 90 (0), INR 1.5 (0), Cr 2.0 (0); haemolysis + no cancer + no transplant = 3
    assert plasmic_score(30, 1, 0, 0, 90, 1.5, 2.0) == 3


def test_plasmic_intermediate():
    # plt 20, haemolysis, no cancer, transplant (0), MCV 88, INR 1.2, Cr 2.5 (0) = 5
    assert plasmic_score(20, 1, 0, 1, 88, 1.2, 2.5) == 5


def test_plasmic_bad_input():
    with pytest.raises(ValueError):
        plasmic_score(20, 2, 0, 0, 88, 1.2, 1.0)


def test_rpi_normal_hct():
    # retic 2 %, Hct 45 -> 2 × 1 / 1.0 = 2.0
    assert reticulocyte_production_index(2, 45) == pytest.approx(2.0)


def test_rpi_anaemia():
    # retic 6 %, Hct 30 -> 6 × 30/45 / 2.0 = 2.0
    assert reticulocyte_production_index(6, 30) == pytest.approx(2.0)


def test_rpi_maturation_boundaries():
    # Hct 35 -> factor 1.5: 4.5 × 35/45 / 1.5 = 2.333 -> 2.33; Hct 14 -> factor 3.0: 9 × 14/45 / 3 = 0.93
    assert reticulocyte_production_index(4.5, 35) == pytest.approx(2.33)
    assert reticulocyte_production_index(9, 14) == pytest.approx(0.93)


def test_rpi_bad_input():
    with pytest.raises(ValueError):
        reticulocyte_production_index(2, 0)


def test_mentzer_thalassaemia_trait():
    # MCV 65, RBC 6.0 -> 10.8
    assert mentzer_index(65, 6.0) == pytest.approx(10.8)


def test_mentzer_iron_deficiency():
    # MCV 70, RBC 3.5 -> 20.0
    assert mentzer_index(70, 3.5) == pytest.approx(20.0)


def test_mentzer_bad_input():
    with pytest.raises(ValueError):
        mentzer_index(70, 0)


def test_anc_with_bands():
    # WBC 4.0, segs 30 %, bands 5 % -> 1.4
    assert absolute_neutrophil_count(4.0, 30, 5) == pytest.approx(1.4)


def test_anc_severe_neutropenia():
    # WBC 1.2, segs 20 % -> 0.24
    assert absolute_neutrophil_count(1.2, 20) == pytest.approx(0.24)


def test_anc_bad_input():
    with pytest.raises(ValueError):
        absolute_neutrophil_count(5.0, 80, 30)


def test_cci_adequate():
    # pre 10, post 40 (×10⁹/L), BSA 1.8, 3×10¹¹ -> 30000 × 1.8 / 3 = 18000
    assert corrected_count_increment(10, 40, 1.8, 3) == 18000


def test_cci_refractory():
    # pre 8, post 15, BSA 2.0, 4×10¹¹ -> 7000 × 2 / 4 = 3500
    assert corrected_count_increment(8, 15, 2.0, 4) == 3500


def test_cci_bad_input():
    with pytest.raises(ValueError):
        corrected_count_increment(10, 40, 1.8, 0)


def test_khorana_high_risk():
    # pancreas (2) + plt 400 (1) + Hb 9.5 (1) + WBC 8 + BMI 24 -> 4
    assert khorana_score(2, 400, 9.5, 0, 8, 24) == 4


def test_khorana_low_risk():
    assert khorana_score(0, 250, 13, 0, 7, 26) == 0


def test_khorana_esa_counts_once():
    # Hb < 10 and ESA use together score only 1; lung (1) + BMI 36 (1) + WBC 12 (1) -> 4
    assert khorana_score(1, 200, 9, 1, 12, 36) == 4


def test_khorana_bad_input():
    with pytest.raises(ValueError):
        khorana_score(3, 200, 12, 0, 7, 25)


def test_heart_low_risk():
    # history 1, ECG 0, age 40 (0), 1 risk factor (1), troponin 0 -> 2
    assert heart_score(1, 0, 40, 1, 0, 0) == 2


def test_heart_high_risk():
    # history 2, ECG 2, age 70 (2), 1 RF but known CAD (2), troponin 2 -> 10
    assert heart_score(2, 2, 70, 1, 1, 2) == 10


def test_heart_moderate_age_boundary():
    # history 1, ECG 1, age 45 (1), 3 RF (2), troponin 0 -> 5
    assert heart_score(1, 1, 45, 3, 0, 0) == 5


def test_heart_bad_input():
    with pytest.raises(ValueError):
        heart_score(3, 0, 50, 0, 0, 0)


def test_timi_low_risk():
    # age 50, 2 RF, nothing else -> 0
    assert timi_ua_nstemi(50, 2, 0, 0, 0, 0, 0) == 0


def test_timi_high_risk():
    # age 70 (1), 3 RF (1), CAD, aspirin, angina, ST, marker -> 7
    assert timi_ua_nstemi(70, 3, 1, 1, 1, 1, 1) == 7


def test_timi_age_boundary():
    # age 65 (1) + ST deviation (1) + marker (1) -> 3
    assert timi_ua_nstemi(65, 0, 0, 0, 0, 1, 1) == 3


def test_timi_bad_input():
    with pytest.raises(ValueError):
        timi_ua_nstemi(60, 1, 2, 0, 0, 0, 0)


def test_timi_stemi_low_risk():
    # age 50, no history, SBP 130, HR 80, Killip I, 80 kg, inferior, early -> 0
    assert timi_stemi(50, 0, 130, 80, 0, 80, 0, 0) == 0


def test_timi_stemi_max():
    # age 80 (3) + hx (1) + SBP 90 (3) + HR 110 (2) + Killip (2) + 60 kg (1) + anterior (1) + late (1) -> 14
    assert timi_stemi(80, 1, 90, 110, 1, 60, 1, 1) == 14


def test_timi_stemi_boundaries():
    # age 65 (2), SBP 100 (0), HR 100 (0), weight 67 (0), anterior (1) -> 3
    assert timi_stemi(65, 0, 100, 100, 0, 67, 1, 0) == 3


def test_timi_stemi_bad_input():
    with pytest.raises(ValueError):
        timi_stemi(60, 2, 120, 80, 0, 70, 0, 0)


def test_sgarbossa_negative():
    assert sgarbossa(0, 0, 0) == 0


def test_sgarbossa_positive_threshold():
    # concordant ST depression V1-V3 alone (3) -> positive
    assert sgarbossa(0, 1, 0) == 3
    # discordant STE >= 5 mm alone (2) -> below threshold
    assert sgarbossa(0, 0, 1) == 2


def test_sgarbossa_max():
    assert sgarbossa(1, 1, 1) == 10


def test_sgarbossa_bad_input():
    with pytest.raises(ValueError):
        sgarbossa(2, 0, 0)


def test_smith_sgarbossa_ratio_positive():
    # 3 mm discordant STE over 10 mm S wave -> ratio 0.30 -> positive
    assert smith_modified_sgarbossa(0, 0, 3, 10) == 0.3
    assert smith_sgarbossa_positive(0, 0, 3, 10) is True


def test_smith_sgarbossa_ratio_negative():
    # 4 mm STE over 20 mm S wave -> 0.20 (would be 0 on original 5 mm rule too)
    assert smith_modified_sgarbossa(0, 0, 4, 20) == 0.2
    assert smith_sgarbossa_positive(0, 0, 4, 20) is False


def test_smith_sgarbossa_concordance_positive():
    assert smith_sgarbossa_positive(1, 0, 0, 0) is True
    assert smith_sgarbossa_positive(0, 1, 0, 0) is True


def test_smith_sgarbossa_bad_input():
    with pytest.raises(ValueError):
        smith_modified_sgarbossa(0, 0, 2, 0)
    with pytest.raises(ValueError):
        smith_modified_sgarbossa(2, 0, 1, 10)


def test_rcri_zero():
    assert revised_cardiac_risk_index(0, 0, 0, 0, 0, 0) == 0


def test_rcri_partial():
    # high-risk surgery + insulin-treated diabetes -> class III
    assert revised_cardiac_risk_index(1, 0, 0, 0, 1, 0) == 2


def test_rcri_max():
    assert revised_cardiac_risk_index(1, 1, 1, 1, 1, 1) == 6


def test_rcri_bad_input():
    with pytest.raises(ValueError):
        revised_cardiac_risk_index(0, 2, 0, 0, 0, 0)


def test_stop_bang_zero():
    assert stop_bang(0, 0, 0, 0, 0, 0, 0, 0) == 0


def test_stop_bang_intermediate():
    # snoring + hypertension + male -> 3 (intermediate)
    assert stop_bang(1, 0, 0, 1, 0, 0, 0, 1) == 3


def test_stop_bang_max():
    assert stop_bang(1, 1, 1, 1, 1, 1, 1, 1) == 8


def test_stop_bang_bad_input():
    with pytest.raises(ValueError):
        stop_bang(0, 0, 3, 0, 0, 0, 0, 0)


def test_ariscat_low():
    assert ariscat_score(40, 98, 0, 0, "peripheral", 1, 0) == 0


def test_ariscat_intermediate():
    # age 65 (3) + upper abdominal (15) + 2.5 h (16) = 34
    assert ariscat_score(65, 97, 0, 0, "upper_abdominal", 2.5, 0) == 34


def test_ariscat_max():
    assert ariscat_score(85, 88, 1, 1, "intrathoracic", 4, 1) == 123


def test_ariscat_bad_input():
    with pytest.raises(ValueError):
        ariscat_score(60, 97, 0, 0, "cranial", 1, 0)
    with pytest.raises(ValueError):
        ariscat_score(60, 97, 2, 0, "peripheral", 1, 0)


def test_apfel_zero():
    assert apfel_score(0, 0, 0, 0) == 0


def test_apfel_intermediate():
    # female + non-smoker -> 2 (≈ 39 %)
    assert apfel_score(1, 1, 0, 0) == 2


def test_apfel_max():
    assert apfel_score(1, 1, 1, 1) == 4


def test_apfel_bad_input():
    with pytest.raises(ValueError):
        apfel_score(0, 2, 0, 0)


def test_surgical_apgar_best():
    # EBL 50 (3) + MAP 75 (3) + HR 50 (4) = 10
    assert surgical_apgar_score(50, 75, 50) == 10


def test_surgical_apgar_worst():
    assert surgical_apgar_score(1500, 35, 110) == 0


def test_surgical_apgar_boundaries():
    # EBL 600 (2) + MAP 55 (2) + HR 85 (1) = 5; EBL 1000 (1) + MAP 40 (1) + HR 55 (4) = 6
    assert surgical_apgar_score(600, 55, 85) == 5
    assert surgical_apgar_score(1000, 40, 55) == 6


def test_surgical_apgar_bad_input():
    with pytest.raises(ValueError):
        surgical_apgar_score(-1, 70, 70)


def test_aldrete_full_recovery():
    assert aldrete_score(2, 2, 2, 2, 2) == 10


def test_aldrete_discharge_threshold():
    # one point lost (arousable) -> 9, still dischargeable
    assert aldrete_score(2, 2, 2, 1, 2) == 9
    assert aldrete_score(1, 2, 2, 1, 2) == 8


def test_aldrete_zero():
    assert aldrete_score(0, 0, 0, 0, 0) == 0


def test_aldrete_bad_input():
    with pytest.raises(ValueError):
        aldrete_score(3, 2, 2, 2, 2)


def test_spesi_low_risk():
    assert simplified_pesi(60, False, False, 90, 130, 97) == 0


def test_spesi_all_criteria():
    assert simplified_pesi(85, True, True, 120, 90, 85) == 6


def test_spesi_thresholds():
    assert simplified_pesi(80, False, False, 109, 100, 90) == 0
    assert simplified_pesi(81, False, False, 110, 99, 89) == 4


def test_spesi_bad_input():
    with pytest.raises(ValueError):
        simplified_pesi(60, False, False, 90, 130, 101)


def test_revised_geneva_zero():
    assert revised_geneva(40, False, False, False, False, False, 70, False) == 0


def test_revised_geneva_maximum():
    assert revised_geneva(70, True, True, True, True, True, 110, True) == 22


def test_revised_geneva_heart_rate_bands():
    assert revised_geneva(65, False, False, False, False, False, 74, False) == 0
    assert revised_geneva(66, False, False, False, False, False, 75, False) == 4
    assert revised_geneva(40, False, False, False, False, False, 95, False) == 5


def test_revised_geneva_bad_input():
    with pytest.raises(ValueError):
        revised_geneva(-1, False, False, False, False, False, 80, False)


def test_bova_zero():
    assert bova_score(120, False, False, 90) == 0


def test_bova_maximum():
    assert bova_score(95, True, True, 115) == 7


def test_bova_thresholds():
    assert bova_score(101, False, False, 109) == 0
    assert bova_score(100, False, False, 110) == 3
    assert bova_score(90, False, True, 80) == 4


def test_bova_bad_input():
    with pytest.raises(ValueError):
        bova_score(85, False, False, 90)


def test_hestia_eligible():
    assert hestia_criteria([False] * 11) == 0


def test_hestia_all_present():
    assert hestia_criteria([True] * 11) == 11


def test_hestia_counts_items():
    answers = [False] * len(HESTIA_ITEMS)
    answers[7] = answers[9] = True
    assert hestia_criteria(answers) == 2


def test_hestia_bad_input():
    with pytest.raises(ValueError):
        hestia_criteria([False] * 10)


def test_padua_zero():
    assert padua_score([False] * 11) == 0


def test_padua_maximum():
    assert padua_score([True] * len(PADUA_ITEMS)) == 20


def test_padua_high_risk_threshold():
    answers = [False] * 11
    answers[2] = answers[5] = True  # reduced mobility 3 + age >= 70 1
    assert padua_score(answers) == 4


def test_padua_bad_input():
    with pytest.raises(ValueError):
        padua_score([False] * 12)


def test_improve_vte_zero():
    assert improve_vte_score([False] * 7) == 0


def test_improve_vte_maximum():
    assert improve_vte_score([True] * len(IMPROVE_VTE_ITEMS)) == 12


def test_improve_vte_high_risk_threshold():
    answers = [False] * 7
    answers[0] = answers[6] = True  # previous VTE 3 + age > 60 1
    assert improve_vte_score(answers) == 4


def test_improve_vte_bad_input():
    with pytest.raises(ValueError):
        improve_vte_score([False] * 8)


from calculator import improve_bleeding_score, IMPROVE_BLEED_ITEMS


def test_improve_bleeding_zero():
    assert improve_bleeding_score([False] * 13) == 0


def test_improve_bleeding_high_risk_threshold():
    answers = [False] * 13
    answers[0] = answers[11] = answers[12] = True  # ulcer 4.5 + male 1 + moderate renal 1
    assert improve_bleeding_score(answers) == pytest.approx(6.5)
    answers[10] = True  # age 40–84 1.5
    assert improve_bleeding_score(answers) == pytest.approx(8.0)


def test_improve_bleeding_maximum():
    answers = [True] * len(IMPROVE_BLEED_ITEMS)
    answers[10] = answers[12] = False  # keep the higher age and renal bands
    assert improve_bleeding_score(answers) == pytest.approx(30.5)


def test_improve_bleeding_exclusive_and_length():
    answers = [False] * 13
    answers[3] = answers[10] = True
    with pytest.raises(ValueError):
        improve_bleeding_score(answers)
    with pytest.raises(ValueError):
        improve_bleeding_score([False] * 12)


from calculator import wells_dvt, WELLS_DVT_ITEMS


def test_wells_dvt_zero():
    assert wells_dvt([False] * 10) == 0


def test_wells_dvt_range():
    assert wells_dvt([True] * 9 + [False]) == 9
    assert wells_dvt([False] * 9 + [True]) == -2
    assert wells_dvt([True] * len(WELLS_DVT_ITEMS)) == 7


def test_wells_dvt_likely_threshold():
    answers = [False] * 10
    answers[0] = answers[8] = True  # cancer + previous DVT
    assert wells_dvt(answers) == 2
    answers[9] = True  # alternative diagnosis as likely −2
    assert wells_dvt(answers) == 0


def test_wells_dvt_bad_input():
    with pytest.raises(ValueError):
        wells_dvt([False] * 9)


from calculator import caprini_score, CAPRINI_ITEMS


def test_caprini_zero():
    assert caprini_score([False] * 37) == 0


def test_caprini_weights_and_bands():
    answers = [False] * 37
    answers[0] = answers[20] = True  # age 41–60 1 + bed > 72 h 2
    assert caprini_score(answers) == 3
    answers[35] = True  # hip fracture 5
    assert caprini_score(answers) == 8


def test_caprini_maximum():
    answers = [True] * len(CAPRINI_ITEMS)
    answers[0] = answers[15] = False  # keep only age ≥ 75
    assert caprini_score(answers) == 78


def test_caprini_bad_input():
    answers = [False] * 37
    answers[15] = answers[23] = True
    with pytest.raises(ValueError):
        caprini_score(answers)
    with pytest.raises(ValueError):
        caprini_score([False] * 36)


from calculator import ciwa_ar, CIWA_AR_ITEMS


def test_ciwa_zero():
    assert ciwa_ar([0] * 10) == 0


def test_ciwa_maximum():
    assert ciwa_ar([mx for _, mx in CIWA_AR_ITEMS]) == 67


def test_ciwa_moderate():
    assert ciwa_ar([2, 3, 1, 2, 1, 0, 0, 0, 1, 0]) == 10


def test_ciwa_bad_input():
    with pytest.raises(ValueError):
        ciwa_ar([0] * 9 + [5])
    with pytest.raises(ValueError):
        ciwa_ar([8] + [0] * 9)
    with pytest.raises(ValueError):
        ciwa_ar([0] * 9)


from calculator import cows_score, COWS_ITEMS


def test_cows_zero():
    assert cows_score([0] * 11) == 0


def test_cows_maximum():
    assert cows_score([mx for _, mx in COWS_ITEMS]) == 48


def test_cows_moderate():
    assert cows_score([2, 1, 1, 2, 2, 1, 2, 1, 1, 2, 3]) == 18


def test_cows_bad_input():
    with pytest.raises(ValueError):
        cows_score([5] + [0] * 10)
    with pytest.raises(ValueError):
        cows_score([0] * 10)
    with pytest.raises(ValueError):
        cows_score([1.5] + [0] * 10)


from calculator import rass, RASS_LEVELS


def test_rass_alert_calm():
    assert rass(0) == "Alert and calm"


def test_rass_extremes():
    assert rass(4).startswith("Combative")
    assert rass(-5).startswith("Unarousable")


def test_rass_levels_complete():
    assert [v for v, _ in RASS_LEVELS] == list(range(4, -6, -1))


def test_rass_bad_input():
    with pytest.raises(ValueError):
        rass(5)
    with pytest.raises(ValueError):
        rass(-6)
    with pytest.raises(ValueError):
        rass(1.5)


from calculator import cpot, CPOT_ITEMS


def test_cpot_zero():
    assert cpot([0, 0, 0, 0]) == 0


def test_cpot_maximum():
    assert cpot([mx for _, mx in CPOT_ITEMS]) == 8


def test_cpot_significant_pain():
    assert cpot([1, 1, 1, 0]) == 3


def test_cpot_bad_input():
    with pytest.raises(ValueError):
        cpot([3, 0, 0, 0])
    with pytest.raises(ValueError):
        cpot([0, 0, 0])
    with pytest.raises(ValueError):
        cpot([0.5, 0, 0, 0])


from calculator import behavioral_pain_scale, BPS_ITEMS


def test_bps_minimum():
    assert behavioral_pain_scale([1, 1, 1]) == 3


def test_bps_maximum():
    assert behavioral_pain_scale([hi for _, _, hi in BPS_ITEMS]) == 12


def test_bps_significant_pain():
    assert behavioral_pain_scale([2, 2, 2]) == 6


def test_bps_bad_input():
    with pytest.raises(ValueError):
        behavioral_pain_scale([0, 1, 1])
    with pytest.raises(ValueError):
        behavioral_pain_scale([1, 1])


from calculator import icdsc, ICDSC_ITEMS


def test_icdsc_none():
    assert icdsc([False] * 8) == 0


def test_icdsc_all_present():
    assert icdsc([True] * len(ICDSC_ITEMS)) == 8


def test_icdsc_delirium_threshold():
    assert icdsc([True, True, True, True, False, False, False, False]) == 4


def test_icdsc_bad_input():
    with pytest.raises(ValueError):
        icdsc([False] * 7)


# --- CAM-ICU ---
from calculator import cam_icu


def test_cam_icu_positive_altered_loc():
    assert cam_icu(True, 3, -1, 0) is True


def test_cam_icu_positive_disorganized():
    assert cam_icu(True, 5, 0, 2) is True


def test_cam_icu_negative():
    assert cam_icu(False, 8, -2, 4) is False
    assert cam_icu(True, 2, -2, 4) is False
    assert cam_icu(True, 6, 0, 1) is False


def test_cam_icu_coma_and_bad_input():
    assert cam_icu(True, 10, -4, 5) is None
    with pytest.raises(ValueError):
        cam_icu(True, 11, 0, 0)
    with pytest.raises(ValueError):
        cam_icu(True, 3, 5, 0)
    with pytest.raises(ValueError):
        cam_icu(True, 3, 0, 6)


# --- Murray Lung Injury Score ---
from calculator import murray_lung_injury_score


def test_murray_no_injury():
    assert murray_lung_injury_score(400, 0, 5, 90) == 0.0


def test_murray_moderate():
    # P/F 200 → 2, 2 quadrants → 2, PEEP 10 → 2, Cstat 50 → 2
    assert murray_lung_injury_score(200, 2, 10, 50) == 2.0


def test_murray_severe():
    # P/F 80 → 4, 4 quadrants → 4, PEEP 16 → 4, Cstat 25 → 3
    assert murray_lung_injury_score(80, 4, 16, 25) == 3.75


def test_murray_bad_input():
    with pytest.raises(ValueError):
        murray_lung_injury_score(200, 5, 10, 50)
    with pytest.raises(ValueError):
        murray_lung_injury_score(0, 2, 10, 50)
    with pytest.raises(ValueError):
        murray_lung_injury_score(200, 2, -1, 50)


# --- HACOR score ---
from calculator import hacor_score


def test_hacor_zero():
    assert hacor_score(90, 7.40, 15, 300, 20) == 0


def test_hacor_moderate():
    # HR 125 → 1, pH 7.32 → 2, GCS 14 → 2, P/F 160 → 3, RR 33 → 1
    assert hacor_score(125, 7.32, 14, 160, 33) == 9


def test_hacor_max():
    assert hacor_score(140, 7.10, 8, 80, 50) == 25


def test_hacor_bad_input():
    with pytest.raises(ValueError):
        hacor_score(90, 7.40, 16, 300, 20)
    with pytest.raises(ValueError):
        hacor_score(90, 9.0, 15, 300, 20)
    with pytest.raises(ValueError):
        hacor_score(90, 7.40, 15, 0, 20)


# --- Ventilatory ratio ---
from calculator import ventilatory_ratio


def test_ventilatory_ratio_normal():
    # 7.5 L/min, PaCO2 37.5, PBW 75 kg → exactly predicted
    assert ventilatory_ratio(7.5, 37.5, 75) == 1.0


def test_ventilatory_ratio_high():
    # 12 L/min × 50 mmHg / (70 × 100 × 37.5) = 2.29
    assert ventilatory_ratio(12, 50, 70) == 2.29


def test_ventilatory_ratio_low():
    assert ventilatory_ratio(5, 35, 70) == 0.67


def test_ventilatory_ratio_bad_input():
    with pytest.raises(ValueError):
        ventilatory_ratio(0, 40, 70)
    with pytest.raises(ValueError):
        ventilatory_ratio(8, 40, -1)


from calculator import spo2_fio2_ratio


def test_spo2_fio2_ratio_room_air():
    # 95 / 0.21 = 452.4; (452.4 − 64) / 0.84 = 462.4
    assert spo2_fio2_ratio(95, 0.21) == (452.4, 462.4)


def test_spo2_fio2_ratio_ards_threshold():
    # 94 / 0.4 = 235 → estimated P/F 203.6 (≈ 200 Berlin moderate cut-off)
    assert spo2_fio2_ratio(94, 0.4) == (235.0, 203.6)


def test_spo2_fio2_ratio_severe():
    # 88 / 1.0 = 88 → estimated P/F 28.6
    assert spo2_fio2_ratio(88, 1.0) == (88.0, 28.6)


def test_spo2_fio2_ratio_bad_input():
    with pytest.raises(ValueError):
        spo2_fio2_ratio(0, 0.5)
    with pytest.raises(ValueError):
        spo2_fio2_ratio(95, 21)


from calculator import oxygenation_saturation_index


def test_osi_mild():
    # 0.4 × 12 × 100 / 92 = 5.2
    assert oxygenation_saturation_index(0.4, 12, 92) == 5.2


def test_osi_severe():
    # 0.8 × 20 × 100 / 88 = 18.2
    assert oxygenation_saturation_index(0.8, 20, 88) == 18.2


def test_osi_zero_pressure():
    assert oxygenation_saturation_index(0.21, 0, 95) == 0.0


def test_osi_bad_input():
    with pytest.raises(ValueError):
        oxygenation_saturation_index(21, 10, 95)
    with pytest.raises(ValueError):
        oxygenation_saturation_index(0.5, 10, 0)
    with pytest.raises(ValueError):
        oxygenation_saturation_index(0.5, -1, 95)


from calculator import mnutric_score


def test_mnutric_low_risk():
    # age 45 (0), APACHE 12 (0), SOFA 4 (0), 1 comorbidity (0), same-day ICU (0)
    assert mnutric_score(45, 12, 4, 1, 0) == 0


def test_mnutric_high_risk():
    # age 68 (1), APACHE 22 (2), SOFA 8 (1), 3 comorbidities (1), 2 days (1) = 6
    assert mnutric_score(68, 22, 8, 3, 2) == 6


def test_mnutric_maximum():
    # age 80 (2), APACHE 30 (3), SOFA 12 (2), 2 comorbidities (1), 1 day (1) = 9
    assert mnutric_score(80, 30, 12, 2, 1) == 9


def test_mnutric_bad_input():
    with pytest.raises(ValueError):
        mnutric_score(-1, 10, 5, 0, 0)
    with pytest.raises(ValueError):
        mnutric_score(60, 80, 5, 0, 0)
    with pytest.raises(ValueError):
        mnutric_score(60, 10, 30, 0, 0)
    with pytest.raises(ValueError):
        mnutric_score(60, 10, 5, 1.5, 0)


from calculator import penn_state_rmr


def test_penn_state_2003b():
    # Mifflin 1598.75 × 0.96 + 10 × 31 + 37.5 × 167 − 6212 = 1895.3
    assert penn_state_rmr(70, 175, 40, "male", 10, 37.5) == (1895, "Penn State 2003b")


def test_penn_state_modified_elderly_obese():
    # age 60, BMI 39: Mifflin 1539 × 0.71 + 8 × 64 + 38 × 85 − 3085 = 1749.7
    assert penn_state_rmr(100, 160, 60, "female", 8, 38) == (1750, "Penn State 2010 (modified)")


def test_penn_state_elderly_non_obese_uses_2003b():
    assert penn_state_rmr(70, 175, 70, "m", 10, 37.5)[1] == "Penn State 2003b"


def test_penn_state_bad_input():
    with pytest.raises(ValueError):
        penn_state_rmr(0, 175, 40, "male", 10, 37)
    with pytest.raises(ValueError):
        penn_state_rmr(70, 175, 40, "male", -1, 37)
    with pytest.raises(ValueError):
        penn_state_rmr(70, 175, 40, "male", 10, 50)
    with pytest.raises(ValueError):
        penn_state_rmr(70, 175, 40, "x", 10, 37)


from calculator import nitrogen_balance


def test_nitrogen_balance_negative():
    # 75 g protein = 12 g N; losses 14 + 4 = 18 → −6
    assert nitrogen_balance(75, 14) == -6.0


def test_nitrogen_balance_positive():
    # 125 g protein = 20 g N; losses 12 + 4 = 16 → +4
    assert nitrogen_balance(125, 12) == 4.0


def test_nitrogen_balance_custom_insensible():
    # 100 g protein = 16 g N; losses 10 + 2 = 12 → +4
    assert nitrogen_balance(100, 10, 2) == 4.0


def test_nitrogen_balance_bad_input():
    with pytest.raises(ValueError):
        nitrogen_balance(-1, 10)
    with pytest.raises(ValueError):
        nitrogen_balance(80, -2)
    with pytest.raises(ValueError):
        nitrogen_balance(80, 10, -1)


from calculator import refeeding_risk_nice


def test_refeeding_single_major_criterion():
    high, met = refeeding_risk_nice(15.5, 0, 0)
    assert high is True and "BMI < 16" in met


def test_refeeding_two_minor_criteria():
    # BMI 18 and 7 days poor intake → two minor criteria → high risk
    assert refeeding_risk_nice(18, 5, 7)[0] is True


def test_refeeding_one_minor_not_high():
    assert refeeding_risk_nice(18, 5, 2) == (False, ["BMI < 18.5"])
    assert refeeding_risk_nice(24, 0, 0) == (False, [])


def test_refeeding_bad_input():
    with pytest.raises(ValueError):
        refeeding_risk_nice(0, 5, 2)
    with pytest.raises(ValueError):
        refeeding_risk_nice(20, 120, 2)
    with pytest.raises(ValueError):
        refeeding_risk_nice(20, 5, -1)


from calculator import propofol_calories


def test_propofol_calories_1pct():
    # 50 mcg/kg/min × 70 kg = 210 mg/h = 21 mL/h → 504 mL/day → 554 kcal
    assert propofol_calories(50, 70) == (504.0, 554)


def test_propofol_calories_2pct_halves_volume():
    assert propofol_calories(50, 70, 20) == (252.0, 277)


def test_propofol_calories_zero_dose():
    assert propofol_calories(0, 80) == (0.0, 0)


def test_propofol_calories_bad_input():
    with pytest.raises(ValueError):
        propofol_calories(-5, 70)
    with pytest.raises(ValueError):
        propofol_calories(50, 0)
    with pytest.raises(ValueError):
        propofol_calories(50, 70, 5)


from calculator import aspen_nutrition_targets


def test_aspen_targets_normal_bmi():
    # 70 kg, 175 cm → BMI 22.9 → 25–30 kcal/kg, 1.2–2.0 g/kg actual weight
    kl, kh, pl, ph, bmi, _ = aspen_nutrition_targets(70, 175, "male")
    assert (kl, kh, pl, ph, bmi) == (1750, 2100, 84.0, 140.0, 22.9)


def test_aspen_targets_obese_class1():
    # 100 kg, 175 cm → BMI 32.7; IBW 70.6 → 11–14 kcal/kg actual, 2.0 g/kg IBW
    kl, kh, pl, ph, bmi, _ = aspen_nutrition_targets(100, 175, "male")
    assert (kl, kh, pl, ph) == (1100, 1400, 141.2, 141.2)


def test_aspen_targets_bmi_over_50_uses_ibw():
    # 160 kg, 170 cm → BMI 55.4; IBW 66.0 → 22–25 kcal/kg IBW, 2.5 g/kg IBW
    kl, kh, pl, ph, bmi, basis = aspen_nutrition_targets(160, 170, "male")
    assert (kl, kh, pl, ph) == (1452, 1650, 165.0, 165.0)
    assert "BMI > 50" in basis


def test_aspen_targets_bad_input():
    with pytest.raises(ValueError):
        aspen_nutrition_targets(0, 170, "male")
    with pytest.raises(ValueError):
        aspen_nutrition_targets(70, 0, "male")
    with pytest.raises(ValueError):
        aspen_nutrition_targets(70, 170, "x")


from calculator import kdigo_aki_stage


def test_kdigo_no_aki():
    assert kdigo_aki_stage(1.0, 1.1) == (0, [])


def test_kdigo_stage1_absolute_rise():
    stage, met = kdigo_aki_stage(1.0, 1.3)
    assert stage == 1 and "Cr rise ≥ 0.3 mg/dL" in met


def test_kdigo_stage_uses_worst_criterion():
    # Cr 2.2× baseline = stage 2; UO < 0.3 for 24 h = stage 3
    assert kdigo_aki_stage(1.0, 2.2)[0] == 2
    assert kdigo_aki_stage(1.0, 2.2, 0.2, 24)[0] == 3
    assert kdigo_aki_stage(2.0, 4.1)[0] == 3
    assert kdigo_aki_stage(1.0, 1.0, rrt=True)[0] == 3
    assert kdigo_aki_stage(1.0, 1.0, 0.4, 8)[0] == 1


def test_kdigo_bad_input():
    with pytest.raises(ValueError):
        kdigo_aki_stage(0, 1.0)
    with pytest.raises(ValueError):
        kdigo_aki_stage(1.0, 1.0, -1, 6)


from calculator import furosemide_stress_test


def test_fst_dose_naive_vs_exposed():
    assert furosemide_stress_test(80, True)[0] == 80.0
    assert furosemide_stress_test(80, False)[0] == 120.0


def test_fst_no_uo_returns_none():
    assert furosemide_stress_test(70, True) == (70.0, None)


def test_fst_threshold_200ml():
    assert furosemide_stress_test(70, True, 150)[1] is True
    assert furosemide_stress_test(70, True, 200)[1] is False


def test_fst_bad_input():
    with pytest.raises(ValueError):
        furosemide_stress_test(0, True)
    with pytest.raises(ValueError):
        furosemide_stress_test(70, True, -5)


from calculator import crrt_effluent_dose


def test_crrt_dose_post_dilution():
    # 1000 dialysate + 800 post + 200 UF = 2000 mL/h over 80 kg = 25 mL/kg/h
    assert crrt_effluent_dose(80, 1000, 800, 0, 200) == (2000, 25.0, 25.0)


def test_crrt_dose_pre_dilution_correction():
    # Qp = 200 × 60 × 0.7 = 8400; factor = 8400 / 10400; 2000/80 = 25 → 20.2
    eff, dose, corrected = crrt_effluent_dose(80, 0, 0, 2000, 0, 200, 0.30)
    assert (eff, dose) == (2000, 25.0)
    assert corrected == 20.2


def test_crrt_pre_dilution_needs_blood_flow():
    with pytest.raises(ValueError):
        crrt_effluent_dose(80, 0, 0, 1500)


def test_crrt_bad_input():
    with pytest.raises(ValueError):
        crrt_effluent_dose(0, 1000)
    with pytest.raises(ValueError):
        crrt_effluent_dose(70, -100, 500)
    with pytest.raises(ValueError):
        crrt_effluent_dose(70)


from calculator import citrate_calcium_ratio


def test_citrate_ratio_normal():
    # 2.3 / 1.15 = 2.0, gap 1.15
    assert citrate_calcium_ratio(2.3, 1.15) == (2.0, 1.15)


def test_citrate_ratio_accumulation():
    ratio, gap = citrate_calcium_ratio(2.8, 0.9)
    assert ratio == 3.11 and ratio > 2.5
    assert gap == 1.9


def test_citrate_ratio_mg_dl_conversion():
    # 9.2 mg/dL / 4.008 = 2.295 mmol/L; / 1.15 = 2.0
    assert citrate_calcium_ratio(9.2, 1.15, "mg/dL")[0] == 2.0


def test_citrate_ratio_bad_input():
    with pytest.raises(ValueError):
        citrate_calcium_ratio(0, 1.1)
    with pytest.raises(ValueError):
        citrate_calcium_ratio(1.0, 1.2)
    with pytest.raises(ValueError):
        citrate_calcium_ratio(2.3, 1.1, "mEq/L")


from calculator import mehran_cin_score


def test_mehran_zero():
    assert mehran_cin_score(False, False, False, 60, False, False, 50, 90) == 0


def test_mehran_all_items():
    # 5+5+5 + 4 + 3 + 3 + 3 (300 mL) + 6 (eGFR 15) = 34
    assert mehran_cin_score(True, True, True, 80, True, True, 300, 15) == 34


def test_mehran_egfr_bands():
    base = (False, False, False, 60, False, False, 0)
    assert mehran_cin_score(*base, 59) == 2
    assert mehran_cin_score(*base, 39) == 4
    assert mehran_cin_score(*base, 60) == 0


def test_mehran_bad_input():
    with pytest.raises(ValueError):
        mehran_cin_score(False, False, False, 60, False, False, -1, 90)


from calculator import kinetic_egfr


def test_kinetic_egfr_steady_state():
    # Stable creatinine reduces to SSPCr × eGFR / Cr = 1.0 × 100 / 2.0
    assert kinetic_egfr(1.0, 100, 2.0, 2.0, 24) == 50.0


def test_kinetic_egfr_rising():
    # mean 1.5; 100/1.5 × (1 − 24×1/(24×1.5)) = 66.67 × 0.3333 = 22.2
    assert kinetic_egfr(1.0, 100, 1.0, 2.0, 24) == 22.2


def test_kinetic_egfr_floor_and_recovery():
    assert kinetic_egfr(1.0, 100, 1.0, 3.0, 24) == 0.0
    # falling creatinine: 100/2.5 × (1 + 24×1/(24×1.5)) = 40 × 1.6667 = 66.7
    assert kinetic_egfr(1.0, 100, 3.0, 2.0, 24) == 66.7


def test_kinetic_egfr_bad_input():
    with pytest.raises(ValueError):
        kinetic_egfr(1.0, 100, 1.0, 2.0, 0)


from calculator import dialysis_kt_v


def test_ktv_with_uf():
    # R 0.3; −ln(0.268) = 1.3168 + (4 − 1.05) × 3 / 70 = 0.1264 → 1.44; URR 70 %
    assert dialysis_kt_v(70, 21, 4, 3, 70) == (1.44, 70.0)


def test_ktv_no_uf():
    # R 0.5; −ln(0.468) = 0.759 → 0.76; URR 50 %
    assert dialysis_kt_v(60, 30, 4, 0, 70) == (0.76, 50.0)


def test_ktv_urr_only_depends_on_ratio():
    assert dialysis_kt_v(100, 35, 3.5, 2, 80)[1] == 65.0


def test_ktv_bad_input():
    with pytest.raises(ValueError):
        dialysis_kt_v(60, 60, 4, 0, 70)
    with pytest.raises(ValueError):
        dialysis_kt_v(60, 30, 4, -1, 70)
    with pytest.raises(ValueError):
        dialysis_kt_v(60, 30, 0, 0, 70)


from calculator import electrolyte_free_water_clearance


def test_efwc_positive_loss():
    # 3000 × (1 − (40 + 30) / 140) = 1500 mL/day free-water loss
    assert electrolyte_free_water_clearance(3000, 40, 30, 140) == (1500, None)


def test_efwc_negative_retention():
    # SIADH-like urine: 1000 × (1 − (120 + 60) / 120) = −500
    assert electrolyte_free_water_clearance(1000, 120, 60, 120) == (-500, None)


def test_efwc_with_osmolar_clearance():
    # CH2O = 2000 × (1 − 600 / 300) = −2000
    assert electrolyte_free_water_clearance(2000, 70, 0, 140, 600, 300) == (1000, -2000)


def test_efwc_bad_input():
    with pytest.raises(ValueError):
        electrolyte_free_water_clearance(2000, 70, 0, 0)
    with pytest.raises(ValueError):
        electrolyte_free_water_clearance(-1, 70, 0, 140)


from calculator import urine_protein_creatinine_ratio


def test_upcr_normal():
    # 10 mg/dL protein / 100 mg/dL creatinine = 100 mg/g, 0.1 g/day
    assert urine_protein_creatinine_ratio(10, 100) == (100, 0.1)


def test_upcr_nephrotic():
    # 400 / 100 = 4000 mg/g ≈ 4 g/day
    assert urine_protein_creatinine_ratio(400, 100) == (4000, 4.0)


def test_upcr_zero_protein():
    assert urine_protein_creatinine_ratio(0, 80) == (0, 0.0)


def test_upcr_bad_input():
    with pytest.raises(ValueError):
        urine_protein_creatinine_ratio(30, 0)
    with pytest.raises(ValueError):
        urine_protein_creatinine_ratio(-1, 100)


from calculator import measured_creatinine_clearance


def test_measured_crcl_24h():
    # 100 mg/dL × 1440 mL / (1.0 × 1440 min) = 100 mL/min; excretion 1440 mg
    assert measured_creatinine_clearance(100, 1440, 1.0) == (100.0, None, 1440)


def test_measured_crcl_bsa_normalised():
    # 100 mL/min × 1.73 / 2.0 = 86.5
    assert measured_creatinine_clearance(100, 1440, 1.0, bsa_m2=2.0) == (100.0, 86.5, 1440)


def test_measured_crcl_short_collection():
    # 2-h ICU collection: 80 × 240 / (2.0 × 120) = 80 mL/min
    assert measured_creatinine_clearance(80, 240, 2.0, collection_minutes=120)[0] == 80.0


def test_measured_crcl_bad_input():
    with pytest.raises(ValueError):
        measured_creatinine_clearance(100, 1440, 0)
    with pytest.raises(ValueError):
        measured_creatinine_clearance(100, 1440, 1.0, collection_minutes=0)


from calculator import renal_failure_index


def test_rfi_prerenal():
    # 10 × 2.0 / 100 = 0.2
    assert renal_failure_index(10, 100, 2.0) == (0.2, "prerenal")


def test_rfi_intrinsic():
    # 60 × 3.0 / 30 = 6.0
    assert renal_failure_index(60, 30, 3.0) == (6.0, "intrinsic")


def test_rfi_indeterminate_boundary():
    # 20 × 1.0 / 10 = 2.0 → indeterminate (≤ 2)
    assert renal_failure_index(20, 10, 1.0) == (2.0, "indeterminate")


def test_rfi_bad_input():
    with pytest.raises(ValueError):
        renal_failure_index(10, 0, 1.0)
    with pytest.raises(ValueError):
        renal_failure_index(-1, 100, 1.0)


from calculator import bun_creatinine_ratio


def test_bun_cr_high():
    # 60 / 2.0 = 30 → high (prerenal / GI bleed)
    assert bun_creatinine_ratio(60, 2.0) == (30.0, "high")


def test_bun_cr_normal_boundary():
    # 20 / 1.0 = 20 → normal (≤ 20)
    assert bun_creatinine_ratio(20, 1.0) == (20.0, "normal")


def test_bun_cr_low():
    # 24 / 4.0 = 6 → low
    assert bun_creatinine_ratio(24, 4.0) == (6.0, "low")


def test_bun_cr_bad_input():
    with pytest.raises(ValueError):
        bun_creatinine_ratio(20, 0)
    with pytest.raises(ValueError):
        bun_creatinine_ratio(-1, 1.0)


from calculator import fractional_excretion_magnesium


def test_femg_renal_wasting():
    # UMg 3.5, PMg 1.0, UCr 50, PCr 1.0 → 3.5 / (0.7 × 50) × 100 = 10 % → renal
    assert fractional_excretion_magnesium(3.5, 1.0, 50, 1.0) == (10.0, "renal")


def test_femg_extrarenal():
    # UMg 0.7, PMg 1.0, UCr 100, PCr 1.0 → 0.7 / 70 × 100 = 1 % → extrarenal
    assert fractional_excretion_magnesium(0.7, 1.0, 100, 1.0) == (1.0, "extrarenal")


def test_femg_boundary():
    # exactly 2 % → extrarenal (> 2 required for renal)
    assert fractional_excretion_magnesium(1.4, 1.0, 100, 1.0) == (2.0, "extrarenal")


def test_femg_bad_input():
    with pytest.raises(ValueError):
        fractional_excretion_magnesium(1.0, 0, 100, 1.0)
    with pytest.raises(ValueError):
        fractional_excretion_magnesium(-1, 1.0, 100, 1.0)


from calculator import tmp_gfr_phosphate


def test_tmp_gfr_renal_wasting():
    # FE = 40 × 1 / (2 × 100) = 20 %, TRP 0.80 ≤ 0.86 → 0.80 × 2 = 1.6
    assert tmp_gfr_phosphate(40, 2.0, 100, 1.0) == (20.0, 1.6, "renal")


def test_tmp_gfr_extrarenal():
    # FE 1 %, TRP 0.99 → 0.297 / 0.208 × 2 = 2.856
    assert tmp_gfr_phosphate(2, 2.0, 100, 1.0) == (1.0, 2.86, "extrarenal")


def test_tmp_gfr_boundary():
    # FE exactly 5 % → extrarenal (> 5 required); TRP 0.95 → 0.285 / 0.24 = 1.1875
    assert tmp_gfr_phosphate(5, 1.0, 100, 1.0) == (5.0, 1.19, "extrarenal")


def test_tmp_gfr_bad_input():
    for args in ((-1, 2, 100, 1), (10, 0, 100, 1), (10, 2, 0, 1), (300, 2, 100, 1)):
        with pytest.raises(ValueError):
            tmp_gfr_phosphate(*args)


from calculator import urine_potassium_creatinine_ratio


def test_urine_k_cr_renal_wasting():
    # 40 mEq/L / 1.0 g/L = 40 mEq/g; / 8.84 = 4.52 mEq/mmol
    assert urine_potassium_creatinine_ratio(40, 100) == (40.0, 4.52, "renal")


def test_urine_k_cr_extrarenal():
    # 10 mEq/L / 2.0 g/L = 5 mEq/g; / 8.84 = 0.57 mEq/mmol
    assert urine_potassium_creatinine_ratio(10, 200) == (5.0, 0.57, "extrarenal")


def test_urine_k_cr_boundary():
    # exactly 13 mEq/g → extrarenal (> 13 required for renal)
    assert urine_potassium_creatinine_ratio(13, 100) == (13.0, 1.47, "extrarenal")


def test_urine_k_cr_bad_input():
    for args in ((-1, 100), (20, 0), (20, -5)):
        with pytest.raises(ValueError):
            urine_potassium_creatinine_ratio(*args)


from calculator import fractional_excretion_uric_acid


def test_feua_siadh_likely():
    # 30 × 0.8 / (3 × 50) = 16 %
    assert fractional_excretion_uric_acid(30, 3.0, 50, 0.8) == (16.0, "siadh_likely")


def test_feua_siadh_unlikely():
    # 24 × 1 / (6 × 100) = 4 %
    assert fractional_excretion_uric_acid(24, 6.0, 100, 1.0) == (4.0, "siadh_unlikely")


def test_feua_boundaries():
    # exactly 8 % and 12 % are both indeterminate
    assert fractional_excretion_uric_acid(32, 4.0, 100, 1.0) == (8.0, "indeterminate")
    assert fractional_excretion_uric_acid(48, 4.0, 100, 1.0) == (12.0, "indeterminate")


def test_feua_bad_input():
    for args in ((-1, 4, 100, 1), (30, 0, 100, 1), (30, 4, 0, 1), (30, 4, 100, 0)):
        with pytest.raises(ValueError):
            fractional_excretion_uric_acid(*args)


from calculator import furst_ratio


def test_furst_restriction_likely():
    # (20 + 10) / 120 = 0.25
    assert furst_ratio(20, 10, 120) == (0.25, "likely")


def test_furst_restriction_unlikely():
    # (120 + 60) / 120 = 1.5
    assert furst_ratio(120, 60, 120) == (1.5, "unlikely")


def test_furst_boundaries():
    # exactly 0.5 and 1.0 both fall in the middle band
    assert furst_ratio(40, 20, 120) == (0.5, "partial")
    assert furst_ratio(80, 40, 120) == (1.0, "partial")


def test_furst_bad_input():
    for args in ((-1, 20, 120), (40, -1, 120), (40, 20, 0)):
        with pytest.raises(ValueError):
            furst_ratio(*args)


from calculator import urine_osmolal_gap


def test_uog_impaired():
    # 400 - (2 x (40 + 30) + 560 / 2.8) = 400 - 340 = 60; NH4+ ~ 30
    assert urine_osmolal_gap(400, 40, 30, 560) == (60.0, 30.0, "impaired")


def test_uog_appropriate_with_glucose():
    # 800 - (2 x (20 + 30) + 280 / 2.8 + 180 / 18) = 800 - 210 = 590
    assert urine_osmolal_gap(800, 20, 30, 280, 180) == (590.0, 295.0, "appropriate")


def test_uog_boundaries_and_negative_gap():
    # exactly 150 and 400 are indeterminate; a negative gap gives NH4+ 0
    assert urine_osmolal_gap(350, 50, 50, 0) == (150.0, 75.0, "indeterminate")
    assert urine_osmolal_gap(600, 50, 50, 0) == (400.0, 200.0, "indeterminate")
    assert urine_osmolal_gap(190, 50, 50, 0) == (-10.0, 0.0, "impaired")


def test_uog_bad_input():
    for args in ((0, 40, 30, 500), (400, -1, 30, 500), (400, 40, -1, 500), (400, 40, 30, -1), (400, 40, 30, 500, -1)):
        with pytest.raises(ValueError):
            urine_osmolal_gap(*args)


from calculator import calcium_creatinine_clearance_ratio


def test_cccr_fhh_likely():
    # 5 × 1 / (10 × 100) = 0.005
    assert calcium_creatinine_clearance_ratio(5, 10, 100, 1.0) == (0.005, "fhh_likely")


def test_cccr_phpt_likely():
    # 30 × 0.8 / (12 × 50) = 0.04
    assert calcium_creatinine_clearance_ratio(30, 12, 50, 0.8) == (0.04, "phpt_likely")


def test_cccr_boundaries():
    # exactly 0.01 and 0.02 are both indeterminate
    assert calcium_creatinine_clearance_ratio(10, 10, 100, 1.0) == (0.01, "indeterminate")
    assert calcium_creatinine_clearance_ratio(20, 10, 100, 1.0) == (0.02, "indeterminate")


def test_cccr_bad_input():
    for args in ((-1, 10, 100, 1), (10, 0, 100, 1), (10, 10, 0, 1), (10, 10, 100, 0)):
        with pytest.raises(ValueError):
            calcium_creatinine_clearance_ratio(*args)


from calculator import ich_score


def test_ich_minimum():
    assert ich_score(15, 10, False, False, 60) == (0, 0)


def test_ich_maximum():
    # GCS 3 (2) + volume (1) + IVH (1) + infratentorial (1) + age (1) = 6
    assert ich_score(3, 60, True, True, 85) == (6, 100)


def test_ich_boundaries():
    # GCS bands: 4 | 5–12 | 13; volume 30 mL and age 80 each score
    assert [ich_score(g, 0, False, False, 50)[0] for g in (4, 5, 12, 13)] == [2, 1, 1, 0]
    assert ich_score(15, 29.9, False, False, 79) == (0, 0)
    assert ich_score(15, 30, False, False, 79) == (1, 13)
    assert ich_score(15, 30, False, False, 80) == (2, 26)
    assert ich_score(12, 30, True, False, 79) == (3, 72)
    assert ich_score(4, 30, True, False, 79) == (4, 97)


def test_ich_bad_input():
    for args in ((2, 10, False, False, 60), (16, 10, False, False, 60), (10.5, 10, False, False, 60),
                 (15, -1, False, False, 60), (15, 10, False, False, -1)):
        with pytest.raises(ValueError):
            ich_score(*args)


from calculator import wfns_grade


def test_wfns_grade_1():
    assert wfns_grade(15, False) == 1
    assert wfns_grade(15, True) == 1


def test_wfns_motor_deficit_splits_2_and_3():
    assert [wfns_grade(g, False) for g in (14, 13)] == [2, 2]
    assert [wfns_grade(g, True) for g in (14, 13)] == [3, 3]


def test_wfns_boundaries():
    # below GCS 13 the motor deficit is irrelevant
    for deficit in (False, True):
        assert [wfns_grade(g, deficit) for g in (12, 7, 6, 3)] == [4, 4, 5, 5]


def test_wfns_bad_input():
    for gcs in (2, 16, 13.5):
        with pytest.raises(ValueError):
            wfns_grade(gcs, False)


from calculator import modified_fisher_scale


def test_modified_fisher_no_blood():
    assert modified_fisher_scale("none", False) == (0, 1.0)


def test_modified_fisher_thin():
    assert modified_fisher_scale("thin", False) == (1, 1.0)
    assert modified_fisher_scale("thin", True) == (2, 1.6)


def test_modified_fisher_thick():
    assert modified_fisher_scale("thick", False) == (3, 1.6)
    assert modified_fisher_scale("thick", True) == (4, 2.2)


def test_modified_fisher_bad_input():
    for args in (("none", True), ("diffuse", False), ("", False)):
        with pytest.raises(ValueError):
            modified_fisher_scale(*args)


from calculator import four_score, FOUR_SCORE_ITEMS


def test_four_score_range():
    assert four_score([0, 0, 0, 0]) == 0
    assert four_score([4, 4, 4, 4]) == 16


def test_four_score_intubated():
    # eyes open to pain 1, localising 3, reflexes present 4, breathing above ventilator 1
    assert four_score([1, 3, 4, 1]) == 9


def test_four_score_items_complete():
    assert [name for name, _ in FOUR_SCORE_ITEMS] == [
        "Eye response", "Motor response", "Brainstem reflexes", "Respiration"]
    assert all(len(levels) == 5 for _, levels in FOUR_SCORE_ITEMS)


def test_four_score_bad_input():
    for scores in ([4, 4, 4], [4, 4, 4, 5], [-1, 4, 4, 4], [1.5, 4, 4, 4]):
        with pytest.raises(ValueError):
            four_score(scores)


from calculator import hunt_hess_grade, HUNT_HESS_LEVELS


def test_hunt_hess_unadjusted():
    assert [hunt_hess_grade(g) for g in range(1, 6)] == [1, 2, 3, 4, 5]


def test_hunt_hess_systemic_disease_adds_one():
    # raised by one grade, capped at 5
    assert [hunt_hess_grade(g, True) for g in range(1, 6)] == [2, 3, 4, 5, 5]


def test_hunt_hess_levels_complete():
    assert len(HUNT_HESS_LEVELS) == 5


def test_hunt_hess_bad_input():
    for level in (0, 6, 2.5, -1):
        with pytest.raises(ValueError):
            hunt_hess_grade(level)


from calculator import abc2_haematoma_volume


def test_abc2_typical():
    # C = 8 x 5 mm = 4 cm; 5 x 4 x 4 / 2 = 40 mL
    assert abc2_haematoma_volume(5, 4, 8, 5) == 40.0


def test_abc2_half_slices():
    # C = 2.5 x 10 mm = 2.5 cm; 4 x 3 x 2.5 / 2 = 15 mL
    assert abc2_haematoma_volume(4, 3, 2.5, 10) == 15.0


def test_abc2_feeds_ich_score():
    # 5 x 4 x 3 / 2 = 30 mL, exactly the ICH score volume threshold
    volume = abc2_haematoma_volume(5, 4, 6, 5)
    assert volume == 30.0
    assert ich_score(15, volume, False, False, 60)[0] == 1


def test_abc2_bad_input():
    for args in ((0, 0, 8, 5), (5, -1, 8, 5), (5, 4, 0, 5), (5, 4, 8, 0), (4, 5, 8, 5), (5, 4, 2.3, 5)):
        with pytest.raises(ValueError):
            abc2_haematoma_volume(*args)


from calculator import abcd2_score


def test_abcd2_range():
    assert abcd2_score(40, 120, 80, "other", 5, False) == (0, 1.0)
    # age 1 + BP 1 + weakness 2 + duration 2 + diabetes 1 = 7
    assert abcd2_score(75, 160, 95, "weakness", 90, True) == (7, 8.1)


def test_abcd2_item_boundaries():
    assert [abcd2_score(a, 120, 80, "other", 5, False)[0] for a in (59, 60)] == [0, 1]
    # either pressure alone is enough, and both together still score 1
    assert [abcd2_score(40, s, d, "other", 5, False)[0]
            for s, d in ((139, 89), (140, 80), (120, 90), (140, 90))] == [0, 1, 1, 1]
    assert [abcd2_score(40, 120, 80, "other", t, False)[0] for t in (9, 10, 59, 60)] == [0, 1, 1, 2]
    assert abcd2_score(40, 120, 80, "speech", 5, False)[0] == 1


def test_abcd2_risk_bands():
    assert abcd2_score(60, 120, 80, "weakness", 5, False) == (3, 1.0)
    assert abcd2_score(60, 140, 80, "weakness", 5, False) == (4, 4.1)
    assert abcd2_score(60, 140, 80, "weakness", 10, False) == (5, 4.1)
    assert abcd2_score(60, 140, 80, "weakness", 60, False) == (6, 8.1)


def test_abcd2_bad_input():
    for args in ((-1, 120, 80, "other", 5, False), (60, 0, 80, "other", 5, False),
                 (60, 120, 0, "other", 5, False), (60, 120, 80, "numbness", 5, False),
                 (60, 120, 80, "other", -1, False)):
        with pytest.raises(ValueError):
            abcd2_score(*args)


from calculator import nihss, NIHSS_ITEMS


def test_nihss_range():
    assert nihss([0] * 15) == (0, "no symptoms", 0)
    # published item maxima: 3+2+2+2+3+3+4+4+4+4+2+2+3+2+2 = 42
    maxima = [3, 2, 2, 2, 3, 3, 4, 4, 4, 4, 2, 2, 3, 2, 2]
    assert [len(levels) - 1 for _, levels, _ in NIHSS_ITEMS] == maxima
    assert nihss(maxima) == (42, "severe", 0)


def test_nihss_severity_bands():
    def with_total(total):
        scores = []
        for _, levels, _ in NIHSS_ITEMS:
            scores.append(min(total, len(levels) - 1))
            total -= scores[-1]
        return scores
    assert [nihss(with_total(t))[:2] for t in (1, 4, 5, 15, 16, 20, 21)] == [
        (1, "minor"), (4, "minor"), (5, "moderate"), (15, "moderate"),
        (16, "moderate to severe"), (20, "moderate to severe"), (21, "severe")]


def test_nihss_untestable_items():
    # left arm amputated, intubated (dysarthria): both add 0 and are counted
    scores = [0] * 15
    scores[6] = scores[13] = None
    scores[8] = 3
    assert nihss(scores) == (3, "minor", 2)


def test_nihss_bad_input():
    for i, bad in ((0, 4), (1, 3), (6, 5), (12, -1), (3, 1.5), (0, None), (12, None)):
        scores = [0] * 15
        scores[i] = bad
        with pytest.raises(ValueError):
            nihss(scores)
    with pytest.raises(ValueError):
        nihss([0] * 14)


from calculator import revised_trauma_score


def test_rts_range():
    assert revised_trauma_score(15, 120, 16) == (7.8408, 12)
    assert revised_trauma_score(3, 0, 0) == (0.0, 0)


def test_rts_weighted_example():
    # codes 1, 3, 3: 0.9368 + 2.1978 + 0.8724 = 4.007
    assert revised_trauma_score(5, 80, 35) == (4.007, 7)


def test_rts_code_boundaries():
    # the other two variables stay at code 4, so the triage RTS is 8 + the code
    assert [revised_trauma_score(g, 120, 16)[1] - 8 for g in (3, 4, 5, 6, 8, 9, 12, 13)] == [0, 1, 1, 2, 2, 3, 3, 4]
    assert [revised_trauma_score(15, s, 16)[1] - 8 for s in (0, 1, 49, 50, 75, 76, 89, 90)] == [0, 1, 1, 2, 2, 3, 3, 4]
    assert [revised_trauma_score(15, 120, r)[1] - 8 for r in (0, 1, 5, 6, 9, 10, 29, 30)] == [0, 1, 1, 2, 2, 4, 4, 3]


def test_rts_bad_input():
    for args in ((2, 120, 16), (16, 120, 16), (10.5, 120, 16), (15, -1, 16), (15, 120, -1)):
        with pytest.raises(ValueError):
            revised_trauma_score(*args)


from calculator import injury_severity_score, ISS_REGIONS


def test_iss_three_highest_regions():
    assert len(ISS_REGIONS) == 6
    # 4^2 + 3^2 + 3^2 = 34; the AIS 2 and 1 regions are ignored
    assert injury_severity_score([3, 1, 4, 2, 3, 0]) == 34
    assert injury_severity_score([0, 3, 2, 4, 1, 3]) == 34


def test_iss_range():
    assert injury_severity_score([0] * 6) == 0
    assert injury_severity_score([5, 0, 0, 0, 0, 0]) == 25
    assert injury_severity_score([5] * 6) == 75


def test_iss_ais_6_sets_maximum():
    for i in range(6):
        ais = [0] * 6
        ais[i] = 6
        assert injury_severity_score(ais) == 75


def test_iss_bad_input():
    for ais in ([0] * 5, [0] * 7, [7, 0, 0, 0, 0, 0], [0, -1, 0, 0, 0, 0], [6, 0, 0, 0, 0, 2.5], [None] + [0] * 5):
        with pytest.raises(ValueError):
            injury_severity_score(ais)


from calculator import triss_survival


def test_triss_blunt():
    # b = -0.4499 + 0.8085 x 7.8408 - 0.0835 x 25 = 3.8019 -> 97.8 %
    assert triss_survival(7.8408, 25, 30, "blunt") == 97.8
    # RTS 0, ISS 75, age index 1: b = -0.4499 - 6.2625 - 1.743 = -8.4554 -> 0.0 %
    assert triss_survival(0, 75, 80, "blunt") == 0.0


def test_triss_penetrating():
    # b = -2.5355 + 0.9934 x 4.007 - 0.0651 x 25 = -0.1824 -> 45.5 %
    assert triss_survival(4.007, 25, 30, "penetrating") == 45.5


def test_triss_age_boundaries():
    # age index switches at 55: b = 0.7023 -> 66.9 %, minus 1.743 = -1.0407 -> 26.1 %
    assert [triss_survival(4.007, 25, a, "blunt") for a in (54, 55)] == [66.9, 26.1]
    # under 15 the blunt coefficients apply whatever the mechanism
    assert triss_survival(4.007, 25, 14, "penetrating") == 66.9
    assert triss_survival(4.007, 25, 15, "penetrating") == 45.5


def test_triss_bad_input():
    for args in ((-0.1, 25, 30, "blunt"), (12, 25, 30, "blunt"), (7, -1, 30, "blunt"), (7, 76, 30, "blunt"),
                 (7, 10.5, 30, "blunt"), (7, 25, -1, "blunt"), (7, 25, 30, "burn")):
        with pytest.raises(ValueError):
            triss_survival(*args)


from calculator import abc_transfusion_score


def test_abc_transfusion_range():
    assert abc_transfusion_score(False, 120, 80, False) == 0
    assert abc_transfusion_score(True, 70, 140, True) == 4


def test_abc_transfusion_single_items():
    assert abc_transfusion_score(True, 120, 80, False) == 1
    assert abc_transfusion_score(False, 120, 80, True) == 1


def test_abc_transfusion_boundaries():
    assert [abc_transfusion_score(False, s, 80, False) for s in (0, 90, 91)] == [1, 1, 0]
    assert [abc_transfusion_score(False, 120, h, False) for h in (119, 120)] == [0, 1]


def test_abc_transfusion_bad_input():
    for args in ((False, -1, 80, False), (False, 120, -1, False)):
        with pytest.raises(ValueError):
            abc_transfusion_score(*args)


from calculator import vasoactive_inotropic_score


def test_vis_single_drugs():
    assert vasoactive_inotropic_score() == 0
    assert vasoactive_inotropic_score(dopamine=5) == 5
    assert vasoactive_inotropic_score(dobutamine=7.5) == 7.5
    assert vasoactive_inotropic_score(epinephrine=0.05) == 5
    assert vasoactive_inotropic_score(norepinephrine=0.2) == 20
    assert vasoactive_inotropic_score(milrinone=0.5) == 5


def test_vis_vasopressin_uses_weight():
    # 0.04 U/min / 80 kg = 0.0005 U/kg/min x 10 000 = 5
    assert vasoactive_inotropic_score(vasopressin_u_min=0.04, weight_kg=80) == 5
    assert vasoactive_inotropic_score(vasopressin_u_min=0.04, weight_kg=40) == 10


def test_vis_combined():
    # 3 + 5 + 10 + 30 + 2.5 + 5 = 55.5
    assert vasoactive_inotropic_score(3, 5, 0.1, 0.3, 0.25, 0.04, 80) == 55.5


def test_vis_bad_input():
    for kw in ({"dopamine": -1}, {"norepinephrine": -0.1}, {"vasopressin_u_min": -0.01, "weight_kg": 80},
               {"vasopressin_u_min": 0.04}, {"dopamine": 5, "weight_kg": 0}):
        with pytest.raises(ValueError):
            vasoactive_inotropic_score(**kw)


from calculator import lrinec_score


def test_lrinec_range():
    assert lrinec_score(10, 8, 14, 140, 1.0, 100) == 0
    # 4 + 2 + 2 + 2 + 2 + 1 = 13
    assert lrinec_score(300, 30, 9, 128, 2.5, 250) == 13


def test_lrinec_banded_items():
    assert [lrinec_score(10, w, 14, 140, 1.0, 100) for w in (14.9, 15, 25, 25.1)] == [0, 1, 1, 2]
    assert [lrinec_score(10, 8, h, 140, 1.0, 100) for h in (13.6, 13.5, 11, 10.9)] == [0, 1, 1, 2]


def test_lrinec_single_thresholds():
    assert [lrinec_score(c, 8, 14, 140, 1.0, 100) for c in (149.9, 150)] == [0, 4]
    assert [lrinec_score(10, 8, 14, n, 1.0, 100) for n in (135, 134.9)] == [0, 2]
    assert [lrinec_score(10, 8, 14, 140, c, 100) for c in (1.6, 1.61)] == [0, 2]
    assert [lrinec_score(10, 8, 14, 140, 1.0, g) for g in (180, 181)] == [0, 1]


def test_lrinec_bad_input():
    good = [10, 8, 14, 140, 1.0, 100]
    for i, bad in ((0, -1), (1, -1), (2, 0), (3, 0), (4, 0), (5, 0)):
        args = list(good)
        args[i] = bad
        with pytest.raises(ValueError):
            lrinec_score(*args)


from calculator import scorten


def test_scorten_mortality_bands():
    args = [30, False, 80, 5, 5, 6, 24]
    expected = [3.2, 3.2, 12.1, 35.3, 58.3, 90.0, 90.0, 90.0]
    assert scorten(*args) == (0, 3.2)
    for i, abnormal in enumerate((60, True, 130, 40, 15, 20, 15)):
        args[i] = abnormal
        assert scorten(*args) == (i + 1, expected[i + 1])


def test_scorten_single_items():
    base = [30, False, 80, 5, 5, 6, 24]
    for i, abnormal in enumerate((60, True, 130, 40, 15, 20, 15)):
        args = list(base)
        args[i] = abnormal
        assert scorten(*args)[0] == 1


def test_scorten_boundaries_do_not_score():
    assert scorten(40, False, 120, 10, 10, 14, 20) == (0, 3.2)
    assert scorten(40.1, False, 121, 10.1, 10.1, 14.1, 19.9)[0] == 6


def test_scorten_bad_input():
    base = [30, False, 80, 5, 5, 6, 24]
    for i, bad in ((0, -1), (2, -1), (3, -1), (3, 101), (4, -1), (5, -1), (6, -1)):
        args = list(base)
        args[i] = bad
        with pytest.raises(ValueError):
            scorten(*args)


from calculator import revised_baux_score


def test_revised_baux_without_inhalation_is_original_baux():
    assert revised_baux_score(40, 30, False) == 70
    assert revised_baux_score(0, 12.5, False) == 12.5


def test_revised_baux_inhalation_adds_17():
    assert revised_baux_score(40, 30, True) == 87
    assert revised_baux_score(70, 55, True) == 142


def test_revised_baux_tbsa_limits():
    assert revised_baux_score(20, 100, False) == 120
    for tbsa in (0, -1, 100.1):
        with pytest.raises(ValueError):
            revised_baux_score(20, tbsa, False)


def test_revised_baux_negative_age():
    with pytest.raises(ValueError):
        revised_baux_score(-1, 20, False)


from calculator import abbreviated_burn_severity_index


def test_absi_range():
    assert abbreviated_burn_severity_index(10, "male", 5, False, False) == (2, "≥ 99 %")
    # 1 + 5 + 1 + 1 + 10 = 18
    assert abbreviated_burn_severity_index(90, "female", 100, True, True) == (18, "≤ 10 %")


def test_absi_age_and_tbsa_bands():
    ages = (0, 20, 20.9, 21, 40, 41, 60, 61, 80, 81, 101)
    assert [abbreviated_burn_severity_index(a, "male", 5, False, False)[0] - 1 for a in ages] == [
        1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    sizes = (0.5, 10, 10.5, 20, 21, 90, 91, 100)
    assert [abbreviated_burn_severity_index(10, "male", t, False, False)[0] - 1 for t in sizes] == [
        1, 1, 2, 2, 3, 9, 10, 10]


def test_absi_single_items_and_survival_bands():
    for args in (("female", 5, False, False), ("male", 5, True, False), ("male", 5, False, True)):
        assert abbreviated_burn_severity_index(10, *args)[0] == 3
    # age 10, male: score = 1 + TBSA points, plus 1 each for inhalation and full thickness
    got = [abbreviated_burn_severity_index(10, "male", t, True, True) for t in (10, 20, 30, 40, 50, 60, 70, 80, 90)]
    assert got == [(4, "98 %"), (5, "98 %"), (6, "80–90 %"), (7, "80–90 %"), (8, "50–70 %"), (9, "50–70 %"),
                   (10, "20–40 %"), (11, "20–40 %"), (12, "≤ 10 %")]


def test_absi_bad_input():
    for args in ((-1, "male", 20), (30, "x", 20), (30, "male", 0), (30, "male", 100.1)):
        with pytest.raises(ValueError):
            abbreviated_burn_severity_index(*args, False, False)


from calculator import mgap_score


def test_mgap_range():
    assert mgap_score(False, 15, 30, 130) == (29, "low", 2.8)
    assert mgap_score(True, 3, 70, 40) == (3, "high", 48.0)


def test_mgap_items_and_boundaries():
    assert mgap_score(True, 15, 30, 130)[0] == 25
    assert [mgap_score(False, 15, a, 130)[0] for a in (59.9, 60)] == [29, 24]
    assert [mgap_score(False, 15, 30, s)[0] for s in (0, 59, 60, 120, 121)] == [24, 24, 27, 27, 29]


def test_mgap_risk_groups():
    # blunt, age < 60, SBP > 120: score = GCS + 14
    assert [mgap_score(False, g, 30, 130)[:2] for g in (3, 4, 8, 9)] == [
        (17, "high"), (18, "intermediate"), (22, "intermediate"), (23, "low")]


def test_mgap_bad_input():
    for args in ((2, 30, 120), (16, 30, 120), (14.5, 30, 120), (15, -1, 120), (15, 30, -1)):
        with pytest.raises(ValueError):
            mgap_score(False, *args)


from calculator import gap_score


def test_gap_range():
    assert gap_score(15, 30, 130) == (24, "low")
    assert gap_score(3, 70, 40) == (3, "high")


def test_gap_items_and_boundaries():
    assert [gap_score(15, a, 130)[0] for a in (59.9, 60)] == [24, 21]
    assert [gap_score(15, 30, s)[0] for s in (0, 59, 60, 120, 121)] == [18, 18, 22, 22, 24]


def test_gap_risk_groups():
    # age >= 60, SBP 60-120: score = GCS + 4
    assert [gap_score(g, 70, 100) for g in (6, 7, 14, 15)] == [
        (10, "high"), (11, "moderate"), (18, "moderate"), (19, "low")]


def test_gap_bad_input():
    for args in ((2, 30, 120), (16, 30, 120), (14.5, 30, 120), (15, -1, 120), (15, 30, -1)):
        with pytest.raises(ValueError):
            gap_score(*args)


from calculator import reverse_shock_index_gcs


def test_rsig_typical():
    # 120 / 80 x 15 = 22.5
    assert reverse_shock_index_gcs(120, 80, 15) == 22.5
    # 90 / 120 x 8 = 6.0
    assert reverse_shock_index_gcs(90, 120, 8) == 6.0


def test_rsig_rounding_and_zero_pressure():
    # 100 / 90 x 13 = 14.444
    assert reverse_shock_index_gcs(100, 90, 13) == 14.44
    assert reverse_shock_index_gcs(0, 100, 3) == 0


def test_rsig_scales_with_each_input():
    assert reverse_shock_index_gcs(120, 60, 10) == 2 * reverse_shock_index_gcs(120, 120, 10)
    assert reverse_shock_index_gcs(120, 60, 12) == 2 * reverse_shock_index_gcs(120, 60, 6)


def test_rsig_bad_input():
    for args in ((-1, 80, 15), (120, 0, 15), (120, -5, 15), (120, 80, 2), (120, 80, 16), (120, 80, 14.5)):
        with pytest.raises(ValueError):
            reverse_shock_index_gcs(*args)


from calculator import big_score


def test_big_worked_examples():
    # 10 + 2.5 x 3.6 + 9 = 28; x = 0.392 -> 59.7 %
    assert big_score(10, 3.6, 6) == (28.0, 59.7)
    # score 26: x = -0.008 -> 49.8 %
    assert big_score(12, 2, 6) == (26.0, 49.8)


def test_big_mild_injury():
    # 0 + 2.5 + 0 = 2.5; x = -4.708 -> 0.9 %
    assert big_score(0, 1, 15) == (2.5, 0.9)


def test_big_item_weights_and_negative_deficit():
    base = big_score(5, 1, 10)[0]
    assert big_score(6, 1, 10)[0] - base == 1
    assert big_score(5, 2, 10)[0] - base == 2.5
    assert big_score(5, 1, 9)[0] - base == 1
    assert big_score(-3, 1, 15)[0] == -0.5


def test_big_bad_input():
    for args in ((5, 0, 15), (5, -1, 15), (5, 1, 2), (5, 1, 16), (5, 1, 14.5), (41, 1, 15), (float("nan"), 1, 15)):
        with pytest.raises(ValueError):
            big_score(*args)


from calculator import nexus_cspine, NEXUS_ITEMS


def test_nexus_low_risk():
    assert nexus_cspine([False] * 5) == 0


def test_nexus_any_single_item_fails_the_rule():
    assert len(NEXUS_ITEMS) == 5
    for i in range(5):
        assert nexus_cspine(j == i for j in range(5)) == 1


def test_nexus_counts_items():
    assert nexus_cspine([True, False, True, False, True]) == 3
    assert nexus_cspine([True] * 5) == 5


def test_nexus_bad_input():
    for answers in ([False] * 4, [False] * 6, [None] + [False] * 4, [2] + [False] * 4):
        with pytest.raises(ValueError):
            nexus_cspine(answers)


from calculator import canadian_cspine_rule, CCR_LOW_RISK_ITEMS

CCR_NONE = [False] * 5


def test_ccr_high_risk_overrides_everything():
    everything_reassuring = [True] * 5
    for args in ((65, 15, False, False), (30, 15, True, False), (30, 15, False, True)):
        assert canadian_cspine_rule(*args, everything_reassuring, True) == (True, "high_risk")
    assert canadian_cspine_rule(64.9, 15, False, False, everything_reassuring, True) == (False, "cleared")


def test_ccr_needs_a_low_risk_factor():
    assert len(CCR_LOW_RISK_ITEMS) == 5
    assert canadian_cspine_rule(30, 15, False, False, CCR_NONE, True) == (True, "no_low_risk")
    for i in range(5):
        assert canadian_cspine_rule(30, 15, False, False, (j == i for j in range(5)), True) == (False, "cleared")


def test_ccr_rotation_decides_last():
    low = [False, True, False, False, False]
    assert canadian_cspine_rule(30, 15, False, False, low, False) == (True, "rotation")
    assert canadian_cspine_rule(16, 15, False, False, low, True) == (False, "cleared")


def test_ccr_not_applicable_and_bad_input():
    for age, gcs in ((30, 14), (30, 16), (30, 2), (15.9, 15), (-1, 15), (float("nan"), 15)):
        with pytest.raises(ValueError):
            canadian_cspine_rule(age, gcs, False, False, CCR_NONE, True)
    for low, rotate in (([False] * 4, True), ([None] + [False] * 4, True), (CCR_NONE, None)):
        with pytest.raises(ValueError):
            canadian_cspine_rule(30, 15, False, False, low, rotate)


from calculator import canadian_ct_head_rule, CCHR_HIGH_RISK_ITEMS, CCHR_MEDIUM_RISK_ITEMS

CCHR_NO_HIGH, CCHR_NO_MEDIUM = [False] * 4, [False] * 2


def test_cchr_low_risk():
    for gcs in (13, 14, 15):
        assert canadian_ct_head_rule(30, gcs, CCHR_NO_HIGH, CCHR_NO_MEDIUM) == (False, "low", 0)


def test_cchr_any_single_factor_indicates_ct():
    assert (len(CCHR_HIGH_RISK_ITEMS), len(CCHR_MEDIUM_RISK_ITEMS)) == (4, 2)
    for i in range(4):
        assert canadian_ct_head_rule(30, 15, (j == i for j in range(4)), CCHR_NO_MEDIUM) == (True, "high", 1)
    for i in range(2):
        assert canadian_ct_head_rule(30, 15, CCHR_NO_HIGH, (j == i for j in range(2))) == (True, "medium", 1)


def test_cchr_age_boundary_and_high_outranks_medium():
    assert canadian_ct_head_rule(64.9, 15, CCHR_NO_HIGH, CCHR_NO_MEDIUM) == (False, "low", 0)
    assert canadian_ct_head_rule(65, 15, CCHR_NO_HIGH, CCHR_NO_MEDIUM) == (True, "high", 1)
    assert canadian_ct_head_rule(65, 13, [True] * 4, [True] * 2) == (True, "high", 7)


def test_cchr_not_applicable_and_bad_input():
    for age, gcs in ((30, 12), (30, 16), (30, 14.5), (15.9, 15), (float("nan"), 15)):
        with pytest.raises(ValueError):
            canadian_ct_head_rule(age, gcs, CCHR_NO_HIGH, CCHR_NO_MEDIUM)
    for high, medium in (([False] * 3, CCHR_NO_MEDIUM), (CCHR_NO_HIGH, [False] * 3),
                         ([None] + [False] * 3, CCHR_NO_MEDIUM), (CCHR_NO_HIGH, [2, False])):
        with pytest.raises(ValueError):
            canadian_ct_head_rule(30, 15, high, medium)


from calculator import new_orleans_criteria, NOC_ITEMS

NOC_NONE = [False] * 6


def test_noc_no_criteria():
    assert new_orleans_criteria(30, 15, NOC_NONE) == (False, 0)


def test_noc_any_single_finding_indicates_ct():
    assert len(NOC_ITEMS) == 6
    for i in range(6):
        assert new_orleans_criteria(30, 15, (j == i for j in range(6))) == (True, 1)


def test_noc_age_boundary_and_maximum():
    assert new_orleans_criteria(60, 15, NOC_NONE) == (False, 0)
    assert new_orleans_criteria(61, 15, NOC_NONE) == (True, 1)
    assert new_orleans_criteria(61, 15, [True] * 6) == (True, 7)


def test_noc_not_applicable_and_bad_input():
    for age, gcs in ((30, 14), (30, 16), (30, 2), (2.9, 15), (float("nan"), 15)):
        with pytest.raises(ValueError):
            new_orleans_criteria(age, gcs, NOC_NONE)
    for findings in ([False] * 5, [False] * 7, [None] + [False] * 5, [2] + [False] * 5):
        with pytest.raises(ValueError):
            new_orleans_criteria(30, 15, findings)


from calculator import apache_ii

APACHE_NORMAL = dict(temperature_c=37, map_mmhg=85, heart_rate=80, resp_rate=16, fio2=0.21, pao2=90, paco2=40,
                     ph=7.4, sodium=140, potassium=4, creatinine=1.0, acute_renal_failure=False, haematocrit=40,
                     wbc=8, gcs=15, age=30)


def _apache(**changes):
    return apache_ii(**{**APACHE_NORMAL, **changes})


def test_apache_ii_range():
    assert _apache() == (0, 0, 0, 0)
    worst = _apache(temperature_c=42, map_mmhg=40, heart_rate=190, resp_rate=55, fio2=1.0, pao2=60, ph=7.0, sodium=105,
                    potassium=7.5, creatinine=5, acute_renal_failure=True, haematocrit=15, wbc=0.5, gcs=3, age=80,
                    chronic="nonoperative_or_emergency")
    assert worst == (71, 60, 6, 5)


def test_apache_ii_physiology_bands():
    bands = {
        "temperature_c": ((41, 4), (40.9, 3), (39, 3), (38.9, 1), (38.5, 1), (38.4, 0), (36, 0), (35.9, 1), (34, 1),
                          (33.9, 2), (32, 2), (31.9, 3), (30, 3), (29.9, 4)),
        "map_mmhg": ((160, 4), (159, 3), (130, 3), (129, 2), (110, 2), (109, 0), (70, 0), (69, 2), (50, 2), (49, 4)),
        "heart_rate": ((180, 4), (179, 3), (140, 3), (139, 2), (110, 2), (109, 0), (70, 0), (69, 2), (55, 2), (54, 3),
                       (40, 3), (39, 4)),
        "resp_rate": ((50, 4), (49, 3), (35, 3), (34, 1), (25, 1), (24, 0), (12, 0), (11, 1), (10, 1), (9, 2), (6, 2),
                      (5, 4)),
        "ph": ((7.7, 4), (7.69, 3), (7.6, 3), (7.59, 1), (7.5, 1), (7.49, 0), (7.33, 0), (7.32, 2), (7.25, 2),
               (7.24, 3), (7.15, 3), (7.14, 4)),
        "sodium": ((180, 4), (179, 3), (160, 3), (159, 2), (155, 2), (154, 1), (150, 1), (149, 0), (130, 0), (129, 2),
                   (120, 2), (119, 3), (111, 3), (110, 4)),
        "potassium": ((7, 4), (6.9, 3), (6, 3), (5.9, 1), (5.5, 1), (5.4, 0), (3.5, 0), (3.4, 1), (3, 1), (2.9, 2),
                      (2.5, 2), (2.4, 4)),
        "haematocrit": ((60, 4), (59.9, 2), (50, 2), (49.9, 1), (46, 1), (45.9, 0), (30, 0), (29.9, 2), (20, 2),
                        (19.9, 4)),
        "wbc": ((40, 4), (39.9, 2), (20, 2), (19.9, 1), (15, 1), (14.9, 0), (3, 0), (2.9, 2), (1, 2), (0.9, 4)),
        "creatinine": ((3.5, 4), (3.4, 3), (2, 3), (1.9, 2), (1.5, 2), (1.4, 0), (0.6, 0), (0.5, 2)),
        "gcs": ((15, 0), (14, 1), (3, 12)),
    }
    for name, cases in bands.items():
        for value, points in cases:
            assert _apache(**{name: value})[1] == points, (name, value)


def test_apache_ii_oxygenation_renal_failure_age_and_chronic():
    assert [_apache(pao2=p)[1] for p in (71, 70, 61, 60, 55, 54)] == [0, 1, 1, 3, 3, 4]
    # FiO2 1.0, PaCO2 40: gradient = 663 - PaO2; PaO2 itself no longer scores
    assert [_apache(fio2=1.0, pao2=p)[1] for p in (163, 164, 313, 314, 463, 464)] == [4, 3, 3, 2, 2, 0]
    assert _apache(fio2=0.5, pao2=250)[1] == 0
    assert _apache(creatinine=2.5, acute_renal_failure=True)[1] == 6
    assert [_apache(age=a)[2] for a in (44, 45, 54, 55, 64, 65, 74, 75)] == [0, 2, 2, 3, 3, 5, 5, 6]
    assert [_apache(chronic=c)[3] for c in ("none", "elective", "nonoperative_or_emergency")] == [0, 2, 5]


def test_apache_ii_bad_input():
    for bad in ({"temperature_c": 98.6}, {"map_mmhg": -1}, {"heart_rate": float("nan")}, {"fio2": 40}, {"fio2": 0.2},
                {"pao2": 0}, {"paco2": 0}, {"ph": 5}, {"creatinine": 0}, {"haematocrit": 101}, {"wbc": -1},
                {"gcs": 2}, {"gcs": 14.5}, {"age": -1}, {"chronic": "yes"}):
        with pytest.raises(ValueError):
            _apache(**bad)


from calculator import saps_ii

SAPS_NORMAL = dict(age=30, heart_rate=80, systolic=120, temperature_c=37, urine_l_day=1.5, urea_mmol_l=5, wbc=8,
                   potassium=4, sodium=140, bicarbonate=24, bilirubin=0.8, gcs=15, admission="scheduled_surgical")


def _saps(**changes):
    return saps_ii(**{**SAPS_NORMAL, **changes})


def test_saps_ii_range_and_mortality():
    assert _saps() == (0, 0.0)
    worst = _saps(age=85, heart_rate=30, systolic=60, temperature_c=40, urine_l_day=0.2, urea_mmol_l=35, wbc=0.5,
                  potassium=6, sodium=120, bicarbonate=10, bilirubin=8, gcs=3, admission="unscheduled_surgical",
                  chronic="aids", pf=80)
    assert worst == (163, 100.0)
    # published reference points: 29 points ~ 10 %, 40 ~ 25 %, 52 ~ 50 %
    assert _saps(gcs=3, sodium=150, potassium=5.5)[0] == 30
    assert _saps(gcs=3, temperature_c=39) == (29, 9.7)
    assert _saps(gcs=3, temperature_c=39, pf=90) == (40, 24.7)
    assert _saps(gcs=3, temperature_c=39, pf=90, age=65) == (52, 50.7)


def test_saps_ii_bands():
    bands = {
        "age": ((39, 0), (40, 7), (59, 7), (60, 12), (69, 12), (70, 15), (74, 15), (75, 16), (79, 16), (80, 18)),
        "heart_rate": ((39, 11), (40, 2), (69, 2), (70, 0), (119, 0), (120, 4), (159, 4), (160, 7)),
        "systolic": ((69, 13), (70, 5), (99, 5), (100, 0), (199, 0), (200, 2)),
        "temperature_c": ((30, 0), (38.9, 0), (39, 3)),
        "urine_l_day": ((0, 11), (0.499, 11), (0.5, 4), (0.999, 4), (1, 0)),
        "urea_mmol_l": ((9.9, 0), (10, 6), (29.9, 6), (30, 10)),
        "wbc": ((0.9, 12), (1, 0), (19.9, 0), (20, 3)),
        "potassium": ((2.9, 3), (3, 0), (4.9, 0), (5, 3)),
        "sodium": ((124, 5), (125, 0), (144, 0), (145, 1)),
        "bicarbonate": ((14.9, 6), (15, 3), (19.9, 3), (20, 0)),
        "bilirubin": ((3.9, 0), (4, 4), (5.9, 4), (6, 9)),
        "gcs": ((3, 26), (5, 26), (6, 13), (8, 13), (9, 7), (10, 7), (11, 5), (13, 5), (14, 0)),
        "pf": ((None, 0), (99, 11), (100, 9), (199, 9), (200, 6), (400, 6)),
    }
    for name, cases in bands.items():
        for value, points in cases:
            assert _saps(**{name: value})[0] == points, (name, value)


def test_saps_ii_admission_and_chronic():
    assert [_saps(admission=a)[0] for a in ("scheduled_surgical", "medical", "unscheduled_surgical")] == [0, 6, 8]
    assert [_saps(chronic=c)[0] for c in ("none", "metastatic_cancer", "haematological_malignancy", "aids")] == [
        0, 9, 10, 17]


def test_saps_ii_bad_input():
    for bad in ({"age": -1}, {"heart_rate": float("nan")}, {"temperature_c": 98.6}, {"urine_l_day": 1500},
                {"wbc": -1}, {"gcs": 2}, {"gcs": 14.5}, {"pf": 0}, {"admission": "surgical"}, {"chronic": "yes"}):
        with pytest.raises(ValueError):
            _saps(**bad)


from calculator import meld_3


def test_meld_3_floor_and_cap():
    assert meld_3(0.5, 0.4, 0.9, 140, 4.2, "male") == 6
    # female: 6 + 1.33 = 7.33
    assert meld_3(0.5, 0.4, 0.9, 140, 4.2, "female") == 7
    assert meld_3(5, 40, 6, 120, 1.0, "female") == 40


def test_meld_3_worked_example():
    # 5.010 + 5.74 - 1.846 + 6.301 + 7.722 + 1.85 - 1.268 + 6 = 29.51; female + 1.33 = 30.84
    assert meld_3(2, 3, 2, 130, 2.5, "male") == 30
    assert meld_3(2, 3, 2, 130, 2.5, "female") == 31


def test_meld_3_bounds_and_dialysis():
    # Cr 3.0 only: 6 + 11.14 x 1.0986 = 18.24
    assert [meld_3(cr, 1, 1, 137, 3.5, "male") for cr in (3, 4, 8)] == [18, 18, 18]
    assert meld_3(1, 1, 1, 137, 3.5, "male", dialysis=True) == 18
    # Na 125 only: 6 + 0.82 x 12 = 15.84; albumin 1.5 only: 6 + 3.7 = 9.7
    assert [meld_3(1, 1, 1, na, 3.5, "male") for na in (125, 110)] == [16, 16]
    assert [meld_3(1, 1, 1, 137, alb, "male") for alb in (1.5, 1.0)] == [10, 10]


def test_meld_3_bad_input():
    good = [1, 1, 1, 137, 3.5, "male"]
    for i, bad in ((0, 0), (1, 0), (2, -1), (3, 0), (4, 0), (4, 35), (0, float("nan")), (5, "x")):
        args = list(good)
        args[i] = bad
        with pytest.raises(ValueError):
            meld_3(*args)


from calculator import albi_grade


def test_albi_worked_examples():
    # 0.66 x log10(17.1) = 0.814; minus 0.085 x 45 = 3.825 -> -3.01
    assert albi_grade(1, 4.5) == (-3.01, 1)
    # 0.814 - 3.4 = -2.586
    assert albi_grade(1, 4.0) == (-2.59, 2)
    # 0.66 x log10(171) = 1.474; minus 2.125 = -0.651
    assert albi_grade(10, 2.5) == (-0.65, 3)


def test_albi_grade_boundaries():
    # bilirubin 10 umol/L: score = 0.66 - 0.85 x albumin; -2.60 at 3.8353 g/dL, -1.39 at 2.4118 g/dL
    bili = 10 / 17.1
    assert [albi_grade(bili, a)[1] for a in (3.836, 3.835, 2.412, 2.411)] == [1, 2, 2, 3]


def test_albi_direction():
    assert albi_grade(3, 3.5)[0] > albi_grade(2, 3.5)[0] > albi_grade(2, 4.0)[0]


def test_albi_bad_input():
    for args in ((0, 4), (-1, 4), (1, 0), (1, 40), (float("nan"), 4), (1, float("nan"))):
        with pytest.raises(ValueError):
            albi_grade(*args)


from calculator import kings_college_criteria


def test_kings_paracetamol():
    def met(ph, inr, cr, grade):
        return kings_college_criteria(True, inr, ph=ph, creatinine=cr, encephalopathy_grade=grade)[0]
    assert met(7.29, 1, 1, 0) and not met(7.30, 1, 1, 0)
    # 3.4 mg/dL = 300.6 umol/L, 3.39 mg/dL = 299.7 umol/L; all three needed
    assert met(7.4, 6.6, 3.4, 3)
    assert not any((met(7.4, 6.5, 3.4, 3), met(7.4, 6.6, 3.39, 3), met(7.4, 6.6, 3.4, 2)))


def test_kings_non_paracetamol():
    def run(inr, age, bili, aet=False, jaundice=False):
        return kings_college_criteria(False, inr, age=age, bilirubin=bili, unfavourable_aetiology=aet,
                                      jaundice_over_7_days=jaundice)
    assert run(6.6, 30, 1) == (True, ["INR > 6.5", "INR > 3.5"])
    assert run(6.5, 30, 1) == (False, ["INR > 3.5"])
    # 17.6 mg/dL = 301 umol/L, 17.5 mg/dL = 299 umol/L
    assert run(3.6, 41, 17.6)[0] and not run(3.6, 41, 17.5)[0]
    assert run(1, 9, 1, True, True)[0] and not run(3.5, 10, 1, True, True)[0]
    assert not run(3.5, 40, 1, True, True)[0]


def test_kings_reports_criteria_present():
    assert kings_college_criteria(True, 7, ph=7.4, creatinine=1, encephalopathy_grade=4) == (
        False, ["INR > 6.5", "encephalopathy grade 3–4"])


def test_kings_bad_input():
    para = dict(ph=7.4, creatinine=1, encephalopathy_grade=1)
    for bad in (dict(ph=None), dict(ph=74), dict(ph=float("nan")), dict(creatinine=0), dict(encephalopathy_grade=5),
                dict(encephalopathy_grade=None), dict(creatinine=None)):
        with pytest.raises(ValueError):
            kings_college_criteria(True, 2, **{**para, **bad})
    for args in (dict(age=None, bilirubin=1), dict(age=-1, bilirubin=1), dict(age=30, bilirubin=None)):
        with pytest.raises(ValueError):
            kings_college_criteria(False, 2, **args)
    with pytest.raises(ValueError):
        kings_college_criteria(True, 0, **para)


from calculator import burch_wartofsky


def test_bwps_range():
    assert burch_wartofsky(37, 80) == (0, "unlikely")
    # 30 + 25 + 30 + 20 + 15 + 10 + 10 = 140
    assert burch_wartofsky(41, 160, "severe", "severe", "severe", True, True) == (140, "highly_suggestive")


def test_bwps_temperature_and_heart_rate_bands():
    temps = (37.1, 37.2, 37.7, 37.8, 38.2, 38.3, 38.8, 38.9, 39.3, 39.4, 39.9, 40)
    assert [burch_wartofsky(t, 80)[0] for t in temps] == [0, 5, 5, 10, 10, 15, 15, 20, 20, 25, 25, 30]
    rates = (98, 99, 109, 110, 119, 120, 129, 130, 139, 140)
    assert [burch_wartofsky(37, h)[0] for h in rates] == [0, 5, 5, 10, 10, 15, 15, 20, 20, 25]


def test_bwps_items_and_interpretation():
    assert [burch_wartofsky(37, 80, cns=c)[0] for c in ("mild", "moderate", "severe")] == [10, 20, 30]
    assert [burch_wartofsky(37, 80, gi=g)[0] for g in ("moderate", "severe")] == [10, 20]
    assert [burch_wartofsky(37, 80, heart_failure=h)[0] for h in ("mild", "moderate", "severe")] == [5, 10, 15]
    assert burch_wartofsky(37, 80, atrial_fibrillation=True)[0] == burch_wartofsky(37, 80, precipitant=True)[0] == 10
    assert burch_wartofsky(37, 130) == (20, "unlikely")
    assert burch_wartofsky(37, 140) == (25, "impending")
    assert burch_wartofsky(38.3, 140) == (40, "impending")
    assert burch_wartofsky(38.9, 140) == (45, "highly_suggestive")


def test_bwps_bad_input():
    for args in ((102, 120), (float("nan"), 120), (38, -1), (38, float("nan")), (38, 120, "x"), (38, 120, "mild", "mild"),
                 (38, 120, "mild", "severe", "x")):
        with pytest.raises(ValueError):
            burch_wartofsky(*args)


from calculator import sic_score


def test_sic_range():
    assert sic_score(200, 1.0, 0, 0, 0, 0) == (0, False)
    assert sic_score(50, 2.0, 4, 4, 4, 4) == (6, True)


def test_sic_bands():
    assert [sic_score(p, 1, 0, 0, 0, 0)[0] for p in (99, 100, 149, 150)] == [2, 1, 1, 0]
    assert [sic_score(200, i, 0, 0, 0, 0)[0] for i in (1.2, 1.21, 1.4, 1.41)] == [0, 1, 1, 2]
    for k in range(4):
        assert [sic_score(200, 1, *(n if j == k else 0 for j in range(4)))[0] for n in range(5)] == [0, 1, 2, 2, 2]
    assert sic_score(200, 1, 1, 0, 0, 1)[0] == 2


def test_sic_needs_total_and_coagulation_points():
    assert sic_score(120, 1.3, 2, 0, 0, 0) == (4, False)
    assert sic_score(90, 1.1, 2, 2, 0, 0) == (4, False)
    assert sic_score(90, 1.3, 1, 0, 0, 0) == (4, True)
    assert sic_score(120, 1.5, 0, 1, 0, 0) == (4, True)
    assert sic_score(90, 1.3, 0, 0, 0, 0) == (3, False)
    assert sic_score(90, 1.5, 0, 0, 0, 0) == (4, True)


def test_sic_bad_input():
    nan = float("nan")
    for args in ((-1, 1, 0, 0, 0, 0), (nan, 1, 0, 0, 0, 0), (100, 0, 0, 0, 0, 0), (100, nan, 0, 0, 0, 0),
                 (100, 1, 5, 0, 0, 0), (100, 1, 0, -1, 0, 0), (100, 1, 0, 0, 1.5, 0)):
        with pytest.raises(ValueError):
            sic_score(*args)


from calculator import lactate_clearance


def test_lactate_clearance_known_values():
    assert lactate_clearance(4, 3, 2) == (25.0, 12.5)
    assert lactate_clearance(5, 4.5, 6) == (10.0, 1.7)
    assert lactate_clearance(8, 0, 4) == (100.0, 25.0)


def test_lactate_clearance_unchanged_or_rising():
    assert lactate_clearance(4, 4, 2) == (0.0, 0.0)
    assert lactate_clearance(4, 6, 2) == (-50.0, -25.0)


def test_lactate_clearance_unit_independent():
    assert lactate_clearance(36, 27, 2) == lactate_clearance(4, 3, 2)


def test_lactate_clearance_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((0, 1, 2), (-1, 1, 2), (nan, 1, 2), (inf, 1, 2), (4, -1, 2), (4, nan, 2), (4, inf, 2),
                 (4, 3, 0), (4, 3, -2), (4, 3, nan)):
        with pytest.raises(ValueError):
            lactate_clearance(*args)


from calculator import co2_gap


def test_co2_gap_known_values():
    # 1.34 x 10 x 0.30 + 0.003 x 60 = 4.2 mL/dL
    assert co2_gap(46, 40, 10, 100, 70, 100, 40) == (6.0, 1.43)
    assert co2_gap(44.2, 40, 10, 100, 70, 100, 40) == (4.2, 1.0)


def test_co2_gap_ratio_rises_when_o2_difference_falls():
    assert co2_gap(46, 40, 10, 100, 85, 100, 50)[1] > co2_gap(46, 40, 10, 100, 70, 100, 40)[1]


def test_co2_gap_zero_or_negative():
    assert co2_gap(40, 40, 10, 100, 70, 100, 40) == (0.0, 0.0)
    assert co2_gap(35.8, 40, 10, 100, 70, 100, 40) == (-4.2, -1.0)


def test_co2_gap_bad_input():
    good = (46, 40, 10, 100, 70, 100, 40)
    for i in range(7):
        for bad in (0, -1, float("nan"), float("inf")):
            with pytest.raises(ValueError):
                co2_gap(*good[:i], bad, *good[i + 1:])
    for args in ((46, 40, 10, 101, 70, 100, 40), (46, 40, 10, 70, 100, 40, 100), (46, 40, 10, 70, 70, 40, 40)):
        with pytest.raises(ValueError):
            co2_gap(*args)


from calculator import pulmonary_artery_pulsatility_index


def test_papi_known_values():
    assert pulmonary_artery_pulsatility_index(25, 10, 5) == 3.0
    assert pulmonary_artery_pulsatility_index(30, 21, 10) == 0.9
    assert pulmonary_artery_pulsatility_index(40, 21.5, 10) == 1.85


def test_papi_falls_with_higher_rap_or_narrower_pulse_pressure():
    base = pulmonary_artery_pulsatility_index(40, 20, 10)
    assert pulmonary_artery_pulsatility_index(40, 20, 20) == base / 2
    assert pulmonary_artery_pulsatility_index(30, 20, 10) == base / 2


def test_papi_zero_diastolic_allowed():
    assert pulmonary_artery_pulsatility_index(20, 0, 8) == 2.5


def test_papi_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((25, 10, 0), (25, 10, -2), (25, 10, nan), (25, 10, inf), (10, 25, 5), (10, 10, 5),
                 (25, -1, 5), (nan, 10, 5), (25, nan, 5), (inf, 10, 5)):
        with pytest.raises(ValueError):
            pulmonary_artery_pulsatility_index(*args)


from calculator import diastolic_shock_index


def test_dsi_known_values():
    assert diastolic_shock_index(80, 80) == 1.0
    assert diastolic_shock_index(110, 50) == 2.2
    assert diastolic_shock_index(130, 45) == 2.89


def test_dsi_rises_with_heart_rate_and_falls_with_diastolic():
    assert diastolic_shock_index(120, 50) == 2 * diastolic_shock_index(60, 50)
    assert diastolic_shock_index(100, 40) == 2 * diastolic_shock_index(100, 80)


def test_dsi_exceeds_systolic_shock_index():
    assert diastolic_shock_index(100, 50) > shock_index(100, 90)


def test_dsi_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((0, 50), (-1, 50), (nan, 50), (inf, 50), (100, 0), (100, -5), (100, nan), (100, inf)):
        with pytest.raises(ValueError):
            diastolic_shock_index(*args)


from calculator import modified_shock_index


def test_msi_known_values():
    assert modified_shock_index(70, 120, 75) == 0.78
    assert modified_shock_index(91, 90, 60) == 1.3
    assert modified_shock_index(120, 80, 50) == 2.0


def test_msi_rises_with_heart_rate_and_falls_with_either_pressure():
    base = modified_shock_index(100, 110, 70)
    assert modified_shock_index(130, 110, 70) > base
    assert modified_shock_index(100, 140, 70) < base
    assert modified_shock_index(100, 110, 85) < base


def test_msi_lies_between_systolic_and_diastolic_shock_index():
    assert shock_index(110, 100) < modified_shock_index(110, 100, 55) < diastolic_shock_index(110, 55)


def test_msi_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((0, 120, 80), (-1, 120, 80), (nan, 120, 80), (inf, 120, 80), (90, 80, 120), (90, 80, 80),
                 (90, 120, 0), (90, 120, -5), (90, nan, 80), (90, 120, nan), (90, inf, 80)):
        with pytest.raises(ValueError):
            modified_shock_index(*args)


from calculator import tapse_pasp_ratio


def test_tapse_pasp_known_values():
    assert tapse_pasp_ratio(24, 24) == 1.0
    assert tapse_pasp_ratio(22, 40) == 0.55
    assert tapse_pasp_ratio(15, 75) == 0.2


def test_tapse_pasp_rises_with_tapse_and_falls_with_pressure():
    assert tapse_pasp_ratio(20, 50) == 2 * tapse_pasp_ratio(10, 50)
    assert tapse_pasp_ratio(20, 40) == 2 * tapse_pasp_ratio(20, 80)


def test_tapse_in_cm_rejected():
    with pytest.raises(ValueError, match="mm, not cm"):
        tapse_pasp_ratio(2.2, 40)


def test_tapse_pasp_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((0, 40), (-1, 40), (nan, 40), (inf, 40), (20, 0), (20, -5), (20, nan), (20, inf)):
        with pytest.raises(ValueError):
            tapse_pasp_ratio(*args)


from calculator import age_adjusted_d_dimer


def test_age_adjusted_d_dimer_cutoffs():
    assert [age_adjusted_d_dimer(a, 100)[0] for a in (18, 49, 50, 51, 78)] == [500, 500, 500, 510, 780]


def test_age_adjusted_d_dimer_boundary_is_not_negative():
    assert age_adjusted_d_dimer(78, 779) == (780, True)
    assert age_adjusted_d_dimer(78, 780) == (780, False)
    assert age_adjusted_d_dimer(40, 500) == (500, False)


def test_age_adjusted_d_dimer_changes_result_only_in_older_patients():
    assert age_adjusted_d_dimer(75, 600)[1] and not age_adjusted_d_dimer(45, 600)[1]


def test_age_adjusted_d_dimer_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((17, 400), (121, 400), (nan, 400), (60, -1), (60, nan), (60, inf)):
        with pytest.raises(ValueError):
            age_adjusted_d_dimer(*args)


from calculator import years_algorithm, YEARS_ITEMS


def _years(*present):
    return {key: key in present for key, _ in YEARS_ITEMS}


def test_years_no_items_uses_1000():
    assert years_algorithm(_years(), 999) == (0, 1000, True)
    assert years_algorithm(_years(), 1000) == (0, 1000, False)


def test_years_any_single_item_uses_500():
    for key, _ in YEARS_ITEMS:
        assert years_algorithm(_years(key), 499) == (1, 500, True)
        assert years_algorithm(_years(key), 500) == (1, 500, False)


def test_years_all_items():
    assert years_algorithm(_years(*(key for key, _ in YEARS_ITEMS)), 700) == (3, 500, False)


def test_years_bad_input():
    for d in (-1, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            years_algorithm(_years(), d)
    for items in ({}, {"years_dvt": True}, {**_years(), "other": True}):
        with pytest.raises(ValueError):
            years_algorithm(items, 400)


from calculator import occlusion_pressure_effort


def test_pocc_known_values():
    # Pmus = 0.75 x 12 = 9; transpulmonary = (20 - 8) + 8 = 20
    assert occlusion_pressure_effort(12, 20, 8) == (9.0, 20.0)
    assert occlusion_pressure_effort(20, 15, 5) == (15.0, 23.3)


def test_pocc_without_effort_equals_airway_driving_pressure():
    assert occlusion_pressure_effort(0, 18, 8) == (0.0, 10.0)
    assert occlusion_pressure_effort(9, 5, 5) == (6.8, 6.0)


def test_pocc_support_changes_only_lung_stress():
    low, high = occlusion_pressure_effort(12, 15, 5), occlusion_pressure_effort(12, 20, 5)
    assert low[0] == high[0] and high[1] - low[1] == 5


def test_pocc_bad_input():
    nan, inf = float("nan"), float("inf")
    for args in ((-12, 20, 8), (nan, 20, 8), (inf, 20, 8), (12, 7, 8), (12, 20, -1), (12, nan, 8), (12, 20, nan),
                 (12, inf, 8)):
        with pytest.raises(ValueError):
            occlusion_pressure_effort(*args)
