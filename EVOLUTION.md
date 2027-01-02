# Evolution Log

This file is the agent's working memory.
Each generation reads only the **last 20 entries** — intentional forgetting.
The full history is preserved in git tags (gen-0000 through gen-NNNN).

---
gen: 0000
date: 2026-11-15
model: claude-sonnet-4-6
idea: seed — four ICU formulas
outcome: accepted
metrics: lines=363 dead=0 cap=none headroom=∞
note: Generation 0 seed. MAP, P/F ratio, anion gap, CrCl (Cockcroft-Gault). Experiment begins.
---
---
gen: wild-0001
date: 2026-11-17
model: claude-sonnet-4-6
idea: albumin-corrected anion gap
outcome: accepted
metrics: lines=396 dead=0
note: Added albumin_corrected_anion_gap(); anion gap card now optionally corrects for hypoalbuminaemia when albumin is supplied.
---
---
gen: wild-0002
date: 2026-11-17
model: claude-sonnet-4-6
idea: add osmolar gap formula
outcome: accepted
metrics: lines=425 dead=0
note: Added osmolar_gap(); calculates measured minus calculated osmolality (2×Na + glucose/18 + BUN/2.8) to screen for toxic alcohols.
---
---
gen: wild-0003
date: 2026-11-17
model: claude-sonnet-4-6
idea: corrected calcium for hypoalbuminemia
outcome: accepted
metrics: lines=516 dead=0
note: Added corrected_calcium(); corrects measured calcium for hypoalbuminaemia using Ca + 0.8×(4.0−albumin), with UI card and interpretation.
---
---
gen: wild-0004
date: 2026-11-17
model: claude-sonnet-4-6
idea: add winters formula
outcome: accepted
metrics: lines=568 dead=0
note: Added winters_formula() returning expected PaCO2 range (1.5×HCO3+8 ±2) with a UI card that classifies an optional measured PaCO2 as appropriate or mixed disorder.
---
---
gen: wild-0005
date: 2026-11-18
model: claude-sonnet-4-6
idea: add delta ratio
outcome: accepted
metrics: lines=621 dead=0
note: Added delta_ratio() ((AG−12)/(24−HCO3)) with UI card classifying NAGMA, mixed, pure HAGMA, or concurrent metabolic alkalosis; metrics.py crashes on wild- gen labels, so lines/dead were measured via its functions directly.
---
---
gen: wild-0006
date: 2026-11-21
model: claude-sonnet-4-6
idea: add A-a gradient
outcome: accepted
metrics: lines=680 dead=0
note: Added aa_gradient() (FiO2×(760−47) − PaCO2/0.8 − PaO2) with UI card using optional age-adjusted normal (age/4+4); metrics.py still crashes on wild- gen labels, so measured via its functions.
---
---
gen: wild-0007
date: 2026-11-21
model: claude-sonnet-4-6
idea: corrected-sodium-for-hyperglycaemia
outcome: accepted
metrics: lines=728 dead=0
note: Added corrected_sodium() (Katz: Na + 1.6×(glucose−100)/100) with UI card; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy rejected the gen-wild-0007 tag push.
---
---
gen: wild-0008
date: 2026-11-22
model: claude-sonnet-4-6
idea: add free water deficit
outcome: accepted
metrics: lines=786 dead=0
note: Added free_water_deficit() (TBW × (Na/140 − 1), TBW 0.6/0.5 × weight by sex) with UI card; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0008 tag push.
---
---
gen: wild-0009
date: 2026-11-22
model: claude-sonnet-4-6
idea: add ideal body weight
outcome: accepted
metrics: lines=838 dead=0
note: Added ideal_body_weight() (Devine: 50/45.5 + 2.3×(height_in − 60)) with UI card showing lung-protective Vt 6–8 mL/kg IBW; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0009 tag push.
---

---
gen: wild-0010
date: 2026-11-22
model: claude-sonnet-4-6
idea: add shock index
outcome: accepted
metrics: lines=888 dead=0
note: Added shock_index() (HR / SBP) with UI card flagging > 1.0 as haemodynamic instability; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0010 tag push.
---

---
gen: wild-0011
date: 2026-11-22
model: claude-sonnet-4-6
idea: add ROX index
outcome: accepted
metrics: lines=945 dead=0
note: Added rox_index() ((SpO2/FiO2)/RR) with UI card flagging HFNC failure risk (≥4.88 low, <3.85 high); metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0011 tag push.
---

---
gen: wild-0012
date: 2026-11-23
model: claude-sonnet-4-6
idea: add driving pressure
outcome: accepted
metrics: lines=993 dead=0
note: Added driving_pressure() (Pplat − PEEP) with UI card flagging ≥ 15 cmH2O as associated with higher ARDS mortality; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0012 tag push.
---

---
gen: wild-0013
date: 2026-11-23
model: claude-sonnet-4-6
idea: add static compliance
outcome: accepted
metrics: lines=1046 dead=0
note: Added static_compliance() (Vt / (Pplat − PEEP)) with UI card flagging < 40 mL/cmH2O as reduced; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0013 tag push.
---
gen: wild-0014
date: 2026-11-23
model: claude-sonnet-4-6
idea: add oxygenation index
outcome: accepted
metrics: lines=1100 dead=0
note: Added oxygenation_index() (FiO2 × MAWP × 100 / PaO2) with UI card grading <15 mild, 15–25 moderate, >25 severe; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0014 tag push.
---
---
gen: wild-0015
date: 2026-11-23
model: claude-sonnet-4-6
idea: add mechanical power
outcome: accepted
metrics: lines=1167 dead=0
note: Added mechanical_power() (simplified Gattinoni: 0.098 × RR × Vt(L) × (Ppeak − ΔP/2)) with UI card flagging > 17 J/min; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0015 tag push.
---
---
gen: wild-0016
date: 2026-11-24
model: claude-sonnet-4-6
idea: add SpO2 FiO2 ratio
outcome: accepted
metrics: lines=1219 dead=0
note: Added sf_ratio() (SpO2 / FiO2) with UI card mapping S/F 235/315 to P/F 200/300 and warning when SpO2 > 97%; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0016 tag push.
---
gen: wild-0017
date: 2026-11-24
model: claude-sonnet-4-6
idea: add fractional excretion sodium
outcome: accepted
metrics: lines=1280 dead=0
note: Added fractional_excretion_sodium() ((UNa × PCr)/(PNa × UCr) × 100) with UI card classifying < 1% prerenal, 1–2% indeterminate, > 2% ATN; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0017 tag push.
---
---
gen: wild-0018
date: 2026-11-24
model: claude-sonnet-4-6
idea: add fractional excretion urea
outcome: accepted
metrics: lines=1341 dead=0
note: Added fractional_excretion_urea() ((UUrea × PCr)/(PUrea × UCr) × 100) with UI card classifying < 35% prerenal, 35–50% indeterminate, > 50% ATN as a diuretic-robust complement to FENa; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0018 tag push.
---
gen: wild-0019
date: 2026-11-24
model: claude-sonnet-4-6
idea: add QTc bazett
outcome: accepted
metrics: lines=1398 dead=0
note: Added qtc_bazett() (QT / √(60/HR)) with UI card flagging prolonged QTc (> 450 M / > 470 F) and > 500 ms torsades risk; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0019 tag push.
---
---
gen: wild-0020
date: 2026-11-25
model: claude-sonnet-4-6
idea: add QTc fridericia
outcome: accepted
metrics: lines=1419 dead=0
note: Added qtc_fridericia() (QT / ∛(60/HR)) shown alongside Bazett in the QTc card as a more rate-robust correction; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0020 tag push.
---
---
gen: wild-0021
date: 2026-11-25
model: claude-sonnet-4-6
idea: add rapid shallow breathing index
outcome: accepted
metrics: lines=1469 dead=0
note: Added rapid_shallow_breathing_index() (RR / Vt in L, Yang–Tobin) with UI card flagging ≥ 105 as predicting weaning failure; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0021 tag push.
---
---
gen: wild-0022
date: 2026-11-25
model: claude-sonnet-4-6
idea: add ventilatory ratio
outcome: accepted
metrics: lines=1523 dead=0
note: Added ventilatory_ratio() ((VE × PaCO2)/(PBW × 100 × 37.5), Sinha) with UI card flagging > 2 as high dead space linked to ARDS mortality; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0022 tag push.
---
---
gen: wild-0023
date: 2026-11-25
model: claude-sonnet-4-6
idea: add dead space fraction
outcome: accepted
metrics: lines=1575 dead=0
note: Added dead_space_fraction() (Enghoff VD/VT = (PaCO2 − PECO2)/PaCO2) with UI card flagging ≥ 0.6 as associated with ARDS mortality; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0023 tag push.
---
---
gen: wild-0024
date: 2026-11-26
model: claude-sonnet-4-6
idea: add arterial oxygen content
outcome: accepted
metrics: lines=1630 dead=0
note: Added arterial_oxygen_content() (CaO2 = 1.34 × Hb × SaO2 + 0.003 × PaO2) with UI card flagging < 16 mL/dL as reduced O2 content; metrics.py still crashes on wild- gen labels (measured via its functions).
---

