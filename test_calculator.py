"""
Regression tests — clinical correctness is the selection pressure.
Known inputs must always produce known outputs.
A generation that breaks any test is rejected entirely.
"""

import io

import pytest
from calculator import (
    mean_arterial_pressure,
    pf_ratio,
    anion_gap,
    creatinine_clearance,
    DISCLAIMER,
)


@pytest.fixture
def client():
    from app import app
    return app.test_client()


def test_map_known_values():
    assert mean_arterial_pressure(300, 100) == 166.7 and mean_arterial_pressure(120, 80) == 93.3 and mean_arterial_pressure(90, 60) == 70.0 and mean_arterial_pressure(30, 15) == 20.0


def test_map_kpa_entry_explained():
    for sbp, dbp, msg in ((16, 10.7, "kPa"), (12, 8, r"in kPa, or was a digit dropped from both \(e.g. 12/8 for 120/80\)\?"), (25, 5, "25/5 for 250/50"), (25, 4.9, r"in kPa\? Enter"), (28, 21, r"in kPa\? Enter"), (12, 11.9, r"in kPa\? Enter"), (16, 80, "systolic entered in kPa"), (29.9, 30, "systolic entered in kPa"), (12, 80, r"in kPa, or was a digit dropped \(e.g. 12 for 120\)\?"), (8, 80, r"in kPa\? Enter"), (8.1, 80, "8.1 for 81"), (29, 80, "29 for 290"), (1.2, 80, r"misplaced decimal point \(e.g. 1.2 for 120\)$"), (2, 80, "2 for 200"), (0.85, 80, "0.85 for 85"), (0.84, 80, "Systolic outside"), (2.9, 80, "Systolic outside"), (3.1, 120, "Systolic outside"), (1.2, 8, "Systolic outside"), (1200, 80, "extra digit"), (1200, 800, r"extra digit typed in both \(e.g. 1200/800 for 120/80\)\?$"), (301, 251, "301/251 for 30.1/25.1"), (3000, 1000, "3000/1000 for 300/100"), (3000, 999, "Systolic outside"), (850, 801, "Systolic outside"), (850, 800, "850/800 for 85/80"), (800, 1200, "Systolic outside"), (3001, 1500, "Systolic outside"), (2500, 2001, "Systolic outside"), (400, 80, "Systolic outside"), (3001, 80, "Systolic outside"), (120, 800, "800 for 80"), (90, 850, "extra digit"), (120, 1300, "Diastolic outside"), (120, 2001, "Diastolic outside"), (120, 10.7, "diastolic entered in kPa"), (90, 14.9, r"diastolic entered in kPa\? Enter"), (180, 10, r"in kPa, or was a digit dropped \(e.g. 10 for 100\)\?"), (105, 10, "10 for 100"), (104.9, 10, r"diastolic entered in kPa\? Enter"), (160, 14, "14 for 140"), (120, 0.8, r"misplaced decimal point \(e.g. 0.8 for 80\)$"), (120, 0.1, "0.1 for 10"), (120, 1.15, "1.15 for 115"), (250, 2, "2 for 200"), (120, 1.16, "check for a typo$"), (120, 0.09, "check for a typo$"), (250, 0.4, "check for a typo$")):  # 120/10.7 gave MAP 46.8
        with pytest.raises(ValueError, match=msg):
            mean_arterial_pressure(sbp, dbp)
    for sbp, dbp, msg in ((80, 120, r"swapped, or was the leading 1 left out of the systolic \(e.g. 80 for 180\)\?$"), (40, 80, "40 for 140"), (60, 140, "60 for 160"), (60, 140.1, r"swapped\?$"), (99.9, 110, "99.9 for 199.9"), (100, 120, r"swapped\?$")):  # wrong boxes, or 40/80 for 140/80
        with pytest.raises(ValueError, match=msg):
            mean_arterial_pressure(sbp, dbp)
    for sbp, dbp, name in ((0, 80, "Systolic"), (-0.0, 80, "Systolic"), (-5, 80, "Systolic"), (120, 0, "Diastolic"), (120, -0.0, "Diastolic"), (20, -80, "Diastolic")):  # got "outside" ranges / "swapped?"
        with pytest.raises(ValueError, match=f"{name} must be above 0"):
            mean_arterial_pressure(sbp, dbp)


@pytest.mark.parametrize("sbp,dbp", [(120, 2.9), (90, 9), (290, 250)])  # 9 × 10 is not below SBP 90; implausible DBP
def test_map_implausible_diastolic(sbp, dbp):
    with pytest.raises(ValueError, match="Diastolic outside"):
        mean_arterial_pressure(sbp, dbp)
    for s, d, tens in ((120, 8, "80"), (120, 3, "30"), (100, 9.9, "99")):  # dropped digit got only "Diastolic outside"
        with pytest.raises(ValueError, match=rf"digit dropped \(e.g. {d} for {tens}\)"):
            mean_arterial_pressure(s, d)
    assert mean_arterial_pressure(70, 10) == 30.0 and mean_arterial_pressure(250, 200) == 216.7


