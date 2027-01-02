"""
Regression tests — clinical correctness is the selection pressure.
Known inputs must always produce known outputs.
A generation that breaks any test is rejected entirely.
"""

import pytest
from calculator import (
    mean_arterial_pressure,
    pf_ratio,
    anion_gap,
    corrected_anion_gap,
    creatinine_clearance,
    crcl_dosing_weight,
    expected_paco2,
    DISCLAIMER,
)
from app import app, _map_interp, _pf_interp, _ag_interp, _crcl_interp


def post_form(data):
    """HTML of the page after submitting one calculator form."""
    return app.test_client().post("/", data=data).get_data(as_text=True)


@pytest.mark.parametrize("func,args,expected", [
    (mean_arterial_pressure, (120, 80), 93.3),
    (mean_arterial_pressure, (90, 60), 70.0),
    (mean_arterial_pressure, (400, 100), 200.0),   # SBP upper bound
    (mean_arterial_pressure, (80, 80), 80.0),
    (pf_ratio, (100, 1.0), 100.0),
    (pf_ratio, (60, 0.8), 75.0),                   # severe ARDS
    (pf_ratio, (800, 1.0), 800.0),                 # PaO2 upper bound
    (pf_ratio, (100, 0.21), 476.2),                # room air, minimum FiO2
    (anion_gap, (140, 104, 24), 12.0),
    (anion_gap, (138, 98, 10), 30.0),              # DKA-like
    (anion_gap, (250, 104, 24), 122.0),            # upper bounds
    (anion_gap, (250, 200, 0), 50.0),
    (anion_gap, (140, 30, 100), 10.0),
    (anion_gap, (140, 100, 0), 40.0),              # HCO3 0 is extreme but measurable
    (creatinine_clearance, (50, 70, 1.0, "male"), 87.5),
    (creatinine_clearance, (50, 70, 1.0, "female"), 74.4),
    (creatinine_clearance, (50, 72, 40, "male"), 2.2),     # creatinine upper bound
    (creatinine_clearance, (50, 650, 1.0, "male"), 812.5),  # weight upper bound
    (creatinine_clearance, (50, 70, 1.0, " Female "), 74.4),
    (creatinine_clearance, (50, 70, 1.0, "M"), 87.5),
    # lower (and albumin upper) validation limits are themselves accepted
    (anion_gap, (80, 60, 10), 10.0), (anion_gap, (140, 20, 24), 96.0), (mean_arterial_pressure, (40, 10), 20.0),
    (pf_ratio, (15, 1.0), 15.0), (corrected_anion_gap, (140, 104, 24, 0.5), 20.8),
    (corrected_anion_gap, (140, 104, 24, 6.0), 7.0), (creatinine_clearance, (50, 20, 1.0, "male"), 25.0),
    (creatinine_clearance, (18, 72, 1.0, "male"), 122.0), (creatinine_clearance, (50, 72, 0.1, "male"), 900.0),
    (crcl_dosing_weight, (650, 177.8, "male"), (303.8, "adjusted")),
    (crcl_dosing_weight, (20, 177.8, "male"), (20, "actual")),
    # reference values once repeated inside the tests below
    (anion_gap, (115, 80, 28), 7.0), (anion_gap, (140, 40, 100), 0.0), (anion_gap, (140, 78, 52), 10.0),
    (anion_gap, (140, 90, 45), 5.0), (anion_gap, (140, 95, 40), 5.0), (anion_gap, (140, 95, 40.1), 4.9),
    (anion_gap, (140, 97, 22), 21.0), (anion_gap, (140, 98, 32), 10.0), (anion_gap, (140, 104, 2.4), 33.6),
    (anion_gap, (140, 104, 22), 14.0), (anion_gap, (140, 107.01, 18.99), 14.0), (anion_gap, (140, 108, 16), 16.0),
    (anion_gap, (140, 108, 20), 12.0), (anion_gap, (140, 110, 9.9), 20.1), (anion_gap, (140, 110, 14), 16.0),
    (anion_gap, (140, 112, 18), 10.0), (anion_gap, (140, 116, 8), 16.0), (anion_gap, (140, 120, 8), 12.0),
    (anion_gap, (150, 79.9, 40), 30.1), (anion_gap, (150, 128, 12), 10.0), (anion_gap, (180, 140, 28), 12.0),
    (corrected_anion_gap, (140, 97, 22, 6.0), 16.0), (corrected_anion_gap, (140, 98, 32, 3.5), 11.3),
    (corrected_anion_gap, (140, 104, 22, 2.0), 19.0), (corrected_anion_gap, (140, 104, 24, 2.0), 17.0),
    (corrected_anion_gap, (140, 104, 24, 4.0), 12.0), (corrected_anion_gap, (140, 112, 18, 2.0), 15.0),
    (corrected_anion_gap, (140.5, 104.2, 24.1, 3.1), 14.5),
    (crcl_dosing_weight, (50, 140, 'female'), (45.5, 'ideal')),
    (crcl_dosing_weight, (60, 177.8, 'male'), (60, 'actual')),
    (crcl_dosing_weight, (80, 177.8, 'male'), (73.0, 'ideal')),
    (crcl_dosing_weight, (150, 177.8, 'male'), (103.8, 'adjusted')),
    (crcl_dosing_weight, (156, 172, 'male'), (103.0, 'adjusted')),
    (creatinine_clearance, (30, 200, 0.9, 'male'), 339.5), (creatinine_clearance, (50, 70, 0.9, 'male'), 97.2),
    (creatinine_clearance, (50, 105, 1.0, 'female'), 111.6), (creatinine_clearance, (50, 135.3, 1.0, 'male'), 169.1),
    (creatinine_clearance, (50, 150, 1.0, 'male'), 187.5), (creatinine_clearance, (50, 180, 1.0, 'male'), 225.0),
    (creatinine_clearance, (60, 25, 1.0, 'male'), 27.8), (creatinine_clearance, (70, 35, 0.7, 'female'), 41.3),
    (creatinine_clearance, (70, 42, 0.7, 'female'), 49.6), (creatinine_clearance, (70, 53.4, 1.0, 'female'), 44.1),
    (creatinine_clearance, (70, 100, 0.65, 'male'), 149.6), (creatinine_clearance, (80, 50, 35, 'male'), 1.2),
    (creatinine_clearance, (80, 70, 0.6, 'male'), 97.2), (creatinine_clearance, (85, 45, 0.25, 'female'), 116.9),
    (creatinine_clearance, (95, 60, 1.0, 'female'), 31.9), (mean_arterial_pressure, (16.0, 10.7), 12.5),
    (mean_arterial_pressure, (68, 64), 65.3), (mean_arterial_pressure, (88, 70), 76.0),
    (mean_arterial_pressure, (100, 85), 90.0), (mean_arterial_pressure, (137.7, 127.7), 131.0),
    (mean_arterial_pressure, (150, 70), 96.7), (mean_arterial_pressure, (160, 35), 76.7),
    (mean_arterial_pressure, (170, 60), 96.7), (mean_arterial_pressure, (175, 115), 135.0),
    (mean_arterial_pressure, (185, 50), 95.0), (pf_ratio, (25, 0.21), 119.0), (pf_ratio, (29.9, 0.5), 59.8),
    (pf_ratio, (45, 1.0), 45.0), (pf_ratio, (55, 0.21), 261.9), (pf_ratio, (80, 0.4), 200.0),
    (pf_ratio, (80, 0.5), 160.0), (pf_ratio, (80, 0.9), 88.9), (pf_ratio, (80, 1.0), 80.0),
    (pf_ratio, (90, 0.21), 428.6), (pf_ratio, (130, 0.21), 619.0), (pf_ratio, (168, 0.21), 800.0),
    (pf_ratio, (200, 0.6), 333.3), (pf_ratio, (400, 0.5), 800.0), (pf_ratio, (400, 1.0), 400.0)])
def test_known_values(func, args, expected):
    assert func(*args) == expected


@pytest.mark.parametrize("func,args", [
    (mean_arterial_pressure, (80, 120)),    # fields swapped must not return a plausible MAP
    (mean_arterial_pressure, (120, -10)),
    (mean_arterial_pressure, (1200, 80)),   # extra digit
    (pf_ratio, (100, 0)),
    (pf_ratio, (100, 0.20)),                # below room air
    (pf_ratio, (0, 0.5)),
    (pf_ratio, (-50, 0.5)),
    (pf_ratio, (850, 1.0)),                 # extra digit would hide severe hypoxaemia
    (anion_gap, (0, 104, 24)),
    (anion_gap, (-140, 104, 24)),           # sign errors silently inflate or invert the AG
    (anion_gap, (140, -104, 24)),
    (anion_gap, (140, 104, -24)),
    (anion_gap, (1400, 104, 24)),           # extra digits
    (anion_gap, (140, 1040, 24)),
    (anion_gap, (140, 104, 240)),
    (creatinine_clearance, (50, 70, 0, "male")),
    (creatinine_clearance, (50, 70, 88, "male")),   # µmol/L entered as mg/dL
    (creatinine_clearance, (0, 70, 1.0, "male")),
    (creatinine_clearance, (150, 70, 1.0, "male")),
    (creatinine_clearance, (50, 0, 1.0, "male")),
    (creatinine_clearance, (50, 700, 1.0, "male")),  # extra digit would inflate CrCl tenfold
    (creatinine_clearance, (50, 70, 1.0, "fem")),    # must not default to the male formula
    # dropped digits (14 for 140, 8 for 80, 7 for 70 kg) gave a plausible but false AG, P/F, MAP or CrCl
    *[(anion_gap, (na, 104, 24)) for na in (14, 50, 79.9)], *[(anion_gap, (140, cl, 24)) for cl in (0, 10, 14, 19.9)],
    *[(mean_arterial_pressure, (120, dbp)) for dbp in (0, 8, 9.9)], *[(pf_ratio, (pao2, 0.21)) for pao2 in (1, 8, 14.9)],
    *[(creatinine_clearance, (50, w, 1.0, "male")) for w in (7, 1, 19.9)],
    *[(crcl_dosing_weight, (w, 177.8, "male")) for w in (0, -60, 7, 19.9, 700, float("inf"))],
    # albumin decimal slip (0.4 for 4.0) adds a false +9 mEq/L; total protein (~7) as albumin hides a high AG
    *[(corrected_anion_gap, (140, 104, 24, alb)) for alb in (0.04, 0.4, 0.49)],
    *[(corrected_anion_gap, (140, 96, 24, alb)) for alb in (6.1, 7.0, 8.5)],
    # creatinine in mmol/L (0.088 for 1.0) would give a ~tenfold CrCl; Cockcroft-Gault is adult-only
    *[(creatinine_clearance, (50, 70, cr, "male")) for cr in (0.088, 0.05, 0.099)],
    *[(creatinine_clearance, (age, 30, 0.5, "male")) for age in (1, 10, 17.9)]])
def test_invalid_inputs_rejected(func, args):
    with pytest.raises(ValueError):
        func(*args)


def test_corrected_anion_gap():
    # Normal measured AG 12 with albumin 2.0 g/dL → corrected 17 (masked high-AG acidosis)
    for bad in (0, -1, 11, float("nan")):
        with pytest.raises(ValueError):
            corrected_anion_gap(140, 104, 24, bad)
    with pytest.raises(ValueError):
        corrected_anion_gap(140, 104, -24, 2.0)


def test_corrected_anion_gap_in_app():
    data = {"calc": "ag", "na": "140", "cl": "104", "hco3": "24"}
    html = post_form({**data, "albumin": "2.0"})
    assert "Albumin-corrected AG 17.0" in html and "12.0" in html
    assert "Albumin-corrected" not in post_form({**data, "albumin": ""})


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_inputs_rejected(bad):
    # float("nan") parses from form text and passes every range check silently
    for func, *args in (
            (mean_arterial_pressure, bad, 80), (mean_arterial_pressure, 120, bad), (pf_ratio, bad, 0.5),
            (pf_ratio, 100, bad), (anion_gap, bad, 104, 24), (anion_gap, 140, 104, bad),
            (creatinine_clearance, 50, bad, 1.0, "male"), (creatinine_clearance, 50, 70, bad, "male")):
        with pytest.raises(ValueError):
            func(*args)


@pytest.mark.parametrize("pf,label", [
    (100.0, "Severe"), (100.1, "Moderate"), (200.0, "Moderate"),
    (200.1, "Mild"), (300.0, "Mild"), (300.1, "Normal"),
])
def test_pf_interp_berlin_inclusive_boundaries(pf, label):
    # Berlin ARDS: P/F exactly 100/200/300 belongs to the more severe category
    assert _pf_interp(pf)[0].startswith(label)


def test_disclaimer_present():
    assert "NOT FOR CLINICAL USE" in DISCLAIMER


def test_form_inputs_accept_any_decimal():
    # Browser step validation silently blocked values like creatinine 0.85 or PaO2 85.5,
    # forcing users to round inputs and skewing results (e.g. CrCl by up to ~6%)
    import re
    html = app.test_client().get("/").get_data(as_text=True)
    inputs = re.findall(r'<input type="number"[^>]*>', html)
    assert inputs and all('step="any"' in i for i in inputs)
    assert "102.9" in post_form({"calc": "crcl", "age": "50", "weight": "70", "creatinine": "0.85", "sex": "male"})


def test_crcl_dosing_weight():
    # Actual-weight Cockcroft-Gault overestimates CrCl in obesity
    # 177.8 cm (70 in) male: IBW 73 kg
    # below 5 ft: no subtraction (female IBW floor 45.5)
    for h in (50, 300, float("nan")):
        with pytest.raises(ValueError):
            crcl_dosing_weight(70, h, "male")
    with pytest.raises(ValueError):
        crcl_dosing_weight(70, 170, "x")


def test_crcl_adjusted_in_app():
    data = {"calc": "crcl", "age": "50", "weight": "150", "creatinine": "1.0",
            "sex": "male", "height": "177.8"}
    html = post_form(data)
    assert "187.5" in html and "adjusted body weight 103.8 kg: CrCl 129.8" in html
    data["height"] = ""
    assert "body weight" not in post_form(data)


@pytest.mark.parametrize("v,label,cls", [
    (14.9, "Kidney failure", "crit"), (15.0, "Severely", "crit"), (29.9, "Severely", "crit"),
    (30.0, "Moderately", "warn"), (59.9, "Moderately", "warn"), (60.0, "Mildly", "warn"),
    (89.9, "Mildly", "warn"), (90.0, "Normal", "normal"),
])
def test_crcl_interp_bands_not_ckd_stages(v, label, cls):
    # A single Cockcroft-Gault value cannot stage CKD (needs > 3 months; ICU AKI is non-steady-state)
    text, c = _crcl_interp(v)
    assert text.startswith(label) and c == cls and "CKD" not in text


def test_crcl_adjusted_not_double_rounded():
    # Adjusted CrCl was computed from the dosing weight already rounded to 0.1 kg
    # (156 kg, 172 cm male: AdjBW 103.0488 -> 103.0), shifting CrCl 873.1 to 872.6
    exact, basis = crcl_dosing_weight(156, 172, "male", ndigits=None)
    assert basis == "adjusted" and abs(exact - 103.0488) < 1e-3
    html = post_form({"calc": "crcl", "age": "18", "weight": "156",
        "creatinine": "0.2", "sex": "male", "height": "172"})
    assert "adjusted body weight 103.0 kg: CrCl 873.1" in html


@pytest.mark.parametrize("pf", [75.0, 150.0, 250.0, 400.0])
def test_pf_interp_not_ards_diagnosis(pf):
    # P/F alone cannot diagnose ARDS (Berlin also needs PEEP >= 5, bilateral opacities, onset <= 1 wk)
    text = _pf_interp(pf)[0]
    assert "ARDS" not in text.split(" — ")[0]
    assert ("PEEP" in text) == (pf <= 300)


def test_corrected_ag_low_interp_not_hypoalbuminaemia():
    # A low albumin-corrected AG was labelled "hypoalbuminaemia?" although albumin is already
    # corrected for (Na 140, Cl 110, HCO3 26, albumin 5.0 -> corrected AG 1.5)
    assert "hypoalbuminaemia" in _ag_interp(4.0)[0]
    assert "hypoalbuminaemia" not in _ag_interp(4.0, corrected=True)[0]
    assert _ag_interp(10.0, corrected=True) == _ag_interp(10.0)
    html = post_form({"calc": "ag", "na": "140", "cl": "110", "hco3": "26", "albumin": "5.0"})
    assert "Albumin-corrected AG 1.5 mEq/L — Low (&lt; 8) — paraprotein" in html


@pytest.mark.parametrize("pao2,fio2", [(300, 0.21), (169, 0.21), (401, 0.5), (850, 1.0)])
def test_pf_ratio_pao2_exceeds_fio2_ceiling(pao2, fio2):
    # PaO2 beyond what the FiO2 can deliver (P/F > 800) is a typo or wrong FiO2:
    # PaO2 300 "on room air" would report an impossible P/F of 1428.6
    with pytest.raises(ValueError, match="check FiO2"):
        pf_ratio(pao2, fio2)


@pytest.mark.parametrize("v,label,cls", [
    (64.9, "Below target", "crit"), (65.0, "Low (65–69", "warn"), (69.9, "Low (65–69", "warn"),
    (70.0, "Normal (70–100", "normal"), (100.0, "Normal (70–100", "normal"), (100.1, "Elevated", "warn"),
])
def test_map_interp_bands_consistent(v, label, cls):
    # The Normal label must not claim 65–69.9, which is flagged Low
    text, c = _map_interp(v)
    assert text.startswith(label) and c == cls