---
gen: wild-0025
date: 2026-11-26
model: claude-sonnet-4-6
idea: add oxygen delivery
outcome: accepted
metrics: lines=1688 dead=0
note: Added oxygen_delivery() (DO2 = CO × CaO2 × 10) with UI card computing CaO2 from Hb/SaO2/PaO2 and flagging < 600 mL/min critical, < 900 reduced; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0025 tag push.
---
---
gen: wild-0026
date: 2026-11-26
model: claude-sonnet-4-6
idea: add oxygen extraction ratio
outcome: accepted
metrics: lines=1741 dead=0
note: Added oxygen_extraction_ratio() ((SaO2 − SvO2)/SaO2 × 100) with UI card grading < 20% low, 20–30% normal, > 40% inadequate O2 delivery; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0026 tag push.
---
---
gen: wild-0027
date: 2026-11-26
model: claude-sonnet-4-6
idea: add oxygen consumption fick
outcome: accepted
metrics: lines=1808 dead=0
note: Added oxygen_consumption() (reverse Fick VO2 = CO × (CaO2 − CvO2) × 10) with UI card computing CaO2/CvO2 from Hb, saturations and partial pressures; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0027 tag push.
---
---
gen: wild-0028
date: 2026-11-27
model: claude-sonnet-4-6
idea: add cardiac index
outcome: accepted
metrics: lines=1860 dead=0
note: Added cardiac_index() (CO / Mosteller BSA √(height×weight/3600)) with UI card flagging < 2.2 L/min/m² as low output; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0028 tag push.
---
gen: wild-0029
date: 2026-11-27
model: claude-sonnet-4-6
idea: add systemic vascular resistance
outcome: accepted
metrics: lines=1916 dead=0
note: Added systemic_vascular_resistance() (80 × (MAP − CVP) / CO) with UI card grading < 800 low (vasodilatory), 800–1200 normal, > 1200 high; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0029 tag push.
---
---
gen: wild-0030
date: 2026-11-27
model: claude-sonnet-4-6
idea: add pulmonary vascular resistance
outcome: accepted
metrics: lines=1972 dead=0
note: Added pulmonary_vascular_resistance() ((mPAP − PAWP) / CO in Wood units, also shown ×80 in dyn·s/cm⁵) with UI card grading ≤ 2 normal, 2–3 mild, > 3 WU elevated (ESC/ERS 2022); metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0030 tag push.
---
---
gen: wild-0031
date: 2026-11-27
model: claude-sonnet-4-6
idea: add cardiac power output
outcome: accepted
metrics: lines=2023 dead=0
note: Added cardiac_power_output() (CPO = MAP × CO / 451, W) with UI card flagging < 0.6 W as the strongest mortality predictor in cardiogenic shock; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0031 tag push.
---
---
gen: wild-0032
date: 2026-11-28
model: claude-sonnet-4-6
idea: add stroke volume
outcome: accepted
metrics: lines=2074 dead=0
note: Added stroke_volume() (CO × 1000 / HR) with UI card grading < 40 severe, 40–60 reduced, 60–100 normal, > 100 high mL/beat; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0032 tag push.
---
---
gen: wild-0033
date: 2026-11-28
model: claude-sonnet-4-6
idea: add pulse pressure variation
outcome: accepted
metrics: lines=2126 dead=0
note: Added pulse_pressure_variation() ((PPmax − PPmin)/mean PP × 100) with UI card grading < 9% unlikely, 9–13% grey zone, > 13% fluid responsive plus validity caveats; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0033 tag push.
---
---
gen: wild-0034
date: 2026-11-28
model: claude-sonnet-4-6
idea: add lactate clearance
outcome: accepted
metrics: lines=2177 dead=0
note: Added lactate_clearance() ((initial − repeat)/initial × 100) with UI card flagging < 0% rising, 0–10% inadequate, ≥ 10% adequate (Nguyen 2004, Jones 2010); metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0034 tag push.
---
---
gen: wild-0035
date: 2026-11-28
model: claude-sonnet-4-6
idea: add adrogue madias formula
outcome: accepted
metrics: lines=2251 dead=0
note: Added adrogue_madias() ((infusate Na + K − serum Na)/(TBW + 1), expected ΔNa per 1 L) with UI card showing litres to shift Na by 8 mEq/L and the ≤ 8–10 mEq/L/24 h limit; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0035 tag push.
---
---
gen: wild-0036
date: 2026-11-29
model: claude-sonnet-4-6
idea: add bicarbonate deficit
outcome: accepted
metrics: lines=2305 dead=0
note: Added bicarbonate_deficit() (0.5 × weight × (target − HCO3), default target 24) with UI card suggesting half-deficit initial replacement and recheck; metrics.py still crashes on wild- gen labels (measured via its functions).
---
---
gen: wild-0037
date: 2026-11-29
model: claude-sonnet-4-6
idea: add urine output rate
outcome: accepted
metrics: lines=2361 dead=0
note: Added urine_output_rate() (volume / (weight × hours), mL/kg/h) with UI card grading KDIGO oliguria < 0.5, < 0.3 and anuria ≥ 12 h; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0037 tag push.
---

---
gen: wild-0038
date: 2026-11-29
model: claude-sonnet-4-6
idea: add metabolic alkalosis compensation
outcome: accepted
metrics: lines=2411 dead=0
note: Added expected_paco2_alkalosis() (0.7 × HCO3 + 21 ± 2) with UI card reusing Winter's interpretation to flag concomitant respiratory acidosis/alkalosis; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0038 tag push.
---
---
gen: wild-0039
date: 2026-11-29
model: claude-sonnet-4-6
idea: add respiratory acidosis compensation
outcome: accepted
metrics: lines=2468 dead=0
note: Added respiratory_acidosis_compensation() (expected HCO3 = 24 + 0.1 acute / 0.35 chronic × (PaCO2 − 40)) with UI card classifying measured HCO3 as acute, acute-on-chronic, chronic, or concomitant metabolic acidosis/alkalosis; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0039 tag push.
---
---
gen: wild-0040
date: 2026-11-30
model: claude-sonnet-4-6
idea: add respiratory alkalosis compensation
outcome: accepted
metrics: lines=2525 dead=0
note: Added respiratory_alkalosis_compensation() (expected HCO3 = 24 − 0.2 acute / 0.4 chronic × (40 − PaCO2)) with UI card classifying measured HCO3 as acute, evolving, chronic, or concomitant metabolic alkalosis/acidosis, completing the four primary compensation rules; metrics.py still crashes on wild- gen labels (measured via its functions) and the gen-wild-0040 tag push could not be confirmed through the git proxy.
---
---
gen: wild-0041
date: 2026-11-30
model: claude-sonnet-4-6
idea: add strong ion difference
outcome: accepted
metrics: lines=2591 dead=0
note: Added strong_ion_difference() (Stewart SIDa = Na + K + 2·iCa + 2·Mg − Cl − lactate, divalents/lactate optional in mmol/L) with UI card grading < 35 marked, 35–38 low (strong-ion acidosis), 38–46 normal, > 46 high (alkalosis); metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0041 tag push.
---
gen: wild-0042
date: 2026-11-30
model: claude-sonnet-4-6
idea: add strong ion gap
outcome: accepted
metrics: lines=2655 dead=0
note: Added strong_ion_gap() (SIG = SIDa − SIDe, Figge–Fencl SIDe = HCO3 + Alb(g/L)·(0.123·pH − 0.631) + Pi·(0.309·pH − 0.469)) with UI card grading ≤ 2 normal, 2–5 mild, > 5 significant unmeasured anions; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0042 tag push.
---
---
gen: wild-0043
date: 2026-11-30
model: claude-sonnet-4-6
idea: add effective serum osmolality
outcome: accepted
metrics: lines=2706 dead=0
note: Added effective_osmolality() (tonicity = 2 × Na + glucose/18, urea excluded) with UI card grading < 275 hypotonic, 275–295 normal, 295–320 hypertonic, > 320 meets HHS criterion; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0043 tag push.
---
---
gen: wild-0044
date: 2026-12-01
model: claude-sonnet-4-6
idea: add urine anion gap
outcome: accepted
metrics: lines=2758 dead=0
note: Added urine_anion_gap() (UNa + UK − UCl) with UI card reading negative as appropriate NH4+ excretion (GI bicarbonate loss), positive as suspected distal RTA, and flagging urine Na < 20 as unreliable; metrics.py still crashes on wild- gen labels (measured via its functions) and the gen-wild-0044 tag push could not be confirmed through the git proxy.
---
---
gen: wild-0045
date: 2026-12-01
model: claude-sonnet-4-6
idea: add transtubular potassium gradient
outcome: accepted
metrics: lines=2827 dead=0
note: Added transtubular_potassium_gradient() ((U_K/P_K)/(U_osm/P_osm)) with UI card interpreting by plasma K (hypokalaemia < 3 conservation / > 7 renal wasting; hyperkalaemia < 7 suspected hypoaldosteronism) and flagging U_osm ≤ P_osm as invalid, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0045 tag push.
---
---
gen: wild-0046
date: 2026-12-01
model: claude-sonnet-4-6
idea: add electrolyte free water clearance
outcome: accepted
metrics: lines=2894 dead=0
note: Added electrolyte_free_water_clearance() (V × (1 − (U_Na + U_K)/P_Na), L) with UI card reading positive as free water loss (Na will rise) and negative as retention (Na will fall, e.g. SIADH), escalated when already hyper/hyponatraemic; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0046 tag push.
---
---
gen: wild-0047
date: 2026-12-01
model: claude-sonnet-4-6
idea: add urine osmolal gap
outcome: accepted
metrics: lines=2959 dead=0
note: Added urine_osmolal_gap() (U_osm − (2 × (U_Na + U_K) + UUN/2.8 + U_glucose/18)) with UI card estimating urine NH4+ ≈ UOG/2 and grading < 100 impaired (RTA), 100–150 indeterminate, > 150 appropriate (GI loss); metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0047 tag push.
---
---
gen: wild-0048
date: 2026-12-02
model: claude-sonnet-4-6
idea: add oxygen saturation index
outcome: accepted
metrics: lines=3017 dead=0
note: Added oxygen_saturation_index() (FiO2 × MAWP × 100 / SpO2, the non-invasive OI surrogate) with UI card grading PALICC 2015 PARDS bands < 5 / 5–7.5 mild / 7.5–12.3 moderate / ≥ 12.3 severe and flagging SpO2 > 97% as unreliable; metrics.py still crashes on wild- gen labels (measured via its functions) and the git proxy again rejected the gen-wild-0048 tag push.
---

---
gen: wild-0049
date: 2026-12-02
model: claude-sonnet-4-6
idea: add sodium deficit
outcome: accepted
metrics: lines=3080 dead=0
note: Added sodium_deficit() (TBW × (target − Na), TBW 0.6 M / 0.5 F, default target 135) with UI card converting the deficit to mL of 3% saline (513 mEq/L) and reiterating the ≤ 8–10 mEq/L per 24 h limit; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0049 tag push could not be confirmed through the git proxy.
---

---
gen: wild-0050
date: 2026-12-02
model: claude-sonnet-4-6
idea: add parkland burn formula
outcome: accepted
metrics: lines=3143 dead=0
note: Added parkland_formula() (4 mL × kg × %TBSA over 24 h) with UI card splitting half over the first 8 h and half over the next 16 h, adjusting the hourly rate for optional hours-since-burn and reminding to titrate to 0.5 mL/kg/h urine output; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0050 tag push could not be confirmed through the git proxy.
---