def test_map_implausibly_narrow_pulse_pressure():
    for sbp, dbp, msg in ((120, 118, "below 5"), (120, 120, "identical — was the same value entered in both"), (90.0, 90, "identical"), (120, 119.9, "below 5"), (280, 20, r"above 200 mmHg is implausible — check for a typo, or was the leading 1 left out of the diastolic \(e.g. 20 for 120\)\?$"), (300, 99.9, "99.9 for 199.9"), (215.1, 15, "15 for 115")):  # 120/118: typo for 120/18 or 128/118; 280/20: for 180/20 or 280/120
        with pytest.raises(ValueError, match=msg):
            mean_arterial_pressure(sbp, dbp)
    assert mean_arterial_pressure(85, 80) == 81.7 and mean_arterial_pressure(250, 50) == 116.7 and mean_arterial_pressure(300, 100) == 166.7 and mean_arterial_pressure(215, 15) == 81.7


def test_pf_ratio_pao2_exceeds_inspired_oxygen():
    for pao2, fio2, msg in ((600, 0.5, "implausibly high for this FiO2"), (500, 0.21, "implausibly high"), (1000, 0.21, r"extra digit typed \(e.g. 1000 for 100\)"), (4000, 0.5, "extra digit"), (999, 1.0, "implausibly high"), (3000, 0.21, "implausibly high"), (9000, 1.0, "check both values$"), (1681, 0.21, "check both values$"), (950, 0.21, r"check both values, or was an extra digit typed \(e.g. 950 for 95\)\?$"), (200, 0.21, "200 for 20"), (199, 0.21, "check both values$"), (999, 1.0, "999 for 99.9")):  # P/F 1200 is unattainable; extra digit got only "implausibly high"
        with pytest.raises(ValueError, match=msg):
            pf_ratio(pao2, fio2)
    assert pf_ratio(400, 0.5) == 800.0 and pf_ratio(160, 0.21) == 761.9


def test_pf_ratio_implausible_low_pao2():
    for pao2, msg in ((13, "entered in kPa"), (2, "entered in kPa"), (1.3, "even in kPa"), (0.5, "even in kPa")):  # kPa typed as mmHg; < 2 is impossible in kPa too
        with pytest.raises(ValueError, match=msg):
            pf_ratio(pao2, 0.21)
    for pao2, fio2, msg in ((10, 0.21, r"in kPa, or was a digit dropped \(e.g. 10 for 100\)\?$"), (2, 0.21, "2 for 20"), (19.9, 0.5, "19.9 for 199"), (19, 0.21, r"in kPa\?$"), (10, 50, r"in kPa\?$"), (10, 0, r"in kPa\?$"), (0.95, 0.21, r"misplaced decimal point \(e.g. 0.95 for 95\)$"), (0.2, 0.21, "0.2 for 20"), (0.19, 0.21, "misplaced decimal$"), (1.68, 0.21, "1.68 for 168"), (1.69, 0.21, "misplaced decimal$"), (1.9, 1.0, "1.9 for 190"), (0.95, 0, "misplaced decimal$"), (0.95, 2, "misplaced decimal$")):  # 10 was told only about kPa; 190 on room air is impossible
        with pytest.raises(ValueError, match=msg):
            pf_ratio(pao2, fio2)
    cases = [(v, 0.5, "PaO2 must be above 0") for v in (0, -0.0, -80)] + [(0, 0, "PaO2 must be above 0")]  # previously asked "was it entered in kPa?"
    cases += [(p, f, "PaO2 and FiO2 fields swapped") for p, f in ((0.5, 100), (1, 21), (0.21, 80))]  # typed in each other's box got "was it entered in kPa?"
    cases += [(v, v, r"PaO2 and FiO2 are identical — was the same value entered in both fields\?") for v in (0.21, 0.5, 1, 10, 95, 150)] + [(95, 95.0, "identical"), (95, 94, "percentage"), (0.5, 0.51, "misplaced decimal")]  # 0.5/0.5 got only "misplaced decimal", 95/95 only "percentage"
    for pao2, fio2, msg in cases:
        with pytest.raises(ValueError, match=msg):
            pf_ratio(pao2, fio2)
    assert pf_ratio(20, 0.5) == 40.0 and pf_ratio(60, 0.8) == 75.0  # 75: severe ARDS