@pytest.mark.parametrize("v,label,cls", [
    (90.0, "Normal (90–129", "normal"), (129.9, "Normal (90–129", "normal"),
    (130.0, "Augmented renal clearance", "warn"), (187.5, "Augmented renal clearance", "warn"),
])
def test_crcl_interp_augmented_renal_clearance(v, label, cls):
    # CrCl >= 130 (augmented renal clearance) was labelled "Normal", hiding the risk of
    # subtherapeutic renally cleared antimicrobials (e.g. 18 y, 72 kg, Cr 1.0 -> 122; Cr 0.6 -> 203)
    text, c = _crcl_interp(v)
    assert text.startswith(label) and c == cls
    html = post_form({"calc": "crcl", "age": "50", "weight": "150", "creatinine": "1.0", "sex": "male"})
    assert "187.5" in html and "Augmented renal clearance" in html


@pytest.mark.parametrize("v,corrected", [(-0.1, False), (-30.0, False), (-5.0, True)])
def test_ag_interp_negative_not_hypoalbuminaemia(v, corrected):
    # Hypoalbuminaemia lowers the AG by at most ~10 mEq/L, so a negative AG (Na 140, Cl 130,
    # HCO3 40 -> -30) was wrongly labelled "hypoalbuminaemia?" instead of an entry/lab error
    text, c = _ag_interp(v, corrected)
    assert text.startswith("Negative AG") and "recheck" in text and c == "crit"
    assert _ag_interp(0.0)[0].startswith("Low") and "hypoalbuminaemia" in _ag_interp(0.0)[0]
    html = post_form({"calc": "ag", "na": "140", "cl": "130", "hco3": "40"})
    assert "-30.0" in html and "Negative AG" in html


@pytest.mark.parametrize("call,base,hint,hinted,bare", [
    # albumin in g/L (40 for 4.0 g/dL) or total protein entered as albumin
    (lambda x: corrected_anion_gap(140, 104, 24, x), "Albumin must", "g/L", (40, 25, 10.1), (7, 0, -4)),
    (lambda x: corrected_anion_gap(140, 104, 24, x), "Albumin must", "total protein", (7,), (40, 0)),
    (lambda x: corrected_anion_gap(140, 104, 24, x), "Albumin must", "at least 0.5", (0, -4), (40, 7)),
    # FiO2 as a percentage or as an O2 flow
    (lambda x: pf_ratio(80, x), "between 0.21", "divide by 100", (21, 40, 100), (1.5, 0.1, 150)),
    (lambda x: pf_ratio(80, x), "between 0.21", "L/min", (2, 15, 1.01), (16, 0.1)),
    # PaO2 in kPa (12 for 90 mmHg)
    (lambda x: pf_ratio(x, 0.21), "at least 15 mmHg", "kPa entered?", (12, 8, 2, 14.9), (1.5, 1)),
    # height in metres, inches or feet (5.9 for 5'9")
    (lambda x: crcl_dosing_weight(70, x, "male"), "between 100 and 250 cm", "metres", (1.75, 2.5), (69, 39)),
    (lambda x: crcl_dosing_weight(70, x, "male"), "between 100 and 250 cm", "inches", (69, 40), (39, 300)),
    (lambda x: crcl_dosing_weight(70, x, "male"), "between 100 and 250 cm", "feet entered?", (5.75, 5.9, 3, 8), (2.9, 8.1)),
    (lambda x: crcl_dosing_weight(70, x, "male"), "between 100 and 250 cm", "entered?", (1.75, 69), (39, 300)),
    # BP in kPa (16/9.3 = 120/70 mmHg); not a dropped DBP digit, nor SBP < DBP
    (lambda x: mean_arterial_pressure(*x), "at least 10 mmHg", "kPa entered? multiply by 7.5",
     ((16, 9.3), (39.9, 4)), ((120, 8), (40, 9.3), (16, 3.9), (8, 9))),
    # Cl and HCO3 swapped; 104 / 240 is an extra digit
    (lambda x: anion_gap(140, *x), "must", "Cl and HCO3 swapped?", ((24, 104), (14, 110), (19.9, 80)),
     ((19.9, 79.9), (50.1, 104), (104, 240), (10, 24)))])
def test_rejection_names_the_likely_slip(call, base, hint, hinted, bare):
    # Unit slips and swapped fields were once rejected with no hint of the fix
    for x in hinted + bare:
        with pytest.raises(ValueError) as e:
            call(x)
        assert base in str(e.value) and (hint in str(e.value)) is (x in hinted), x


@pytest.mark.parametrize("alb,expected", [(3.1, 14.3), (3.3, 13.8), (2.9, 14.8), (1.7, 17.8),
                                          (3.7, 12.8), (2.5, 15.8), (4.0, 12.0), (0.5, 20.8)])
def test_corrected_anion_gap_exact_half_up_rounding(alb, expected):
    # Binary floats made 2.5 * (4.0 - 3.1) = 2.2499999 and round() is half-even, so
    # AG 12 + albumin 3.1 reported 14.2 instead of 14.25 -> 14.3
    assert corrected_anion_gap(140, 104, 24, alb) == expected


@pytest.mark.parametrize("data,hint,raw", [
    ({"calc": "ag", "na": "140", "cl": "104", "hco3": "24", "albumin": "40"}, "g/L entered?", "12.0"),
    ({"calc": "ag", "na": "140", "cl": "104", "hco3": "24", "albumin": "7"}, "total protein", "12.0"),
    ({"calc": "crcl", "age": "50", "weight": "150", "creatinine": "1.0", "sex": "male",
      "height": "1.75"}, "metres entered?", "187.5"),
])
def test_app_shows_optional_input_error_with_raw_result(data, hint, raw):
    # An invalid albumin/height was silently swallowed: the raw result showed with no corrected
    # value and no error, so the user never learned the correction was dropped (or the unit fix)
    html = post_form(data)
    assert raw in html and hint in html and 'class="error"' in html


def test_app_crcl_sex_not_silently_male():
    # The sex select defaulted to Male and a missing sex fell back to "male", so a woman whose
    # sex was never chosen got the male CrCl (87.5 instead of 74.4, ~18% overestimate)
    html = app.test_client().get("/").get_data(as_text=True)
    assert '<select name="sex" required>' in html and 'value="" disabled selected' in html
    html = post_form({"calc": "crcl", "age": "50", "weight": "70", "creatinine": "1.0"})
    assert "87.5" not in html and "Sex must be" in html
    html = post_form({"calc": "crcl", "age": "50", "weight": "70", "creatinine": "1.0", "sex": "female"})
    assert "74.4" in html and 'value="female" selected' in html


@pytest.mark.parametrize("v,label,cls", [
    (250.0, "Augmented renal clearance", "warn"), (250.1, "Implausibly high", "crit"),
    (650.0, "Implausibly high", "crit"),
])
def test_crcl_interp_implausibly_high(v, label, cls):
    # CrCl > 250 was labelled augmented renal clearance, hiding a creatinine unit slip
    # (0.15 mmol/L entered as mg/dL -> CrCl ~650) or CG overestimation at very low creatinine
    text, c = _crcl_interp(v)
    assert text.startswith(label) and c == cls
    html = post_form({"calc": "crcl", "age": "40", "weight": "70", "creatinine": "0.15", "sex": "male"})
    assert "648.1" in html and "Implausibly high" in html and "mmol/L" in html


@pytest.mark.parametrize("v,hco3,acidosis", [(16.0, 30, False), (16.0, 22, False), (16.0, 21.9, True),
                                             (16.0, None, True), (20.0, 26, False)])
def test_ag_interp_elevated_needs_low_hco3_for_acidosis(v, hco3, acidosis):
    # AG 16 with HCO3 30 was labelled "high AG acidosis" although HCO3 is not low: that is a
    # mixed acidosis + metabolic alkalosis (or AG rise from alkalaemia), not a simple acidosis
    text, c = _ag_interp(v, hco3=hco3)
    assert ("high AG acidosis" in text) is acidosis and c == "warn"
    html = post_form({"calc": "ag", "na": "140", "cl": "94", "hco3": "30"})
    assert "16.0" in html and "mixed metabolic alkalosis" in html
    assert _ag_interp(25.0, hco3=30)[1] == "crit"


@pytest.mark.parametrize("v,hco3,nagma", [(10.0, 15, True), (12.0, 21.9, True), (8.0, 10, True),
                                          (10.0, 22, False), (10.0, None, False), (12.0, 24, False)])
def test_ag_interp_normal_ag_low_hco3_flags_nagma(v, hco3, nagma):
    # Na 140, Cl 115, HCO3 15 -> AG 10 was shown green "Normal", hiding a normal-AG
    # (hyperchloraemic) metabolic acidosis (diarrhoea, saline, RTA)
    text, c = _ag_interp(v, hco3=hco3)
    assert ("hyperchloraemic" in text) is nagma and c == ("warn" if nagma else "normal")
    html = post_form({"calc": "ag", "na": "140", "cl": "115", "hco3": "15"})
    assert "10.0" in html and "hyperchloraemic" in html


@pytest.mark.parametrize("v,hco3,corrected,flag", [(6.0, 20, False, True), (0.0, 10, False, True),
    (7.9, 21.9, True, True), (6.0, 22, False, False), (6.0, None, False, False), (8.0, 15, False, False)])
def test_ag_interp_low_ag_low_hco3_flags_acidosis(v, hco3, corrected, flag):
    # Na 130, Cl 104, HCO3 20 -> AG 6 read only "hypoalbuminaemia?", hiding the acidosis and
    # that hypoalbuminaemia may mask a high-AG acidosis
    text, c = _ag_interp(v, corrected=corrected, hco3=hco3)
    assert ("acidosis present" in text) is flag and c == "warn"
    assert ("enter albumin" in text) is (flag and not corrected)
    html = post_form({"calc": "ag", "na": "130", "cl": "104", "hco3": "20"})
    assert "6.0" in html and "acidosis present" in html and "enter albumin" in html


@pytest.mark.parametrize("data,raw,acid", [
    ({"na": "140", "cl": "108", "hco3": "26", "albumin": "4.5"}, "6.0", False),
    ({"na": "130", "cl": "104", "hco3": "20", "albumin": "4.0"}, "6.0", True)])
def test_raw_low_ag_with_albumin_entered_not_hypoalbuminaemia(data, raw, acid):
    # With albumin entered (4.5, normal) the raw AG 6 still read "hypoalbuminaemia?" / "enter
    # albumin", contradicting the corrected line; it now defers to the albumin-corrected AG
    text, c = _ag_interp(6.0, hco3=float(data["hco3"]), albumin_known=True)
    assert "hypoalbuminaemia" not in text and "enter albumin" not in text and c == "warn"
    assert "see albumin-corrected AG" in text and ("acidosis present" in text) is acid
    assert _ag_interp(10.0, hco3=24, albumin_known=True)[1] == _ag_interp(10.0, hco3=24)[1] == "normal"
    html = post_form({"calc": "ag", **data})
    assert raw in html and "hypoalbuminaemia?" not in html and "enter albumin" not in html
    assert "see albumin-corrected AG" in html
    # a rejected albumin leaves the raw hint asking for albumin
    html = post_form({"calc": "ag", **data, "albumin": "40"})
    assert "g/L entered" in html and "see albumin-corrected AG" not in html


@pytest.mark.parametrize("sbp,dbp,cls", [(80, 80, "warn"), (75, 70, "warn"),
                                         (60, 55, "crit"), (120, 80, "normal")])
def test_map_interp_narrow_pulse_pressure(sbp, dbp, cls):
    # SBP 80 / DBP 80 (pulse pressure 0) read green "Normal (70–100 mmHg)"; a pulse pressure
    # < 10 is a damped line, entry error or LVAD, so the reading is flagged, MAP unchanged
    v = mean_arterial_pressure(sbp, dbp)
    text, c = _map_interp(v, sbp, dbp)
    assert c == cls and ("pulse pressure < 10" in text) is (sbp - dbp < 10)
    assert text.startswith(_map_interp(v)[0])
    assert _map_interp(v, 120, 80) == _map_interp(v)  # boundary: PP >= 10 unchanged
    assert "pulse pressure < 10" not in _map_interp(70.0, 100, 90)[0]  # PP = 10 boundary (SBP ≥ 90)
    html = post_form({"calc": "map", "sbp": str(sbp), "dbp": str(dbp)})
    assert str(v) in html and ("pulse pressure &lt; 10" in html) is (sbp - dbp < 10)


@pytest.mark.parametrize("v,hco3,alk", [(25.0, 30, True), (20.1, 22, True), (25.0, 21.9, False),
                                        (25.0, None, False), (40.0, 24, True)])
def test_ag_interp_marked_ag_normal_hco3_flags_concurrent_alkalosis(v, hco3, alk):
    # Na 140, Cl 85, HCO3 30 -> AG 25 read only "Markedly elevated": an AG rise this large
    # with HCO3 >= 22 implies a concurrent metabolic alkalosis, which the label hid
    text, c = _ag_interp(v, hco3=hco3)
    assert ("concurrent metabolic alkalosis" in text) is alk and c == "crit"
    assert text.startswith("Markedly elevated")
    html = post_form({"calc": "ag", "na": "140", "cl": "85", "hco3": "30"})
    assert "25.0" in html and "concurrent metabolic alkalosis" in html


@pytest.mark.parametrize("v,hco3,note", [(16.0, 8, "< 0.4"), (25.0, 18, "> 2"), (20.0, 14, None),
                                         (25.0, 21.9, "> 2"), (16.0, 22, None), (16.0, None, None),
                                         (13.0, 10, "< 0.4")])
def test_ag_interp_delta_ratio_flags_mixed_disorder(v, hco3, note):
    # A high AG with low HCO3 was always read as a simple high-AG acidosis; the delta ratio
    # (AG - 12) / (24 - HCO3) < 0.4 or > 2 reveals a co-existing NAGMA or metabolic alkalosis
    text, c = _ag_interp(v, hco3=hco3)
    assert ("delta ratio" in text) is (note is not None)
    assert not note or note in text
    assert c == ("crit" if v > 20 else "warn")
    html = post_form({"calc": "ag", "na": "140", "cl": "116", "hco3": "8"})
    assert "16.0" in html and "delta ratio 0.25 &lt; 0.4" in html


@pytest.mark.parametrize("cl,hco3,alb,raw,corr", [("114", "10", "2.0", "16.0", "21.0"),
                                                  ("97", "18", "5.6", "25.0", "21.0")])
def test_raw_ag_delta_ratio_defers_to_corrected_when_albumin_known(cl, hco3, alb, raw, corr):
    # Na 140, Cl 114, HCO3 10, albumin 2.0: raw AG 16 gave delta ratio 0.29 "co-existing NAGMA?"
    # while the corrected AG 21 gives 0.64 (simple high-AG acidosis); the raw line must defer
    assert anion_gap(140, float(cl), float(hco3)) == float(raw)
    assert corrected_anion_gap(140, float(cl), float(hco3), float(alb)) == float(corr)
    text, _ = _ag_interp(float(raw), hco3=float(hco3), albumin_known=True)
    assert "delta ratio" not in text
    assert "delta ratio" in _ag_interp(float(raw), hco3=float(hco3))[0]  # unchanged without albumin
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert raw in html and corr in html and "co-existing" not in html


@pytest.mark.parametrize("pao2, fio2, flag", [
    (18, 0.5, True),     # 18 kPa (135 mmHg) read as mmHg -> P/F 36, false severe ARDS
    (29.9, 1.0, True),
    (30, 0.21, False),
    (90, 0.21, False),
])
def test_pf_interp_low_pao2_flags_kpa_or_venous(pao2, fio2, flag):
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(pf_ratio(pao2, fio2)) in html
    assert ("kPa entered (× 7.5) or venous sample?" in html) == flag


@pytest.mark.parametrize("pao2, fio2, label, cls", [
    (70, 0.21, "Above ARDS range (> 300) but PaO₂ < 80 mmHg — hypoxaemia", "warn"),  # P/F 333.3
    (79.9, 0.25, "Above ARDS range (> 300) but PaO₂ < 80 mmHg — hypoxaemia", "warn"),
    (80, 0.21, "Normal (> 300)", "normal"),
    (95, 0.21, "Normal (> 300)", "normal"),
])
def test_pf_interp_above_300_low_pao2_not_normal(pao2, fio2, label, cls):
    # PaO2 70 on room air gave P/F 333.3 shown green "Normal" although PaO2 < 80 is hypoxaemia
    v = pf_ratio(pao2, fio2)
    assert v > 300
    assert _pf_interp(v, pao2) == (label, cls)
    assert _pf_interp(v) == ("Normal (> 300)", "normal")  # unchanged without PaO2
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    from markupsafe import escape
    assert str(v) in html and str(escape(label)) in html