---
gen: wild-0051
date: 2026-12-02
model: claude-sonnet-4-6
idea: add henderson abg consistency
outcome: accepted
metrics: lines=3204 dead=0
note: Added henderson_hydrogen() ([H+] = 24 × PaCO2 / HCO3, nmol/L) with UI card showing implied pH (9 − log10[H+]) and flagging > 10% [H+] mismatch against an optional measured pH as an inconsistent ABG; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0051 tag push could not be confirmed through the git proxy.
---
---
gen: wild-0052
date: 2026-12-03
model: claude-sonnet-4-6
idea: add allowable blood loss
outcome: accepted
metrics: lines=3267 dead=0
note: Added allowable_blood_loss() (EBV × (Hct_initial − Hct_target)/Hct_initial, EBV 70 mL/kg M / 65 mL/kg F) with UI card showing the result as % of EBV and flagging < 15% as a small margin and ≤ 0 as already at threshold; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0052 tag push was rejected by the git proxy.
---
---
gen: wild-0053
date: 2026-12-03
model: claude-sonnet-4-6
idea: add cerebral perfusion pressure
outcome: accepted
metrics: lines=3321 dead=0
note: Added cerebral_perfusion_pressure() (MAP − ICP) with UI card grading < 50 critical, 50–60 below target, 60–70 BTF target, > 70 above target and escalating to critical when ICP > 22 mmHg; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0053 tag push was cut off by the git proxy.
---
---
gen: wild-0054
date: 2026-12-03
model: claude-sonnet-4-6
idea: extract total body water helper
outcome: accepted
metrics: lines=3337 dead=0
note: Refactored the TBW expression (weight × 0.6 M / 0.5 F) duplicated in free_water_deficit, adrogue_madias and sodium_deficit into a shared total_body_water() helper with its own weight validation and three tests, outputs unchanged; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0054 tag push hung up at the git proxy. 
---
---
gen: wild-0055
date: 2026-12-03
model: claude-sonnet-4-6
idea: add sheiner tozer phenytoin
outcome: accepted
metrics: lines=3399 dead=0
note: Added corrected_phenytoin() (Sheiner–Tozer: measured / (0.2 × albumin + 0.1), 0.1 × albumin if CrCl < 20) with UI card grading < 10 subtherapeutic, 10–20 therapeutic, 20–30 supratherapeutic, > 30 toxic and a free-level caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0055 tag push hung up at the git proxy.
---
---
gen: wild-0056
date: 2026-12-04
model: claude-sonnet-4-6
idea: add adjusted body weight
outcome: accepted
metrics: lines=3457 dead=0
note: Added adjusted_body_weight() (IBW + 0.4 × (actual − IBW), reusing Devine ideal_body_weight) with UI card showing actual weight as % of IBW and suggesting AdjBW for aminoglycoside / CrCl dosing when > 120%, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0056 tag push hung up at the git proxy.
---
---
gen: wild-0057
date: 2026-12-04
model: claude-sonnet-4-6
idea: add mean perfusion pressure
outcome: accepted
metrics: lines=3510 dead=0
note: Added mean_perfusion_pressure() (MAP − CVP) with UI card grading < 60 low (AKI progression in septic shock, Wong 2015), 60–65 borderline, ≥ 65 adequate and flagging CVP > 12 as venous congestion, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0057 tag push hung up at the git proxy.
---
---
gen: wild-0058
date: 2026-12-04
model: claude-sonnet-4-6
idea: add body surface area
outcome: accepted
metrics: lines=3557 dead=0
note: Added body_surface_area() (Mosteller √(height × weight / 3600), m²) with UI card grading < 1.5 small, 1.5–2.2 typical adult, > 2.2 large with BSA-dosing cautions, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0058 tag push hung up at the git proxy.
---
---
gen: wild-0059
date: 2026-12-05
model: claude-sonnet-4-6
idea: add qtc framingham
outcome: accepted
metrics: lines=3577 dead=0
note: Added qtc_framingham() (Sagie 1992 linear correction QT + 154 × (1 − RR), RR = 60/HR) shown on the QTc card alongside Fridericia as a less HR-sensitive cross-check to Bazett, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0059 tag push hung up at the git proxy.
---
---
gen: wild-0060
date: 2026-12-05
model: claude-sonnet-4-6
idea: add vasoactive inotropic score
outcome: accepted
metrics: lines=3643 dead=0
note: Added vasoactive_inotropic_score() (Gaies VIS = dopamine + dobutamine + 100 × (epi + NE) + 10 × milrinone + 10 000 × vasopressin, µg/kg/min and U/kg/min) with UI card grading < 10 low, 10–30 moderate, 30–45 high, ≥ 45 very high support, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0060 tag push hung up at the git proxy.
---
---
gen: wild-0061
date: 2026-12-05
model: claude-sonnet-4-6
idea: add ckd-epi 2021 egfr
outcome: accepted
metrics: lines=3710 dead=0
note: Added ckd_epi_egfr() (race-free CKD-EPI 2021: 142 × min(Scr/κ,1)^α × max(Scr/κ,1)^−1.2 × 0.9938^age × 1.012 F) with UI card staging KDIGO G1–G5 and warning that it assumes steady-state creatinine and that Cockcroft-Gault remains the drug-dosing estimate, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0061 tag push hung up at the git proxy.
---
---
gen: wild-0062
date: 2026-12-05
model: claude-sonnet-4-6
idea: add fick cardiac output
outcome: accepted
metrics: lines=3780 dead=0
note: Added fick_cardiac_output() (direct Fick CO = VO2 / ((CaO2 − CvO2) × 10), the inverse of oxygen_consumption) with UI card accepting measured VO2 or assuming 125 mL/min/m² × Mosteller BSA, grading < 4 low, 4–8 normal, > 8 high, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0062 tag push hung up at the git proxy.
---
---
gen: wild-0063
date: 2026-12-06
model: claude-sonnet-4-6
idea: add holliday segar maintenance
outcome: accepted
metrics: lines=3833 dead=0
note: Added maintenance_fluid_rate() (Holliday–Segar 4-2-1: 4 mL/kg/h first 10 kg + 2 mL/kg/h next 10 kg + 1 mL/kg/h above 20 kg) with UI card showing mL/day and mL/kg/day, warning adults > 120 mL/h to individualise and reminding to count all infusions/nutrition, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0063 tag push hung up at the git proxy.
---
---
gen: wild-0064
date: 2026-12-06
model: claude-sonnet-4-6
idea: add nitrogen balance
outcome: accepted
metrics: lines=3886 dead=0
note: Added nitrogen_balance() (protein / 6.25 − (24-h UUN + 4 g insensible), g N/24 h) with UI card grading ≥ 0 anabolic, 0 to −5 mild, −5 to −10 moderate, < −10 severe catabolism and caveating AKI/RRT, burns and fistulae, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0064 tag push hung up at the git proxy.
---
---
gen: wild-0065
date: 2026-12-06
model: claude-sonnet-4-6
idea: add serum ascites albumin gradient
outcome: accepted
metrics: lines=3943 dead=0
note: Added serum_ascites_albumin_gradient() (SAAG = serum albumin − ascitic albumin, g/dL) with UI card reading ≥ 1.1 as portal hypertensive ascites (sub-split by optional ascitic protein ≥ 2.5 cardiac/Budd–Chiari vs < 2.5 cirrhotic) and < 1.1 as non-portal, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0065 tag push hung up at the git proxy.
---
---
gen: wild-0066
date: 2026-12-06
model: claude-sonnet-4-6
idea: add pulmonary shunt fraction
outcome: accepted
metrics: lines=4020 dead=0
note: Added shunt_fraction() (Berggren Qs/Qt = (CcO2 − CaO2)/(CcO2 − CvO2) × 100) with UI card deriving CcO2 from the alveolar gas equation PAO2 and reusing arterial_oxygen_content for all three contents, grading < 5 normal, 5–10 mild, 10–20 moderate, 20–30 large, > 30 severe and flagging FiO2 < 1.0 as venous admixture, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0066 tag push hung up at the git proxy.
---
---
gen: wild-0067
date: 2026-12-07
model: claude-sonnet-4-6
idea: add lights criteria pleural
outcome: accepted
metrics: lines=4097 dead=0
note: Added lights_criteria() (exudate if fluid/serum protein > 0.5, fluid/serum LDH > 0.6, or fluid LDH > ⅔ × serum LDH ULN, default 222) returning both ratios and the verdict, with UI card flagging borderline exudates (protein ≤ 0.65, LDH ≤ 0.8) as possible diuresed HF transudates and refreshing the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0067 tag push hung up at the git proxy. 
---
---
gen: wild-0068
date: 2026-12-07
model: claude-sonnet-4-6
idea: add crrt effluent dose
outcome: accepted
metrics: lines=4168 dead=0
note: Added crrt_effluent_dose() (effluent / weight × Qp / (Qp + pre-filter replacement), Qp = Qb × 60 × (1 − Hct)) with UI card grading < 20 underdosed, 20–25 KDIGO target, 25–35 acceptable for downtime, > 35 high intensity (RENAL/ATN no benefit), plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0068 tag push hung up at the git proxy.
---
---
gen: wild-0069
date: 2026-12-07
model: claude-sonnet-4-6
idea: add fluid overload percent
outcome: accepted
metrics: lines=4227 dead=0
note: Added fluid_overload_percent() (Goldstein FO% = (cumulative in − out, L) / admission weight × 100) with UI card showing net balance and grading < 0 net removal, < 5 minimal, 5–10 moderate, ≥ 10 overload (mortality signal, consider de-resuscitation/RRT), ≥ 20 severe, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0069 tag push was rejected (403) by the git proxy.
---
---
gen: wild-0070
date: 2026-12-07
model: claude-sonnet-4-6
idea: add kdigo creatinine aki stage
outcome: accepted
metrics: lines=4289 dead=0
note: Added aki_creatinine_ratio() (current / baseline serum creatinine) with UI card staging KDIGO 1 (≥ 1.5× or rise ≥ 0.3 mg/dL), 2 (≥ 2×), 3 (≥ 3×, Cr ≥ 4.0 or on RRT) and reminding to stage on the worse of creatinine and urine output criteria, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0070 tag push hung up at the git proxy.
---
---
gen: wild-0071
date: 2026-12-08
model: claude-sonnet-4-6
idea: add arterial alveolar ratio
outcome: accepted
metrics: lines=4329 dead=0
note: Added arterial_alveolar_ratio() (a/A = PaO2 / PAO2 via the alveolar gas equation) shown on the A–a gradient card as an FiO2-independent companion, grading ≥ 0.75 normal, 0.35–0.75 impaired, < 0.35 severe/refractory, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0071 tag push hung up at the git proxy.
---
---
gen: wild-0072
date: 2026-12-08
model: claude-sonnet-4-6
idea: add pleural albumin gradient
outcome: accepted
metrics: lines=4370 dead=0
note: Added serum_effusion_albumin_gradient() (serum − pleural fluid albumin, g/dL) as optional inputs on the Light's criteria card, flagging > 1.2 as reclassifying a Light's exudate to a transudate (diuresed heart failure, Roth 1990) and ≤ 1.2 as a true exudate, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0072 tag push hung up at the git proxy.
---
---
gen: wild-0073
date: 2026-12-08
model: claude-sonnet-4-6
idea: add sodium correction rate
outcome: accepted
metrics: lines=4434 dead=0
note: Added sodium_correction_rate() ((current − initial Na) / hours × 24, mmol/L/24 h) with UI card flagging hyponatraemia rises > 8 as upper limit and > 10 as ODS-risk overcorrection, and hypernatraemia falls > 10 / > 12 as too rapid, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0073 tag push hung up at the git proxy.
---
---
gen: wild-0074
date: 2026-12-08
model: claude-sonnet-4-6
idea: add urea reduction ratio
outcome: accepted
metrics: lines=4489 dead=0
note: Added urea_reduction_ratio() ((pre − post BUN) / pre × 100) with UI card grading < 60 inadequate, 60–65 below KDOQI minimum, ≥ 65 adequate (≈ Kt/V 1.2) and a post-sample recirculation caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0074 tag push hung up at the git proxy.
---
---
gen: wild-0075
date: 2026-12-09
model: claude-sonnet-4-6
idea: add daugirdas kt v
outcome: accepted
metrics: lines=4548 dead=0
note: Added daugirdas_kt_v() (second-generation single-pool Kt/V = −ln(R − 0.008 × t) + (4 − 3.5R) × UF / W) as optional session-time / UF / post-weight inputs on the URR card, grading < 1.0 inadequate, 1.0–1.2 below KDOQI minimum, 1.2–1.4 meets minimum, ≥ 1.4 at target, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions).
---
---
gen: wild-0076
date: 2026-12-09
model: claude-sonnet-4-6
idea: add target respiratory rate
outcome: accepted
metrics: lines=4604 dead=0
note: Added target_respiratory_rate() (new RR = current RR × current PaCO2 / target PaCO2, assuming constant Vt, dead space and VCO2) with a ventilator UI card grading < 8 very low, 8–30 achievable, 30–35 auto-PEEP risk, > 35 consider permissive hypercapnia, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0076 tag push hung up at the git proxy.
---
---
gen: wild-0077
date: 2026-12-09
model: claude-sonnet-4-6
idea: add venous arterial co2 gap
outcome: accepted
metrics: lines=4655 dead=0
note: Added venous_arterial_co2_gap() (Pv-aCO2 = central venous PCO2 − PaCO2, mmHg) with a UI card beside the O2 extraction card grading < 0 implausible sampling, ≤ 6 adequate flow, > 6 inadequate cardiac output/tissue flow even with ScvO2 ≥ 70%, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0077 tag push hung up at the git proxy.
---
---
gen: wild-0078
date: 2026-12-09
model: claude-sonnet-4-6
idea: add meld na score
outcome: accepted
metrics: lines=4732 dead=0
note: Added meld_na() (UNOS 2016: MELD = 10 × (0.957 ln Cr + 0.378 ln bili + 1.120 ln INR + 0.643) with values < 1 floored, Cr capped at 4 or set to 4 on dialysis, then if > 11 MELD + 1.32(137 − Na) − 0.033·MELD·(137 − Na), Na bounded 125–137, capped at 40) with a UI card beside SAAG grading 90-day mortality bands and warning it is not for acute liver failure, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0078 tag push hung up at the git proxy.
---
---
gen: wild-0079
date: 2026-12-10
model: claude-sonnet-4-6
idea: add child pugh score
outcome: accepted
metrics: lines=4810 dead=0
note: Added child_pugh() (bilirubin < 2 / 2–3 / > 3 mg/dL, albumin > 3.5 / 2.8–3.5 / < 2.8 g/dL, INR < 1.7 / 1.7–2.3 / > 2.3, ascites and encephalopathy graded 0–2, each 1–3 points) with a UI card beside MELD-Na classifying A 5–6, B 7–9, C 10–15 with 1-year survival, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0079 tag push hung up at the git proxy.
---