def test_anion_gap_implausible_sodium():
    for na, msg in ((1400, "extra digit typed \\(e.g. 1400 for 140\\)"), (900, "extra digit"), (2000, "extra digit"), (250, r"check for a typo, or was the first digit mistyped \(e.g. 250 for 150\)\?$"), (240, "240 for 140"), (218, "218 for 118"), (217.9, "check for a typo$"), (300, "300 for 200"), (300.1, "check for a typo$"), (201, "check for a typo$"), (899, "Sodium outside"), (2001, "Sodium outside"), (14, "digit dropped \\(e.g. 14 for 140\\)"), (8.9, "potassium \\(K⁺\\) value; enter sodium"), (4.0, "potassium"), (2, "potassium"), (1.4, "misplaced decimal point \\(e.g. 1.4 for 140\\)"), (0.9, "misplaced decimal"), (1.99, "misplaced decimal"), (0.89, "Sodium outside"), (20, "Sodium outside"), (29.9, "Sodium outside"), (30, "30 for 130"), (40, r"leading 1 left out \(e.g. 40 for 140\)")):
        with pytest.raises(ValueError, match=msg):
            anion_gap(na, 104, 24)
    assert anion_gap(200, 100, 20) == 80.0 and anion_gap(140, 50, 24) == 66.0 and anion_gap(200, 160, 24) == 16.0 and anion_gap(200, 104, 24) == 72.0 and anion_gap(140, 104, 24) == 12.0 and anion_gap(138, 98, 10) == 30.0  # normal; DKA-like


@pytest.mark.parametrize("hco3", [99, 601, 0.19])  # typo / misplaced decimal for 24
def test_anion_gap_implausible_bicarbonate(hco3):
    with pytest.raises(ValueError, match="Bicarbonate outside"):
        anion_gap(140, 104, hco3)
    for v, tenth in ((240, "24"), (100, "10"), (600, "60")):  # extra digit previously got only "Bicarbonate outside 2–60"
        with pytest.raises(ValueError, match=f"extra digit typed \\(e.g. {v} for {tenth}\\)"):
            anion_gap(140, 104, v)
    for v, meant in ((0.24, "24"), (0.2, "20"), (0.6, "60"), (0.61, "6.1"), (1.8, "18"), (1.99, "19.9")):  # every value got the fixed example "0.24 for 24"
        with pytest.raises(ValueError, match=rf"misplaced decimal point \(e.g. {v} for {meant}\)$"):
            anion_gap(140, 104, v)
    for args, name in (((140, 104, 0), "Bicarbonate"), ((0, 104, 24), "Sodium"), ((-140, 104, 24), "Sodium"), ((140, -0.0, 104), "Chloride")):  # previously "outside" or "swapped?"
        with pytest.raises(ValueError, match=f"{name} must be above 0"):
            anion_gap(*args)
    assert anion_gap(140, 70, 60) == 10.0 and anion_gap(140, 100, 2) == 38.0


def test_anion_gap_chloride_not_below_sodium():  # Na/Cl swaps previously gave a plausible gap of -7; other swaps got only "Chloride/Sodium outside"
    for args, msg in (((120, 125, 2), "swapped"), ((110, 110, 3), "Sodium and chloride are identical"), ((140, 140.0, 24), "identical — was the same value entered in both"), ((140, 140.1, 24), "swapped"), ((140, 24, 104), "Cl⁻ and HCO₃⁻ fields swapped"), ((140, 10, 24), r"digit dropped \(e.g. 10 for 100\)"), ((140, 5, 24), "digit dropped"), ((140, 4.9, 24), "looks like a potassium"), ((140, 2, 24), "potassium"), ((140, 1.9, 24), "Chloride outside"), ((140, 1.04, 24), r"misplaced decimal point \(e.g. 1.04 for 104\)"), ((140, 0.98, 24), "0.98 for 98"), ((140, 0.5, 24), "misplaced"), ((140, 1.6, 24), "misplaced"), ((140, 0.49, 24), "Chloride outside"), ((140, 1.61, 24), "Chloride outside"), ((140, 16, 24), r"leading 1 left out \(e.g. 16 for 116\)\?$"), ((140, 20, 24), "20 for 120"), ((140, 26, 24), "26 for 126"), ((140, 26.1, 24), "check for a typo$"), ((140, 40, 5), "check for a typo$"), ((155, 49.9, 10), "49.9 for 149.9"), ((140, 15.9, 24), "digit dropped"), ((140, 20, 20), "identical"), ((140, 1000, 24), "1000 for 100"), ((140, 1600, 24), "extra digit"), ((140, 499, 24), "Chloride outside"), ((140, 204, 24), r"check for a typo, or was the first digit mistyped \(e.g. 204 for 104\)\?$"), ((140, 160.1, 24), "160.1 for 60.1"), ((200, 260, 24), "260 for 160"), ((200, 260.1, 24), "check for a typo$"), ((140, 226, 24), "226 for 126"), ((140, 226.1, 24), "check for a typo$"), ((120, 220, 2), "check for a typo$"), ((180, 176, 24), "176 for 76"), ((180, 175.9, 24), "check for a typo$"), ((140, 204, 204), "identical"), ((140, 1601, 24), "Chloride outside"), ((24, 104, 140), "Na⁺ and HCO₃⁻ fields swapped"), ((85, 140, 40), "Na⁺ and Cl⁻ fields swapped"), ((50, 90, 24), "Na⁺ and Cl⁻ fields swapped"), ((89.9, 160, 24), "Na⁺ and Cl⁻ fields swapped"), ((49.9, 140, 24), "49.9 for 149.9"), ((50, 89.9, 24), "Sodium outside"), ((40, 24, 104), "Na⁺ and HCO₃⁻ fields swapped"), ((85, 89.9, 24), "Sodium outside"), ((85, 161, 24), "Sodium outside"), ((140, 104, 104.0), "Chloride and bicarbonate are identical"), ((140, 61, 61), "Chloride and bicarbonate are identical"), ((140, 104, 140), "Sodium and bicarbonate are identical"), ((140, 24, 24), "Chloride and bicarbonate are identical"), ((24, 104, 24.0), "Sodium and bicarbonate are identical"), ((140, 24, 25), "Chloride outside"), ((24, 104, 25), "Sodium outside"), ((140, 104, 105), "extra digit"), ((200, 100, 2), "Anion gap above 80"), ((140, 130, 40), "exceeds Na⁺ by more than 10")):
        with pytest.raises(ValueError, match=msg):
            anion_gap(*args)
    assert anion_gap(126, 125, 2) == -1.0 and anion_gap(140, 60, 60) == 20.0 and str(anion_gap(140, 115.04, 25)) == "0.0"  # gap -0.04 once shown as "-0.0"