@pytest.mark.parametrize("cr, flag", [(0.4, True), (0.59, True), (0.6, False), (1.0, False)])
def test_crcl_interp_low_creatinine_flags_overestimate(cr, flag):
    # Age 80, 50 kg, Cr 0.4 -> CrCl 104.2 was shown green "Normal" although a creatinine < 0.6
    # usually reflects low muscle mass, so CG overstates clearance (renal overdosing)
    v = creatinine_clearance(80, 50, cr, "male")
    text, cls = _crcl_interp(v, cr)
    assert ("CG may overestimate" in text) == flag
    assert text.startswith(_crcl_interp(v)[0])
    if flag:
        assert cls in ("warn", "crit")
    else:
        assert (text, cls) == _crcl_interp(v)
    html = post_form({"calc": "crcl", "age": 80, "weight": 50, "creatinine": cr, "sex": "male", "height": 170})
    assert str(v) in html
    assert html.count("CG may overestimate") == (2 if flag else 0)


def test_crcl_interp_low_creatinine_keeps_crit():
    assert _crcl_interp(300.0, 0.3)[1] == "crit"


@pytest.mark.parametrize("pao2, fio2, word", [
    (150, 0.6, "oxygenation impairment"),   # P/F 250: PaO2 normal only on supplemental O2
    (80, 1.0, "oxygenation impairment"),    # P/F 80, still crit
    (79.9, 0.4, "hypoxaemia"),              # P/F 199.8: PaO2 itself low
    (60, 0.8, "hypoxaemia"),
])
def test_pf_interp_normoxaemic_low_pf_not_hypoxaemia(pao2, fio2, word):
    # PaO2 150 on FiO2 0.6 (P/F 250) was labelled "Mild hypoxaemia" although PaO2 is normal
    v = pf_ratio(pao2, fio2)
    text, cls = _pf_interp(v, pao2)
    assert word in text and cls == _pf_interp(v)[1]
    assert text.split(" ")[0] == _pf_interp(v)[0].split(" ")[0] and "PEEP" in text
    assert "hypoxaemia" in _pf_interp(v)[0]  # unchanged without PaO2
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and word in html


def test_app_html_bounds_do_not_hide_unit_hints():
    # HTML min="15"/max="6" made the browser refuse PaO2 in kPa and albumin in g/L, so the
    # server-side unit hints (gen 41, gen 44) were unreachable from the form
    import re
    html = app.test_client().get("/").get_data(as_text=True)
    for name in ("pao2", "albumin"):
        tag = re.search(rf'<input[^>]*name="{name}"[^>]*>', html).group(0)
        assert "min=" not in tag and "max=" not in tag
    assert "multiply by 7.5" in post_form({"calc": "pf", "pao2": "12", "fio2": "0.21"})
    assert "divide by 10" in post_form({"calc": "ag", "na": "140", "cl": "104", "hco3": "24", "albumin": "40"})


@pytest.mark.parametrize("wt, height, flag", [
    ("150", "", True), ("120.1", "", True), ("120", "", False), ("150", "175", False),
])
def test_app_crcl_obese_without_height_flags_overestimate(wt, height, flag):
    # Age 50, 150 kg, Cr 1.0 -> CrCl 187.5 was shown as augmented clearance with no hint that
    # actual-weight CG overestimates in obesity (> 120 kg is > 120% of IBW up to ~207 cm)
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "creatinine": "1.0", "sex": "male", "height": height})
    assert str(creatinine_clearance(50, float(wt), 1.0, "male")) in html
    assert ("enter height" in html) == flag


@pytest.mark.parametrize("sbp,dbp,flag", [(185, 50, True), (180.1, 80, True), (180, 80, False),
                                          (170, 121, True), (170, 120, False), (120, 80, False)])
def test_map_interp_hypertensive_crisis_flag(sbp, dbp, flag):
    # SBP 185 / DBP 50 -> MAP 95 was shown green "Normal (70–100 mmHg)" although SBP > 180
    # (or DBP > 120) is the hypertensive-crisis threshold whatever the MAP; MAP itself unchanged
    v = mean_arterial_pressure(sbp, dbp)
    text, c = _map_interp(v, sbp, dbp)
    assert ("hypertensive crisis" in text) is flag and text.startswith(_map_interp(v)[0])
    assert c == "crit" if flag else (text, c) == _map_interp(v)
    html = post_form({"calc": "map", "sbp": str(sbp), "dbp": str(dbp)})
    assert str(v) in html and ("hypertensive crisis" in html) is flag


@pytest.mark.parametrize("sbp,dbp", [(130, 125), (190, 185), (200, 195)])
def test_map_interp_crisis_not_masked_by_narrow_pulse_pressure(sbp, dbp):
    # The narrow-pulse-pressure branch returned before the crisis check, so SBP 130 / DBP 125
    # (DBP > 120) read only warn "pulse pressure < 10" with no hypertensive-crisis flag
    v = mean_arterial_pressure(sbp, dbp)
    text, c = _map_interp(v, sbp, dbp)
    assert "pulse pressure < 10" in text and "hypertensive crisis" in text and c == "crit"
    assert text.startswith(_map_interp(v)[0])
    html = post_form({"calc": "map", "sbp": str(sbp), "dbp": str(dbp)})
    assert str(v) in html and "hypertensive crisis" in html and "pulse pressure &lt; 10" in html


@pytest.mark.parametrize("v,hco3,cls", [(10.0, 18, "warn"), (12.0, 21.9, "warn"), (8.0, 24, "normal"),
                                        (6.0, 26, "warn")])
def test_raw_normal_ag_with_albumin_entered_defers_to_corrected(v, hco3, cls):
    # Na 140, Cl 112, HCO3 18, albumin 2.0: raw AG 10 read "normal-AG (hyperchloraemic) acidosis?"
    # while the corrected AG 15 is a high-AG acidosis; the raw line now defers to the corrected AG
    text, c = _ag_interp(v, hco3=hco3, albumin_known=True)
    assert "hyperchloraemic" not in text and "see albumin-corrected AG" in text and c == cls
    assert ("acidosis present" in text) is (hco3 < 22)
    assert "hyperchloraemic" in _ag_interp(10.0, hco3=18)[0]  # unchanged without albumin
    html = post_form({"calc": "ag", "na": "140", "cl": "112", "hco3": "18", "albumin": "2.0"})
    assert "10.0" in html and "15.0" in html and "hyperchloraemic" not in html
    assert "high AG acidosis" in html


@pytest.mark.parametrize("cl,hco3,alb,cls", [(102, 24, 5.5, "normal"), (106, 20, 5.0, "warn")])
def test_raw_high_ag_defers_to_corrected_when_albumin_high(cl, hco3, alb, cls):
    # Albumin > 4 raises the raw AG: Na 140, Cl 102, HCO3 24, albumin 5.5 -> raw AG 14 read
    # "high AG acidosis" while the corrected AG 10.3 is normal; the raw line now defers
    v, c = anion_gap(140, cl, hco3), corrected_anion_gap(140, cl, hco3, alb)
    assert v > 12 and c <= 12
    text, k = _ag_interp(v, hco3=hco3, albumin_known=True, corr=c)
    assert "high AG acidosis" not in text and "see albumin-corrected AG" in text and k == cls
    assert ("acidosis present" in text) is (hco3 < 22)
    # unchanged when the corrected AG is also high, or without albumin
    assert "high AG acidosis" in _ag_interp(14.0, hco3=18, albumin_known=True, corr=15.0)[0]
    assert "high AG acidosis" in _ag_interp(14.0, hco3=18)[0]
    html = post_form({"calc": "ag", "na": "140", "cl": str(cl), "hco3": str(hco3), "albumin": str(alb)})
    assert str(v) in html and str(c) in html and "high AG acidosis" not in html


@pytest.mark.parametrize("pao2, fio2, flag", [
    (150, 0.21, True),    # air bubble on room air: P/F 714.3 was shown green "Normal"
    (690, 0.95, True),    # FiO2 x 713 = 677.4
    (149, 0.21, False),   # FiO2 x 713 = 149.7, physically possible
    (500, 1.0, False),
    (60, 0.8, False),
])
def test_pf_interp_pao2_above_alveolar_maximum(pao2, fio2, flag):
    # PaO2 cannot exceed FiO2 x (760 - 47) at sea level, yet validation allows up to FiO2 x 800
    v = pf_ratio(pao2, fio2)
    text, cls = _pf_interp(v, pao2, fio2)
    assert ("above the sea-level alveolar maximum" in text) == flag
    assert text.startswith(_pf_interp(v, pao2)[0])
    # 149 on room air is within 25 mmHg of the alveolar maximum: warn (gen 81), not crit
    near = not flag and pao2 > 713 * fio2 - 25
    assert cls == ("crit" if flag else "warn" if near else _pf_interp(v, pao2)[1])
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("air bubble in sample" in html) == flag


@pytest.mark.parametrize("pao2,fio2,flag", [
    (130, 0.21, True),    # P/F 619 was green "Normal"; needs PaCO2 < 20 with zero A-a gradient
    (124.8, 0.21, True),  # FiO2 x 713 - 25 = 124.73
    (124.7, 0.21, False),
    (100, 0.21, False),
    (690, 1.0, True),     # 688 < 690 <= 713
    (650, 1.0, False),
    (25, 0.21, False),    # PaO2 < 30 kPa/venous flag keeps precedence
])
def test_pf_interp_pao2_near_alveolar_maximum(pao2, fio2, flag):
    v = pf_ratio(pao2, fio2)
    text, cls = _pf_interp(v, pao2, fio2)
    assert ("no A–a gradient" in text) == flag
    assert text.startswith(_pf_interp(v, pao2)[0]) or not flag  # PaO2 < 30 now keeps the room-air note
    assert not flag or (cls == "warn" and "above the sea-level alveolar maximum" not in text)
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("no A–a gradient" in html) == flag


@pytest.mark.parametrize("hco3,alb,flag", [("2.4", "", True), ("0", "", True), ("4.9", "3.0", True),
                                           ("5", "", False), ("24", "", False), ("24", "2.0", False)])
def test_ag_interp_flags_hco3_below_reportable_range(hco3, alb, flag):
    # HCO3 2.4 (decimal slip for 24) with Na 140, Cl 104 -> AG 33.6 read "Markedly elevated", a
    # false high-AG acidosis; < 5 is below most labs' reportable range, so the raw line asks to verify
    v = anion_gap(140, 104, float(hco3))
    html = post_form({"calc": "ag", "na": "140", "cl": "104", "hco3": hco3, "albumin": alb})
    assert str(v) in html and ("decimal slip, e.g. 2.4 for 24" in html) == flag
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("decimal slip")[0]


@pytest.mark.parametrize("sbp,dbp,flag,cls", [(160, 35, True, "warn"), (90, 30, True, "crit"),
                                              (200, 35, True, "crit"), (130, 40, False, "normal"),
                                              (120, 80, False, "normal")])
def test_map_interp_flags_low_diastolic(sbp, dbp, flag, cls):
    # SBP 160 / DBP 35 -> MAP 76.7 was shown green "Normal" despite a diastolic < 40 mmHg
    v = mean_arterial_pressure(sbp, dbp)
    text, k = _map_interp(v, sbp, dbp)
    assert ("DBP < 40 mmHg" in text) is flag and k == cls
    assert text.startswith(_map_interp(v)[0])
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and ("low diastolic pressure" in html) is flag


@pytest.mark.parametrize("pao2,fio2,flag", [(55, 0.21, True), (59.9, 0.4, True), (45, 0.6, True),
                                            (60, 0.21, False), (60, 0.8, False), (80, 0.4, False)])
def test_pf_interp_pao2_below_60_flags_respiratory_failure(pao2, fio2, flag):
    # PaO2 55 on room air (P/F 261.9) read only warn "Mild hypoxaemia" although PaO2 < 60 mmHg
    # is hypoxaemic respiratory failure; the band is kept, the reading is flagged crit
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("respiratory failure" in text) is flag
    assert text.split(" ")[0] == _pf_interp(v)[0].split(" ")[0]  # same Berlin band
    assert c == ("crit" if flag else _pf_interp(v)[1])
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("hypoxaemic respiratory failure" in html) is flag


@pytest.mark.parametrize("v,hco3,alk", [(10.0, 40, True), (12.0, 28.1, True), (8.0, 35, True),
                                        (10.0, 28, False), (10.0, 24, False), (10.0, None, False)])
def test_ag_interp_normal_ag_high_hco3_flags_alkalosis(v, hco3, alk):
    # Na 140, Cl 90, HCO3 40 -> AG 10 was shown green "Normal", hiding a metabolic alkalosis
    text, c = _ag_interp(v, hco3=hco3)
    assert ("metabolic alkalosis" in text) is alk and c == ("warn" if alk else "normal")
    assert _ag_interp(10.0, corrected=True, hco3=40)[1] == "warn"
    html = post_form({"calc": "ag", "na": "140", "cl": "90", "hco3": "40"})
    assert "10.0" in html and "HCO₃ &gt; 28" in html


@pytest.mark.parametrize("sbp,dbp,flag,cls", [(88, 70, True, "warn"), (89.9, 60, True, "warn"),
                                              (80, 40, True, "crit"), (90, 65, False, "normal"),
                                              (120, 80, False, "normal")])
def test_map_interp_flags_systolic_hypotension(sbp, dbp, flag, cls):
    # SBP 88 / DBP 70 -> MAP 76 was shown green "Normal" although SBP < 90 mmHg is hypotension
    v = mean_arterial_pressure(sbp, dbp)
    text, k = _map_interp(v, sbp, dbp)
    assert ("SBP < 90 mmHg" in text) is flag and k == cls
    assert text.startswith(_map_interp(v)[0])
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and ("systolic hypotension" in html) is flag


@pytest.mark.parametrize("v,hco3,flag", [(16.0, 16, True), (16.0, 14, True), (16.0, 19, False),
                                         (20.0, 14, False), (17.0, 19, False), (21.0, 10, True)])
def test_ag_interp_delta_ratio_mid_band_flags_combined_acidosis(v, hco3, flag):
    # Delta ratio 0.4-0.8 (AG 16, HCO3 16 -> 0.50) was silent; it suggests combined high-AG +
    # normal-AG acidosis. 0.8 itself (AG 20, HCO3 14) and > 0.8 stay silent; < 0.4 keeps its label
    text, c = _ag_interp(v, hco3=hco3)
    assert ("combined high-AG + normal-AG" in text) is flag
    assert c == ("crit" if v > 20 else "warn")
    html = post_form({"calc": "ag", "na": "140", "cl": "108", "hco3": "16"})
    assert "16.0" in html and "delta ratio 0.50 (0.4–0.8)" in html


@pytest.mark.parametrize("v,hco3,corrected,flag", [(5.0, 40, False, True), (7.9, 28.1, False, True),
                                                   (3.0, 35, True, True), (5.0, 28, False, False),
                                                   (5.0, None, False, False), (5.0, 24, True, False)])
def test_ag_interp_low_ag_high_hco3_flags_alkalosis(v, hco3, corrected, flag):
    # Na 140, Cl 95, HCO3 40 -> AG 5 read only "Low (< 8) — hypoalbuminaemia?", hiding the
    # metabolic alkalosis that the 8-12 band already flags (HCO3 > 28)
    text, c = _ag_interp(v, corrected=corrected, hco3=hco3)
    assert text.startswith("Low (< 8)") and ("metabolic alkalosis" in text) is flag and c == "warn"
    assert ("hypoalbuminaemia" in text) is (not corrected)
    html = post_form({"calc": "ag", "na": "140", "cl": "95", "hco3": "40"})
    assert "5.0" in html and "HCO₃ &gt; 28: metabolic alkalosis" in html


@pytest.mark.parametrize("pao2,fio2,flag", [(400, 1.0, True), (300.1, 0.6, True), (450, 0.8, True),
                                            (120, 0.3, False), (100, 0.21, False), (250, 0.5, False)])
def test_pf_interp_flags_hyperoxaemia(pao2, fio2, flag):
    # PaO2 400 on FiO2 1.0 -> P/F 400 was shown green "Normal" despite hyperoxaemia (PaO2 > 300)
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("hyperoxaemia" in text) is flag
    assert text.startswith(_pf_interp(v)[0].split(" —")[0])  # same band
    assert not flag or c == "warn"
    assert "hyperoxaemia" not in _pf_interp(v)[0]  # unchanged without PaO2
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("hyperoxaemia" in html) is flag


@pytest.mark.parametrize("wt, height, sex, flag", [
    ("140", "165", "female", True),   # raw 110.2 Normal vs adjusted 70.9 Mildly reduced
    ("70", "175", "male", False),     # ideal-weight basis, same band
    ("50", "175", "male", False),     # below IBW: actual weight used
])
def test_app_crcl_raw_defers_to_weight_adjusted_band(wt, height, sex, flag):
    # Above IBW the raw actual-weight CrCl band contradicted the weight-adjusted dosing CrCl
    html = post_form({"calc": "crcl", "age": "60", "weight": wt, "creatinine": "1.2", "sex": sex, "height": height})
    assert str(creatinine_clearance(60, float(wt), 1.2, sex)) in html
    assert ("dose by the weight-adjusted CrCl" in html) == flag


@pytest.mark.parametrize("sbp,dbp,flag", [(170, 60, True), (160.5, 60, True), (160, 60, False), (180, 80, False),
                                          (120, 80, False), (200, 90, True)])