---
gen: wild-0080
date: 2026-12-10
model: claude-sonnet-4-6
idea: add albi grade
outcome: accepted
metrics: lines=4862 dead=0
note: Added albi_score() (Johnson 2015 ALBI = 0.66 × log10(bilirubin µmol/L) − 0.085 × albumin g/L, inputs in mg/dL and g/dL converted ×17.1 and ×10) with a UI card beside Child-Pugh grading 1 ≤ −2.60, 2 ≤ −1.39, 3 > −1.39 as an objective alternative without subjective ascites/encephalopathy, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0080 tag push hung up at the git proxy.
---
---
gen: wild-0081
date: 2026-12-10
model: claude-sonnet-4-6
idea: add maddrey discriminant function
outcome: accepted
metrics: lines=4915 dead=0
note: Added maddrey_discriminant_function() (DF = 4.6 × (patient PT − control PT, s) + bilirubin mg/dL) with a UI card beside ALBI grading < 32 non-severe, ≥ 32 severe alcoholic hepatitis (consider prednisolone), ≥ 54 very severe, with a Lille day-7 reminder, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0081 tag push hung up at the git proxy.
---

---
gen: wild-0082
date: 2026-12-10
model: claude-sonnet-4-6
idea: add lille model
outcome: accepted
metrics: lines=4985 dead=0
note: Added lille_score() (Louvet 2007: R = 3.19 − 0.101·age + 0.147·albumin g/L + 0.0165·Δbilirubin µmol/L − 0.206·[Cr > 1.3] − 0.0065·day-0 bilirubin µmol/L − 0.0096·PT s; Lille = e^−R / (1 + e^−R)) with a UI card beside Maddrey grading < 0.16 complete, 0.16–0.45 partial, ≥ 0.45 non-responder (consider stopping steroids), plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0082 tag push hung up at the git proxy.

---
---
gen: wild-0083
date: 2026-12-11
model: claude-sonnet-4-6
idea: add qsofa score
outcome: accepted
metrics: lines=5046 dead=0
note: Added qsofa_score() (Sepsis-3 2016: 1 point each for RR ≥ 22/min, SBP ≤ 100 mmHg, altered mentation GCS < 15; 0–3) with a UI card after Shock Index grading ≥ 2 high risk (assess full SOFA), 1 reassess, 0 negative but insensitive, and a reminder not to delay antibiotics for a low score, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0083 tag push hung up at the git proxy.
---
---
gen: wild-0084
date: 2026-12-11
model: claude-sonnet-4-6
idea: add glasgow coma scale
outcome: accepted
metrics: lines=5123 dead=0
note: Added glasgow_coma_scale() (Teasdale & Jennett: eye 1–4 + verbal 1–5 + motor 1–6, integer-validated, total 3–15) with a UI card beside qSOFA using descriptor dropdowns, showing the E/V/M breakdown and grading 15 normal, 13–14 mild, 9–12 moderate, ≤ 8 severe (consider airway protection) with an intubated "VT" caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0084 tag push hung up at the git proxy.
---
---
gen: wild-0085
date: 2026-12-11
model: claude-sonnet-4-6
idea: add sofa score
outcome: accepted
metrics: lines=5243 dead=0
note: Added sofa_score() (Vincent 1996: respiration P/F with 3–4 only on respiratory support, platelets, bilirubin, cardiovascular MAP < 70 or vasopressor tiers, GCS, renal creatinine or urine output < 500/< 200 mL/day; returns total 0–24 and the six organ subscores) with a UI card before GCS showing the per-organ breakdown, mortality bands and the Sepsis-3 acute rise ≥ 2 reminder, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0085 tag push hung up at the git proxy.
---
---
gen: wild-0086
date: 2026-12-11
model: claude-sonnet-4-6
idea: add curb-65 score
outcome: accepted
metrics: lines=5313 dead=0
note: Added curb65_score() (Lim 2003: 1 point each for confusion, BUN > 19 mg/dL, RR ≥ 30, SBP < 90 or DBP ≤ 60, age ≥ 65; 0–5) with a UI card after qSOFA grading 0–1 low (outpatient), 2 intermediate (consider admission), 3 severe, 4–5 consider ICU and a CAP-only caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0086 tag push hung up at the git proxy.
---
---
gen: wild-0087
date: 2026-12-12
model: claude-sonnet-4-6
idea: add spesi score
outcome: accepted
metrics: lines=5388 dead=0
note: Added spesi_score() (Jiménez 2010 simplified PESI: 1 point each for age > 80, cancer, chronic heart failure or lung disease, HR ≥ 110, SBP < 100, SpO2 < 90%; 0–6) with a UI card after CURB-65 grading 0 low risk (~1% 30-day mortality, consider early discharge) and ≥ 1 not low risk (~10.9%), with a confirmed-PE / ESC 2019 RV-imaging and troponin caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0087 tag push hung up at the git proxy.
---
---
gen: wild-0088
date: 2026-12-12
model: claude-sonnet-4-6
idea: add wells pe score
outcome: accepted
metrics: lines=5484 dead=0
note: Added wells_pe_score() (Wells 2000: DVT signs 3, PE most likely 3, HR > 100 1.5, immobilisation ≥ 3 d / surgery ≤ 4 wk 1.5, previous DVT/PE 1.5, haemoptysis 1, malignancy 1; 0–12.5) with a UI card before sPESI grading < 2 low, 2–4 moderate/PE unlikely (D-dimer), 4.5–6 moderate/PE likely and > 6 high (CTPA), plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0088 tag push hung up at the git proxy.
---
---
gen: wild-0089
date: 2026-12-12
model: claude-sonnet-4-6
idea: add perc rule
outcome: accepted
metrics: lines=5580 dead=0
note: Added perc_rule() (Kline PE Rule-out Criteria: 1 each for age ≥ 50, HR ≥ 100, SpO2 < 95%, haemoptysis, oestrogen use, previous DVT/PE, unilateral leg swelling, surgery/trauma ≤ 4 wk; 0–8) with a UI card after Wells grading 0 PERC negative (PE excluded without D-dimer if gestalt probability < 15%) and ≥ 1 positive (obtain D-dimer), with a not-for-inpatient/ICU caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0089 tag push hung up at the git proxy.
---
---
gen: wild-0090
date: 2026-12-12
model: claude-sonnet-4-6
idea: add revised geneva score
outcome: accepted
metrics: lines=5682 dead=0
note: Added geneva_score() (Klok 2008 simplified revised Geneva: 1 each for age > 65, previous DVT/PE, surgery/fracture ≤ 1 month, active malignancy, unilateral leg pain, haemoptysis, deep-vein palpation pain with unilateral oedema; HR 75–94 1, ≥ 95 2; 0–9) with a UI card after PERC grading 0–1 low, 2–4 intermediate, ≥ 5 high and two-tier ≤ 2 PE unlikely (D-dimer) / ≥ 3 likely (CTPA) as a gestalt-free alternative to Wells, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0090 tag push hung up at the git proxy.
---

---
gen: wild-0091
date: 2026-12-13
model: claude-sonnet-4-6
idea: add 4ts hit score
outcome: accepted
metrics: lines=5766 dead=0
note: Added four_ts_score() (Warkentin/Lo 2006 heparin-induced thrombocytopenia pre-test probability: thrombocytopenia, timing, thrombosis/sequelae and other causes each graded 0–2, integer-validated; 0–8) with a UI card after sPESI using descriptor dropdowns and grading 0–3 low (NPV > 99%), 4–5 intermediate, 6–8 high (stop heparin, non-heparin anticoagulant, PF4 testing) with a no-platelets/no-warfarin caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0091 tag push hung up at the git proxy.
---
---
gen: wild-0092
date: 2026-12-13
model: claude-sonnet-4-6
idea: add isth dic score
outcome: accepted
metrics: lines=5839 dead=0
note: Added isth_dic_score() (Taylor 2001 ISTH overt DIC: platelets > 100 0 / 50–100 1 / < 50 2, fibrin marker 0/2/3, PT prolongation < 3 s 0 / 3–6 s 1 / > 6 s 2, fibrinogen < 1 g/L 1; 0–8) with a UI card after 4Ts grading ≥ 5 compatible with overt DIC (repeat daily) and < 5 non-overt (repeat in 1–2 days) with an underlying-cause caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0092 tag push hung up at the git proxy.
---
---
gen: wild-0093
date: 2026-12-13
model: claude-sonnet-4-6
idea: add sic score
outcome: accepted
metrics: lines=5906 dead=0
note: Added sic_score() (Iba 2017 sepsis-induced coagulopathy: platelets ≥ 150 0 / 100–149 1 / < 100 2, PT-INR ≤ 1.2 0 / ≤ 1.4 1 / > 1.4 2, four-item SOFA (resp + CV + hepatic + renal) capped at 2; 0–6) with a UI card after ISTH DIC grading ≥ 4 with platelet + INR points > 2 as SIC (assess for overt DIC), plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0093 tag push hung up at the git proxy.
---
---
gen: wild-0094
date: 2026-12-13
model: claude-sonnet-4-6
idea: add cha2ds2-vasc score
outcome: accepted
metrics: lines=5973 dead=0
note: Added cha2ds2_vasc() (Lip 2010: CHF 1, hypertension 1, age ≥ 75 2 / 65–74 1, diabetes 1, prior stroke/TIA/thromboembolism 2, vascular disease 1, female sex 1; 0–9) with a checkbox UI card after SIC grading by sex-adjusted ESC 2020 thresholds (0 low/no antithrombotic, 1 consider OAC, ≥ 2 OAC recommended) with a non-valvular-AF / HAS-BLED / transient ICU-AF caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0094 tag push hung up at the git proxy.
---
---
gen: wild-0095
date: 2026-12-14
model: claude-sonnet-4-6
idea: add has-bled score
outcome: accepted
metrics: lines=6039 dead=0
note: Added has_bled() (Pisters 2010: 1 point each for uncontrolled hypertension, abnormal renal function, abnormal liver function, stroke, bleeding history/predisposition, labile INR, age > 65, antiplatelet/NSAID drugs, alcohol ≥ 8 drinks/week; 0–9) with a checkbox UI card after CHA₂DS₂-VASc grading 0–1 low, 2 moderate, ≥ 3 high bleeding risk with a "flag modifiable risks, not a reason to withhold OAC" caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0095 tag push hung up at the git proxy.
---
---
gen: wild-0096
date: 2026-12-14
model: claude-sonnet-4-6
idea: add news2 score
outcome: accepted
metrics: lines=6120 dead=0
note: Added news2_score() (RCP 2017 NEWS2, SpO2 scale 1: RR, SpO2, supplemental O2 2, SBP, pulse, new confusion/VPU 3, temperature; 0–20, returning the total and whether any single parameter scores 3) with a UI card before CURB-65 grading 0–4 low (single 3 → urgent ward review), 5–6 medium (urgent review), ≥ 7 high (emergency critical-care assessment) with a scale-2 hypercapnic caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0096 tag push hung up at the git proxy.
---