def test_crcl_implausible_creatinine():
    cases = [(50, 70, cr, msg) for cr, msg in ((88, "entered in µmol/L"), (2700, "entered in µmol/L"), (5000, "even in µmol/L"), (88000, "even in µmol/L"), (0, "Creatinine must be above 0"), (-0.0, "Creatinine must be above 0"), (-1, "Creatinine must be above 0"), (0.02, "0.02 for 0.2"), (0.088, "0.088 for 0.88"), (0.09, r"in mmol/L, or was the decimal point misplaced \(e.g. 0.09 for 0.9\)\? Enter mg/dL"), (0.099, "0.099 for 0.99"), (0.019, "0.019 for 1.9"), (0.012, r"misplaced decimal point \(e.g. 0.012 for 1.2\)$"), (0.01, "0.01 for 1"), (0.001, "0.001 for 0.1"), (0.0009, "misplaced decimal$"))]  # 5000 was asked "entered in µmol/L?"; 0.088 mmol/L got only "misplaced decimal"
    for age, w, cr, msg in (*cases, (50, 70, 70.0, r"µmol/L, or was the weight value typed again as creatinine\?$"), (50, 70, 50, "the age value typed again"), (70, 70, 70, "the age and weight value typed again"), (50, 70, 71, "71 for 0.71"), (50, 70, 120, r"in µmol/L, or was the decimal point left out \(e.g. 120 for 1.2\)\?$"), (50, 70, 31, "31 for 0.31"), (50, 70, 2700, "2700 for 27"), (50, 70, 2701, "check for a typo$"), (50, 70, 88.4, r"in µmol/L\?$"), (50, 5000, 5000, "even in µmol/L"), (18, 400, 0.1, "above 1000")):  # 70/70 was told only about µmol/L; 18/400/0.1: each input passes, CrCl 6778 cannot
        with pytest.raises(ValueError, match=msg):
            creatinine_clearance(age, w, cr, "male")
    assert creatinine_clearance(50, 72, 0.1, "male") == 900.0 and creatinine_clearance(50, 70, 30, "male") == 2.9


def test_crcl_implausible_weight():
    for w, msg in ((450, "pounds"), (900, "pounds"), (70000, "grams"), (20000, "grams"), (5000, "check for a typo"), (10**6, "check for a typo"), (700, r"extra digit typed \(e.g. 700 for 70\), or was it entered in pounds\?"), (901, r"901 for 90.1\)\?$"), (1200, r"1200 for 120\)\?$"), (2000, "2000 for 200"), (2001, "check for a typo"),  # all got "grams or pounds?"
                   (7, r"digit dropped \(e.g. 7 for 70\)"), (3, "digit dropped"), (19.9, "digit dropped"), (2.9, "check for a typo"), (2.1, "check for a typo"), (2, "2 for 200"), (0.7, r"misplaced decimal point \(e.g. 0.7 for 70\)$"), (0.2, "0.2 for 20"), (0.19, "check for a typo"), (0, "Weight must be above 0"), (-0.0, "Weight must be above 0"), (-70, "Weight must be above 0")):  # 7 got only "check for a typo"
        with pytest.raises(ValueError, match=msg):
            creatinine_clearance(50, w, 1.0, "male")
    for w, cr in ((1.0, 70), (0.8, 20), (19.9, 400)):  # swapped boxes previously got "was it entered in µmol/L?"
        with pytest.raises(ValueError, match="weight and creatinine fields swapped"):
            creatinine_clearance(50, w, cr, "male")
    assert creatinine_clearance(50, 400, 1.0, "male") == 500.0 and creatinine_clearance(50, 20, 1.0, "male") == 25.0