def test_map_interp_flags_wide_pulse_pressure(sbp, dbp, flag):
    # SBP 170 / DBP 60 -> MAP 96.7 was shown green "Normal" despite a pulse pressure of 110 mmHg
    v = mean_arterial_pressure(sbp, dbp)
    text, c = _map_interp(v, sbp, dbp)
    assert ("pulse pressure > 100" in text) is flag
    assert text.startswith(_map_interp(v)[0])  # same band
    assert not flag or c in ("warn", "crit")
    assert c == "crit" if sbp > 180 else True
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and ("pulse pressure &gt; 100" in html) is flag


@pytest.mark.parametrize("pao2,fio2,room_air", [(55, 0.21, True), (62, 0.21, True), (100, 0.4, False),
                                                (150, 0.6, False), (90, 0.21, False)])
def test_pf_interp_room_air_berlin_not_applicable(pao2, fio2, room_air):
    # Berlin ARDS requires PEEP/CPAP >= 5 cmH2O, impossible on room air, yet PaO2 55 on FiO2 0.21
    # (P/F 261.9) read "Berlin ARDS range if PEEP >= 5"; the band and class are kept, the caveat changes
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("not applicable" in text) is room_air
    assert ("Berlin ARDS range if" in text) is (v <= 300 and not room_air)
    assert text.split(" ")[0] == _pf_interp(v)[0].split(" ")[0] and c == _pf_interp(v, pao2)[1]
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("on room air" in html) is room_air


@pytest.mark.parametrize("wt,height,sex,flag", [("50", "140", "female", True), ("80", "150", "male", True),
                                                ("40", "140", "female", False), ("70", "152.4", "male", False),
                                                ("80", "177.8", "male", False)])
def test_app_crcl_short_stature_devine_floor_flag(wt, height, sex, flag):
    # Devine IBW is defined only from 5 ft; below it the floor (50/45.5 kg) was used for an "ideal"
    # weight CrCl with no caveat (140 cm, 50 kg female); below IBW the actual weight is used, no flag
    html = post_form({"calc": "crcl", "age": "60", "weight": wt, "creatinine": "1.0", "sex": sex, "height": height})
    assert str(creatinine_clearance(60, float(wt), 1.0, sex)) in html
    assert ("Devine IBW undefined" in html) is flag


@pytest.mark.parametrize("cr,flag", [(0.25, True), (0.1, True), (0.29, True), (0.3, False), (0.4, False)])
def test_crcl_interp_creatinine_below_03_unit_slip(cr, flag):
    # 0.25 mmol/L (= 2.8 mg/dL) entered as mg/dL: age 85, 45 kg female -> CrCl 116.9 read
    # "Normal ... low muscle mass?" warn instead of ~10.4; below 0.3 mg/dL the unit slip is flagged crit
    v = creatinine_clearance(85, 45, cr, "female")
    text, c = _crcl_interp(v, cr)
    assert ("mmol/L entered?" in text) is flag and "CG may overestimate" in text
    assert text.startswith(_crcl_interp(v)[0])
    assert not flag or c == "crit"
    html = post_form({"calc": "crcl", "age": 85, "weight": 45, "creatinine": cr, "sex": "female"})
    assert str(v) in html and ("mmol/L entered?" in html) is flag


@pytest.mark.parametrize("wt,sex,flag", [("105", "female", True), ("97.1", "female", True),
                                         ("97", "female", False), ("105", "male", False),
                                         ("120.1", "male", True)])
def test_app_crcl_obese_without_height_female_threshold(wt, sex, flag):
    # A 105 kg woman, age 50, Cr 1.0 -> CrCl 111.6 green "Normal" had no obesity hint (cut was 120 kg
    # for both sexes), yet > 97 kg exceeds 120% of female Devine IBW up to ~191 cm
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "creatinine": "1.0", "sex": sex})
    assert str(creatinine_clearance(50, float(wt), 1.0, sex)) in html
    assert ("enter height" in html) is flag


@pytest.mark.parametrize("cr,flag", [(35, True), (20.1, True), (40, True), (20, False), (10, False), (1.0, False)])
def test_crcl_interp_creatinine_above_20_umol_slip(cr, flag):
    # 35 µmol/L (= 0.4 mg/dL) entered as mg/dL: age 80, 50 kg male -> CrCl 1.2 "Kidney failure" instead
    # of ~104; above 20 mg/dL the µmol/L slip is flagged crit, keeping the band
    v = creatinine_clearance(80, 50, cr, "male")
    text, c = _crcl_interp(v, cr)
    assert ("µmol/L entered?" in text) is flag
    assert text.startswith(_crcl_interp(v)[0])
    if flag:
        assert c == "crit"
    else:
        assert (text, c) == _crcl_interp(v, cr) and "µmol/L" not in text
    html = post_form({"calc": "crcl", "age": 80, "weight": 50, "creatinine": cr, "sex": "male"})
    assert str(v) in html and ("µmol/L entered?" in html) is flag


@pytest.mark.parametrize("sbp,dbp,flag,cls", [(100, 85, True, "warn"), (100, 75.1, True, "warn"),
                                              (100, 75, False, "normal"), (120, 80, False, "normal"),
                                              (70, 55, True, "crit"), (100, 92, False, "warn")])
def test_map_interp_flags_narrow_proportional_pulse_pressure(sbp, dbp, flag, cls):
    # SBP 100 / DBP 85 -> MAP 90 was shown green "Normal" although PP / SBP < 25% means low stroke volume
    v = mean_arterial_pressure(sbp, dbp)
    text, k = _map_interp(v, sbp, dbp)
    assert ("pulse pressure < 25% of SBP" in text) is flag and k == cls
    assert text.startswith(_map_interp(v)[0])
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and ("pulse pressure &lt; 25% of SBP" in html) is flag


@pytest.mark.parametrize("na,cl,alb,flag", [("180", "140", "", True), ("115", "80", "", True),
                                            ("119.9", "80", "3.0", True), ("120", "84", "", False),
                                            ("160", "124", "", False), ("161", "125", "2.0", True)])
def test_ag_interp_flags_critical_sodium(na, cl, alb, flag):
    # Na 180, Cl 140, HCO3 28 -> AG 12 was shown green "Normal", hiding a critical hypernatraemia;
    # Na < 120 or > 160 now flags the raw AG line crit, AG numbers unchanged
    v = anion_gap(float(na), float(cl), 28)
    html = post_form({"calc": "ag", "na": na, "cl": cl, "hco3": "28", "albumin": alb})
    assert str(v) in html and ("critical sodium" in html) == flag
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("critical sodium")[0]


@pytest.mark.parametrize("cl,hco3,alb,flag", [("78", "52", "", True), ("60", "70", "3.0", True),
                                              ("40", "100", "", True), ("88", "50", "", False),
                                              ("104", "24", "", False), ("80", "50.1", "4.0", True)])
def test_ag_interp_flags_hco3_above_reportable_range(cl, hco3, alb, flag):
    # Na 140, Cl 78, HCO3 52 (transposed for 25) -> AG 10 read only warn "metabolic alkalosis?";
    # HCO3 > 50 is above most labs' reportable range, so the raw AG line asks to verify (crit)
    v = anion_gap(140, float(cl), float(hco3))
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert str(v) in html and ("transposed digits, e.g. 52 for 25" in html) == flag
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("transposed digits")[0]


@pytest.mark.parametrize("cl,hco3,alb,flag", [("128", "12", "", True), ("79.9", "40", "", True),
                                              ("125", "10", "2.5", True), ("80", "40", "", False),
                                              ("120", "12", "", False), ("104", "24", "4.0", False)])
def test_ag_interp_flags_critical_chloride(cl, hco3, alb, flag):
    # Na 150, Cl 128, HCO3 12 -> AG 10 read only warn "normal-AG acidosis?", hiding a critical
    # hyperchloraemia; Cl < 80 or > 120 now flags the raw AG line crit, AG numbers unchanged
    v = anion_gap(150, float(cl), float(hco3))
    html = post_form({"calc": "ag", "na": "150", "cl": cl, "hco3": hco3, "albumin": alb})
    assert str(v) in html and ("critical chloride" in html) == flag
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("critical chloride")[0]


@pytest.mark.parametrize("wt,ht,flag", [("180", "170", True), ("115.6", "170", True),
                                        ("115", "170", False), ("90", "175", False)])
def test_crcl_adj_flags_bmi_40(wt, ht, flag):
    # Age 50, 180 kg, 170 cm male (BMI 62), Cr 1.0 got a confident adjusted CrCl band although CG is
    # imprecise at BMI >= 40; the weight-adjusted line now flags it warn, CrCl numbers unchanged
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "height": ht, "creatinine": "1.0", "sex": "male"})
    assert ("CG imprecise in morbid obesity" in html) == flag


@pytest.mark.parametrize("wt,ht,cr,flag", [("42", "170", "0.7", True), ("53.4", "170", "1.0", True),
                                           ("53.5", "170", "1.0", False), ("70", "175", "1.0", False)])
def test_crcl_adj_flags_bmi_below_18_5(wt, ht, cr, flag):
    # Age 70, 42 kg, 170 cm female (BMI 14.5), Cr 0.7 got a confident weight-adjusted CrCl band although
    # CG is imprecise when underweight; the weight-adjusted line now flags it warn, CrCl numbers unchanged
    html = post_form({"calc": "crcl", "age": "70", "weight": wt, "height": ht, "creatinine": cr, "sex": "female"})
    assert str(creatinine_clearance(70, float(wt), float(cr), "female")) in html
    assert ("underweight, CG imprecise" in html) == flag
    assert not flag or 'interp warn">Using actual' in html


@pytest.mark.parametrize("cl,hco3,alb,flag", [("120", "8", "", True), ("104", "5", "", True),
                                              ("110", "9.9", "2.5", True), ("110", "10", "", False),
                                              ("104", "4.9", "", False), ("104", "24", "4.0", False)])
def test_ag_interp_flags_critical_bicarbonate(cl, hco3, alb, flag):
    # Na 140, Cl 120, HCO3 8 -> AG 12 read only warn "normal-AG acidosis?", hiding a severe
    # metabolic acidaemia; HCO3 5–9.9 now flags the raw AG line crit (< 5 keeps its decimal-slip note)
    v = anion_gap(140, float(cl), float(hco3))
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert str(v) in html and ("critical bicarbonate" in html) == flag
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("critical bicarbonate")[0]


@pytest.mark.parametrize("pao2,fio2,flag", [(200, 0.6, True), (250, 0.8, True), (300, 1.0, False),
                                            (180, 0.59, False), (150, 0.4, False), (400, 1.0, False)])
def test_pf_interp_flags_high_fio2_wean(pao2, fio2, flag):
    # PaO2 200 on FiO2 0.6 -> P/F 333 was shown green "Normal" although FiO2 ≥ 0.6 with a PaO2 above
    # target risks oxygen toxicity; the > 300 band now prompts FiO2 weaning (warn), P/F numbers unchanged
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("wean FiO₂" in text) is flag and text.split()[0] == _pf_interp(v)[0].split()[0]  # same band
    assert not flag or c == "warn"
    assert _pf_interp(v)[0] == _pf_interp(v)[0].split(" — FiO₂")[0]  # unchanged without PaO2/FiO2
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("wean FiO₂" in html) is flag


@pytest.mark.parametrize("wt,ht,shown", [("53.4", "170", "BMI 18.4 &lt; 18.5"), ("42", "170", "BMI 14.5 &lt; 18.5"),
                                         ("53.45", "170", "BMI 18.4 &lt; 18.5")])
def test_crcl_adj_underweight_bmi_display_never_crosses_cutoff(wt, ht, shown):
    # 53.4 kg, 170 cm (BMI 18.48) printed "BMI 18.5 < 18.5": rounding crossed the cut-off; the
    # underweight caveat now truncates the displayed BMI, flag decision and CrCl numbers unchanged
    html = post_form({"calc": "crcl", "age": "70", "weight": wt, "height": ht, "creatinine": "1.0", "sex": "female"})
    assert shown in html and "BMI 18.5 &lt; 18.5" not in html


@pytest.mark.parametrize("v,hco3,corrected,flag", [(10.0, 18, False, True), (12.0, 21.9, False, True),
                                                   (10.0, 18, True, False), (10.0, 22, False, False),
                                                   (10.0, None, False, False)])
def test_ag_interp_nagma_asks_for_albumin(v, hco3, corrected, flag):
    # Na 140, Cl 112, HCO3 18 -> AG 10 read only "normal-AG acidosis?", yet with albumin 2.0 the
    # corrected AG is 15 (high-AG acidosis); the uncorrected NAGMA label now asks for albumin
    text, c = _ag_interp(v, corrected=corrected, hco3=hco3)
    assert ("check albumin" in text) is flag
    assert ("hyperchloraemic" in text) is (hco3 is not None and hco3 < 22) and c == ("warn" if hco3 and hco3 < 22 else "normal")
    html = post_form({"calc": "ag", "na": "140", "cl": "112", "hco3": "18"})
    assert "10.0" in html and "check albumin" in html
    html = post_form({"calc": "ag", "na": "140", "cl": "112", "hco3": "18", "albumin": "2.0"})
    assert "check albumin" not in html and "15.0" in html


@pytest.mark.parametrize("wt,ht,flag", [("25", "180", True), ("38.8", "180", True), ("38.9", "180", False),
                                        ("42", "170", False)])
def test_crcl_adj_bmi_below_12_entry_check(wt, ht, flag):
    # BMI < 12 is at/below the survivable extreme and where a weight/height entry slip lands (age 60,
    # 25 kg, 180 cm, BMI 7.7 read only warn "underweight"); the weight-adjusted line now flags it crit
    html = post_form({"calc": "crcl", "age": "60", "weight": wt, "height": ht, "creatinine": "1.0", "sex": "male"})
    assert "underweight, CG imprecise" in html  # underweight caveat kept in every case
    assert ("BMI &lt; 12: below the survivable range" in html) is flag


@pytest.mark.parametrize("v,hco3,alk", [(13.0, 24, False), (16.0, 22, False), (14.0, 24, False),
                                        (13.0, 26, True), (16.0, 30, True), (20.0, 26, True)])
def test_ag_interp_mild_ag_bicarbonate_gap_no_false_alkalosis(v, hco3, alk):
    # AG 13 with HCO3 24 read "mixed metabolic alkalosis?" although HCO3 + ΔAG = 25 is normal;
    # only a bicarbonate gap HCO3 + (AG − 12) > 26 now suggests a concurrent alkalosis
    text, c = _ag_interp(v, hco3=hco3)
    assert ("mixed metabolic alkalosis" in text) is alk and c == "warn"
    assert ("no alkalosis evident" in text) is not alk and "high AG acidosis" not in text
    html = post_form({"calc": "ag", "na": "140", "cl": "103", "hco3": "24"})
    assert "13.0" in html and "no alkalosis evident" in html and "mixed metabolic" not in html


@pytest.mark.parametrize("wt,height,flag", [("35", "", True), ("39.9", "", True), ("40", "", False),
                                            ("35", "160", False), ("70", "", False)])
def test_app_crcl_underweight_without_height_prompts_height(wt, height, flag):
    # Age 70, 35 kg female, Cr 0.7 -> CrCl 41.3 read a confident "Moderately reduced" with no hint that
    # < 40 kg (BMI < 18.5 at any height ≥ 147 cm) makes CG imprecise; without height it now asks for it
    html = post_form({"calc": "crcl", "age": "70", "weight": wt,
        "creatinine": "0.7", "sex": "female", "height": height})
    assert str(creatinine_clearance(70, float(wt), 0.7, "female")) in html
    assert ("weight &lt; 40 kg: likely underweight" in html) is flag


@pytest.mark.parametrize("v,hco3,corrected,hint", [(16.0, 14, False, True), (16.0, 8, False, True),
                                                   (16.0, 14, True, False), (20.0, 14, False, False),
                                                   (25.0, 18, False, False)])
def test_ag_delta_ratio_low_uncorrected_asks_albumin(v, hco3, corrected, hint):
    # Uncorrected, a delta ratio < 0.8 may only reflect hypoalbuminaemia lowering the AG (Na 140,
    # Cl 110, HCO3 14 -> AG 16, ratio 0.40 "combined acidosis?" vs corrected AG 21 with albumin 2.0
    # -> 0.90, simple high-AG acidosis); ratio >= 0.8 and the corrected line carry no hint
    text, c = _ag_interp(v, corrected=corrected, hco3=hco3)
    assert ("check albumin" in text) is hint
    assert c == ("crit" if v > 20 else "warn")
    html = post_form({"calc": "ag", "na": "140", "cl": "110", "hco3": "14"})
    assert "16.0" in html and "uncorrected for albumin" in html
    html = post_form({"calc": "ag", "na": "140", "cl": "110", "hco3": "14", "albumin": "2.0"})
    assert "21.0" in html and "uncorrected for albumin" not in html


@pytest.mark.parametrize("age,v,flag", [(70, 149.6, True), (65, 130.0, True), (64.9, 149.6, False),
                                        (70, 129.9, False), (70, 250.1, False), (30, 187.5, False)])
def test_crcl_interp_elderly_arc_flags_overestimate(age, v, flag):
    # ARC is a young-patient phenomenon; age 70, 100 kg male, Cr 0.65 -> CrCl 149.6 read "risk of
    # underdosing" although at ≥ 65 a CG ≥ 130 more likely reflects low muscle mass (overdosing risk)
    text, c = _crcl_interp(v, age=age)
    assert ("ARC uncommon in older adults" in text) is flag
    assert text.startswith(_crcl_interp(v)[0]) and c == _crcl_interp(v)[1]
    html = post_form({"calc": "crcl", "age": "70", "weight": "100", "creatinine": "0.65", "sex": "male"})
    assert "149.6" in html and "ARC uncommon in older adults" in html
    html = post_form({"calc": "crcl", "age": "70", "weight": "100",
        "creatinine": "0.65", "sex": "male", "height": "185"})
    assert "ARC uncommon in older adults" in html  # raw actual-weight line keeps the flag with height