---
gen: wild-0097
date: 2026-12-14
model: claude-sonnet-4-6
idea: add wells dvt score
outcome: accepted
metrics: lines=6184 dead=0
note: Added wells_dvt_score() (Wells 1997/2003: 1 point each for active cancer, paralysis/cast, bedridden ≥ 3 d or surgery ≤ 12 wk, deep-vein tenderness, entire leg swollen, calf swelling > 3 cm, pitting oedema, collateral superficial veins, previous DVT; −2 if an alternative diagnosis is as likely; −2 to 9) with a checkbox UI card after Wells PE grading ≤ 0 low, 1 moderate/DVT unlikely (D-dimer), 2 moderate/DVT likely and ≥ 3 high (compression ultrasound) with an outpatient-only/ICU D-dimer caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0097 tag push hung up at the git proxy.
---
---
gen: wild-0098
date: 2026-12-14
model: claude-sonnet-4-6
idea: add bisap score
outcome: accepted
metrics: lines=6247 dead=0
note: Added bisap_score() (Wu 2008 acute pancreatitis: 1 point each for BUN > 25 mg/dL, impaired mental status, SIRS ≥ 2 criteria, age > 60, pleural effusion; 0–5) with a checkbox UI card after Lille grading 0–1 low, 2 intermediate, ≥ 3 high risk with in-hospital mortality per point (0.1–9.5%) and a 24 h / revised Atlanta caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0098 tag push hung up at the git proxy.
---
---
gen: wild-0099
date: 2026-12-15
model: claude-sonnet-4-6
idea: add glasgow-blatchford score
outcome: accepted
metrics: lines=6337 dead=0
note: Added glasgow_blatchford_score() (Blatchford 2000 upper GI bleeding, BUN mg/dL 18.2–22.3 2 / 22.4–27.9 3 / 28–70 4 / > 70 6, sex-specific Hb g/dL men 12–12.9 1 / 10–11.9 3 / < 10 6 and women 10–11.9 1 / < 10 6, SBP 100–109 1 / 90–99 2 / < 90 3, HR ≥ 100 1, melaena 1, syncope 2, hepatic disease 2, cardiac failure 2; 0–23) with a UI card after BISAP grading ≤ 1 very low risk (consider outpatient), 2–6 admit, ≥ 7 high risk (urgent endoscopy) with a pre-endoscopy triage caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0099 tag push hung up at the git proxy.
---
---
gen: wild-0100
date: 2026-12-15
model: claude-sonnet-4-6
idea: add aims65 score
outcome: accepted
metrics: lines=6401 dead=0
note: Added aims65_score() (Saltzman 2011 upper GI bleeding: 1 point each for albumin < 3.0 g/dL, INR > 1.5, altered mental status, SBP ≤ 90 mmHg, age ≥ 65; 0–5) with a UI card after Glasgow-Blatchford grading 0–1 low, 2 high, ≥ 3 high risk with in-hospital mortality per point (0.3–24.5%) and a "mortality not intervention, pair with GBS" caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0100 tag push hung up at the git proxy.
---
---
gen: wild-0101
date: 2026-12-15
model: claude-sonnet-4-6
idea: add clinical rockall score
outcome: accepted
metrics: lines=6475 dead=0
note: Added clinical_rockall_score() (Rockall 1996 pre-endoscopy: age < 60 0 / 60–79 1 / ≥ 80 2, shock HR ≥ 100 with SBP ≥ 100 1 / SBP < 100 2, comorbidity 0 none / 2 cardiac failure, IHD or major / 3 renal or liver failure or disseminated malignancy; 0–7) with a UI card after AIMS65 using a comorbidity dropdown, grading 0 low risk, 1–4 not low risk, ≥ 5 high risk with a "complete the full Rockall after endoscopy" caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0101 tag push hung up at the git proxy.
---
---
gen: wild-0102
date: 2026-12-15
model: claude-sonnet-4-6
idea: add full rockall score
outcome: accepted
metrics: lines=6562 dead=0
note: Added full_rockall_score() (Rockall 1996 post-endoscopy: clinical Rockall 0–7 reused from clinical_rockall_score() + endoscopic diagnosis Mallory-Weiss/no lesion 0 / other 1 / upper GI malignancy 2 + major stigmata of recent haemorrhage 0 / 2; 0–11, integer-validated) with a UI card after clinical Rockall using descriptor dropdowns, grading ≤ 2 low (rebleed ≈ 4%, mortality ≈ 0.1%), 3–7 intermediate, ≥ 8 high (mortality ≈ 40%) with a "mortality not rebleeding, use GBS for triage" caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions) and the branch push again needed the repo re-added to session sources.
---
---
gen: wild-0103
date: 2026-12-16
model: claude-sonnet-4-6
idea: add ranson criteria
outcome: accepted
metrics: lines=6651 dead=0
note: Added ranson_score() (Ranson 1974 non-gallstone acute pancreatitis: admission age > 55, WBC > 16, glucose > 200 mg/dL, LDH > 350, AST > 250; 48 h Hct fall > 10 points, BUN rise > 5 mg/dL, Ca < 8 mg/dL, PaO2 < 60, base deficit > 4, fluid sequestration > 6 L; 1 point each, 0–11) with a UI card after BISAP grading 0–2 mild (≈ 0–3%), 3–4 severe (≈ 15%), 5–6 severe (≈ 40%), ≥ 7 very severe with a 48 h data / use-BISAP-for-early-triage caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0103 tag push hung up at the git proxy.
---
---
gen: wild-0104
date: 2026-12-16
model: claude-sonnet-4-6
idea: add hacor score
outcome: accepted
metrics: lines=6727 dead=0
note: Added hacor_score() (Duan 2017 NIV failure in hypoxaemic respiratory failure: HR ≥ 121 1, pH ≥ 7.35 0 / 7.30–7.34 2 / 7.25–7.29 3 / < 7.25 4, GCS 15 0 / 13–14 2 / 11–12 5 / ≤ 10 10, P/F ≥ 201 0 / 176–200 2 / 151–175 3 / 126–150 4 / 101–125 5 / ≤ 100 6, RR ≤ 30 0 / 31–35 1 / 36–40 2 / 41–45 3 / ≥ 46 4; 0–25, GCS integer-validated, FiO2 0.21–1.0) with a UI card after ROX grading ≤ 5 low and > 5 high risk of NIV failure (consider early intubation) with a 1-hour-of-NIV caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0104 tag push hung up at the git proxy.
---
---
gen: wild-0105
date: 2026-12-16
model: claude-sonnet-4-6
idea: add padua prediction score
outcome: accepted
metrics: lines=6801 dead=0
note: Added padua_score() (Barbar 2010 VTE risk in hospitalised medical patients: active cancer 3, previous VTE 3, reduced mobility ≥ 3 d 3, thrombophilia 3, trauma/surgery ≤ 1 month 2, age ≥ 70 1, heart/respiratory failure 1, acute MI/ischaemic stroke 1, acute infection/rheumatologic disorder 1, BMI ≥ 30 1, hormonal treatment 1; 0–20) with a checkbox UI card after HAS-BLED grading ≥ 4 high risk (≈ 11% VTE, prophylaxis recommended) and < 4 low (≈ 0.3%) with a medical-not-surgical / weigh-bleeding-risk caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0105 tag push hung up at the git proxy.
---
---
gen: wild-0106
date: 2026-12-16
model: claude-sonnet-4-6
idea: add sirs criteria
outcome: accepted
metrics: lines=6882 dead=0
note: Added sirs_criteria() (ACCP/SCCM 1992: 1 point each for T > 38 or < 36 °C, HR > 90, RR > 20 or PaCO2 < 32 mmHg (optional), WBC > 12 or < 4 ×10⁹/L or > 10% bands (optional); 0–4) with a UI card after qSOFA grading ≥ 2 SIRS present (assess for sepsis/SOFA) and < 2 absent, with a Sepsis-1-superseded / non-specific caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0106 tag push hung up at the git proxy.
---
---
gen: wild-0107
date: 2026-12-17
model: claude-sonnet-4-6
idea: add cpis score
outcome: accepted
metrics: lines=6970 dead=0
note: Added cpis_score() (Pugin 1991 modified Clinical Pulmonary Infection Score for VAP: temperature 36.5–38.4 0 / 38.5–38.9 1 / ≥ 39 or ≤ 36 2, WBC < 4 or > 11 1 (+1 bands ≥ 50%), secretions 0–2, P/F ≤ 240 without ARDS 2, CXR 0 none / 1 diffuse / 2 localised, culture 0–2; 0–12, grades integer-validated) with a UI card after SIRS grading > 6 suggests VAP and ≤ 6 VAP less likely (reassess at 72 h), plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0107 tag push hung up at the git proxy.
---
---
gen: wild-0108
date: 2026-12-17
model: claude-sonnet-4-6
idea: add murray lung injury score
outcome: accepted
metrics: lines=7050 dead=0
note: Added murray_lis() (Murray 1988: mean of CXR consolidation quadrants 0–4, P/F ≥ 300 0 / 225–299 1 / 175–224 2 / 100–174 3 / < 100 4, PEEP ≤ 5 0 / 6–8 1 / 9–11 2 / 12–14 3 / ≥ 15 4 and optional static compliance ≥ 80 0 / 60–79 1 / 40–59 2 / 20–39 3 / ≤ 19 4; 0–4, quadrants integer-validated) with a UI card after HACOR grading 0 none, 0.1–2.5 mild-moderate, > 2.5 severe lung injury with a pre-Berlin / LIS > 3 ECMO-referral caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0108 tag push hung up at the git proxy.
---
---
gen: wild-0109
date: 2026-12-17
model: claude-sonnet-4-6
idea: add four score
outcome: accepted
metrics: lines=7143 dead=0
note: Added four_score() (Wijdicks 2005 Full Outline of UnResponsiveness: eye, motor, brainstem reflexes and respiration each integer-validated 0–4; 0–16) with a descriptor-dropdown UI card after GCS grading 16 fully responsive, 13–15 mild, 8–12 moderate, 1–7 severe and 0 evaluate for brain death, with a testable-when-intubated caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0109 tag push hung up at the git proxy.
---
---
gen: wild-0110
date: 2026-12-17
model: claude-sonnet-4-6
idea: add mnutric score
outcome: accepted
metrics: lines=7213 dead=0
note: Added nutric_score() (Heyland 2011 / Rahman 2016 modified NUTRIC without IL-6: age < 50 0 / 50–74 1 / ≥ 75 2, APACHE II < 15 0 / 15–19 1 / 20–27 2 / ≥ 28 3, SOFA < 6 0 / 6–9 1 / ≥ 10 2, comorbidities ≥ 2 1, ≥ 1 hospital day before ICU 1; 0–9, comorbidities integer-validated) with a UI card after SOFA grading 5–9 high nutrition risk (benefits from adequate protein/energy) and 0–4 low with a ventilated-ICU / not-a-nutritional-assessment caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0110 tag push hung up at the git proxy.
---
---
gen: wild-0111
date: 2026-12-18
model: claude-sonnet-4-6
idea: add ich score
outcome: accepted
metrics: lines=7279 dead=0
note: Added ich_score() (Hemphill 2001 spontaneous intracerebral haemorrhage: GCS 13–15 0 / 5–12 1 / 3–4 2, volume ≥ 30 mL (ABC/2) 1, intraventricular extension 1, infratentorial origin 1, age ≥ 80 1; 0–6, GCS integer-validated 3–15) with a UI card after FOUR grading 30-day mortality 0%, 13%, 26%, 72%, 97%, 100% with a presentation-GCS / self-fulfilling-DNR caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0111 tag push hung up at the git proxy.
---
---
gen: wild-0112
date: 2026-12-18
model: claude-sonnet-4-6
idea: add wfns sah grade
outcome: accepted
metrics: lines=7338 dead=0
note: Added wfns_grade() (Drake 1988 WFNS subarachnoid haemorrhage grade: GCS 15 → I, 13–14 without focal motor deficit → II / with deficit → III, 7–12 → IV, 3–6 → V; GCS integer-validated 3–15) with a UI card after ICH Score grading I–III good-grade and IV–V poor-grade SAH with a grade-after-resuscitation / aneurysmal-only caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0112 tag push hung up at the git proxy.
---
---
gen: wild-0113
date: 2026-12-18
model: claude-sonnet-4-6
idea: add modified fisher scale
outcome: accepted
metrics: lines=7398 dead=0
note: Added modified_fisher_grade() (Frontera 2006 CT grade for aneurysmal SAH: 0 no SAH/IVH, 1 thin SAH, 2 thin SAH + IVH, 3 thick SAH, 4 thick SAH + IVH; thick-without-SAH rejected) with a dropdown UI card after WFNS grading symptomatic vasospasm risk ≈ 0%, 24%, 33%, 33%, 40% with an initial-CT / day 3–14 caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0113 tag push hung up at the git proxy.
---
---
gen: wild-0114
date: 2026-12-18
model: claude-sonnet-4-6
idea: add hunt hess grade
outcome: accepted
metrics: lines=7460 dead=0
note: Added hunt_hess_grade() (Hunt 1968 SAH clinical grade: minimal headache I, moderate–severe headache / nuchal rigidity II, drowsy / confused / mild focal deficit III, stupor / hemiparesis IV, deep coma / moribund V; serious systemic disease or severe angiographic vasospasm adds one grade, capped at V; unknown level rejected) with a descriptor-dropdown UI card between WFNS and modified Fisher grading historical mortality ≈ 11%, 26%, 37%, 71%, 100% with a subjective-descriptor / report-with-WFNS caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0114 tag push hung up at the git proxy.
---
---
gen: wild-0115
date: 2026-12-19
model: claude-sonnet-4-6
idea: add gcs pupils score
outcome: accepted
metrics: lines=7522 dead=0
note: Added gcs_pupils_score() (Brennan 2018 GCS-P = GCS 3–15 minus pupil reactivity score 0 both react / 1 one unreactive / 2 both unreactive; 1–15, GCS integer-validated) with a dropdown UI card after FOUR grading 1–2 extended low range (very poor TBI prognosis), 3–8 severe, 9–12 moderate, 13–15 mild with a drug/ocular-cause pupil caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0115 tag push hung up at the git proxy.
---
---
gen: wild-0116
date: 2026-12-19
model: claude-sonnet-4-6
idea: add cam-icu delirium
outcome: accepted
metrics: lines=7591 dead=0
note: Added cam_icu() (Ely 2001 CAM-ICU: delirium if Feature 1 acute change/fluctuating course AND Feature 2 inattention > 2 errors on the 10-letter SAVEAHAART test AND either Feature 3 RASS ≠ 0 or Feature 4 > 1 error on 4 questions + command; errors and RASS integer-validated, RASS −4/−5 rejected as not assessable) with a UI card after GCS-Pupils reporting positive/negative with a look-for-causes / screen-every-shift caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0116 tag push hung up at the git proxy.
---
---
gen: wild-0117
date: 2026-12-19
model: claude-sonnet-4-6
idea: add abc massive transfusion score
outcome: accepted
metrics: lines=7650 dead=0
note: Added abc_score() (Nunez 2009 Assessment of Blood Consumption: 1 point each for penetrating mechanism, ED SBP ≤ 90 mmHg, ED HR ≥ 120 bpm, positive FAST; 0–4, negative vitals rejected) with a UI card after Shock Index grading ≥ 2 massive transfusion likely (consider MTP) and 0–1 unlikely with a first-ED-vitals / decision-aid caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0117 tag push hung up at the git proxy.
---
---
gen: wild-0118
date: 2026-12-19
model: claude-sonnet-4-6
idea: add revised trauma score
outcome: accepted
metrics: lines=7721 dead=0
note: Added revised_trauma_score() (Champion 1989 RTS = 0.9368 GCSc + 0.7326 SBPc + 0.2908 RRc, each coded 0–4: GCS 13–15 4 / 9–12 3 / 6–8 2 / 4–5 1 / 3 0, SBP > 89 4 / 76–89 3 / 50–75 2 / 1–49 1 / 0 0, RR 10–29 4 / > 29 3 / 6–9 2 / 1–5 1 / 0 0; 0–7.8408, GCS integer-validated 3–15) with a UI card after the ABC score grading < 4 severe (trauma-centre triage threshold), < 7.84 abnormal and 7.84 normal with a physiology-only / pair-with-ISS caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0118 tag push hung up at the git proxy.
---
---
gen: wild-0119
date: 2026-12-20
model: claude-sonnet-4-6
idea: add injury severity score
outcome: accepted
metrics: lines=7794 dead=0
note: Added injury_severity_score() (Baker 1974 ISS: highest AIS 0–6 in six body regions — head/neck, face, chest, abdomen/pelvic contents, extremities/pelvic girdle, external — sum of squares of the three highest, any AIS 6 sets 75; 0–75, AIS integer-validated) with a UI card after the Revised Trauma Score grading 0–8 minor, 9–15 moderate, > 15 major trauma, > 24 very severe and 75 maximal with an anatomical-only / one-injury-per-region / pair-with-RTS caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions) and the branch push again needed the repo re-added to session sources.
---
---
gen: wild-0120
date: 2026-12-20
model: claude-sonnet-4-6
idea: add triss survival probability
outcome: accepted
metrics: lines=7870 dead=0
note: Added triss_probability() (Boyd 1987 TRISS with MTOS coefficients revised Champion 1995: Ps = 1/(1+e^-b), b = b0 + b1·RTS + b2·ISS + b3·AgeIndex (age ≥ 55); blunt −0.4499/0.8085/−0.0835/−1.7430, penetrating −2.5355/0.9934/−0.0651/−1.1360, age < 15 uses blunt; RTS 0–7.8408, ISS integer 0–75) with a UI card after ISS grading Ps < 50% unexpected survival, 50–89% intermediate, ≥ 90% expected with an audit-not-triage caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0120 tag push hung up at the git proxy.
---
---
gen: wild-0121
date: 2026-12-20
model: claude-sonnet-4-6
idea: add mgap trauma score
outcome: accepted
metrics: lines=7941 dead=0
note: Added mgap_score() (Sartorius 2010 MGAP: GCS 3–15 points + blunt mechanism 4 / penetrating 0 + age < 60 5 + SBP > 120 5 / 60–120 3 / < 60 0; 3–29, GCS integer-validated) with a UI card after TRISS grading 3–17 high, 18–22 intermediate, 23–29 low risk of in-hospital death with a first-values / no-anatomical-scoring caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0121 tag push hung up at the git proxy.
---
---
gen: wild-0122
date: 2026-12-20
model: claude-sonnet-4-6
idea: add gap trauma score
outcome: accepted
metrics: lines=8005 dead=0
note: Added gap_score() (Kondo 2011 GAP = GCS 3–15 points + age < 60 3 + SBP > 120 6 / 60–120 4 / < 60 0; 3–24, GCS integer-validated) with a UI card after MGAP grading 3–10 severe (high risk of in-hospital death), 11–18 moderate and 19–24 low with a mechanism-free / mainly-blunt-registry caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0122 tag push hung up at the git proxy.
---
---
gen: wild-0123
date: 2026-12-21
model: claude-sonnet-4-6
idea: add glasgow imrie score
outcome: accepted
metrics: lines=8078 dead=0
note: Added glasgow_imrie_score() (Blamey 1984 modified Glasgow/Imrie acute pancreatitis, worst 48 h values, 1 point each: PaO2 < 60 mmHg, age > 55, WBC > 15, Ca < 8 mg/dL, BUN > 45 mg/dL, LDH > 600, albumin < 3.2 g/dL, glucose > 180 mg/dL; 0–8, negatives rejected) with a UI card after Ranson grading ≥ 3 severe and 0–2 mild with a gallstone/alcoholic-validated / pair-with-BISAP caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions) and the branch push again needed the repo re-added to session sources.
---
---
gen: wild-0124
date: 2026-12-21
model: claude-sonnet-4-6
idea: add balthazar ct severity index
outcome: accepted
metrics: lines=8156 dead=0
note: Added balthazar_ctsi() (Balthazar 1990 CT severity index for acute pancreatitis: CT grade A 0 / B 1 / C 2 / D 3 / E 4 plus necrosis none 0 / ≤ 30% 2 / > 30–50% 4 / > 50% 6; 0–10, grade and necrosis 0–100% validated) with a dropdown UI card after Glasgow-Imrie grading 0–3 mild, 4–6 moderate, 7–10 severe with mortality/complication rates and a CT-at-72–96 h / Atlanta-organ-failure caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0124 tag push hung up at the git proxy.
---
---
gen: wild-0125
date: 2026-12-21
model: claude-sonnet-4-6
idea: add modified ctsi
outcome: accepted
metrics: lines=8224 dead=0
note: Added modified_ctsi() (Mortele 2004 modified CT severity index for acute pancreatitis: inflammation normal 0 / intrinsic pancreatic abnormality ± peripancreatic stranding 2 / fluid collection or fat necrosis 4, necrosis none 0 / ≤ 30% 2 / > 30% 4, extrapancreatic complication 2; 0–10, inflammation points and necrosis 0–100% validated) with a dropdown UI card after Balthazar grading 0–2 mild, 4–6 moderate, 8–10 severe with an Atlanta-organ-failure caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0125 tag push hung up at the git proxy.
---
---
gen: wild-0126
date: 2026-12-21
model: claude-sonnet-4-6
idea: add harmless acute pancreatitis score
outcome: accepted
metrics: lines=8295 dead=0
note: Added haps_score() (Lankisch 2009 Harmless Acute Pancreatitis Score: harmless course predicted only if no rebound tenderness/guarding AND haematocrit < 43% men / < 39.6% women AND creatinine < 2 mg/dL; sex, haematocrit 0–100% and positive creatinine validated) with a UI card after modified CTSI reporting harmless (≈ 98% specificity) vs not harmless, with a rule-out-only / reassess-with-BISAP caveat, plus refreshed the stale footer; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0126 tag push hung up at the git proxy.
---