def test_crcl_implausible_age():
    assert creatinine_clearance(18, 72, 1.0, "male") == 122.0
    assert creatinine_clearance(50, 70, 1.0, " Female ") == 74.4 and creatinine_clearance(50, 70, 1.0, "M") == 87.5  # sex case/whitespace
    assert creatinine_clearance(120, 72, 1.0, "male") == 20.0
    # birth year, plain typo, 18–120 years in months, and in days (18250 = 50 y) got only "above 120 years"
    for age, msg in ((1975, "birth year"), (150, "above 120"), (216, "months"), (1440, "months"), (6570, "days"), (18250, "days"), (43830, "days"), (19750315, "date of birth"), (20011231, "date of birth"), (15031975, "date of birth"), (3151975, "date of birth"), (31122100, "date of birth"), (1011900, "date of birth"), (15131975, "check for a typo"), (32011975, "check for a typo"), (15001975, "check for a typo"), (15031899, "check for a typo"), (0, "Age must be above 0"), (-0.0, "Age must be above 0"), (-5, "Age must be above 0")):
        with pytest.raises(ValueError, match=msg):
            creatinine_clearance(age, 70, 1.0, "male")
    for age, w, msg in ((150, 60, "age and weight fields swapped"), (121, 120, "swapped"), (215, 20, "swapped"), (150, 121, r"above 120 years is implausible — check for a typo, or was an extra 1 typed in front \(e.g. 150 for 50\)\?$"), (150, 60, r"swapped, or was an extra 1 typed in front \(e.g. 150 for 50\)\?$"), (120.5, 130, "120.5 for 20.5"), (215.9, 60, "215.9 for 115.9"), (1441, 130, "check for a typo$"), (300, 60, "months"), (500, 70, r"age in months, or was an extra digit typed \(e.g. 500 for 50\)\? Enter age in years$"), (216, 70, "216 for 21"), (655, 70, "655 for 65"), (1200, 70, "1200 for 120"), (1201, 70, r"age in months\. Enter"), (18250, 70, r"age in days\. Enter"), (1441, 60, "check for a typo"), (2500, 60, "check for a typo"), (5, 20, r"paediatric formula, or was a digit dropped \(e.g. 5 for 50\)\?$"), (1.8, 70, "1.8 for 18"), (12, 70, "12 for 120"), (1.7, 70, "paediatric formula$"), (0.5, 70, r"paediatric formula, or was the decimal point misplaced \(e.g. 0.5 for 50\)\?$"), (0.18, 70, "0.18 for 18"), (1.2, 70, "1.2 for 120"), (0.17, 70, "paediatric formula$"), (1.21, 70, "paediatric formula$"), (12.1, 70, "paediatric formula$"), (17.9, 70, "paediatric formula$")):  # swap got only "check for a typo"; 5 or 0.5 (typos for 50) only "use a paediatric formula"
        with pytest.raises(ValueError, match=msg):
            creatinine_clearance(age, w, 1.0, "male")
    for age, cr, msg in ((1.2, 65, "age and creatinine fields swapped"), (17.9, 18, "swapped"), (5, 121, "µmol/L"), (25, 70, "µmol/L")):  # swaps got "was it entered in µmol/L?"
        with pytest.raises(ValueError, match=msg):
            creatinine_clearance(age, 70, cr, "male")


@pytest.mark.parametrize("sex, msg", [("", "none was given"), ("  ", "none was given"), (" xyz ", "not 'xyz'"), (None, "none was given"), (1, "not int")])
def test_crcl_invalid_sex_rejected(sex, msg):
    with pytest.raises(ValueError, match=msg):
        creatinine_clearance(50, 70, 1.0, sex)


@pytest.mark.parametrize("call, msg", [
    (lambda: mean_arterial_pressure(float("nan"), 80), "finite"),
    (lambda: pf_ratio(float("inf"), 0.5), "finite"),
    (lambda: anion_gap(140, float("nan"), 24), "finite"),
    (lambda: creatinine_clearance(50, float("inf"), 1.0, "male"), "finite"),
    (lambda: mean_arterial_pressure(10**400, 80), "too large"),  # math.isfinite raises OverflowError for these
    (lambda: pf_ratio(100, -10**400), "too large"),
    (lambda: anion_gap(140, 104, 10**400), "too large"),
    (lambda: creatinine_clearance(10**400, 70, 1.0, "male"), "too large"),
])
def test_nonfinite_and_huge_inputs_rejected(call, msg):
    with pytest.raises(ValueError, match=msg):
        call()