@pytest.mark.parametrize("age,height,flag", [("95", "", True), ("92.1", "", True), ("92", "", False),
                                             ("60", "", False), ("95", "160", True)])
def test_app_crcl_age_above_92_beyond_cg_cohort(age, height, flag):
    # CG was derived in ages 18–92; above that the estimate is extrapolated (age 95, 60 kg female,
    # Cr 1.0 -> 31.9 "Moderately reduced" shown with no caveat); both lines now flag it, value kept
    html = post_form({"calc": "crcl", "age": age, "weight": "60",
        "creatinine": "1.0", "sex": "female", "height": height})
    assert str(creatinine_clearance(float(age), 60, 1.0, "female")) in html
    assert html.count("beyond the CG derivation cohort") == (0 if not flag else 2 if height else 1)


@pytest.mark.parametrize("sbp,dbp,flag,cls", [(175, 115, True, "crit"), (170, 110.2, True, "crit"),
                                              (170, 110, False, "warn"), (140, 90, False, "warn")])
def test_map_interp_above_130_autoregulation_flag(sbp, dbp, flag, cls):
    # SBP 175 / DBP 115 -> MAP 135 (below the SBP 180 / DBP 120 crisis cut-offs) read only warn
    # "Elevated" although MAP > 130 exceeds cerebral autoregulation; now crit, MAP unchanged
    v = mean_arterial_pressure(sbp, dbp)
    text, k = _map_interp(v, sbp, dbp)
    assert text.startswith("Elevated (> 100 mmHg)") and ("MAP > 130" in text) is flag and k == cls
    assert _map_interp(130.0) == ("Elevated (> 100 mmHg)", "warn") and _map_interp(130.1)[1] == "crit"
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and ("MAP &gt; 130" in html) is flag


@pytest.mark.parametrize("wt,ht,flag", [("150", "130", True), ("135.3", "130", True), ("135.2", "130", False),
                                        ("180", "170", False)])
def test_crcl_adj_bmi_above_80_entry_check(wt, ht, flag):
    # BMI > 80 is beyond almost any recorded patient and where a height slip lands (150 kg, 130 cm for
    # 180, BMI 89 read only warn "imprecise"); the weight-adjusted line now flags it crit, mirror of BMI < 12
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "height": ht, "creatinine": "1.0", "sex": "male"})
    assert "CG imprecise in morbid obesity" in html  # BMI ≥ 40 caveat kept in every case
    assert ("BMI &gt; 80: beyond the recorded range" in html) is flag
    assert ('interp crit">Using' if flag else 'interp warn">Using') in html  # crit only when > 80


@pytest.mark.parametrize("sbp,dbp,flag,cls", [(68, 64, True, "crit"), (69.9, 62, True, "crit"),
                                              (70, 63, False, "warn"), (75, 70, False, "warn")])
def test_map_interp_flags_severe_systolic_hypotension(sbp, dbp, flag, cls):
    # SBP 68 / DBP 64 -> MAP 65.3 read only warn "Low" although SBP < 70 mmHg is peri-arrest hypotension
    v = mean_arterial_pressure(sbp, dbp)
    text, k = _map_interp(v, sbp, dbp)
    assert ("SBP < 70 mmHg" in text) is flag and k == cls
    assert text.startswith(_map_interp(v)[0]) and "SBP < 90 mmHg" in text
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and ("severe hypotension" in html) is flag


@pytest.mark.parametrize("v,hco3,shown", [(14.0, 18.99, "0.39 &lt; 0.4"), (16.0, 8, "0.25 &lt; 0.4"),
                                          (15.9, 19.11, "0.79 (0.4–0.8)"), (16.0, 16, "0.50 (0.4–0.8)"),
                                          (24.0, 18.01, "2.01 &gt; 2"), (25.0, 18, "2.17 &gt; 2")])
def test_ag_delta_ratio_display_never_contradicts_band(v, hco3, shown):
    # A ratio within 0.005 of a cut-off rounded onto it in 2-dp display (AG 14, HCO3 18.99 -> 0.3992
    # printed "0.40 < 0.4"); the shown value is now clamped into its band, band decision unchanged
    from markupsafe import escape
    text, _ = _ag_interp(v, hco3=hco3)
    assert "delta ratio " + shown in str(escape(text))
    for bad in ("0.40 < 0.4", "0.80 (0.4", "2.00 > 2"):
        assert bad not in text


@pytest.mark.parametrize("wt,ht,shown", [("135.3", "130", "BMI 80.1 ≥ 40"), ("135.2", "130", "BMI 80 ≥ 40"),
                                         ("150", "130", "BMI 88.8 ≥ 40"), ("180", "170", "BMI 62 ≥ 40")])
def test_crcl_adj_obese_bmi_display_never_contradicts_above_80(wt, ht, shown):
    # 135.3 kg, 130 cm (BMI 80.06) printed "BMI 80 ≥ 40" beside "BMI > 80"; above 80 the shown BMI is
    # now 1 dp clamped to ≥ 80.1, flag decisions and CrCl numbers unchanged
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "height": ht, "creatinine": "1.0", "sex": "male"})
    assert shown in html and not ("BMI 80 ≥ 40" in html and "BMI &gt; 80" in html)


@pytest.mark.parametrize("cl,hco3,alb", [(104, 22, 2.0), (102, 24, 2.5), (96, 28, 3.0)])
def test_raw_ag_bicarbonate_gap_defers_to_corrected_when_albumin_known(cl, hco3, alb):
    # Na 140, Cl 104, HCO3 22, albumin 2.0: raw AG 14 read "no alkalosis evident" (22 + 2 = 24) while
    # the corrected AG 19 reads "mixed metabolic alkalosis?" (22 + 7 = 29); the raw line now defers
    v, c = anion_gap(140, cl, hco3), corrected_anion_gap(140, cl, hco3, alb)
    assert 12 < v <= 20 and c > 12
    text, k = _ag_interp(v, hco3=hco3, albumin_known=True, corr=c)
    assert "see albumin-corrected AG" in text and k == "warn"
    assert "no alkalosis evident" not in text and "mixed metabolic alkalosis" not in text
    # unchanged without albumin, and the corrected line still carries the bicarbonate gap
    assert "no alkalosis evident" in _ag_interp(14.0, hco3=22)[0]
    assert "mixed metabolic alkalosis" in _ag_interp(19.0, corrected=True, hco3=22)[0]
    html = post_form({"calc": "ag", "na": "140", "cl": str(cl), "hco3": str(hco3), "albumin": str(alb)})
    assert "no alkalosis evident" not in html and "see albumin-corrected AG" in html


@pytest.mark.parametrize("cl,hco3,alb", [(97, 22, 6.0), (100, 18, 5.5), (95, 24, 5.0)])
def test_raw_marked_ag_defers_to_corrected_when_albumin_high(cl, hco3, alb):
    # Na 140, Cl 97, HCO3 22, albumin 6.0: raw AG 21 read crit "concurrent metabolic alkalosis?" while
    # the corrected AG 16 reads "no alkalosis evident"; the raw line now defers to the corrected AG
    v, c = anion_gap(140, cl, hco3), corrected_anion_gap(140, cl, hco3, alb)
    assert v > 20 and 12 < c <= 20
    text, k = _ag_interp(v, hco3=hco3, albumin_known=True, corr=c)
    assert "Markedly elevated" not in text and "see albumin-corrected AG" in text and k == "warn"
    assert ("acidosis present" in text) is (hco3 < 22)
    # unchanged when the corrected AG is also > 20, or without albumin
    assert "Markedly elevated" in _ag_interp(22.0, hco3=18, albumin_known=True, corr=25.0)[0]
    assert "Markedly elevated" in _ag_interp(21.0, hco3=22)[0]
    html = post_form({"calc": "ag", "na": "140", "cl": str(cl), "hco3": str(hco3), "albumin": str(alb)})
    assert str(v) in html and str(c) in html and "see albumin-corrected AG" in html


@pytest.mark.parametrize("v", [65.0, 69.7, 69.9, 15.0, 29.6, 30.0, 59.6, 59.9, 60.0, 89.6, 89.9, 90.0, 129.6, 129.9])
def test_band_labels_contain_one_decimal_value(v):
    # Shown to 1 dp, a value like MAP 69.7 or CrCl 59.6 must not sit above its band's printed upper
    # edge ("Low (65–69 mmHg)", "30–59 mL/min" contradicted the number shown beside them)
    import re
    text = _map_interp(v)[0] if 65 <= v < 70 else _crcl_interp(v)[0]
    lo, hi = map(float, re.search(r"\((\d+(?:\.\d)?)–(\d+(?:\.\d)?) ", text).groups())
    assert lo <= v <= hi, text


@pytest.mark.parametrize("sbp,dbp,phrase", [(137.7, 127.7, "pulse pressure < 10"),
                                            (156.3, 56.3, "pulse pressure > 100"),
                                            (105.2, 78.9, "pulse pressure < 25%")])
def test_map_interp_pulse_pressure_exact_tie_not_flagged(sbp, dbp, phrase):
    # Binary float subtraction put exact-tie pulse pressures across the cut-off (137.7 − 127.7 =
    # 9.999…; 156.3 − 56.3 = 100.000…1; PP 26.3 vs 0.25 × 105.2), flagging values that sit on the edge
    v = mean_arterial_pressure(sbp, dbp)
    text, _ = _map_interp(v, sbp, dbp)
    assert phrase not in text
    # just past each cut-off still flags
    s2, d2 = {"pulse pressure < 10": (137.6, 127.7), "pulse pressure > 100": (156.4, 56.3),
              "pulse pressure < 25%": (105.2, 79.0)}[phrase]
    assert phrase in _map_interp(mean_arterial_pressure(s2, d2), s2, d2)[0]
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert str(v) in html and phrase.replace("<", "&lt;").replace(">", "&gt;") not in html


@pytest.mark.parametrize("wt,ht,flag,absent", [("102.4", "160", "BMI 40 ≥ 40", None),
                                               ("129.6", "180", "BMI 40 ≥ 40", None),
                                               ("156.8", "140", "BMI 80 ≥ 40", "BMI &gt; 80"),
                                               ("192.2", "155", "BMI 80 ≥ 40", "BMI &gt; 80")])
def test_crcl_bmi_exact_tie_on_stated_side(wt, ht, flag, absent):
    # Binary floats put exact-tie BMIs across the cut-offs (102.4 kg, 160 cm = BMI 40.0 computed
    # 39.999… and lost the BMI ≥ 40 caveat; 156.8 kg, 140 cm = 80.0 computed 80.000…1, flagged "> 80")
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "height": ht, "creatinine": "1.0", "sex": "male"})
    assert flag in html
    assert not absent or absent not in html
    assert str(creatinine_clearance(50, float(wt), 1.0, "male")) in html  # numbers unchanged


@pytest.mark.parametrize("pao2,fio2", [(232, 0.29), (456, 0.57), (464, 0.58), (224, 0.28)])
def test_pf_ratio_exact_800_tie_accepted(pao2, fio2):
    # 800 x FiO2 in binary floats can fall just below the true cap (231.99999... for 0.29);
    # a P/F of exactly 800 must be accepted as it is for FiO2 0.5 or 1.0
    assert pf_ratio(pao2, fio2) == 800.0


@pytest.mark.parametrize("pao2,fio2", [(232.1, 0.29), (456.1, 0.57), (224.1, 0.28)])
def test_pf_ratio_just_over_800_still_rejected(pao2, fio2):
    with pytest.raises(ValueError, match="must not exceed"):
        pf_ratio(pao2, fio2)


@pytest.mark.parametrize("pao2,fio2,phrase", [(206.77, 0.29, "above the sea-level alveolar maximum"),
                                              (249.55, 0.35, "above the sea-level alveolar maximum"),
                                              (124.73, 0.21, "no A–a gradient"),
                                              (181.77, 0.29, "no A–a gradient")])
def test_pf_interp_alveolar_ceiling_exact_tie_not_flagged(pao2, fio2, phrase):
    # 713 x FiO2 in binary floats can fall just below the true ceiling (206.76999... for 0.29),
    # so a PaO2 exactly at FiO2 x 713 (or FiO2 x 713 - 25) was flagged as above it
    v = pf_ratio(pao2, fio2)
    assert phrase not in _pf_interp(v, pao2, fio2)[0]
    # just past the ceiling still flags
    assert phrase in _pf_interp(pf_ratio(pao2 + 0.01, fio2), pao2 + 0.01, fio2)[0]
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and phrase not in html


@pytest.mark.parametrize("w,h,sex,ibw", [(68.4, 165.1, "female", 57.0), (101.4, 190.5, "male", 84.5),
                                         (115.2, 203.2, "male", 96.0), (142.8, 228.6, "male", 119.0)])
def test_crcl_dosing_weight_120pct_ibw_tie_is_ideal(w, h, sex, ibw):
    """Exactly 120% of IBW is not 'above 120%': ideal weight, not adjusted (float tie)."""
    assert crcl_dosing_weight(w, h, sex) == (ibw, "ideal")
    assert crcl_dosing_weight(w + 0.1, h, sex)[1] == "adjusted"


@pytest.mark.parametrize("v,hco3,absent,present", [(13.2, 21, "&lt; 0.4", "0.4–0.8"),
                                                   (14.4, 18, "&lt; 0.4", "0.4–0.8"),
                                                   (16.4, 18.5, "0.4–0.8", None),
                                                   (15.2, 20, "0.4–0.8", None)])
def test_ag_delta_ratio_exact_tie_on_stated_side(v, hco3, absent, present):
    # Binary floats put exact-tie delta ratios across the cut-offs (AG 13.2, HCO3 21: 1.2 / 3 computed
    # 0.39999… and read "< 0.4"; AG 16.4, HCO3 18.5: 0.79999… read "0.4–0.8"); ties now fall on the stated side
    from markupsafe import escape
    text = str(escape(_ag_interp(v, hco3=hco3)[0]))
    assert absent not in text
    assert not present or present in text
    # just past each cut-off still flags
    assert absent in str(escape(_ag_interp(round(v - 0.1, 1), hco3=hco3)[0]))
    cl = round(140 - v - hco3, 1)
    assert anion_gap(140, cl, hco3) == v  # numbers unchanged
    html = post_form({"calc": "ag", "na": "140", "cl": str(cl), "hco3": str(hco3)})
    assert str(v) in html and absent not in html


@pytest.mark.parametrize("pao2,fio2,shown", [(125, 0.21, "(124.7 mmHg)"), (428, 0.6, "(427.8 mmHg)"),
                                             (642, 0.9, "(641.7 mmHg)"), (206.78, 0.29, "(206.7 mmHg)"),
                                             (689, 1.0, "(688.0 mmHg)")])
def test_pf_alveolar_ceiling_display_never_above_flagged_pao2(pao2, fio2, shown):
    # Shown to 0 dp the ceilings rounded up past the flagged PaO2 (PaO2 125 on room air: "> FiO₂ × 713 − 25
    # (125 mmHg)"; 428 on 0.6: "> FiO₂ × 713 (428 mmHg)"); now floored to 1 dp, never above the PaO2
    text, cls = _pf_interp(round(pao2 / fio2, 1), pao2, fio2)
    assert shown in text and cls in ("warn", "crit")
    assert float(shown[1:].split()[0]) < pao2


@pytest.mark.parametrize("pao2,fio2,cap", [(204.9, 0.256, "204.8"), (232.1, 0.29, "232"),
                                           (800.5, 1.0, "800"), (171.3, 0.214, "171.2")])
def test_pf_ratio_cap_message_never_below_rejected_pao2(pao2, fio2, cap):
    # The 0-dp cap rounded up past the rejected PaO2 ("204.9 … must not exceed 205"); floored to 1 dp
    with pytest.raises(ValueError, match=f"must not exceed {cap} mmHg"):
        pf_ratio(pao2, fio2)
    assert float(cap) < pao2


@pytest.mark.parametrize("cl,hco3,alb,flag", [("90", "45", "", True), ("95", "40.1", "", True),
                                              ("85", "50", "2.5", True), ("95", "40", "", False),
                                              ("80", "50.1", "", False), ("104", "24", "4.0", False)])
def test_ag_interp_flags_critical_high_bicarbonate(cl, hco3, alb, flag):
    # Na 140, Cl 90, HCO3 45 -> AG 5 read only warn "metabolic alkalosis?", hiding a critical
    # bicarbonate; HCO3 40.1–50 now flags the raw AG line crit (> 50 keeps its transposed-digit note)
    v = anion_gap(140, float(cl), float(hco3))
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert str(v) in html and ("HCO₃ &gt; 40 mEq/L: critical bicarbonate" in html) == flag
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("critical bicarbonate")[0]