---
gen: wild-0127
date: 2026-12-22
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: accept decimal inputs
outcome: accepted
metrics: lines=8302 dead=0
note: Gave all 60 number inputs in app.py that lacked one an explicit step (any for 58 continuous fields such as weight, 1 for the HACOR GCS and Murray CXR quadrant counts) because browsers were rejecting decimals like 72.5 kg, with a test that every number input declares a step, plus refreshed the footer; no formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0127 tag push was refused with HTTP 403.
---

---
gen: wild-0128
date: 2026-12-22
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: anchor error messages to cards
outcome: accepted
metrics: lines=8307 dead=0
note: Gave all 123 card error messages in app.py the id their form posts to (/#card), because on invalid input the browser stayed at the top of the page and the error was off-screen, with a test that every form anchor has a matching error id, plus refreshed the footer; no formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0128 tag push failed.
---

---
gen: wild-0129
date: 2026-12-22
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: accept full precision inputs
outcome: accepted
metrics: lines=8316 dead=0
note: Changed the coarse steps (0.01, 0.1, 0.5, 10, and 1 on nine continuous fields) on 164 number inputs in app.py to any, because browsers were rejecting valid values such as creatinine 1.25 mg/dL on the CrCl card, with a test that only the 21 integer score inputs restrict their step, plus refreshed the footer; no formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0129 tag push was refused with HTTP 403.
---

---
gen: wild-0130
date: 2026-12-22
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: readable input error messages
outcome: accepted
metrics: lines=8351 dead=0
note: Routed all 124 card error handlers in app.py through a new _error_text() helper, because blank or non-numeric inputs showed raw Python errors such as "could not convert string to float: ''", with tests that every card handles a blank form readably and range errors still pass through, plus refreshed the footer; no formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0130 tag push was refused with HTTP 403.
---

---
gen: wild-0131
date: 2026-12-23
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: fix aki threshold rounding
outcome: accepted
metrics: lines=8359 dead=0
note: Rounded the creatinine rise in _aki_interp() in app.py because floating-point error made some exact 0.3 mg/dL rises (e.g. 0.9 to 1.2) report "No AKI" instead of KDIGO stage 1, with a test covering baselines 0.7 to 3.6, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0131 tag push was refused with HTTP 403.
---

---
gen: wild-0132
date: 2026-12-23
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: require cam-icu feature 4
outcome: accepted
metrics: lines=8377 dead=0
note: Made the CAM-ICU card in app.py ask for Feature 4 when Features 1 and 2 are present and RASS is 0, because a blank field was silently scored as 0 errors and reported "Negative — no delirium", with a test that blank stays allowed where it cannot change the result, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0132 tag push was refused with HTTP 403.
---

---
gen: wild-0133
date: 2026-12-23
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: fix aki stage 3 without rise
outcome: accepted
metrics: lines=8390 dead=0
note: Made _aki_interp() in app.py apply the creatinine ≥ 4.0 mg/dL stage 3 criterion only when creatinine has risen ≥ 0.3 mg/dL or ≥ 1.5× baseline, because stable chronic kidney disease (e.g. 4.2 to 4.2) was reported as KDIGO stage 3 AKI, with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: a grep of idea: lines also showed slugs older than the last 20 entries; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0133 tag push was refused with HTTP 403.
---

---
gen: wild-0134
date: 2026-12-23
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag negative aa gradient
outcome: accepted
metrics: lines=8407 dead=0
note: Made the A–a gradient card in app.py report a negative gradient as implausible and hide its a/A ratio, because PaO2 above alveolar PO2 (e.g. 150 mmHg with FiO2 entered as 0.21) was shown as "Normal", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0134 tag push was refused with HTTP 403.
---

---
gen: wild-0135
date: 2026-12-24
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: fix pf berlin boundaries
outcome: accepted
metrics: lines=8416 dead=0
note: Made _pf_interp() in app.py include the upper bound in each ARDS grade (severe ≤ 100, moderate ≤ 200, mild ≤ 300, per the Berlin definition), because P/F ratios of exactly 100, 200 and 300 (e.g. PaO2 60 on FiO2 0.6) were graded one step too mild and 300 as normal, with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0135 tag push was refused with HTTP 403.
---

---
gen: wild-0136
date: 2026-12-24
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: reject swapped blood pressures
outcome: accepted
metrics: lines=8437 dead=0
note: Made the MAP and CURB-65 cards in app.py refuse a systolic BP below the diastolic BP through a new _blood_pressure() helper, because swapped entries were scored silently (80/120 gave MAP 106.7 "Elevated" instead of 93.3, and a false CURB-65 hypotension point), with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0136 tag push was refused with HTTP 403.
---

---
gen: wild-0137
date: 2026-12-24
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag worsening dysnatraemia
outcome: accepted
metrics: lines=8450 dead=0
note: Made _nar_interp() in app.py warn when sodium falls from a low start or rises from a high start, because worsening hyponatraemia (e.g. 125 to 118 over 24 h) or hypernatraemia was shown in green as "within usual limits", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0137 tag push failed.
---

---
gen: wild-0138
date: 2026-12-24
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: grade lactate clearance by level
outcome: accepted
metrics: lines=8467 dead=0
note: Made _lc_interp() in app.py consider the repeat lactate as well as the percentage, because 10 to 8 mmol/L was shown in green as "adequate clearance" and 0.8 to 1.0 mmol/L in red as "rising lactate" (now a warning while the repeat is ≥ 4, and normal when it is ≤ 2), with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: ran git diff --stat on the uncommitted change; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0138 tag push was refused with HTTP 403.
---

---
gen: wild-0139
date: 2026-12-25
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: limit compensation formulas to scope
outcome: accepted
metrics: lines=8494 dead=0
note: Made the Winter's formula and metabolic alkalosis compensation cards in app.py say the formula does not apply when HCO3 is ≥ 22 or ≤ 26 mEq/L respectively, because a normal blood gas (HCO3 24, PaCO2 40) was reported as concomitant respiratory alkalosis by one card and respiratory acidosis by the other, with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0139 tag push was refused with HTTP 403.
---

---
gen: wild-0140
date: 2026-12-25
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag bradypnoea in rsbi
outcome: accepted
metrics: lines=8510 dead=0
note: Made _rsbi_interp() in app.py report a respiratory rate of 0 as no spontaneous breaths and a rate below 8 as bradypnoea, because apnoea (index 0) and RR 4 with Vt 500 mL (index 8) were shown in green as "favourable for extubation", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: a grep of idea: lines also showed slugs older than the last 20 entries; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0140 tag push was refused with HTTP 403.
---

---
gen: wild-0141
date: 2026-12-25
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: do not grade invalid ttkg
outcome: accepted
metrics: lines=8526 dead=0
note: Made _ttkg_interp() in app.py return a "not valid" warning when urine osmolality is at or below plasma osmolality, because the formula does not hold in dilute urine yet results were still graded (e.g. K 6.0, U_osm 150 was shown in green as "appropriate renal K⁺ excretion"), with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0141 tag push failed.
---

---
gen: wild-0142
date: 2026-12-25
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag infusates that worsen sodium
outcome: accepted
metrics: lines=8546 dead=0
note: Made _am_interp() in app.py warn when the chosen infusate would lower an already low sodium or raise an already high one, because 0.45% saline at Na 120 (−1.0 mEq/L per litre) and 0.9% saline at Na 150 (+0.1) were shown in green, with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0142 tag push was refused with HTTP 403.
---

---
gen: wild-0143
date: 2026-12-26
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: stage oliguria by duration
outcome: accepted
metrics: lines=8566 dead=0
note: Made _uo_interp() in app.py use the collection period to pick the KDIGO stage, because 0.4 mL/kg/h over 14 h (stage 2) was shown as the same warning as over 2 h (too short to stage), with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: ran git diff --stat on calculator.py after the commit; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0143 tag push was refused with HTTP 403.
---

---
gen: wild-0144
date: 2026-12-26
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag implausible negative osmolar gap
outcome: accepted
metrics: lines=8578 dead=0
note: Made _og_interp() in app.py report an osmolar gap below −14 as implausible, because a measured osmolality far below the calculated one (e.g. 240 vs 290, gap −50) was shown in green as "Normal", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0144 tag push was refused with HTTP 403.
---

---
gen: wild-0145
date: 2026-12-26
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag opposite dysnatraemia in deficit cards
outcome: accepted
metrics: lines=8595 dead=0
note: Made _fwd_interp() and _nad_interp() in app.py flag hyponatraemia on the free water deficit card and hypernatraemia on the sodium deficit card, because Na 110 was shown in green as "No free water deficit" and Na 165 in green as "No sodium deficit", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0145 tag push was refused with HTTP 403.
---

---
gen: wild-0146
date: 2026-12-26
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag short qtc
outcome: accepted
metrics: lines=8609 dead=0
note: Made _qtc_interp() in app.py warn when the Bazett QTc is below 350 ms, because a short QTc (e.g. QT 280 at HR 60) was shown in green as "normal", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0146 tag push was refused with HTTP 403.
---

---
gen: wild-0147
date: 2026-12-27
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: limit delta ratio to acidosis
outcome: accepted
metrics: lines=8627 dead=0
note: Made _dr_interp() in app.py decline to grade the delta ratio when HCO3 is ≥ 22 and the anion gap is ≤ 16, because near-normal results were graded as disorders (Na 140, HCO3 23: Cl 105 gave "hyperchloraemic acidosis" and Cl 102 gave "metabolic alkalosis" in red), with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0147 tag push was refused with HTTP 403.
---

---
gen: wild-0148
date: 2026-12-27
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag bradypnoea in rox index
outcome: accepted
metrics: lines=8643 dead=0
note: Made _rox_interp() in app.py flag a respiratory rate below 8 as bradypnoea, because few breaths raise the index and RR 4 (ROX 28.75) was shown in green as "low risk of HFNC failure", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviations: a grep of idea: lines also showed slugs older than the last 20 entries, and app.py, calculator.py and test_calculator.py were read in part, not in full; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0148 tag push was refused with HTTP 403.
---

---
gen: wild-0149
date: 2026-12-27
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag high plateau pressure
outcome: accepted
metrics: lines=8657 dead=0
note: Made _dp_interp() in app.py warn when plateau pressure is above 30 cmH2O despite a driving pressure below 15, because Pplat 35 with PEEP 22 (difference 13) was shown in green as "within lung-protective target", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0149 tag push was refused with HTTP 403.
---

---
gen: wild-0150
date: 2026-12-27
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag pulmonary hypertension with normal pvr
outcome: accepted
metrics: lines=8673 dead=0
note: Made _pvr_interp() in app.py warn when mean PA pressure is above 20 mmHg despite a resistance of 2 WU or less, because mPAP 40 with PAWP 35 (PVR 1.0) was shown in green as "normal" (now isolated post-capillary PH, or unclassified PH when PAWP is ≤ 15), with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0150 tag push was refused with HTTP 403.
---

---
gen: wild-0151
date: 2026-12-28
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypotension in shock index
outcome: accepted
metrics: lines=8689 dead=0
note: Made _si_interp() in app.py flag a systolic BP below 90 mmHg when the index is 1.0 or less, because hypotension without tachycardia (e.g. HR 40 with SBP 70, index 0.57) was shown in green as "Normal", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: a grep of idea: lines also showed slugs older than the last 20 entries; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0151 tag push was refused with HTTP 403.
---

---
gen: wild-0152
date: 2026-12-28
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypotension with normal svr
outcome: accepted
metrics: lines=8702 dead=0
note: Made _svr_interp() in app.py flag a MAP below 65 mmHg when the resistance is within 800–1200 dyn·s/cm⁵, because MAP 50 with CVP 10 and CO 4 (SVR 800) was shown in green as "normal", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviations: a grep of idea: lines also showed slugs older than the last 20 entries, and app.py, calculator.py and test_calculator.py were read in part, not in full; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before cloning, and the gen-wild-0152 tag push was refused with HTTP 403.
---

---
gen: wild-0153
date: 2026-12-28
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with normal o2er
outcome: accepted
metrics: lines=8718 dead=0
note: Made _o2er_interp() in app.py warn when SaO2 is below 90% although the extraction ratio is 20–30%, because SaO2 70 with SvO2 52 (25.7%) was shown in green as "normal O₂ extraction", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0153 tag push was refused with HTTP 403.
---

---
gen: wild-0154
date: 2026-12-28
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypotension with adequate cpo
outcome: accepted
metrics: lines=8733 dead=0
note: Made _cpo_interp() in app.py flag a MAP below 65 mmHg when cardiac power is 0.8 W or more, because MAP 50 with CO 8 (0.89 W) was shown in green as "adequate cardiac power", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0154 tag push was refused with HTTP 403.
---

---
gen: wild-0155
date: 2026-12-29
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag low output with normal stroke volume
outcome: accepted
metrics: lines=8749 dead=0
note: Made _sv_interp() in app.py warn when cardiac output is below 4 L/min although stroke volume is 60–100 mL, because CO 2.5 at HR 30 (83.3 mL) was shown in green as "normal stroke volume", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before cloning, and the gen-wild-0155 tag push was refused with HTTP 403.
---

---
gen: wild-0156
date: 2026-12-29
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag severe hypoxaemia in oxygenation index
outcome: accepted
metrics: lines=8765 dead=0
note: Made _oi_interp() in app.py flag a P/F ratio of 100 or less when the index is below 15, because PaO2 50 on FiO2 1.0 with mean airway pressure 5 (OI 10) was shown in green as "mild hypoxaemia", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0156 tag push was refused with HTTP 403.
---

---
gen: wild-0157
date: 2026-12-29
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with normal sf ratio
outcome: accepted
metrics: lines=8780 dead=0
note: Made _sf_interp() in app.py warn when SpO2 is below 90% although the S/F ratio is above 315, because SpO2 80 on room air (S/F 381) was shown in green as "≈ P/F > 300", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0157 tag push was refused with HTTP 403.
---

---
gen: wild-0158
date: 2026-12-29
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with normal aa gradient
outcome: accepted
metrics: lines=8798 dead=0
note: Made _aa_interp() in app.py flag a PaO2 below 60 mmHg when the A–a gradient is within the expected range, because PaO2 50 with PaCO2 75 on room air (gradient 6.0) was shown in green as "Normal" (now hypoventilation, or an FiO2 check when PaCO2 is ≤ 45), with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: app.py, calculator.py and test_calculator.py were read in part, not in full; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0158 tag push was refused with HTTP 403.
---

---
gen: wild-0159
date: 2026-12-30
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with low osi
outcome: accepted
metrics: lines=8813 dead=0
note: Made _osi_interp() in app.py warn when SpO2 is below 90% although the index is below 5, because SpO2 75 on FiO2 0.6 with mean airway pressure 6 (OSI 4.8) was shown in green as "below PARDS threshold", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: a grep of idea: lines also showed slugs older than the last 20 entries; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0159 tag push was refused with HTTP 403.
---

---
gen: wild-0160
date: 2026-12-30
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with normal do2
outcome: accepted
metrics: lines=8826 dead=0
note: Made _do2_interp() in app.py warn when SaO2 is below 90% although oxygen delivery is 900 mL/min or more, because SaO2 70 with Hb 12 and CO 8 (912 mL/min) was shown in green as "normal resting O₂ delivery", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0160 tag push was refused with HTTP 403.
---

---
gen: wild-0161
date: 2026-12-30
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: add calculator search box
outcome: accepted
metrics: lines=8866 dead=0
note: Added a search box to app.py that hides cards whose title or formula does not match the typed words, because 123 calculators on one page could only be found by scrolling, with a test (page markup only; the filtering itself was checked in Chromium, not by the test suite), plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0161 tag push was refused with HTTP 403.
---

---
gen: wild-0162
date: 2026-12-30
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with normal cao2
outcome: accepted
metrics: lines=8879 dead=0
note: Made _cao2_interp() in app.py warn when SaO2 is below 90% although arterial O2 content is 16 mL/dL or more, because SaO2 75 with Hb 18 (18.2 mL/dL) was shown in green as "normal", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: ran git show --stat on this generation's own commit; metrics.py still crashes on wild- gen labels (measured via its functions), the repo was re-added to session sources before the branch push, and the gen-wild-0162 tag push was refused with HTTP 403.
---

---
gen: wild-0163
date: 2026-12-31
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypercapnia with normal ventilatory ratio
outcome: accepted
metrics: lines=8894 dead=0
note: Made _vr_interp() in app.py warn when PaCO2 is above 45 mmHg although the ventilatory ratio is 1.5 or less, because PaCO2 80 with minute ventilation 4 L/min (ratio 1.22) was shown in green as "near-normal ventilatory efficiency", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: app.py and test_calculator.py were read in part, not in full; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0163 tag push was refused with HTTP 403.
---

---
gen: wild-0164
date: 2026-12-31
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag unreactive pupils in gcs-p
outcome: accepted
metrics: lines=8910 dead=0
note: Made _gcsp_interp() in app.py warn when any pupil is unreactive although GCS-P is 13 or more, because GCS 14 with one fixed pupil (13) was shown in green as "mild", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0164 tag push was refused with HTTP 403.
---

---
gen: wild-0165
date: 2026-12-31
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypoxaemia with normal aa ratio
outcome: accepted
metrics: lines=8925 dead=0
note: Made _aar_interp() in app.py flag a PaO2 below 60 mmHg when the a/A ratio is 0.75 or more, because PaO2 50 with PaCO2 75 on room air (0.89) was shown in green as "normal", with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviations: app.py, calculator.py and test_calculator.py were read in part, not in full, and git diff --stat was run on this generation's uncommitted change; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0165 tag push was refused with HTTP 403.
---

---
gen: wild-0166
date: 2026-12-31
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypotension in low-risk mgap and gap
outcome: accepted
metrics: lines=8946 dead=0
note: Made _mgap_interp() and _gap_interp() in app.py flag a systolic BP below 90 mmHg when the score is in the low-risk range, because GCS 15 at age 30 gave MGAP 24 (blunt, SBP 50) and GAP 22 (SBP 80), both shown in green as "low risk", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0166 tag push was refused with HTTP 403.
---

---
gen: wild-0167
date: 2027-01-01
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypotension in low-risk curb65
outcome: accepted
metrics: lines=8963 dead=0
note: Made _curb65_interp() in app.py flag a systolic BP below 90 mmHg when the score is 0–1, because age 40 with BP 70/40 (score 1) was shown in green as "may be suitable for outpatient care", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0167 tag push was refused with HTTP 403.
---

---
gen: wild-0168
date: 2027-01-01
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: grade severe corrected sodium
outcome: accepted
metrics: lines=8978 dead=0
note: Made _cna_interp() in app.py mark a corrected sodium below 120 or above 160 mEq/L as critical, because 108 and 175 were shown in yellow like 134 and 146, with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0168 tag push was refused with HTTP 403.
---

---
gen: wild-0169
date: 2027-01-01
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: grade severe corrected calcium
outcome: accepted
metrics: lines=8993 dead=0
note: Made _ca_interp() in app.py mark a corrected calcium below 7.6 or above 14 mg/dL as critical, because 5.5 and 16 were shown in yellow like 8.4 and 10.6, with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0169 tag push was refused with HTTP 403.
---

---
gen: wild-0170
date: 2027-01-01
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag hypotension in low-risk aims65
outcome: accepted
metrics: lines=9010 dead=0
note: Made _aims65_interp() in app.py flag a systolic BP below 90 mmHg when the score is 0–1, because age 40 with SBP 60 (score 1) was shown in green as "low risk", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0170 tag push was refused with HTTP 403.
---

---
gen: wild-0171
date: 2027-01-02
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag bradypnoea in low hacor
outcome: accepted
metrics: lines=9026 dead=0
note: Made _hacor_interp() in app.py flag a respiratory rate below 8/min when the score is 5 or less, because HACOR gives no points for a slow rate and RR 4 (score 0) was shown in green as "low risk of NIV failure", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0171 tag push was refused with HTTP 403.
---

---
gen: wild-0172
date: 2027-01-02
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: grade severe hypertension in map
outcome: accepted
metrics: lines=9039 dead=0
note: Made _map_interp() in app.py mark a MAP of 140 mmHg or more as critical, because 240/150 (MAP 180) was shown in yellow like 101, with a test, plus refreshed the footer; no calculator.py formula changed; protocol deviation: app.py, calculator.py and test_calculator.py were read in part, not in full; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0172 tag push was refused with HTTP 403.
---

---
gen: wild-0173
date: 2027-01-02
model: runtime-selected, not claude-sonnet-4-6 (see commit trailer)
idea: flag abnormal ph in abg consistency
outcome: accepted
metrics: lines=9061 dead=0
note: Made _hh_interp() in app.py grade the pH when the blood gas values agree, because PaCO2 80 with HCO3 10 (pH 6.72) was shown in green as "Consistent", with a test, plus refreshed the footer; no calculator.py formula changed; metrics.py still crashes on wild- gen labels (measured via its functions), the branch push needed the repo re-added to session sources, and the gen-wild-0173 tag push was refused with HTTP 403.
---