@pytest.mark.parametrize("call", [
    lambda: mean_arterial_pressure("120", 80),
    lambda: pf_ratio(None, 0.5),
    lambda: anion_gap(140, 104, True),
    lambda: creatinine_clearance(50, [70], 1.0, "male"),
])
def test_non_numeric_inputs_rejected(call):
    with pytest.raises(ValueError, match="must be int or float numbers, not (str|NoneType|bool|list)$"):
        call()
    from decimal import Decimal  # a numeric type that is not int/float: now named in the message
    with pytest.raises(ValueError, match="not Decimal"):
        mean_arterial_pressure(Decimal("120"), 80)


def test_disclaimer_present():
    assert "NOT FOR CLINICAL USE" in DISCLAIMER


def test_app_crcl_missing_sex_not_defaulted_to_male(client):
    data = {"calc": "crcl", "age": "50", "weight": "70", "creatinine": "1.0"}
    html = client.post("/", data=data).get_data(as_text=True)
    assert "Sex must be" in html and "none was given" in html and "87.5" not in html
    assert '<option value="">' in html and "selected" not in html  # the form preselected Male, so a forgotten sex computed as male
    html = client.post("/", data={**data, "sex": " M"}).get_data(as_text=True)
    assert "87.5" in html and '<option value="male" selected>' in html
    for sex in ("female", " F", "FEMALE"):  # "F" computed as female but redisplayed with Male selected
        html = client.post("/", data={**data, "sex": sex}).get_data(as_text=True)
        assert "74.4" in html and '<option value="female" selected>' in html
    assert "106.6" in client.post("/", data={**data, "weight": "72.5", "creatinine": "0.85", "sex": "male"}).get_data(as_text=True)


def test_app_unknown_calc_reports_error(client):
    assert "Unknown or missing calculator selection" in client.post("/", data={}).get_data(as_text=True)
    html = client.post("/", data={"calc": "bogus<b>", "sbp": "120"}).get_data(as_text=True)  # bad value was not named
    assert "Unknown calculator &#39;bogus&lt;b&gt;&#39; — choose one of: map, pf, ag, crcl" in html
    html = client.get("/").get_data(as_text=True)
    assert "Unknown or missing" not in html and html.count('type="number"') == html.count('type="number" step="any"') == 10  # default step=1 made browsers block weight 72.5; step=0.1 blocked creatinine 0.85
    html = client.get("/?calc=map&sbp=120&dbp=80").get_data(as_text=True)  # silently ignored before
    assert "Query-string parameters are ignored" in html and "93.3" not in html
    html = client.post("/", json={"calc": "map", "sbp": 120, "dbp": 80}).get_data(as_text=True)
    assert "sent as application/json" in html and "Unknown or missing" not in html
    html = client.post("/", data="calc=map&sbp=120&dbp=80", content_type="text/plain").get_data(as_text=True)
    assert "sent as text/plain" in html and "Unknown or missing" not in html


def test_app_rejects_oversized_post(client):
    resp = client.post("/", data={"calc": "map", "sbp": "1" * 20000, "dbp": "80"})
    assert resp.status_code == 413 and "too large" in resp.get_data(as_text=True)
    resp = client.put("/", data={"calc": "map", "sbp": "120", "dbp": "80"})  # got Flask's bare "Method Not Allowed" page
    assert resp.status_code == 405 and "submit the form" in resp.get_data(as_text=True) and "POST" in resp.headers["Allow"]
    resp = client.get("/map<b>")  # unknown URL got Flask's bare "Not Found" page
    assert resp.status_code == 404 and "/map<b> not found" in resp.get_data(as_text=True) and resp.mimetype == "text/plain"


def test_app_decimal_comma_gets_specific_error(client):
    html = client.post("/", data={"calc": "crcl", "age": "50", "weight": " ", "sex": "male"}).get_data(as_text=True)
    assert "Missing values for weight, creatinine" in html  # previously named only the first blank field
    html = client.post("/", data={"calc": "crcl", "age": "50", "weight": "70", "creatinine": "", "sex": " "}).get_data(as_text=True)
    assert "Missing values for creatinine, sex" in html  # the unselected sex was only reported after creatinine was filled in
    html = client.post("/", data={"calc": "map", "sbp": "120"}).get_data(as_text=True)
    assert "Missing value for dbp" in html


def test_app_non_ascii_digits_rejected(client):
    for raw, msg in (("١٢٠", "non-ASCII"), ("１２０", "non-ASCII"), ("1_20", "underscore"), ("120–80", "&#39;–&#39;"), ("12\u00a00", "&#39;\\xa0&#39;")):  # Arabic-Indic / fullwidth 120; en dash / invisible NBSP now named
        html = client.post("/", data={"calc": "map", "sbp": raw, "dbp": "80"}).get_data(as_text=True)
        assert msg in html and "93.3" not in html