@pytest.mark.parametrize("age, cr, flag", [
    (70, 0.55, True),    # Cr < 0.6 branch used to drop age -> lost the elderly ARC caveat
    (70, 0.45, True),
    (64, 0.55, False),   # below 65: no elderly caveat
    (70, 0.65, True),    # Cr >= 0.6 path unchanged
])
def test_crcl_low_creatinine_keeps_elderly_arc_caveat(age, cr, flag):
    v = creatinine_clearance(age, 100, cr, "male")
    assert v >= 130
    text, cls = _crcl_interp(v, cr, age)
    assert ("ARC uncommon in older adults" in text) == flag
    assert ("creatinine < 0.6" in text) == (cr < 0.6)
    assert cls == "warn"


@pytest.mark.parametrize("pao2,fio2,room_air", [(25, 0.21, True), (29.9, 0.21, True), (18, 0.21, True),
                                                (25, 0.3, False), (18, 0.5, False)])
def test_pf_low_pao2_keeps_room_air_berlin_note(pao2, fio2, room_air):
    # The PaO2 < 30 branch re-called itself without FiO2, so PaO2 25 on room air (P/F 119) read
    # "Berlin ARDS range if PEEP ≥ 5" instead of the room-air "not applicable" note
    v = pf_ratio(pao2, fio2)
    text, cls = _pf_interp(v, pao2, fio2)
    assert ("on room air: Berlin ARDS needs PEEP/CPAP" in text) == room_air
    assert ("Berlin ARDS range if PEEP" in text) == (not room_air) or v > 300
    assert "PaO₂ < 30 mmHg:" in text and "venous sample" in text and cls == "crit"


@pytest.mark.parametrize("v,hco3,corrected,resp", [(12.0, 20, False, True), (10.0, 15, True, True),
                                                   (8.0, 21.9, False, True), (12.0, 22, False, False),
                                                   (10.0, 30, False, False), (16.0, 18, False, False)])
def test_ag_interp_nagma_offers_compensated_respiratory_alkalosis(v, hco3, corrected, resp):
    # Normal AG + HCO3 < 22 read only "normal-AG acidosis?", but chronic respiratory alkalosis
    # (over-ventilation, sepsis, liver failure) gives the same picture; offer it and ask for pH/PaCO2
    text, c = _ag_interp(v, corrected=corrected, hco3=hco3)
    assert ("compensated respiratory alkalosis" in text) is resp
    assert not resp or ("hyperchloraemic" in text and c == "warn")
    html = post_form({"calc": "ag", "na": "140", "cl": "108", "hco3": "20"})
    assert "12.0" in html and "compensated respiratory alkalosis — check pH/PaCO₂" in html


@pytest.mark.parametrize("pao2,fio2,rf", [(25, 0.21, True), (15, 1.0, True), (29.9, 0.5, True),
                                          (30, 0.21, True), (59.9, 0.3, True), (60, 0.3, False)])
def test_pf_low_pao2_keeps_respiratory_failure_flag(pao2, fio2, rf):
    # The PaO2 < 30 branch re-called itself without PaO2, so PaO2 25 dropped the PaO2 < 60
    # "hypoxaemic respiratory failure" flag that PaO2 30-59 receives
    text, cls = _pf_interp(pf_ratio(pao2, fio2), pao2, fio2)
    assert ("PaO₂ < 60 mmHg: hypoxaemic respiratory failure" in text) == rf
    assert ("PaO₂ < 30 mmHg:" in text and "venous sample" in text) == (pao2 < 30)
    assert cls == ("crit" if rf else "warn")


@pytest.mark.parametrize("cl,hco3,alb,masked", [(104, 24, 0.5, True), (106, 24, 2.0, True),
                                                (112, 24, 3.2, False), (108, 24, 4.0, False),
                                                (120, 10, 1.0, True)])
def test_raw_normal_ag_masked_by_low_albumin_not_green(cl, hco3, alb, masked):
    # Na 140, Cl 104, HCO3 24, albumin 0.5: raw AG 12 was shown green "Uncorrected 8–12" beside the
    # corrected AG 20.8 crit; a raw AG ≤ 12 with corrected AG > 12 now says the high AG is masked (warn)
    v, c = anion_gap(140, cl, hco3), corrected_anion_gap(140, cl, hco3, alb)
    assert v <= 12 and (c > 12) is masked
    text, k = _ag_interp(v, hco3=hco3, albumin_known=True, corr=c)
    assert "see albumin-corrected AG" in text and ("masks a raised AG" in text) is masked
    assert k == ("warn" if masked or hco3 < 22 or v < 8 else "normal")
    html = post_form({"calc": "ag", "na": "140", "cl": str(cl), "hco3": str(hco3), "albumin": str(alb)})
    assert str(v) in html and str(c) in html and ("masks a raised AG" in html) is masked


@pytest.mark.parametrize("pao2,fio2,hint", [(45, 1.0, True), (30, 0.4, True), (59.9, 0.64, True),
                                            (30, 0.3, False), (55, 0.21, False), (59.9, 0.6, False),
                                            (60, 1.0, False), (25, 1.0, False)])
def test_pf_interp_mid_low_pao2_kpa_hint_when_possible(pao2, fio2, hint):
    # PaO2 in kPa on O2 (45 kPa = 337.5 mmHg on FiO2 1.0) landed in 30–59.9 and read "Severe" with no unit
    # hint; the hint appears only when × 7.5 does not exceed the alveolar maximum FiO2 × 713
    v = pf_ratio(pao2, fio2)
    text, cls = _pf_interp(v, pao2, fio2)
    assert ("kPa entered? (× 7.5 =" in text) is hint
    assert text.split(" ")[0] == _pf_interp(v)[0].split(" ")[0]  # same Berlin band
    assert not (pao2 < 60) or cls == "crit"
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("kPa entered? (× 7.5 =" in html) is hint


@pytest.mark.parametrize("pao2,fio2,kpa", [(25, 0.21, False), (29.9, 0.21, False), (18, 0.21, True),
                                           (19.96, 0.21, True), (19.97, 0.21, False), (28.5, 0.3, True),
                                           (28.6, 0.3, False), (29.9, 0.5, True), (15, 1.0, True)])
def test_pf_low_pao2_kpa_note_only_when_possible(pao2, fio2, kpa):
    # PaO2 25 on room air read "kPa entered (× 7.5)?", yet 187.5 mmHg exceeds the room-air alveolar
    # maximum (FiO2 × 713 = 149.7); the kPa hint is now offered only when the converted value is possible
    v = pf_ratio(pao2, fio2)
    text, cls = _pf_interp(v, pao2, fio2)
    assert ("kPa entered (× 7.5) or venous sample?" in text) is kpa
    assert ("venous sample or entry error? (not kPa" in text) is (not kpa)
    assert cls == "crit" and "hypoxaemic respiratory failure" in text
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert str(v) in html and ("not kPa: × 7.5 = " in html) is (not kpa)


@pytest.mark.parametrize("cl,hco3,alb,high", [(98, 32, 3.5, True), (95, 30, 5.5, True), (100, 28, 3.5, False),
                                              (100, 28.1, 3.5, True), (104, 24, 3.5, False), (98, 36, 1.0, True)])
def test_raw_ag_with_albumin_keeps_high_bicarbonate_flag(cl, hco3, alb, high):
    # Without albumin Na 140, Cl 98, HCO3 32 -> AG 10 reads warn "metabolic alkalosis?", but entering albumin
    # 3.5 turned the raw line green "Uncorrected 8–12"; the raw line now keeps the HCO3 > 28 flag as warn
    v, c = anion_gap(140, cl, hco3), corrected_anion_gap(140, cl, hco3, alb)
    text, k = _ag_interp(v, hco3=hco3, albumin_known=True, corr=c)
    assert "see albumin-corrected AG" in text and ("HCO₃ > 28, metabolic alkalosis" in text) is high
    assert not high or k == "warn"
    html = post_form({"calc": "ag", "na": "140", "cl": str(cl), "hco3": str(hco3), "albumin": str(alb)})
    assert str(v) in html and ("HCO₃ &gt; 28, metabolic alkalosis" in html or "HCO₃ > 28, metabolic alkalosis"
                               in html) is high


@pytest.mark.parametrize("wt,height,caveat", [
    ("150", "1.75", "weight &gt; 120 kg"), ("150", "69", "weight &gt; 120 kg"), ("150", "nan", "weight &gt; 120 kg"),
    ("35", "1.6", "weight &lt; 40 kg"), ("70", "1.75", None), ("150", "175", None), ("35", "160", None)])
def test_app_crcl_rejected_height_keeps_weight_caveat(wt, height, caveat):
    # 150 kg with height "1.75" (metres, rejected) showed raw CrCl 187.5 without the obesity-overestimate
    # caveat that a blank height gets, although no weight-adjusted CrCl could be offered either
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "creatinine": "1.0", "sex": "male", "height": height})
    assert str(creatinine_clearance(50, float(wt), 1.0, "male")) in html  # numbers unchanged
    assert ("; enter height" in html) is (caveat is not None)
    assert not caveat or caveat in html
    rejected = height not in ("175", "160")
    assert ('class="error"' in html) is rejected and ("body weight" in html) is not rejected


@pytest.mark.parametrize("cr,height,shown", [("0.9", "", True), ("0.9", "175", True), ("3.0", "", True),
                                             ("0", "", False)])
def test_app_crcl_states_steady_state_assumption(cr, height, shown):
    # Age 50, 70 kg, Cr 0.9 -> CrCl 97.2 read green "Normal" with no hint that Cockcroft-Gault needs a stable
    # creatinine (early AKI: creatinine lags the GFR fall); shown once with any CrCl result, never without one
    html = post_form({"calc": "crcl", "age": "50", "weight": "70", "creatinine": cr, "sex": "male", "height": height})
    assert html.count("Assumes stable creatinine: overestimates while creatinine is rising (AKI)") == int(shown)
    if shown:
        assert str(creatinine_clearance(50, 70, float(cr), "male")) in html  # numbers unchanged
    assert "Assumes stable creatinine" not in app.test_client().get("/").get_data(as_text=True)


@pytest.mark.parametrize("age,wt,height,sex,cr,basis,flag", [
    (40, 110, 175, "male", 1.2, "adjusted", True),      # raw 127.3 vs 99.9, both "Normal": was green, no caveat
    (50, 150, 200, "male", 1.0, "adjusted", True),      # raw 187.5 vs 144.8, both "Augmented"
    (50, 68.5, 165.1, "female", 1.0, "adjusted", True),  # just above 120% of IBW
    (50, 68.4, 165.1, "female", 1.0, "ideal", False),   # exactly 120% of IBW, same band: unchanged
    (50, 80, 177.8, "male", 1.0, "ideal", False),
    (50, 60, 177.8, "male", 1.0, "actual", False)])
def test_app_crcl_raw_flags_overestimate_whenever_adjusted_weight(age, wt, height, sex, cr, basis, flag):
    # The raw line lost its obesity-overestimate caveat when raw and adjusted-weight CrCl shared a band
    exact, b = crcl_dosing_weight(wt, height, sex, ndigits=None)
    v, a = creatinine_clearance(age, wt, cr, sex), creatinine_clearance(age, exact, cr, sex)
    assert b == basis and _crcl_interp(v)[0] == _crcl_interp(a)[0]  # same band in every case
    html = post_form({"calc": "crcl", "age": age, "weight": wt, "creatinine": cr, "sex": sex, "height": height})
    assert f'class="val">{v}<' in html and f"CrCl {a} mL/min" in html  # numbers unchanged
    raw = html.split('id="crcl"')[1].split("Using ")[0]
    assert ("actual-weight CG overestimates above ideal" in raw) is flag
    assert not flag or 'interp warn">' in raw


@pytest.mark.parametrize("wt,height,cr,cls,flag", [
    (45, 175, 0.7, "warn", True),     # BMI 14.7: raw 102.7 was green "Normal" above the same 102.7 in warn
    (35, 175, 0.6, "crit", True),     # BMI 11.4: entry check below is crit
    (49, 110, 0.8, "warn", True),     # BMI 40.5 but below the 50 kg IBW floor, so actual weight is used
    (57, 175, 0.9, "normal", False),  # BMI 18.6, actual weight: unchanged
    (45, "", 0.7, "normal", False)])  # no height, so no BMI: unchanged
def test_app_crcl_raw_line_shares_bmi_caution_on_actual_weight(wt, height, cr, cls, flag):
    # With actual weight as the dosing weight both lines show one CrCl, so they must not differ in caution
    v = creatinine_clearance(25, wt, cr, "male")
    html = post_form({"calc": "crcl", "age": 25, "weight": wt, "creatinine": cr, "sex": "male", "height": height})
    assert f'class="val">{v}<' in html  # numbers unchanged
    raw = html.split('id="crcl"')[1].split("Using ")[0]
    assert ("CG imprecise at this BMI" in raw) is flag and f'interp {cls}">' in raw
    if height:
        assert f"Using actual body weight {float(wt)} kg: CrCl {v} mL/min" in html
        assert f'interp {cls}">Using actual' in html


@pytest.mark.parametrize("pao2,fio2,flag,cls", [
    (250, 0.5, True, "warn"),      # P/F 500 was green "Normal" at ~2x the usual PaO2 target
    (200.1, 0.4, True, "warn"),    # just above the cut-off
    (200, 0.4, False, "normal"),   # exactly 200: unchanged
    (95, 0.21, False, "normal"),   # healthy room-air value: unchanged
    (250, 0.6, False, "warn"),     # FiO2 >= 0.6 keeps its own weaning prompt
    (310, 0.5, False, "warn")])    # > 300 keeps its hyperoxaemia label
def test_pf_interp_flags_pao2_above_200_below_fio2_06(pao2, fio2, flag, cls):
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("PaO₂ > 200 mmHg" in text) is flag and c == cls and text.startswith("Normal (> 300)")
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert f'class="val">{v}<' in html and ("above usual target" in html) is flag  # numbers unchanged


@pytest.mark.parametrize("pao2,fio2,flag", [
    (250, 1.0, True),      # P/F 250: read only "Mild oxygenation impairment" on 100% O2
    (200.1, 1.0, True),    # just above the cut-off
    (300, 1.0, True),      # top of the mild band
    (200, 0.8, False),     # exactly 200 (P/F 250): unchanged
    (150, 0.6, False),     # P/F 250 with PaO2 at an ordinary level: unchanged
    (55, 0.21, False)])    # hypoxaemic mild band: unchanged
def test_pf_interp_mild_band_flags_pao2_above_200(pao2, fio2, flag):
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert text.startswith("Mild") and ("titrate FiO₂ down" in text) is flag
    assert c == ("crit" if pao2 < 60 else "warn")  # class unchanged
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert f'class="val">{v}<' in html and ("titrate FiO₂ down" in html) is flag  # numbers unchanged


@pytest.mark.parametrize("pao2,fio2,bubble,cls", [
    (150, 0.21, True, "crit"),     # above the ceiling, bubble plausible: unchanged
    (130, 0.21, True, "warn"),     # near the ceiling, bubble plausible: unchanged
    (160, 0.21, True, "crit"),     # at the room-air PO2 limit
    (160.1, 0.21, False, "crit"),
    (428, 0.6, False, "crit"),     # a bubble (~150-160 mmHg) would lower this PaO2, not raise it
    (240, 0.35, False, "warn")])   # near the ceiling (249.55)
def test_pf_interp_air_bubble_only_when_it_could_raise_pao2(pao2, fio2, bubble, cls):
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("not an air bubble" in text) is (not bubble) and c == cls
    assert "air bubble" in text and "FiO₂ underestimated" in text
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert f'class="val">{v}<' in html and ("not an air bubble" in html) is (not bubble)  # numbers unchanged


@pytest.mark.parametrize("pao2,fio2,flag,cls", [
    (240, 0.35, True, "warn"),     # near the ceiling (224.55): lost the > 200 prompt that PaO2 220 gets
    (250, 0.35, True, "crit"),     # above the ceiling (249.55)
    (200.1, 0.29, True, "warn"),   # just above the cut-off
    (200, 0.28, False, "crit"),    # exactly 200, above the ceiling (199.64): unchanged
    (300, 0.45, True, "warn"),     # top of the range
    (301, 0.45, False, "warn"),    # > 300 keeps its hyperoxaemia label
    (150, 0.21, False, "crit"),    # ordinary PaO2 above the room-air ceiling: unchanged
    (220, 0.35, True, "warn")])    # below the ceiling flags: already prompted, once only
def test_pf_interp_ceiling_flags_keep_pao2_above_200_prompt(pao2, fio2, flag, cls):
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert text.count("PaO₂ > 200 mmHg: above usual target") == int(flag) and c == cls
    assert ("FiO₂ × 713" in text) is (pao2 != 220) and ("hyperoxaemia" in text) is (pao2 > 300)
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert f'class="val">{v}<' in html and ("above usual target" in html) is flag  # numbers unchanged


@pytest.mark.parametrize("age,wt,cr,weight_cause", [
    (30, 200, 0.9, True),      # 339.5: weight drives it, yet it read "overestimates at very low creatinine"
    (20, 110, 0.6, True),      # 305.6: creatinine exactly at the 0.6 cut-off
    (20, 110, 0.59, False),    # below 0.6: keeps the low-creatinine explanation
    (40, 70, 0.15, False),     # mmol/L slip: unchanged
    (30, 140, 0.9, None)])     # 237.7: not above 250, neither explanation