def test_app_overlong_form_values_rejected(client):
    for raw in ("0000000000120", "1" * 5000):
        html = client.post("/", data={"calc": "map", "sbp": raw, "dbp": "80"}).get_data(as_text=True)
        assert "too long" in html and "93.3" not in html
    for calc in (" map", "MAP", "Map\n"):  # calc case/whitespace tolerated (was "Unknown or missing calculator selection")
        assert "93.3" in client.post("/", data={"calc": calc, "sbp": "120.00000000", "dbp": "80"}).get_data(as_text=True)


def test_app_duplicate_form_fields_rejected(client):
    html = client.post("/", data={"calc": "map", "sbp": ["120", "150"], "dbp": "80"}).get_data(as_text=True)
    assert "more than once" in html and "93.3" not in html
    html = client.post("/", data={"calc": "crcl", "age": "50", "weight": "70", "creatinine": "1.0", "sex": ["male", "female"]}).get_data(as_text=True)
    assert "sex was submitted more than once" in html and "87.5" not in html
    html = client.post("/", data={"calc": ["map", "pf"], "sbp": "120", "dbp": "80"}).get_data(as_text=True)
    assert "selection was submitted more than once" in html and "93.3" not in html
    html = client.post("/", data={"calc": "map", "sbp": "120", "dbp": "80", "sex": ["male", "female"]}).get_data(as_text=True)
    assert "93.3" in html and "more than once" not in html  # sex is irrelevant to MAP but blocked it
    html = client.post("/", data={"calc": "map", "sbp": (io.BytesIO(b"120"), "sbp.txt"), "dbp": "80"}).get_data(as_text=True)
    assert "sbp was sent as a file upload" in html and "Missing value" not in html  # previously "Missing value for sbp"
    html = client.post("/", data={"calc": "crcl", "age": "50", "weight": "70", "creatinine": "1.0", "sex": (io.BytesIO(b"male"), "sex.txt")}).get_data(as_text=True)
    assert "sex was sent as a file upload" in html and "none was given" not in html
    html = client.post("/", data={"calc": (io.BytesIO(b"map"), "calc.txt"), "sbp": "120", "dbp": "80"}).get_data(as_text=True)
    assert "Calculator selection was sent as a file upload" in html and "missing calculator" not in html
    for body, ctype in ((b"calc=map&sbp=\xff&dbp=80", "application/x-www-form-urlencoded"), (b"--x\r\nbroken", "multipart/form-data; boundary=x")):  # got "missing calculator selection"
        assert "Form data could not be read" in client.post("/", data=body, content_type=ctype).get_data(as_text=True)
    assert "no boundary parameter" in client.post("/", data=b"calc=map&sbp=120&dbp=80", content_type="multipart/form-data").get_data(as_text=True)


def test_app_negative_anion_gap_flagged_not_hypoalbuminaemia(client):
    html = client.post("/", data={"calc": "ag", "na": "140", "cl": "120", "hco3": "30"}).get_data(as_text=True)
    assert "-10.0" in html and "Negative gap" in html and "hypoalbuminaemia" not in html
    html = client.post("/", data={"calc": "ag", "na": "140", "cl": "108", "hco3": "26"}).get_data(as_text=True)
    assert "6.0" in html and "hypoalbuminaemia" in html


def test_app_stray_symbol_in_value_named(client):
    cases = [(raw, f"contains a &#39;{ch}&#39;") for raw, ch in (("120/80", "/"), ("(120)", "("), ("120!", "!"), ("#80", "#"), ("12\x000", "\\x00"), ("120\x7f", "\\x7f"), ("120-80", "-"), ("5-10", "-"), ("--5", "-"), ("120+5", "+"))]  # control chars were echoed invisibly; BP/range/sum dashes
    cases += [(raw, "contains no digits") for raw in (".", "-", "+.")]  # no digits at all previously got only the bare "must be a number"
    cases += [(raw, "more than one decimal point") for raw in ("1.2.0", "120..5")] + [(raw, "sbp must be a finite number") for raw in ("nan", "inf", "-Infinity")] + [("50%", "% sign"), ("0,5", "use a dot for decimals")]
    cases += [(raw, "remove units") for raw in ("120 mmHg", "120mmHg")] + [(raw, "contains a space") for raw in ("12 0", "1 20")] + [("1.2e2", "exponent notation")] + [(raw, "remove units or letters") for raw in ("pending", "see chart")]  # units / stray space got only the generic message
    for raw, msg in cases:
        html = client.post("/", data={"calc": "map", "sbp": raw, "dbp": "80"}).get_data(as_text=True)
        assert msg in html and "93.3" not in html


def test_pf_ratio_oxygen_flow_rate_explained():
    flows = [(f, "O₂ flow in L/min") for f in (2, 15, 20.5)] + [(p, "percentage") for p in (21, 50)]  # L/min flow or 50% typed as FiO2
    flows += [(5, r"flow in L/min, not FiO2; or was the decimal point misplaced \(e.g. 5 for 0.5\)\?$"), (2.1, "2.1 for 0.21"), (10, "10 for 1"), (2.09, "not FiO2$"), (10.1, "not FiO2$")]  # 0.209 is below room air, 1.01 above 1
    for fio2, msg in flows + [(0.05, r"less than room air — check for a misplaced decimal \(e.g. 0.05 for 0.5\)"), (0.12, r"less than room air — check for a typo \(room air"), (0.12, r"wrong order \(e.g. 0.12 for 0.21\)\?$"), (0.19, "0.19 for 0.91"), (0.11, r"room air is 0.21\)$"), (0.2, r"room air is 0.21\)$"), (0.125, r"room air is 0.21\)$"), (0.209, r"room air is 0.21\)$"), (0.001, "check for a typo"), (0, "above 0"), (-0.0, "above 0"), (-0.5, "above 0"), (150, "even as a percentage — enter it"), (500, r"extra digit typed \(e.g. 500 for 50%\)\? Enter it as a fraction"), (210, "210 for 21%"), (1000, "1000 for 100%"), (209, "percentage — enter it"), (1001, "percentage — enter it")]:  # 0.05: typo for 0.5; 150/1000 got the generic range message
        with pytest.raises(ValueError, match=msg):
            pf_ratio(100, fio2)
    assert pf_ratio(100, 1.0) == 100.0 and pf_ratio(84, 0.21) == 400.0


def test_app_negative_form_values_rejected(client):
    assert "hco3 cannot be negative" in client.post("/", data={"calc": "ag", "na": "140", "cl": "104", "hco3": "-24"}).get_data(as_text=True)
    for raw in ("-120", "-0", "-0.0"):  # -120 got "swapped?"; -0.0 < 0 is False, so "-0" slipped past the sign check
        html = client.post("/", data={"calc": "map", "sbp": raw, "dbp": "80"}).get_data(as_text=True)
        assert "sbp cannot be negative" in html and "Systolic outside" not in html and "swapped" not in html


def test_app_very_high_crcl_not_labelled_normal(client):
    base = {"calc": "crcl", "age": "18", "weight": "150", "sex": "male"}
    html = client.post("/", data={**base, "creatinine": "0.3"}).get_data(as_text=True)
    assert "847.2" in html and "Very high" in html and "Normal (≥ 90" not in html
    html = client.post("/", data={**base, "creatinine": "2.0"}).get_data(as_text=True)
    assert "Very high" not in html and "Normal (≥ 90" in html


def test_app_error_is_target_of_form_anchor(client):
    for calc in ("map", "pf", "ag", "crcl"):  # forms post to /#<calc>, but errors had no such id, so on phones they stayed off-screen
        html = client.post("/", data={"calc": calc}).get_data(as_text=True)
        assert f'action="/#{calc}"' in html and html.count(f'id="{calc}"') == 1 and f'<div class="error" id="{calc}" role="alert">Missing values' in html


def test_app_pf_boundaries_use_inclusive_berlin_cutoffs(client):
    for pao2, fio2, val, label in (("100", "1.0", "100.0", "Severe"), ("100.1", "1.0", "100.1", "Moderate"), ("100", "0.5", "200.0", "Moderate"), ("100.1", "0.5", "200.2", "Mild"), ("150", "0.5", "300.0", "Mild"), ("150.1", "0.5", "300.2", "Normal")):  # exactly 100/200/300 were graded one step too mild
        html = client.post("/", data={"calc": "pf", "pao2": pao2, "fio2": fio2}).get_data(as_text=True)
        assert f'<span class="val">{val}</span>' in html and f"{label} " in html.split('id="pf"')[1].split("</form>")[0]


def test_app_map_normal_label_matches_its_cutoffs(client):
    for sbp, dbp, val, label in (("85", "54.9", "64.9", "Below target"), ("85", "55", "65.0", "Low — monitor"), ("89.7", "60", "69.9", "Low — monitor"), ("90", "60", "70.0", "Normal (70–100 mmHg)"), ("120", "90", "100.0", "Normal (70–100 mmHg)"), ("120.3", "90", "100.1", "Elevated")):  # the label claimed 65–100 was normal
        html = client.post("/", data={"calc": "map", "sbp": sbp, "dbp": dbp}).get_data(as_text=True)
        assert f'<span class="val">{val}</span>' in html and label in html


def test_app_debugger_off_unless_requested(monkeypatch):
    import runpy
    import werkzeug.serving
    seen = []
    monkeypatch.setattr(werkzeug.serving, "run_simple", lambda *_a, **kw: seen.append(kw["use_debugger"]))
    monkeypatch.delenv("FLASK_DEBUG", raising=False)
    runpy.run_path("app.py", run_name="__main__")  # debug=True was hard-coded
    monkeypatch.setenv("FLASK_DEBUG", "1")
    runpy.run_path("app.py", run_name="__main__")
    assert seen == [False, True]