def test_crcl_implausibly_high_names_weight_when_creatinine_ordinary(age, wt, cr, weight_cause):
    v = creatinine_clearance(age, wt, cr, "male")
    text, c = _crcl_interp(v, cr, age)
    assert text.startswith("Implausibly high (> 250 mL/min)") is (weight_cause is not None)
    assert ("check weight (lb entered?" in text) is (weight_cause is True)
    assert ("at very low creatinine" in text) is (weight_cause is False)
    assert c == ("warn" if weight_cause is None else "crit")  # class unchanged
    html = post_form({"calc": "crcl", "age": age, "weight": wt, "creatinine": cr, "sex": "male"})
    assert f'class="val">{v}<' in html and ("check weight (lb entered?" in html) is (weight_cause is True)


@pytest.mark.parametrize("na,cl,hco3,disorder", [
    (135.0, 122.0, 14.0, "acidosis (or compensated respiratory alkalosis)?"),
    (130.0, 109.1, 21.9, "acidosis (or compensated respiratory alkalosis)?"),
    (130.0, 109.0, 22.0, None),       # cut-offs themselves are not flagged
    (130.0, 103.0, 28.0, None),
    (130.0, 102.9, 28.1, "metabolic alkalosis (or compensated respiratory acidosis)?"),
    (120.0, 90.0, 32.0, "metabolic alkalosis (or compensated respiratory acidosis)?")])
def test_ag_negative_flags_abnormal_hco3(na, cl, hco3, disorder):
    # Na 135, Cl 122, HCO3 14 -> AG -1 read only "recheck values", never mentioning the acidosis
    # Float inputs, as the app converts them: integer inputs return -1 where the app shows -1.0
    v = anion_gap(na, cl, hco3)
    assert v < 0
    text, c = _ag_interp(v, hco3=hco3)
    assert text.startswith("Negative AG") and c == "crit"  # band and class unchanged
    assert ("AG unreliable, check pH/PaCO₂" in text) is (disorder is not None)
    assert disorder is None or disorder in text
    data = {"calc": "ag", "na": str(na), "cl": str(cl), "hco3": str(hco3)}
    page = app.test_client().post("/", data=data).get_data(as_text=True)
    assert f'class="val">{v}<' in page  # numbers unchanged
    assert page.count("AG unreliable, check pH/PaCO₂") == (0 if disorder is None else 1)
    # albumin 4.0 leaves the AG unchanged: the raw and corrected lines both carry the flag
    page = app.test_client().post("/", data={**data, "albumin": "4.0"}).get_data(as_text=True)
    assert page.count("AG unreliable, check pH/PaCO₂") == (0 if disorder is None else 2)


@pytest.mark.parametrize("wt,height,sex,cr,cls,flag", [
    ("45", "120", "female", "0.6", "warn", True),     # BMI 31.2, below the 45.5 kg floor: had no caveat
    ("45", "120", "female", "0.4", "warn", True),
    ("43.2", "120", "female", "0.6", "warn", True),   # BMI exactly 30
    ("43.1", "120", "female", "0.6", "warn", False),  # BMI 29.9: unchanged
    ("49", "125", "male", "0.6", "normal", None),     # BMI 31.4; at age 30 the band alone is green
    ("40", "140", "female", "0.6", "warn", False),    # BMI 20.4: unchanged
    ("49", "110", "male", "0.8", "warn", False),      # BMI 40.5 keeps its morbid-obesity caveat only
    ("50", "120", "female", "0.6", "warn", False)])   # above the floor: "ideal" basis keeps its floor caveat
def test_app_crcl_obese_below_ibw_floor_flagged(wt, height, sex, cr, cls, flag):
    # Below 5 ft an obese patient can weigh less than the floored IBW, so actual weight was used silently
    age = 30 if flag is None else 60
    v = creatinine_clearance(age, float(wt), float(cr), sex)
    if flag is None:
        assert _crcl_interp(v, float(cr), age)[1] == cls  # green before the caveat
    html = post_form({"calc": "crcl", "age": str(age), "weight": wt, "creatinine": cr, "sex": sex, "height": height})
    assert f'class="val">{v}<' in html  # numbers unchanged
    raw, dosing = html.split('id="crcl"')[1].split("Using ")
    assert ("no obesity adjustment applied" in dosing) is (flag is not False)
    if flag is not False:
        assert f"CrCl {v} mL/min" in dosing and "CG imprecise at this BMI" in raw
        assert 'interp warn">' in raw and 'interp normal">' not in html


@pytest.mark.parametrize("na,cl,hco3,alb,flag", [
    ("140", "104", "24", "", True),      # AG 12: green "Normal" with no hint, yet 17.0 at albumin 2.0
    ("140", "110", "22", "", True),      # AG 8 and HCO3 22: both lower cut-offs
    ("140", "98", "32", "", True),       # AG 10, HCO3 > 28 label did not mention albumin either
    ("140", "104", "24", "40", True),    # albumin in g/L is rejected, so the AG is still uncorrected
    ("140", "104", "24", "2.0", False),  # corrected line shown instead
    ("140", "103.9", "24", "", False),   # AG 12.1: already flagged as raised
    ("140", "110.1", "22", "", False),   # AG 7.9: already asks "hypoalbuminaemia?"
    ("140", "108.1", "21.9", "", False)])  # AG 10, HCO3 < 22: already asks for albumin
def test_app_normal_ag_without_albumin_states_uncorrected(na, cl, hco3, alb, flag):
    v = anion_gap(float(na), float(cl), float(hco3))
    html = post_form({"calc": "ag", "na": na, "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{v}<' in html  # numbers unchanged
    assert html.count("Not corrected for albumin") == int(flag)
    if flag:
        assert f'interp {_ag_interp(v, hco3=float(hco3))[1]}">' in html  # band class unchanged


@pytest.mark.parametrize("sbp,dbp,shown", [
    (16.0, 10.7, "120/80 mmHg"),   # MAP 12.5 read only as peri-arrest hypotension
    (39.9, 20.0, "299/150 mmHg"),  # just below the cut-off
    (40.0, 20.0, None),            # exactly 40: unchanged
    (68.0, 40.0, None),
    (120.0, 80.0, None)])
def test_map_interp_kpa_hint_below_sbp_40(sbp, dbp, shown):
    v = mean_arterial_pressure(sbp, dbp)
    text, c = _map_interp(v, sbp, dbp)
    assert ("kPa entered?" in text) is (shown is not None) and (shown is None or shown in text)
    assert c == ("normal" if sbp == 120 else "crit")  # class unchanged
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert f'class="val">{v}<' in html and ("kPa entered?" in html) is (shown is not None)


@pytest.mark.parametrize("cl,hco3,alb,acid,alk", [
    ("104", "4", "", True, False),       # HCO3 5–9.9 named the acidaemia, the more extreme 4 did not
    ("104", "4.9", "3.0", True, False),  # kept when the raw line defers to the corrected AG
    ("104", "5", "", False, False),      # 5 and 50 keep their critical-bicarbonate notes
    ("80", "50", "", False, False),
    ("80", "50.1", "", False, True),
    ("78", "52", "4.0", False, True),
    ("104", "24", "", False, False)])
def test_app_extreme_hco3_names_disorder_if_genuine(cl, hco3, alb, acid, alk):
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{anion_gap(140.0, float(cl), float(hco3))}<' in html  # numbers unchanged
    assert html.count("if genuine, severe metabolic acidaemia: check pH") == int(acid)
    assert html.count("if genuine, severe metabolic alkalosis: check pH and K⁺") == int(alk)
    assert not (acid or alk) or 'interp crit">' in html.split('id="ag"')[1].split("if genuine")[0]


@pytest.mark.parametrize("fio2, flow", [(21, True), (50, True), (60, True), (60.1, False), (100, False)])
def test_pf_ratio_fio2_percentage_hint_names_high_flow(fio2, flow):
    # A high-flow cannula rate (50 L/min on FiO2 0.9, PaO2 80) was told only to "divide by 100",
    # giving P/F 160 instead of 88.9; 21-60 now names both readings, above 60 only the percentage
    html = post_form({"calc": "pf", "pao2": "80", "fio2": str(fio2)})
    assert "percentage entered? divide by 100" in html
    assert ("high-flow O2 in L/min, enter the set FiO2" in html) is flow


@pytest.mark.parametrize("cl,alb,corr,flag,cls", [
    ("100", "5.8", 11.5, True, "warn"),     # total protein as albumin: AG 16 read green "Normal" 11.5
    ("100", "5.6", 12.0, True, "warn"),     # just above the cut-off
    ("100", "5.5", 12.3, False, "warn"),    # exactly 5.5: unchanged
    ("104", "5.5", 8.3, False, "normal"),
    ("100", "4.0", 16.0, False, "warn"),
    ("80", "6.0", 31.0, True, "crit")])     # a crit band stays crit
def test_app_corrected_ag_flags_albumin_above_5_5(cl, alb, corr, flag, cls):
    assert corrected_anion_gap(140.0, float(cl), 24.0, float(alb)) == corr  # numbers unchanged
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": "24", "albumin": alb})
    assert f'interp {cls}">Albumin-corrected AG {corr} mEq/L' in html
    assert html.count("total protein entered?") == int(flag)


@pytest.mark.parametrize("cl,hco3,alb,flag,cls", [
    ("90", "30", "", 1, "warn"),       # AG 20, bicarbonate gap 38: read only "mixed metabolic alkalosis?"
    ("85", "30", "", 1, "crit"),       # AG 25, HCO3 >= 22
    ("97", "18", "", 1, "crit"),       # AG 25, delta ratio 2.17
    ("98", "26", "", 1, "warn"),       # AG 16, bicarbonate gap 30
    ("104", "22", "2.0", 1, "warn"),   # only the corrected AG 19 (gap 29) carries it, not the raw line
    ("102", "24", "", 0, "warn"),      # AG 14, bicarbonate gap exactly 26: no alkalosis evident
    ("102", "18", "", 0, "warn"),      # AG 20, delta ratio 1.33: simple high-AG acidosis
    ("104", "24", "", 0, "normal")])
def test_app_raised_ag_high_hco3_offers_chronic_respiratory_acidosis(cl, hco3, alb, flag, cls):
    # A baseline HCO3 raised by chronic CO2 retention gives the same picture as a metabolic alkalosis
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{anion_gap(140.0, float(cl), float(hco3))}<' in html  # numbers unchanged
    assert html.count("metabolic alkalosis? (or chronic respiratory acidosis with raised baseline") == flag
    assert f'interp {cls}">' in html.split('id="ag"')[1]  # class unchanged


@pytest.mark.parametrize("wt,height,sex,cr,hint", [
    ("154", "", "male", "1.0", "69.8"),       # 70 kg patient in lb: 192.5 "Augmented" had no unit hint
    ("154", "175", "male", "1.0", "69.8"),    # BMI 50.3: on the weight-adjusted line instead
    ("120", "", "male", "1.0", None),         # exactly at the male cut-off: unchanged
    ("97.1", "", "female", "1.0", "44.0"),    # just above the female cut-off
    ("102.4", "160", "male", "1.0", "46.4"),  # BMI exactly 40
    ("102.3", "160", "male", "1.0", None),    # BMI 39.96
    ("250", "", "male", "1.0", ""),           # 312.5: the > 250 label already asks, not repeated
    ("70", "175", "male", "1.0", None)])
def test_app_crcl_obese_weight_asks_pounds(wt, height, sex, cr, hint):
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "creatinine": cr, "sex": sex, "height": height})
    assert f'class="val">{creatinine_clearance(50, float(wt), float(cr), sex)}<' in html  # numbers unchanged
    assert html.count("lb entered?") == (0 if hint is None else 1)
    assert not hint or f"lb entered? (÷ 2.205 = {hint} kg)" in html


@pytest.mark.parametrize("cl,hco3,alb,flag", [
    ("24", "98", "", True),        # true Cl 98, HCO3 24: AG 18 is right, but it read "metabolic alkalosis?"
    ("24", "98", "2.0", True),     # kept when the raw line defers to the corrected AG
    ("50", "80", "", True),        # both cut-offs
    ("50.1", "80", "", False),
    ("50", "79.9", "", False),
    ("104", "24", "", False)])
def test_app_ag_flags_swapped_chloride_bicarbonate(cl, hco3, alb, flag):
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{anion_gap(140.0, float(cl), float(hco3))}<' in html  # numbers unchanged
    assert html.count("Cl and HCO₃ swapped?") == int(flag)
    assert not flag or 'interp crit">' in html.split('id="ag"')[1].split("swapped?")[0]


@pytest.mark.parametrize("data,hint", [
    ({"calc": "map", "sbp": "16", "dbp": "9.3"}, "kPa entered? multiply by 7.5"),
    ({"calc": "map", "sbp": "120", "dbp": "8"}, "at least 10 mmHg"),
    ({"calc": "ag", "na": "140", "cl": "14", "hco3": "110"}, "Cl and HCO3 swapped?"),
    ({"calc": "ag", "na": "140", "cl": "1040", "hco3": "24"}, "Chloride must not exceed 200")])
def test_app_html_bounds_do_not_hide_dbp_and_chloride_hints(data, hint):
    # min="10" on DBP and min="20" on Cl made the browser block the entry with a generic range message,
    # so the server's kPa and swapped-field hints (BP 16/9.3 kPa = 120/70 mmHg) were never shown
    import re
    html = post_form(data)
    for name in ("sbp", "dbp", "na", "cl", "hco3"):
        tag = re.search(rf'<input type="number"[^>]*name="{name}"[^>]*>', html).group()
        assert "min=" not in tag and "max=" not in tag
    assert 'class="error"' in html and hint in html  # still rejected by the server
    assert 'class="val"' not in html


@pytest.mark.parametrize("pao2,fio2,flag,cls", [
    (90, 0.28, True, "warn"),       # P/F 321.4 was green "Normal" although PaO2 is normal only on O2
    (199.9, 0.5, True, "warn"),     # P/F 399.8, just below the cut-off
    (120, 0.3, False, "normal"),    # P/F exactly 400: unchanged
    (80, 0.21, False, "normal"),    # P/F 381 on room air: unchanged
    (90, 0.3, False, "warn"),       # P/F exactly 300 keeps its mild band
    (79, 0.25, False, "warn"),      # PaO2 < 80 keeps its hypoxaemia label
    (200, 0.6, False, "warn")])     # FiO2 >= 0.6 keeps its weaning prompt
def test_pf_interp_flags_300_to_400_on_supplemental_oxygen(pao2, fio2, flag, cls):
    v = pf_ratio(pao2, fio2)
    text, c = _pf_interp(v, pao2, fio2)
    assert ("mildly impaired oxygenation" in text) is flag and c == cls
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert f'class="val">{v}<' in html and ("mildly impaired oxygenation" in html) is flag  # numbers unchanged


@pytest.mark.parametrize("na,cl,hco3,alb,flag", [
    ("141", "104", "24", "", True),      # AG 13, gap 25: read "no alkalosis evident" with no albumin caveat
    ("140", "102", "24", "", True),      # AG 14, gap exactly 26
    ("140", "101.9", "24", "", False),   # AG 14.1, gap 26.1: alkalosis label, no reassurance to qualify
    ("140", "104", "24", "", False),     # AG 12: has its own uncorrected line
    ("141", "104", "24", "40", True),    # rejected albumin counts as missing
    ("141", "104", "24", "4.0", False),  # corrected AG 13: already corrected
    ("141", "104", "24", "2.0", False)])
def test_app_mild_ag_no_alkalosis_label_asks_for_albumin(na, cl, hco3, alb, flag):
    html = post_form({"calc": "ag", "na": na, "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{anion_gap(float(na), float(cl), float(hco3))}<' in html  # numbers unchanged
    assert ("low albumin hides a larger AG rise" in html) is flag
    if alb == "2.0":  # the case the caveat warns about
        assert "Albumin-corrected AG 18.0 mEq/L" in html and "mixed metabolic alkalosis?" in html


@pytest.mark.parametrize("wt,height,flag", [
    ("170", "70", True),      # true 70 kg, 170 cm: "multiply by 2.54" kept 170 kg as the weight
    ("140", "40", True),      # both lower cut-offs
    ("139.9", "70", False),
    ("250", "99.9", True),    # both upper cut-offs
    ("250.1", "70", False),
    ("170", "39.9", False),   # no unit hint below 40 either
    ("170", "1.75", False),   # metres hint unchanged
    ("170", "100", False),    # accepted height
    ("70", "69", False)])     # ordinary weight: inches is the only reading
def test_app_crcl_height_rejection_names_swapped_weight(wt, height, flag):
    html = post_form({"calc": "crcl", "age": "50", "weight": wt, "creatinine": "1.0", "sex": "male", "height": height})
    assert f'class="val">{creatinine_clearance(50, float(wt), 1.0, "male")}<' in html  # numbers unchanged
    assert ("weight and height swapped?" in html) is flag
    assert ("inches entered? multiply by 2.54" in html) is (40 <= float(height) < 100)


@pytest.mark.parametrize("wt,height,sex,flag", [
    ("90", "", "female", True),      # 118.1 green "Normal" with no caveat, yet 88.4 at 160 cm
    ("90", "1.6", "female", True),   # rejected height counts as missing
    ("90", "160", "female", False),  # weight-adjusted line shown instead
    ("97", "", "female", True),      # upper cut-offs; above them the obesity caveat applies
    ("97.1", "", "female", False),
    ("120", "", "male", True),
    ("120.1", "", "male", False),
    ("45.5", "", "female", False),   # at the Devine floor actual weight is used at any height
    ("45.6", "", "female", True),
    ("50", "", "male", False),
    ("50.1", "", "male", True)])
def test_app_crcl_without_height_states_actual_weight(wt, height, sex, flag):
    v = creatinine_clearance(40, float(wt), 0.9, sex)
    html = post_form({"calc": "crcl", "age": "40", "weight": wt, "creatinine": "0.9", "sex": sex, "height": height})
    assert f'class="val">{v}<' in html  # numbers unchanged
    assert html.count("Calculated from actual weight") == int(flag)
    assert not (height == "160") or (v == 118.1 and "CrCl 88.4 mL/min" in html)


@pytest.mark.parametrize("age,wt,cr,flag,cls", [
    (80, 70, 0.6, True, "warn"),      # 97.2 was green "Normal" although Cr 0.59 is warned
    (65, 70, 0.79, True, "warn"),     # both cut-offs: age 65, creatinine just below 0.8
    (65, 70, 0.8, False, "normal"),   # exactly 0.8: unchanged
    (64.9, 70, 0.79, False, "normal"),
    (80, 60, 0.6, False, "warn"),     # 83.3: below the Normal band, already warn
    (80, 70, 0.59, False, "warn"),    # < 0.6 keeps its own caveat
    (70, 100, 0.7, False, "warn")])   # 138.9: keeps the elderly ARC caveat
def test_crcl_normal_band_elderly_low_creatinine_not_green(age, wt, cr, flag, cls):
    v = creatinine_clearance(age, wt, cr, "male")
    text, c = _crcl_interp(v, cr, age)
    assert ("age ≥ 65 with creatinine < 0.8" in text) is flag and c == cls
    assert text.startswith(_crcl_interp(v)[0])  # band unchanged
    html = post_form({"calc": "crcl", "age": age, "weight": wt, "creatinine": cr, "sex": "male"})
    assert f'class="val">{v}<' in html and ("age ≥ 65 with creatinine &lt; 0.8" in html) is flag


@pytest.mark.parametrize("sbp,dbp,flag,cls", [
    (150, 70, True, "warn"),      # MAP 96.7 was green "Normal"
    (140, 80, True, "warn"),      # both cut-offs: SBP exactly 140, MAP exactly 100
    (139.9, 80, False, "normal"),
    (140, 80.2, False, "warn"),   # MAP 100.1: already warn "Elevated"
    (180, 60, True, "warn"),
    (180.1, 60, False, "crit"),   # above 180 the crisis flag applies instead
    (140, 35, True, "warn"),      # MAP 70.0: added to the low-diastolic flag
    (140, 34, False, "warn"),     # MAP 69.3: below the Normal band
    (120, 80, False, "normal")])
def test_map_interp_flags_isolated_systolic_hypertension(sbp, dbp, flag, cls):
    v = mean_arterial_pressure(sbp, dbp)
    text, c = _map_interp(v, sbp, dbp)
    assert ("isolated systolic hypertension" in text) is flag and c == cls
    assert text.startswith(_map_interp(v)[0])  # band unchanged
    html = post_form({"calc": "map", "sbp": sbp, "dbp": dbp})
    assert f'class="val">{v}<' in html and ("isolated systolic hypertension" in html) is flag


@pytest.mark.parametrize("wt,height,sex,cm", [
    ("45", "", "male", 156),        # 102.7 green "Normal" with no caveat, yet BMI 14.7 at 175 cm
    ("45", "1.75", "male", 156),    # rejected height counts as missing
    ("45", "175", "male", None),    # height known: the BMI caveat applies instead
    ("40", "", "female", 148),      # lower cut-off; below it the < 40 kg caveat applies
    ("39.9", "", "female", None),
    ("45.5", "", "female", 157),    # upper cut-offs; above them the actual-weight line applies
    ("45.6", "", "female", None),
    ("50", "", "male", 165),
    ("50.1", "", "male", None)])
def test_app_crcl_low_weight_without_height_states_possible_underweight(wt, height, sex, cm):
    v = creatinine_clearance(25, float(wt), 0.7, sex)
    html = post_form({"calc": "crcl", "age": "25", "weight": wt, "creatinine": "0.7", "sex": sex, "height": height})
    assert f'class="val">{v}<' in html  # numbers unchanged
    assert ("Possibly underweight" in html) is (cm is not None)
    if cm:
        assert f"BMI is below 18.5 if taller than {cm} cm" in html
        assert float(wt) / (cm / 100) ** 2 <= 18.5 < float(wt) / ((cm - 1) / 100) ** 2
        assert f'interp {_crcl_interp(v, 0.7, 25)[1]}">' in html  # band class unchanged


@pytest.mark.parametrize("cl,alb,corr,shown,cls", [
    ("104", "0.6", 20.5, "4.0", "crit"),    # normal albumin in mmol/L: AG 12 read crit with no unit hint
    ("104", "0.99", 19.5, "6.6", "warn"),   # just below the cut-off
    ("104", "1.0", 19.5, None, "warn"),     # exactly 1.0: unchanged
    ("112", "0.5", 12.8, "3.3", "warn"),    # lower validation limit
    ("113", "0.5", 11.8, "3.3", "warn"),    # a green "Normal" band is raised to warn
    ("104", "4.0", 12.0, None, "normal")])
def test_app_corrected_ag_flags_albumin_below_1(cl, alb, corr, shown, cls):
    assert corrected_anion_gap(140.0, float(cl), 24.0, float(alb)) == corr  # numbers unchanged
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": "24", "albumin": alb})
    assert f'interp {cls}">Albumin-corrected AG {corr} mEq/L' in html
    assert html.count("mmol/L entered?") == int(shown is not None)
    assert shown is None or f"mmol/L entered? × 6.65 = {shown} g/dL" in html


@pytest.mark.parametrize("calc,key,value,error", [
    ("crcl", "creatinine", "1_2", "Creatinine must be a number"),  # was silently read as 12 mg/dL
    ("crcl", "creatinine", "1,2", "Creatinine must be a number (use a decimal point, not a comma)"),
    ("crcl", "weight", "", "Weight is required"),
    ("crcl", "height", "1,75", "Height must be a number (use a decimal point, not a comma)"),
    ("map", "dbp", "", "Diastolic BP is required"),
    ("map", "sbp", "1_20", "Systolic BP must be a number"),
    ("pf", "fio2", None, "FiO₂ is required"),        # field absent from the request
    ("pf", "pao2", "abc", "PaO₂ must be a number"),
    ("ag", "hco3", " ", "Bicarbonate is required"),
    ("ag", "albumin", "2,0", "Albumin must be a number (use a decimal point, not a comma)"),
    ("crcl", "creatinine", " 1.2 ", None),           # surrounding spaces stay accepted
    ("crcl", "height", "", None), ("ag", "albumin", "", None)])  # optional fields stay optional
def test_app_malformed_input_names_the_field(calc, key, value, error):
    data = {"map": {"sbp": "120", "dbp": "80"}, "pf": {"pao2": "90", "fio2": "0.5"},
            "ag": {"na": "140", "cl": "104", "hco3": "24", "albumin": "4.0"},
            "crcl": {"age": "50", "weight": "70", "creatinine": "1.2", "height": "175", "sex": "male"}}[calc]
    data = {k: v for k, v in {**data, "calc": calc, key: value}.items() if v is not None}
    html = post_form(data)
    assert "could not convert" not in html and "Bad Request" not in html
    assert ('class="error">' in html) is (error is not None)
    assert error is None or f'class="error">{error}<' in html
    # a bad required field gives no value; a bad optional one keeps the raw result
    assert ('class="val">' in html) is (error is None or key in ("height", "albumin"))
    if calc == "crcl" and key != "weight" and (error is None or key == "height"):
        assert 'class="val">72.9<' in html  # numbers unchanged


@pytest.mark.parametrize("na,cl,hco3,alb,swapped_ag", [
    ("104", "140", "24", "", "12.0"),     # AG -60 read "bromide?" and "critical sodium; correct slowly"
    ("104", "140", "24", "2.0", "12.0"),  # kept when albumin is entered
    ("120", "120.1", "10", "", "-9.9"),   # upper Na cut-off
    ("119.9", "120", "10", "", "-9.9"),   # lower Cl cut-off
    ("120", "120", "10", "", None),       # Cl not above Na
    ("120.1", "121", "10", "", None),
    ("110", "119.9", "10", "", None),
    ("80", "160", "24", "", "56.0"),      # upper Cl cut-off
    ("80", "160.1", "24", "", None),
    ("140", "104", "24", "", None)])
def test_app_ag_flags_swapped_sodium_chloride(na, cl, hco3, alb, swapped_ag):
    html = post_form({"calc": "ag", "na": na, "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{anion_gap(float(na), float(cl), float(hco3))}<' in html  # numbers unchanged
    assert html.count("Na and Cl swapped?") == int(swapped_ag is not None)
    if swapped_ag:
        assert f"Na and Cl swapped? (AG would be {swapped_ag})" in html
        assert 'interp crit">' in html.split('id="ag"')[1].split("swapped?")[0]


@pytest.mark.parametrize("cl,hco3,alb,corr,flag,cls", [
    ("106", "24", "5.0", 7.5, True, "warn"),      # raw AG 10 was green beside a corrected AG shown warn "Low"
    ("108", "24", "4.1", 7.8, True, "warn"),      # raw AG exactly 8
    ("103.5", "24", "6.0", 7.5, True, "warn"),    # raw AG 12.5, above the normal band
    ("105.5", "24", "5.0", 8.0, False, "normal"),  # corrected AG exactly 8: unchanged
    ("108.1", "24", "4.1", 7.7, False, "warn"),   # raw AG 7.9 is already labelled low
    ("110", "20", "5.0", 7.5, True, "warn"),      # keeps the HCO3 < 22 flag
    ("104", "24", "4.0", 12.0, False, "normal")])
def test_app_raw_ag_not_green_when_high_albumin_hides_low_ag(cl, hco3, alb, corr, flag, cls):
    v = anion_gap(140.0, float(cl), float(hco3))
    assert corrected_anion_gap(140.0, float(cl), float(hco3), float(alb)) == corr  # numbers unchanged
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    raw = html.split('id="ag"')[1].split("Albumin-corrected")[0]
    assert f'class="val">{v}<' in raw and f'interp {cls}">' in raw and "see albumin-corrected AG" in raw
    assert ("hides a low AG" in raw) is flag and ("acidosis present" in raw) is (hco3 == "20")


@pytest.mark.parametrize("pao2,fio2,flag,cls", [
    (85, "1", True, "crit"),       # 1 L/min typed as FiO2: P/F 85 "Severe" with no hint (about 354 at FiO2 0.24)
    (85, "1.0", True, "crit"),     # genuine 100% O2 is the same number, so it is asked, not assumed
    (120, "1", True, "warn"),      # moderate band stays warn
    (146, "1", True, "warn"),      # upper cut-off: 0.24 x 713 - 25
    (146.1, "1", False, "warn"),   # not plausible on 1 L/min
    (30, "1", True, "crit"),       # lower cut-off
    (29.9, "1", False, "crit"),    # keeps its kPa / venous note
    (85, "0.99", False, "crit"),
    (85, "0.24", False, "warn")])
def test_pf_interp_fio2_1_asks_litre_flow(pao2, fio2, flag, cls):
    v = pf_ratio(pao2, float(fio2))
    text, c = _pf_interp(v, pao2, float(fio2))
    assert ("1 L/min entered?" in text) is flag and c == cls
    assert text.split(" ")[0] == _pf_interp(v)[0].split(" ")[0]  # band unchanged
    html = post_form({"calc": "pf", "pao2": pao2, "fio2": fio2})
    assert f'class="val">{v}<' in html and ("1 L/min entered?" in html) is flag  # numbers unchanged


@pytest.mark.parametrize("na,cl,hco3,alb,flag,cls", [
    ("122", "86", "24", "", True, "warn"),       # AG 12 was green "Normal" with no sodium hint
    ("122", "86", "24", "4.0", True, "warn"),    # kept when the raw line defers to the corrected AG
    ("120", "86", "24", "", True, "warn"),       # lower cut-off; below it the critical-sodium flag applies
    ("119.9", "86", "24", "", False, "crit"),
    ("124.9", "90", "24", "", True, "warn"),     # just below the upper cut-off
    ("125", "90", "24", "", False, "normal"),    # exactly 125: unchanged
    ("124", "80", "20", "", True, "crit"),       # AG 24: a crit band stays crit
    ("122", "79", "31", "", True, "crit"),       # added to the critical-chloride flag
    ("140", "104", "24", "", False, "normal")])
def test_app_ag_flags_profound_hyponatraemia(na, cl, hco3, alb, flag, cls):
    html = post_form({"calc": "ag", "na": na, "cl": cl, "hco3": hco3, "albumin": alb})
    raw = html.split('id="ag"')[1].split("Albumin-corrected")[0]
    assert f'class="val">{anion_gap(float(na), float(cl), float(hco3))}<' in raw  # numbers unchanged
    assert f'interp {cls}">' in raw and html.count("profound hyponatraemia") == int(flag)
    assert ("critical sodium" in html) is (float(na) < 120)


@pytest.mark.parametrize("na,cl,hco3,alb,flag,cls", [
    ("155", "119", "24", "", True, "warn"),      # AG 12 was green "Normal" with no sodium hint
    ("155", "119", "24", "4.0", True, "warn"),   # kept when the raw line defers to the corrected AG
    ("150", "114", "24", "", False, "normal"),   # exactly 150: unchanged
    ("150.1", "114.1", "24", "", True, "warn"),
    ("160", "120", "28", "", True, "warn"),      # upper cut-off; above it the critical-sodium flag applies
    ("160.1", "120", "28", "", False, "crit"),
    ("155", "107", "24", "", True, "crit"),      # AG 24: a crit band stays crit
    ("155", "125", "20", "", True, "crit")])     # added to the critical-chloride flag
def test_app_ag_flags_hypernatraemia_above_150(na, cl, hco3, alb, flag, cls):
    html = post_form({"calc": "ag", "na": na, "cl": cl, "hco3": hco3, "albumin": alb})
    raw = html.split('id="ag"')[1].split("Albumin-corrected")[0]
    assert f'class="val">{anion_gap(float(na), float(cl), float(hco3))}<' in raw  # numbers unchanged
    assert f'interp {cls}">' in raw and html.count("significant hypernatraemia") == int(flag)
    assert ("critical sodium" in html) is (float(na) > 160)


@pytest.mark.parametrize("age,wt,cr,height,count,cls", [
    (80, 60, 0.6, "", 1, "warn"),      # 83.3 had no overestimate hint although Cr 0.59 has one
    (80, 40, 0.7, "", 1, "warn"),      # 47.6
    (110, 40, 0.7, "", 1, "crit"),     # 23.8: a crit band stays crit
    (65, 60, 0.79, "", 1, "warn"),     # both cut-offs: age 65, creatinine just below 0.8
    (65, 60, 0.8, "", 0, "warn"),
    (64.9, 60, 0.79, "", 0, "warn"),
    (80, 60, 0.59, "", 0, "warn"),     # < 0.6 keeps its own caveat
    (80, 70, 0.6, "", 0, "warn"),      # 97.2: the Normal band has its own label
    (80, 60, 0.6, "170", 2, "warn"),   # also on the weight-adjusted line
    (80, 70, 0.6, "160", 1, "warn")])  # raw 97.2 Normal, dosing CrCl 86.3 on adjusted weight
def test_app_crcl_reduced_bands_elderly_low_creatinine_caveat(age, wt, cr, height, count, cls):
    v = creatinine_clearance(age, wt, cr, "male")
    text, c = _crcl_interp(v, cr, age)
    assert text.startswith(_crcl_interp(v)[0]) and c == cls  # band unchanged
    html = post_form({"calc": "crcl", "age": age, "weight": wt, "creatinine": cr, "sex": "male", "height": height})
    assert f'class="val">{v}<' in html  # number unchanged
    assert html.count("creatinine &lt; 0.8 mg/dL at age ≥ 65: CG can overestimate") == count


@pytest.mark.parametrize("cl,hco3,alb,paco2", [
    ("100", "14", "", 29.0),      # AG 26: a "normal" PaCO2 of 40 is an added respiratory acidosis, never stated
    ("100", "14", "2.0", 29.0),   # once only when the corrected line is shown
    ("100", "14", "40", 29.0),    # kept when the albumin is rejected
    ("115", "15", "", 30.5),      # normal-AG acidosis
    ("104", "21.9", "", 40.9),    # upper cut-off; exactly 40.85, binary floats gave 40.8
    ("104", "22", "", None),
    ("104", "5", "", 15.5),       # lower cut-off
    ("104", "4.9", "", None),
    ("104", "24", "", None)])
def test_app_ag_states_expected_paco2(cl, hco3, alb, paco2):
    html = post_form({"calc": "ag", "na": "140", "cl": cl, "hco3": hco3, "albumin": alb})
    assert f'class="val">{anion_gap(140.0, float(cl), float(hco3))}<' in html  # numbers unchanged
    assert html.count("expected PaCO₂ is") == int(paco2 is not None)
    if paco2 is None:
        with pytest.raises(ValueError):
            expected_paco2(float(hco3))
    else:
        assert expected_paco2(float(hco3)) == paco2 and f"expected PaCO₂ is {paco2} ± 2 mmHg" in html
