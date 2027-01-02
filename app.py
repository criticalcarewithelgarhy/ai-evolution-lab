"""ICU Calculator — single-file Flask app: routes, formula calls and inline Jinja2 template (metrics.py flags any split)."""

import re
from flask import Flask, request, render_template_string
from pathlib import Path
from calculator import (
    mean_arterial_pressure, pf_ratio, anion_gap,
    corrected_anion_gap, corrected_sodium, creatinine_clearance, winters_formula, alkalosis_expected_paco2,
    delta_ratio, aa_gradient, serum_osmolality, corrected_calcium, predicted_body_weight, shock_index, free_water_deficit, rox_index, qsofa_score, driving_pressure, oxygenation_index, sf_ratio, static_compliance, rsbi, qtc_bazett, qtc_fridericia, fractional_excretion_sodium, fractional_excretion_urea, ventilatory_ratio, parkland_formula, bicarbonate_deficit, cerebral_perfusion_pressure, glasgow_coma_scale, oxygen_delivery, mechanical_power, adrogue_madias, cardiac_index, oxygen_extraction_ratio, urine_output_rate, lactate_clearance, dead_space_fraction, henderson_hasselbalch_ph, strong_ion_difference, systemic_vascular_resistance, pulmonary_vascular_resistance, co2_gap, DISCLAIMER,
)

app = Flask(__name__)


def _current_gen_info():
    try:
        text = Path("EVOLUTION.md").read_text(encoding="utf-8")
        entries = re.findall(r"^gen:\s*(\d+)\s*$(?:\s*^date:\s*(.+?)\s*$)?", text, re.M)
        if entries:
            g, d = max(entries, key=lambda e: int(e[0]))
            return f"gen-{int(g):04d} · {d}"
    except OSError:
        pass
    return "gen-0000"

TEMPLATE = """{% macro result(key, unit="") %}
  {% if results[key] is defined %}
  <div class="result" id="{{ key }}">
    <span class="val">{{ results[key] }}</span>{% if unit %}<span class="unit">{{ unit }}</span>{% endif %}
    <div class="interp {{ results[key ~ '_cls'] }}">{{ results[key ~ '_interp'] }}</div>
  </div>
  {% elif results[key ~ '_error'] is defined %}
  <div class="error">{{ results[key ~ '_error'] }}</div>
  {% endif %}
{% endmacro -%}
{% macro num(name, label, ph, step="any") %}
      <div class="field"><label>{{ label }}</label><input type="number" name="{{ name }}" step="{{ step }}" value="{{ form[name] or '' }}" placeholder="{{ ph }}"></div>
{% endmacro -%}
{% macro sel(name, label, opts) %}
      <div class="field"><label>{{ label }}</label><select name="{{ name }}">
{%- for v, t in opts %}<option value="{{ v }}" {% if form[name] == v %}selected{% endif %}>{{ t }}</option>{% endfor %}</select></div>
{% endmacro -%}
{% macro card(key, title, formula, unit="") %}
  <div class="card">
    <h2>{{ title|safe }}</h2>
    <div class="formula">{{ formula|safe }}</div>
    <form method="POST" action="/#{{ key }}">
      <input type="hidden" name="calc" value="{{ key }}">
{{ caller() }}      <button class="btn" type="submit">Calculate</button>
    </form>
    {{ result(key, unit) }}
  </div>
{% endmacro -%}
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ICU Calculator</title>
<style>
  :root{--bg:#0d1117;--surface:#161b22;--border:#30363d;--text:#e6edf3;--muted:#8b949e;--blue:#58a6ff;--green:#3fb950;--red:#ff7b72;--yellow:#e3b341}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:var(--bg);color:var(--text);padding:32px 20px;max-width:860px;margin:0 auto}
  a{color:var(--blue);text-decoration:none}
  header{margin-bottom:24px}
  header h1{font-size:1.3rem;font-weight:600}
  .nav{font-size:.8rem;color:var(--muted);margin-top:8px}
  .disclaimer{background:rgba(227,179,65,.1);border:1px solid rgba(227,179,65,.3);border-radius:6px;padding:10px 14px;font-size:.78rem;color:var(--yellow);margin:16px 0 24px}
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
  @media(max-width:600px){.grid{grid-template-columns:1fr}}
  .card{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:20px}
  .card h2{font-size:.95rem;font-weight:600;margin-bottom:3px}
  .formula{font-size:.72rem;color:var(--muted);font-family:monospace;margin-bottom:14px}
  .field{margin-bottom:10px}
  .field label{display:block;font-size:.75rem;color:var(--muted);margin-bottom:3px}
  .field input,.field select{width:100%;background:var(--bg);border:1px solid var(--border);border-radius:6px;padding:8px 10px;color:var(--text);font-size:.875rem}
  .btn{width:100%;margin-top:14px;background:var(--blue);color:#000;border:none;border-radius:6px;padding:9px;font-size:.875rem;font-weight:600;cursor:pointer}
  .btn:hover{opacity:.9}
  .result{margin-top:12px;background:var(--bg);border-radius:6px;padding:12px 14px}
  .result .val{font-size:1.8rem;font-weight:700;color:var(--blue);font-variant-numeric:tabular-nums}
  .result .unit{font-size:.8rem;color:var(--muted);margin-left:6px}
  .interp{font-size:.78rem;margin-top:4px}
  .normal{color:var(--green)} .warn{color:var(--yellow)} .crit{color:var(--red)}
  .error{color:var(--red);font-size:.8rem;margin-top:8px}
  footer{margin-top:40px;padding-top:16px;border-top:1px solid var(--border);font-size:.72rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px}
</style>
</head>
<body>
<header>
  <h1>ICU Calculator</h1>
  <div class="nav">
    <a href="https://criticalcarewithelgarhy.github.io/ai-evolution-lab/">← Evolution Dashboard</a> ·
    <a href="https://github.com/criticalcarewithelgarhy/ai-evolution-lab" target="_blank">GitHub</a>
  </div>
</header>

<div class="disclaimer">⚠ {{ disclaimer }} · AI-modified experiment ·
  <a href="https://github.com/criticalcarewithelgarhy/ai-evolution-lab" style="color:var(--yellow);">See the experiment →</a>
</div>

<div class="grid">

  {% call card("map", "Mean Arterial Pressure", "MAP = DBP + (SBP − DBP) / 3", "mmHg") %}
      {{ num("sbp", "Systolic BP (mmHg)", "120") }}
      {{ num("dbp", "Diastolic BP (mmHg)", "80") }}
  {% endcall %}

  {% call card("pf", "P/F Ratio", "P/F = PaO₂ / FiO₂", "mmHg") %}
      {{ num("pao2", "PaO₂ (mmHg)", "100") }}
      {{ num("fio2", "FiO₂ (0.21 – 1.0)", "0.21", "0.01") }}
      {{ num("pf_peep", "PEEP / CPAP (cmH₂O, optional)", "5", "0.1") }}
  {% endcall %}

  {% call card("ag", "Anion Gap", "AG = Na⁺ − (Cl⁻ + HCO₃⁻)", "mEq/L") %}
      {{ num("na", "Sodium Na⁺ (mEq/L)", "140") }}
      {{ num("cl", "Chloride Cl⁻ (mEq/L)", "104") }}
      {{ num("hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "24") }}
  {% endcall %}

  {% call card("crcl", "Creatinine Clearance", "Cockcroft-Gault", "mL/min") %}
      {{ num("age", "Age (years)", "50") }}
      {{ num("weight", "Weight (kg)", "70") }}
      {{ num("creatinine", "Serum Creatinine (mg/dL)", "1.0", "0.1") }}
      {{ sel("sex", "Sex", [("male", "Male"), ("female", "Female")]) }}
  {% endcall %}

  {% call card("cag", "Corrected Anion Gap", "AG<sub>corr</sub> = AG + 2.5 × (4 − Albumin)", "mEq/L") %}
      {{ num("cag_na", "Sodium Na⁺ (mEq/L)", "140") }}
      {{ num("cag_cl", "Chloride Cl⁻ (mEq/L)", "104") }}
      {{ num("cag_hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "24") }}
      {{ num("albumin", "Albumin (g/dL)", "4.0", "0.1") }}
  {% endcall %}

  {% call card("cna", "Corrected Sodium", "Na<sub>corr</sub> = Na<sub>meas</sub> + 1.6 × (Glucose − 100) / 100 (Katz; Hillier 2.4)", "mEq/L") %}
      {{ num("cna_na", "Measured Sodium Na⁺ (mEq/L)", "135") }}
      {{ num("glucose", "Blood Glucose (mg/dL)", "100") }}
  {% endcall %}

  {% call card("win", "Winter's Formula", "Expected PaCO₂ = 1.5 × HCO₃⁻ + 8 ± 2", "mmHg (± 2)") %}
      {{ num("win_hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "12", "0.1") }}
      {{ num("win_paco2", "Measured PaCO₂ (mmHg, optional)", "26", "0.1") }}
  {% endcall %}

  {% call card("malk", "Metabolic Alkalosis Compensation", "Expected PaCO₂ = 0.7 × HCO₃⁻ + 21 ± 2", "mmHg (± 2)") %}
      {{ num("malk_hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "34", "0.1") }}
      {{ num("malk_paco2", "Measured PaCO₂ (mmHg, optional)", "45", "0.1") }}
  {% endcall %}

  {% call card("dr", "Delta Ratio", "Δ/Δ = (AG − 12) / (24 − HCO₃⁻)") %}
      {{ num("dr_na", "Sodium Na⁺ (mEq/L)", "138") }}
      {{ num("dr_cl", "Chloride Cl⁻ (mEq/L)", "98") }}
      {{ num("dr_hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "10", "0.1") }}
  {% endcall %}

  {% call card("aa", "A–a Gradient", "A–a = FiO₂ × (P<sub>atm</sub> − 47) − PaCO₂ / 0.8 − PaO₂", "mmHg") %}
      {{ num("aa_pao2", "PaO₂ (mmHg)", "90") }}
      {{ num("aa_paco2", "PaCO₂ (mmHg)", "40") }}
      {{ num("aa_fio2", "FiO₂ (0.21 – 1.0)", "0.21", "0.01") }}
      {{ num("aa_age", "Age (years, optional)", "50") }}
      {{ num("aa_patm", "Barometric Pressure (mmHg, optional; sea level 760)", "760") }}
  {% endcall %}

  {% call card("osm", "Serum Osmolality", "Osm = 2 × Na⁺ + Glucose / 18 + BUN / 2.8", "mOsm/kg") %}
      {{ num("osm_na", "Sodium Na⁺ (mEq/L)", "140") }}
      {{ num("osm_glu", "Glucose (mg/dL)", "90") }}
      {{ num("osm_bun", "BUN (mg/dL)", "14") }}
      {{ num("osm_meas", "Measured Osmolality (mOsm/kg, optional)", "300") }}
  {% endcall %}

  {% call card("cca", "Corrected Calcium", "Ca<sub>corr</sub> = Ca + 0.8 × (4 − Albumin)", "mg/dL") %}
      {{ num("cca_ca", "Total Calcium (mg/dL)", "8.0", "0.1") }}
      {{ num("cca_alb", "Albumin (g/dL)", "4.0", "0.1") }}
  {% endcall %}

  {% call card("pbw", "Predicted Body Weight &amp; Tidal Volume", "PBW = 50 (♂) / 45.5 (♀) + 0.91 × (Height − 152.4); V<sub>T</sub> 6–8 mL/kg", "kg") %}
      {{ num("pbw_ht", "Height (cm)", "170", "0.1") }}
      {{ sel("pbw_sex", "Sex", [("male", "Male"), ("female", "Female")]) }}
  {% endcall %}

  {% call card("si", "Shock Index", "SI = HR / SBP") %}
      {{ num("si_hr", "Heart Rate (bpm)", "80") }}
      {{ num("si_sbp", "Systolic BP (mmHg)", "120") }}
  {% endcall %}

  {% call card("fwd", "Free Water Deficit", "FWD = TBW × (Na⁺ / 140 − 1); TBW = 0.6 (♂) / 0.5 (♀) × Weight", "L") %}
      {{ num("fwd_na", "Sodium Na⁺ (mEq/L)", "160") }}
      {{ num("fwd_wt", "Weight (kg)", "70", "0.1") }}
      {{ sel("fwd_sex", "Sex", [("male", "Male"), ("female", "Female")]) }}
  {% endcall %}

  {% call card("rox", "ROX Index", "ROX = (SpO₂ / FiO₂) / RR") %}
      {{ num("rox_spo2", "SpO₂ (%)", "95") }}
      {{ num("rox_fio2", "FiO₂ (0.21 – 1.0)", "0.5", "0.01") }}
      {{ num("rox_rr", "Respiratory Rate (breaths/min)", "20") }}
      {{ num("rox_h", "Hours on HFNC (optional; 2, 6 or 12)", "6", "0.5") }}
  {% endcall %}

  {% call card("qsofa", "qSOFA", "1 pt each: RR ≥ 22 · SBP ≤ 100 · altered mentation", "/ 3") %}
      {{ num("qs_rr", "Respiratory Rate (breaths/min)", "18") }}
      {{ num("qs_sbp", "Systolic BP (mmHg)", "120") }}
      {{ sel("qs_ams", "Altered mentation (GCS < 15)", [("no", "No"), ("yes", "Yes")]) }}
  {% endcall %}

  {% call card("dp", "Driving Pressure", "ΔP = P<sub>plat</sub> − PEEP", "cmH₂O") %}
      {{ num("dp_pplat", "Plateau Pressure (cmH₂O)", "25", "0.1") }}
      {{ num("dp_peep", "PEEP (cmH₂O)", "10", "0.1") }}
  {% endcall %}

  {% call card("oi", "Oxygenation Index", "OI = FiO₂ × mPaw × 100 / PaO₂") %}
      {{ num("oi_fio2", "FiO₂ (0.21 – 1.0)", "0.6", "0.01") }}
      {{ num("oi_mpaw", "Mean Airway Pressure (cmH₂O)", "15", "0.1") }}
      {{ num("oi_pao2", "PaO₂ (mmHg)", "75") }}
  {% endcall %}

  {% call card("sf", "SpO₂/FiO₂ Ratio", "S/F = SpO₂ / FiO₂ (valid if SpO₂ ≤ 97%)") %}
      {{ num("sf_spo2", "SpO₂ (%)", "92") }}
      {{ num("sf_fio2", "FiO₂ (0.21 – 1.0)", "0.4", "0.01") }}
  {% endcall %}

  {% call card("cst", "Static Compliance", "C<sub>stat</sub> = V<sub>T</sub> / (P<sub>plat</sub> − PEEP)", "mL/cmH₂O") %}
      {{ num("cst_vt", "Tidal Volume (mL)", "450") }}
      {{ num("cst_pplat", "Plateau Pressure (cmH₂O)", "25", "0.1") }}
      {{ num("cst_peep", "PEEP (cmH₂O)", "10", "0.1") }}
  {% endcall %}

  {% call card("rsbi", "Rapid Shallow Breathing Index", "RSBI = RR / V<sub>T</sub> (L)", "breaths/min/L") %}
      {{ num("rsbi_rr", "Respiratory Rate (breaths/min)", "25") }}
      {{ num("rsbi_vt", "Spontaneous Tidal Volume (mL)", "400") }}
  {% endcall %}

  {% call card("qtc", "Corrected QT (Bazett)", "QTc = QT / √(60 / HR); Fridericia QT / ∛(60 / HR)", "ms") %}
      {{ num("qtc_qt", "QT Interval (ms)", "400") }}
      {{ num("qtc_hr", "Heart Rate (bpm)", "75") }}
  {% endcall %}

  {% call card("fena", "Fractional Excretion of Sodium", "FENa = (U<sub>Na</sub> × P<sub>Cr</sub>) / (P<sub>Na</sub> × U<sub>Cr</sub>) × 100", "%") %}
      {{ num("fena_una", "Urine Sodium (mEq/L)", "20") }}
      {{ num("fena_pna", "Plasma Sodium (mEq/L)", "140") }}
      {{ num("fena_ucr", "Urine Creatinine (mg/dL)", "80", "0.1") }}
      {{ num("fena_pcr", "Plasma Creatinine (mg/dL)", "2.0", "0.1") }}
  {% endcall %}

  {% call card("feu", "Fractional Excretion of Urea", "FEUrea = (U<sub>Urea</sub> × P<sub>Cr</sub>) / (P<sub>Urea</sub> × U<sub>Cr</sub>) × 100", "%") %}
      {{ num("feu_uu", "Urine Urea Nitrogen (mg/dL)", "300") }}
      {{ num("feu_pu", "Blood Urea Nitrogen (mg/dL)", "40") }}
      {{ num("feu_ucr", "Urine Creatinine (mg/dL)", "80", "0.1") }}
      {{ num("feu_pcr", "Plasma Creatinine (mg/dL)", "2.0", "0.1") }}
  {% endcall %}

  {% call card("vr", "Ventilatory Ratio", "VR = (V<sub>E</sub> × 1000 × PaCO₂) / (PBW × 100 × 37.5)") %}
      {{ num("vr_ve", "Minute Ventilation (L/min)", "9", "0.1") }}
      {{ num("vr_paco2", "PaCO₂ (mmHg)", "45") }}
      {{ num("vr_pbw", "Predicted Body Weight (kg)", "70", "0.1") }}
  {% endcall %}

  {% call card("pkl", "Parkland Burn Resuscitation", "24-h volume = 4 mL × Weight × %TBSA; ½ in first 8 h", "mL / 24 h") %}
      {{ num("pkl_wt", "Weight (kg)", "70", "0.1") }}
      {{ num("pkl_tbsa", "Burned TBSA (%, 2nd/3rd degree)", "30", "0.1") }}
  {% endcall %}

  {% call card("bcd", "Bicarbonate Deficit", "HCO₃⁻ deficit = 0.5 × Weight × (24 − HCO₃⁻)", "mEq") %}
      {{ num("bcd_hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "10", "0.1") }}
      {{ num("bcd_wt", "Weight (kg)", "70", "0.1") }}
  {% endcall %}

  {% call card("cpp", "Cerebral Perfusion Pressure", "CPP = MAP − ICP", "mmHg") %}
      {{ num("cpp_map", "Mean Arterial Pressure (mmHg)", "85") }}
      {{ num("cpp_icp", "Intracranial Pressure (mmHg)", "15") }}
  {% endcall %}

  {% call card("gcs", "Glasgow Coma Scale", "GCS = Eye (1–4) + Verbal (1–5) + Motor (1–6)", "/ 15") %}
      {{ sel("gcs_e", "Eye opening", [("4", "4 · Spontaneous"), ("3", "3 · To sound"), ("2", "2 · To pressure"), ("1", "1 · None")]) }}
      {{ sel("gcs_v", "Verbal response", [("5", "5 · Oriented"), ("4", "4 · Confused"), ("3", "3 · Words"), ("2", "2 · Sounds"), ("1", "1 · None")]) }}
      {{ sel("gcs_m", "Motor response", [("6", "6 · Obeys commands"), ("5", "5 · Localising"), ("4", "4 · Normal flexion"), ("3", "3 · Abnormal flexion"), ("2", "2 · Extension"), ("1", "1 · None")]) }}
  {% endcall %}

  {% call card("do2", "Oxygen Delivery", "DO₂ = CO × (1.34 × Hb × SaO₂ + 0.003 × PaO₂) × 10", "mL O₂/min") %}
      {{ num("do2_co", "Cardiac Output (L/min)", "5", "0.1") }}
      {{ num("do2_hb", "Haemoglobin (g/dL)", "15", "0.1") }}
      {{ num("do2_sao2", "SaO₂ (%)", "98", "0.1") }}
      {{ num("do2_pao2", "PaO₂ (mmHg)", "100") }}
  {% endcall %}

  {% call card("mp", "Mechanical Power", "MP = 0.098 × RR × V<sub>T</sub> (L) × (P<sub>peak</sub> − ΔP / 2)", "J/min") %}
      {{ num("mp_rr", "Respiratory Rate (breaths/min)", "20") }}
      {{ num("mp_vt", "Tidal Volume (mL)", "450") }}
      {{ num("mp_ppeak", "Peak Pressure (cmH₂O)", "30", "0.1") }}
      {{ num("mp_pplat", "Plateau Pressure (cmH₂O)", "25", "0.1") }}
      {{ num("mp_peep", "PEEP (cmH₂O)", "10", "0.1") }}
  {% endcall %}

  {% call card("am", "Adrogué–Madias Na⁺ Change", "ΔNa⁺ per 1 L = (Infusate Na⁺ − Serum Na⁺) / (TBW + 1)", "mEq/L per L") %}
      {{ num("am_na", "Serum Sodium Na⁺ (mEq/L)", "120") }}
      {{ num("am_inf", "Infusate Na⁺ (mEq/L; NS 154, 3% 513, D5W 0)", "154") }}
      {{ num("am_wt", "Weight (kg)", "70") }}
      {{ sel("am_sex", "Sex", [("male", "Male"), ("female", "Female")]) }}
  {% endcall %}

  {% call card("ci", "Cardiac Index", "CI = CO / BSA; BSA (Mosteller) = √(Height × Weight / 3600)", "L/min/m²") %}
      {{ num("ci_co", "Cardiac Output (L/min)", "5", "0.1") }}
      {{ num("ci_ht", "Height (cm)", "170", "0.1") }}
      {{ num("ci_wt", "Weight (kg)", "70", "0.1") }}
  {% endcall %}

  {% call card("o2er", "O₂ Extraction Ratio", "O₂ER = (SaO₂ − SvO₂) / SaO₂ × 100", "%") %}
      {{ num("o2er_sao2", "SaO₂ (%)", "98", "0.1") }}
      {{ num("o2er_svo2", "SvO₂ / ScvO₂ (%)", "70", "0.1") }}
  {% endcall %}

  {% call card("uo", "Urine Output Rate", "UO = Volume / (Weight × Hours)", "mL/kg/h") %}
      {{ num("uo_vol", "Urine Volume (mL)", "180") }}
      {{ num("uo_wt", "Weight (kg)", "70", "0.1") }}
      {{ num("uo_hr", "Collection Period (h)", "6", "0.5") }}
  {% endcall %}

  {% call card("lac", "Lactate Clearance", "Clearance = (Lactate<sub>initial</sub> − Lactate<sub>repeat</sub>) / Lactate<sub>initial</sub> × 100", "%") %}
      {{ num("lac_init", "Initial Lactate (mmol/L)", "4.0", "0.1") }}
      {{ num("lac_rep", "Repeat Lactate (mmol/L, 2–6 h later)", "3.0", "0.1") }}
  {% endcall %}

  {% call card("vdvt", "Dead-Space Fraction", "V<sub>D</sub>/V<sub>T</sub> = (PaCO₂ − P<sub>E</sub>CO₂) / PaCO₂ (Bohr–Enghoff)") %}
      {{ num("vdvt_paco2", "PaCO₂ (mmHg)", "45") }}
      {{ num("vdvt_peco2", "Mixed Expired PECO₂ (mmHg)", "20") }}
  {% endcall %}

  {% call card("hh", "Henderson–Hasselbalch pH", "pH = 6.1 + log₁₀(HCO₃⁻ / (0.03 × PaCO₂))") %}
      {{ num("hh_hco3", "Bicarbonate HCO₃⁻ (mEq/L)", "24", "0.1") }}
      {{ num("hh_paco2", "PaCO₂ (mmHg)", "40", "0.1") }}
      {{ num("hh_ph", "Measured pH (optional)", "7.40", "0.01") }}
  {% endcall %}

  {% call card("sid", "Strong Ion Difference", "SID<sub>a</sub> = Na⁺ + K⁺ − Cl⁻ − Lactate (Stewart, simplified)", "mEq/L") %}
      {{ num("sid_na", "Sodium Na⁺ (mEq/L)", "140") }}
      {{ num("sid_k", "Potassium K⁺ (mEq/L)", "4.0", "0.1") }}
      {{ num("sid_cl", "Chloride Cl⁻ (mEq/L)", "104") }}
      {{ num("sid_lac", "Lactate (mmol/L, optional)", "1.0", "0.1") }}
  {% endcall %}

  {% call card("svr", "Systemic Vascular Resistance", "SVR = 80 × (MAP − CVP) / CO", "dyn·s·cm⁻⁵") %}
      {{ num("svr_map", "MAP (mmHg)", "85") }}
      {{ num("svr_cvp", "CVP (mmHg)", "8") }}
      {{ num("svr_co", "Cardiac Output (L/min)", "5.0", "0.1") }}
  {% endcall %}

  {% call card("pvr", "Pulmonary Vascular Resistance", "PVR = 80 × (mPAP − PAWP) / CO", "dyn·s·cm⁻⁵") %}
      {{ num("pvr_mpap", "Mean PA Pressure (mmHg)", "25") }}
      {{ num("pvr_pawp", "PA Wedge Pressure (mmHg)", "12") }}
      {{ num("pvr_co", "Cardiac Output (L/min)", "5.0", "0.1") }}
  {% endcall %}

  {% call card("pco2", "Venous–Arterial CO₂ Gap", "Pcv–aCO₂ = PcvCO₂ − PaCO₂", "mmHg") %}
      {{ num("pco2_v", "Central Venous PCO₂ (mmHg)", "46", "0.1") }}
      {{ num("pco2_a", "Arterial PaCO₂ (mmHg)", "40", "0.1") }}
      {{ num("pco2_scvo2", "ScvO₂ (%, optional)", "72", "0.1") }}
  {% endcall %}
</div>

<footer>
  <span>{{ gen_info }} · Seed: MAP · P/F · Anion Gap · CrCl · Corr AG · Corr Na · Winter's · Alkalosis PaCO₂ · Δ/Δ · A–a · Osm · Corr Ca · PBW · SI · FWD · ROX · qSOFA · ΔP · OI · S/F · C<sub>stat</sub> · RSBI · QTc · FENa · FEUrea · VR · Parkland · HCO₃⁻ deficit · CPP · GCS · DO₂ · MP · ΔNa⁺ · CI · O₂ER · UO · Lactate clearance · V<sub>D</sub>/V<sub>T</sub> · H–H pH · SID · SVR · PVR · Pcv–aCO₂</span>
  <span><a href="https://criticalcarewithelgarhy.github.io/ai-evolution-lab/" style="color:var(--muted)">Evolution Dashboard →</a></span>
</footer>
</body>
</html>"""


def _map_interp(v, pp=None, sbp=120):
    if pp is not None and pp <= 0: return "Systolic must exceed diastolic — check for swapped or mistyped BP values; MAP not interpretable", "crit"
    note = "" if pp is None else f" · pulse pressure {pp:.0f} mmHg" + (" (wide > 60)" if pp > 60 else " (narrow < 25)" if pp < 25 else "")
    if sbp < 90: note += f" · SBP {sbp:g} < 90 mmHg — systolic hypotension; an adequate MAP does not exclude shock, check perfusion and lactate"
    if v < 65:   return "Below target — vasopressor threshold" + note, "crit"
    if v < 70:   return "Low — monitor closely" + note, "warn"
    if v <= 100: return "Normal (65–100 mmHg)" + note, "warn" if sbp < 90 else "normal"
    return "Elevated" + note, "warn"

def _pf_interp(v, peep=None):
    note = " — Berlin ARDS grading requires PEEP ≥ 5 cmH₂O" if peep is not None and peep < 5 else ""
    if v <= 100: return "Severe ARDS (≤ 100)" + note, "crit"
    if v <= 200: return "Moderate ARDS (> 100 to ≤ 200)" + note, "warn"
    if v <= 300: return "Mild ARDS (> 200 to ≤ 300)" + note, "warn"
    return "Normal (> 300)", "normal"

def _ag_interp(v, raw=None, hco3=24):
    note = "" if raw is None else f" · uncorrected AG {raw:.1f}"
    if v < 8:    return "Low (< 8) — check albumin" + (f"; HCO₃⁻ {hco3:g} < 22 — possible normal-AG (hyperchloraemic) metabolic acidosis: GI loss, RTA, saline" if hco3 < 22 else "") + note, "warn"
    if v <= 12 and hco3 > 26: return f"Normal (8–12 mEq/L) — but HCO₃⁻ {hco3:g} > 26: metabolic alkalosis or compensation for chronic hypercapnia; check pH, PaCO₂ and K⁺" + note, "warn"
    if v <= 12:  return ("Normal (8–12 mEq/L)" + note, "normal") if hco3 >= 22 else (f"Normal AG with HCO₃⁻ {hco3:g} < 22 — normal-AG (hyperchloraemic) metabolic acidosis: GI loss, RTA, saline" + note, "warn")
    if v <= 20:  return "Elevated — high AG acidosis" + note, "warn"
    return "Markedly elevated" + note, "crit"

def _cna_interp(v, hillier=None, glucose=100):
    note = "" if hillier is None else f" · Hillier (2.4) {hillier:.1f} mEq/L" + (f" (glucose {glucose:g} > 400 mg/dL — Hillier fits better)" if glucose > 400 else "")
    if glucose < 70: note = f" · glucose {glucose:g} < 70 mg/dL — hypoglycaemia, treat now (or check units: mg/dL, not mmol/L); correction does not apply, use measured Na⁺"
    warn, ok = ("crit", "crit") if glucose < 70 else ("warn", "normal")
    if v < 125:  return "Profound hyponatraemia (< 125 mEq/L) — seizure/cerebral oedema risk; avoid over-rapid correction" + note, "crit"
    if v < 135:  return "Hyponatraemia (< 135 mEq/L)" + note, warn
    if v <= 145: return "Normal (135–145 mEq/L)" + note, ok
    if v <= 150: return "Mild hypernatraemia" + note, warn
    return "Severe hypernatraemia (> 150 mEq/L)" + note, "crit"

def _win_interp(expected, measured, inapplicable="", severe=""):
    if inapplicable: return f"{inapplicable} — compensation formula does not apply", "warn"
    rng = f"expected range {expected - 2:.1f}–{expected + 2:.1f} mmHg"
    ok = "crit" if severe else "normal"
    if measured is None: return "E" + rng[1:] + severe, ok
    if measured > expected + 2: return f"PaCO₂ {measured:g} above {rng} — concomitant respiratory acidosis" + severe, "crit"
    if measured < expected - 2: return f"PaCO₂ {measured:g} below {rng} — concomitant respiratory alkalosis" + severe, "crit" if severe else "warn"
    return f"Appropriate respiratory compensation ({rng})" + severe, ok

def _dr_interp(v, ag=None, hco3=10):
    note = "" if ag is None else f" · AG {ag:.1f}" + (" — AG not elevated (≤ 12), Δ/Δ not applicable" if ag <= 12 else "")
    if hco3 > 24: return f"HCO₃⁻ {hco3:g} > 24 — no bicarbonate fall, Δ/Δ bands do not apply" + (f"; AG {ag:.1f} raised — high-AG acidosis with concurrent metabolic alkalosis" if ag is not None and ag > 12 else ""), "crit" if ag is not None and ag > 12 else "warn"
    if v < 0.4:  return "< 0.4 — hyperchloraemic normal-AG acidosis" + note, "warn"
    if v < 1:    return "0.4–1 — mixed high-AG + normal-AG acidosis" + note, "warn"
    if v <= 2:   return "1–2 — pure high-AG metabolic acidosis" + note, "normal"
    return "> 2 — concurrent metabolic alkalosis" + note, "crit"

def _aa_interp(v, age, pao2=None):
    limit, note = (age / 4 + 4 if age is not None else 15), ("" if pao2 is None else f" · alveolar PAO₂ {v + pao2:.1f} mmHg")
    if v < 0: return "Negative — PaO₂ exceeds calculated alveolar PO₂, not physiological; check FiO₂, barometric pressure and ABG values" + note, "warn"
    if v <= limit and pao2 is not None and pao2 < 60: return f"Normal gradient (≤ {limit:.0f}) — but PaO₂ {pao2:g} < 60 mmHg: hypoxaemia without a gas-exchange defect; consider hypoventilation (check PaCO₂) or low inspired O₂" + note, "crit"
    if v <= limit: return f"Normal (≤ {limit:.0f} mmHg expected)" + note, "normal"
    return f"Elevated (> {limit:.0f}) — V/Q mismatch, shunt or diffusion defect" + note, "warn"

def _osm_interp(v, measured, eff=None):
    note = "" if eff is None else f" · effective (tonicity) {eff:.1f} mOsm/kg" + (" (> 320 — HHS range)" if eff > 320 else "")
    if measured is not None:
        gap = measured - v
        if gap > 10: return f"Osmolar gap {gap:.1f} (> 10) — consider toxic alcohols" + note, "crit"
        note = f" · osmolar gap {gap:.1f} — " + ("normal (≤ 10)" if gap >= -10 else "measured well below calculated (< −10), not physiological; check for sample, unit or entry error") + note
    if v < 275:  return "Low (< 275 mOsm/kg)" + note, "warn"
    if v <= 295: return "Normal (275–295 mOsm/kg)" + note, "warn" if "not physiological" in note else "normal"
    if v <= 320: return "Elevated (> 295 mOsm/kg)" + note, "crit" if eff and eff > 320 else "warn"
    return "Markedly elevated (> 320) — hyperosmolar state" + note, "crit"

def _cca_interp(v, alb=4):
    mm = f" · {v / 4.008:.2f} mmol/L" + (f" · albumin {alb:g} < 3 g/dL — Payne correction unreliable in critical illness, measure ionised Ca" if alb < 3 else "")
    if v < 7.5:   return "Severe hypocalcaemia (< 7.5 mg/dL) — tetany/arrhythmia risk, check ionised Ca and ECG" + mm, "crit"
    if v < 8.5:   return "Hypocalcaemia (< 8.5 mg/dL) — check ionised Ca" + mm, "warn"
    if v <= 10.5: return "Normal (8.5–10.5 mg/dL)" + mm, "normal"
    if v <= 12:   return "Mild hypercalcaemia" + mm, "warn"
    return "Severe hypercalcaemia (> 12 mg/dL)" + mm, "crit"

def _pbw_interp(v, ht=170):
    if v <= 0: return f"Height {ht:g} cm gives a PBW ≤ 0 — not interpretable; check height is in cm (not metres or inches), do not set VT from this", "crit"
    if ht > 250: return f"Height {ht:g} cm is implausibly tall (> 250) — check for millimetres or an extra digit; do not set VT from this PBW", "crit"
    note = f" · height {ht:g} < 152.4 cm — Devine formula extrapolated below 5 ft; PBW less reliable, check VT against compliance" if ht < 152.4 else ""
    return f"Lung-protective VT: {6 * v:.0f} mL (6 mL/kg) – {8 * v:.0f} mL (8 mL/kg)" + note, "warn" if note else "normal"

def _si_interp(v, sbp=120, hr=80):
    note = f" · SBP {sbp:g} < 90 mmHg — overt hypotension regardless of SI" if sbp < 90 else ""
    slow = f" · HR {hr:g} < 50 bpm — bradycardia lowers SI; a low value does not exclude shock (heart block, β-blockade)" if hr < 50 else ""
    ok = "crit" if note else "warn" if slow else "normal"
    if v < 0.5:  return "Low (< 0.5)" + note + slow, ok
    if v <= 0.7: return "Normal (0.5–0.7)" + note + slow, ok
    if v <= 0.9: return "Borderline (0.7–0.9) — reassess" + note + slow, "crit" if note else "warn"
    return "Elevated (> 0.9) — possible occult shock" + note + slow, "crit"

def _fwd_interp(v, na=140):
    if na < 135: return f"Na {na:g} < 135 — hyponatraemia: free water excess ~{-v:.1f} L, not a deficit; see Adrogué–Madias card", "warn"
    if v <= 0:  return "No free water deficit (Na ≤ 140)", "normal"
    hours = max(48, 2.4 * (na - 140))  # 48 h is too fast above Na 160: keep the fall to 140 within 10 mEq/L per 24 h
    plan = f" — replace over ~{hours:.0f} h (~{v * 1000 / hours:.0f} mL/h free water + ongoing losses); correct Na ≤ 10 mEq/L per 24 h"
    return ("Mild deficit" + plan, "warn") if v <= 3 else ("Significant deficit" + plan, "crit")

def _rox_interp(v, hours=None, spo2=95):
    lo = 3.85 if hours is None or hours >= 12 else 3.47 if hours >= 6 else 2.85  # Roca 2019 failure cut-offs at 12/6/2 h
    at = "" if hours is None else f" (at {hours:g} h on HFNC)"
    if v >= 4.88 and spo2 < 88: return f"≥ 4.88 — but SpO₂ {spo2:g}% < 88%: hypoxaemia despite a favourable ROX; raise FiO₂/support, do not read as HFNC success" + at, "crit"
    if v >= 4.88: return "≥ 4.88 — HFNC success likely" + at, "normal"
    if v >= lo: return f"{lo}–4.88 — indeterminate, reassess in 1–2 h" + at, "warn"
    return f"< {lo} — high risk of HFNC failure, consider intubation" + at, "crit"

def _qsofa_interp(v, met="", rr=18, sbp=120):
    note = (f" · met: {met}" if met else "") + (f" · RR {rr:g} ≤ 8 breaths/min — bradypnoea, not scored by qSOFA; assess airway and ventilation now (opioids, sedation, fatigue)" if rr <= 8 else "")
    if sbp < 90: note += f" · SBP {sbp:g} < 90 mmHg — overt hypotension, scores only 1 point; assess for shock now whatever the qSOFA"
    if v >= 2: return "≥ 2 — high risk of poor outcome, assess for sepsis/organ dysfunction" + note, "crit"
    return "< 2 — low risk, but does not exclude sepsis" + note, "crit" if rr <= 8 or sbp < 90 else "normal"

def _dp_interp(v, pplat=0):
    note = f" · Pplat {pplat:g} > 30 cmH₂O — exceeds ARDSNet plateau limit" if pplat > 30 else ""
    if v <= 15: return "≤ 15 cmH₂O — within lung-protective target" + note, "crit" if note else "normal"
    return "> 15 cmH₂O — associated with higher ARDS mortality, consider lowering VT" + note, "crit"

def _oi_interp(v, pf=None):
    note = "" if pf is None else f" · P/F {pf:.0f} mmHg (same FiO₂/PaO₂)"
    if v < 15 and pf is not None and pf <= 200: return "< 15 — but P/F in " + ("severe (≤ 100)" if pf <= 100 else "moderate (≤ 200)") + " range; hypoxaemia despite low OI" + note, "crit" if pf <= 100 else "warn"
    if v < 15:  return "< 15 — mild oxygenation impairment" + note, "normal"
    if v <= 25: return "15–25 — moderate impairment" + note, "warn"
    if v <= 40: return "25–40 — severe impairment" + note, "crit"
    return "> 40 — very severe, consider ECMO referral" + note, "crit"

def _sf_interp(v, spo2):
    note = f" · SpO₂ {spo2:g}% > 97% — flat dissociation curve, S/F unreliable; wean FiO₂ to SpO₂ ≤ 97% or use P/F" if spo2 > 97 else ""
    if v < 235: return "< 235 — ≈ P/F < 200, moderate–severe hypoxaemia" + note, "crit"
    if v < 315: return "235–315 — ≈ P/F 200–300, mild hypoxaemia" + note, "warn"
    if spo2 < 88: return f"≥ 315 — but SpO₂ {spo2:g}% < 88%: hypoxaemia despite a favourable S/F at low FiO₂; give/raise O₂ and check ABG", "crit"
    return "≥ 315 — ≈ P/F ≥ 300" + note, "warn" if note else "normal"

def _cst_interp(v, dp=0, pplat=0):
    note = f" · ΔP {dp:g} cmH₂O" + (" (> 15 — above lung-protective target)" if dp > 15 else "") + (f" · Pplat {pplat:g} > 30 cmH₂O — exceeds ARDSNet plateau limit" if pplat > 30 else "")
    if v < 20: return "< 20 — very stiff respiratory system, severe ARDS/restriction" + note, "crit"
    if v < 40: return "20–40 — reduced compliance (e.g. ARDS, oedema, fibrosis)" + note, "crit" if dp > 15 or pplat > 30 else "warn"
    return "≥ 40 — normal or near-normal compliance" + note, "crit" if dp > 15 or pplat > 30 else "normal"

def _rsbi_interp(v, rr=20):
    if rr == 0: return "No spontaneous breaths (RR 0) — apnoea; RSBI not interpretable, not ready for a breathing trial", "crit"
    if rr <= 8 and v < 105: return f"< 105 — but RR {rr:g} ≤ 8 breaths/min: bradypnoea lowers RSBI; do not read as weaning success, assess respiratory drive (opioids, sedation) and PaCO₂", "crit"
    note = f" · RR {rr:g} > 35 breaths/min — tachypnoea is itself an SBT failure criterion" if rr > 35 else ""
    if v < 105: return "< 105 — weaning/extubation success likely" + note, "crit" if note else "normal"
    return "≥ 105 — high risk of weaning failure" + note, "crit"

def _qtc_interp(v, fridericia, hr=75):
    note = f" · Fridericia {fridericia:.0f} ms" + (f" (HR {hr:g} > 90 — Bazett over-corrects, prefer Fridericia)" if hr > 90 else f" (HR {hr:g} < 60 — Bazett under-corrects; band graded on Fridericia)" if hr < 60 else "")
    if max(v, fridericia) < 340: return "< 340 ms — short QT; consider hypercalcaemia, digoxin or short QT syndrome (arrhythmia risk)" + note, "warn"
    if hr < 60: v = fridericia  # Bazett would hide a long QT at slow rates, where torsades risk is highest
    if v <= 450: return "≤ 450 ms — normal" + note, "normal"
    if v <= 500: return "450–500 ms — prolonged, review QT-prolonging drugs and K⁺/Mg²⁺" + note, "warn"
    return "> 500 ms — high torsades risk" + note, "crit"

def _fe_interp(lo, hi, diuretics):
    return lambda v: (f"< {lo}% — suggests prerenal AKI ({diuretics} on diuretics)", "warn") if v < lo else \
        (f"{lo}–{hi}% — indeterminate", "warn") if v <= hi else (f"> {hi}% — suggests intrinsic renal injury (e.g. ATN)", "crit")

def _vr_interp(v, paco2=40):
    note = f" · PaCO₂ {paco2:g} > 45 mmHg — hypercapnia despite VE; dead space not offset" if paco2 > 45 else ""
    if v <= 1.5: return "≤ 1.5 — near-normal ventilatory efficiency" + note, "warn" if note else "normal"
    if v <= 2:   return "1.5–2 — increased dead space" + note, "warn"
    return "> 2 — high dead space, associated with higher ARDS mortality" + note, "crit"

def _pkl_interp(v, tbsa=20):
    note = f" · TBSA {tbsa:g}% < 20% — formula-driven resuscitation usually not needed in adults; oral/maintenance fluids may suffice" if tbsa < 20 else ""
    return f"First 8 h: {v / 2:.0f} mL ({v / 16:.0f} mL/h); next 16 h: {v / 2:.0f} mL ({v / 32:.0f} mL/h) — titrate to urine output 0.5 mL/kg/h" + note, "warn" if note else "normal"

def _bcd_interp(v, hco3=24):
    if hco3 > 26: return f"No bicarbonate deficit — HCO₃⁻ {hco3:g} > 26 mEq/L: metabolic alkalosis or compensation for chronic hypercapnia; do not give bicarbonate, check pH and PaCO₂", "warn"
    if v <= 0: return "No bicarbonate deficit (HCO₃⁻ ≥ 24)", "normal"
    sev = f" · HCO₃⁻ {hco3:g} < 10 mEq/L — severe metabolic acidosis, check pH and AG" if hco3 < 10 else ""
    return f"Replace ~half ({v / 2:.0f} mEq ≈ {v / 2:.0f} mL 8.4% NaHCO₃, 1 mEq/mL) over first hours, recheck ABG — benefit mainly if pH < 7.1 or AKI" + sev, "crit" if sev else "warn"

def _cpp_interp(v, icp=0, mapv=85):
    note = (f" · ICP {icp:g} > 22 mmHg — intracranial hypertension, treat (BTF)" if icp > 22 else "") + (f" · MAP {mapv:g} < 65 mmHg — systemic hypotension driving CPP, restore MAP first" if mapv < 65 else "")
    if v < 50:  return "< 50 mmHg — cerebral ischaemia risk" + note, "crit"
    if v < 60:  return "50–60 mmHg — below TBI target" + note, "warn"
    if v <= 70: return "60–70 mmHg — within TBI target" + note, "crit" if note else "normal"
    return "> 70 mmHg — above target; avoid aggressive augmentation (ARDS risk)" + note, "crit" if note else "warn"

def _gcs_interp(v, evm=""):
    evm = f" · {evm}" if evm else ""
    if v <= 8:  return "3–8 — severe; consider airway protection" + evm, "crit"
    if v <= 12: return "9–12 — moderate impairment" + evm, "warn"
    return "13–15 — mild or normal" + evm, "normal"

def _do2_interp(v, co=None, hb=12, sao2=98):
    note = ("" if not co else f" · CaO₂ {v / (co * 10):.1f} mL O₂/dL (normal ~20)") + (f" · Hb {hb:g} < 7 g/dL — anaemia limiting DO₂ (restrictive transfusion threshold)" if hb < 7 else "")
    if sao2 < 88: note += f" · SaO₂ {sao2:g}% < 88% — arterial hypoxaemia limiting DO₂; correct oxygenation, do not rely on a high CO"
    if v < 500: return "< 500 mL/min — critically low; risk of anaerobic metabolism" + note, "crit"
    if v < 900: return "500–900 mL/min — reduced; optimise CO, Hb and oxygenation" + note, "warn"
    return "≥ 900 mL/min — normal range" + note, "warn" if hb < 7 or sao2 < 88 else "normal"

def _mp_interp(v, dp=0, pplat=0):
    note = f" · ΔP {dp:g} cmH₂O" + (" (> 15 — above lung-protective target)" if dp > 15 else "") + (f" · Pplat {pplat:g} > 30 cmH₂O — exceeds ARDSNet plateau limit" if pplat > 30 else "")
    if v <= 12: return "≤ 12 J/min — within commonly cited safe range" + note, "crit" if dp > 15 or pplat > 30 else "normal"
    if v <= 17: return "12–17 J/min — elevated; consider reducing RR, VT or pressures" + note, "crit" if dp > 15 or pplat > 30 else "warn"
    return "> 17 J/min — associated with higher mortality and VILI risk" + note, "crit"

def _am_interp(v, na=140):
    if abs(v) < 1e-9: return "No expected change in serum Na⁺", "normal"
    wrong = f" · Na {na:g} — this infusate moves Na⁺ further from normal" if (na < 135 and v < 0) or (na > 145 and v > 0) else ""
    return f"{'Rise' if v > 0 else 'Fall'} of {abs(v):.1f} mEq/L per litre — ~{10 / abs(v):.1f} L reaches the 10 mEq/L per 24 h limit; recheck Na⁺ often" + wrong, "crit" if wrong else "warn"

def _ci_interp(v, bsa=None):
    note = "" if bsa is None else f" · BSA {bsa:.2f} m² (Mosteller)"
    if v < 1.8: return "< 1.8 L/min/m² — cardiogenic shock range" + note, "crit"
    if v < 2.5: return "1.8–2.5 L/min/m² — low output; assess preload, contractility, afterload" + note, "warn"
    if v <= 4:  return "2.5–4.0 L/min/m² — normal" + note, "normal"
    return "> 4.0 L/min/m² — high output (e.g. sepsis, anaemia, inotropes)" + note, "warn"

def _o2er_interp(v, svo2=100, sao2=100):
    note = (f" · SvO₂/ScvO₂ {svo2:g}% < 70% — below sepsis resuscitation target" if svo2 < 70 else "") + (f" · SaO₂ {sao2:g}% < 90% — arterial hypoxaemia lowering DO₂; ratio understates the supply problem" if sao2 < 90 else "")
    if v < 20:  return "< 20% — low extraction; consider impaired O₂ utilisation (e.g. sepsis, shunt)" + note, "warn"
    if v <= 30: return "20–30% — normal extraction" + note, "warn" if note else "normal"
    if v <= 40: return "30–40% — increased extraction; check DO₂ (CO, Hb, SaO₂)" + note, "warn"
    return "> 40% — supply-dependent range; risk of tissue hypoxia" + note, "crit"

def _uo_interp(v, hours):
    if v > 3: return "> 3 mL/kg/h — polyuria; consider diabetes insipidus, osmotic diuresis or diuretics; check Na⁺ and volume status", "warn"
    if v >= 0.5: return "≥ 0.5 mL/kg/h — adequate urine output", "normal"
    if v == 0 and hours >= 12: return "Anuria for ≥ 12 h — KDIGO AKI stage 3 (urine criterion)", "crit"
    if v < 0.3 and hours >= 24: return "< 0.3 mL/kg/h for ≥ 24 h — KDIGO AKI stage 3 (urine criterion)", "crit"
    if v < 0.5 and hours >= 12: return "< 0.5 mL/kg/h for ≥ 12 h — KDIGO AKI stage 2 (urine criterion)", "crit"
    if hours >= 6: return "< 0.5 mL/kg/h for ≥ 6 h — KDIGO AKI stage 1 (urine criterion)", "warn"
    return "Oliguria (< 0.5 mL/kg/h) — KDIGO staging needs ≥ 6 h", "warn"

def _lac_interp(v, repeat=0, initial=0):
    if max(initial, repeat) < 2: return "Both lactates < 2 mmol/L — no hyperlactataemia; clearance not meaningful", "normal"
    note = (f" · repeat lactate {repeat:g} mmol/L still ≥ 2 — persistent hyperlactataemia, aim to normalise" if repeat >= 2 else "") + (f" · initial lactate {initial:g} ≥ 4 mmol/L — SSC: give 30 mL/kg crystalloid if hypoperfused" if initial >= 4 else "")
    if v < 0:   return "Lactate rising — reassess perfusion and source control" + note, "crit"
    if v < 10:  return "< 10% — inadequate clearance, associated with higher sepsis mortality" + note, "warn"
    return "≥ 10% — adequate clearance; continue lactate-guided resuscitation" + note, "warn" if note else "normal"

def _vdvt_interp(v, paco2=40):
    note = f" · PaCO₂ {paco2:g} > 45 mmHg — hypercapnia; dead space not offset by ventilation" if paco2 > 45 else ""
    if v < 0.2: return "< 0.2 — below the physiological range; check PECO₂ is mixed expired CO₂, not end-tidal (which underestimates dead space)" + note, "warn"
    if v <= 0.35: return "0.2–0.35 — normal dead space" + note, "warn" if note else "normal"
    if v < 0.57:  return "0.35–0.57 — increased dead space (e.g. ARDS, PE, low cardiac output)" + note, "warn"
    return "≥ 0.57 — markedly increased; associated with higher ARDS mortality" + note, "crit"

def _hh_interp(v, measured, paco2=40):
    note = f" · PaCO₂ {paco2:g} mmHg" + (" (> 45 — respiratory acidosis component)" if paco2 > 45 else " (< 35 — respiratory alkalosis component)" if paco2 < 35 else "")
    if measured is not None and round(abs(v - measured), 3) > 0.05:  # round: 7.40 − 7.35 is 0.0500…07 in floats
        return f"Differs from measured pH {measured:.2f} by > 0.05 — ABG internally inconsistent, recheck sample", "crit"
    if v < 7.35: return "< 7.35 — acidaemia" + note, "crit" if v < 7.2 else "warn"
    if v <= 7.45: return "7.35–7.45 — normal pH" + (" (consistent with measured)" if measured is not None else "") + note + ("" if 35 <= paco2 <= 45 else "; compensated or mixed disorder, not a normal gas"), "normal" if 35 <= paco2 <= 45 else "warn"
    return "> 7.45 — alkalaemia" + note, "crit" if v > 7.55 else "warn"

def _sid_interp(v, k=4, lac=0):
    note = f" · K⁺ {k:g} mEq/L — " + ("hyperkalaemia (> 5.5), check ECG" if k > 5.5 else "hypokalaemia (< 3.5)") if not 3.5 <= k <= 5.5 else ""
    if lac > 2: note += f" · lactate {lac:g} > 2 mmol/L — hyperlactataemia; a normal or high SID does not exclude lactic acidosis, check perfusion and pH"
    if v < 34:  return "< 34 — markedly low SID; strong-ion acidosis (e.g. saline-induced hyperchloraemia, lactate)" + note, "crit"
    if v < 38:  return "34–38 — low SID; strong-ion metabolic acidosis" + note, "crit" if k > 6 else "warn"
    if v <= 44: return "38–44 — normal SID" + note, ("crit" if k > 6 else "warn") if note else "normal"
    return "> 44 — high SID; strong-ion metabolic alkalosis (e.g. Cl⁻ loss)" + note, "crit" if k > 6 else "warn"

def _svr_interp(v, mapv=65):
    wu = f" ({v / 80:.1f} Wood units)" + (f" · MAP {mapv:g} < 65 mmHg — hypotension, below vasopressor target" if mapv < 65 else "")
    if v < 500:   return "< 500 — markedly low; vasoplegia (e.g. septic shock), consider vasopressors" + wu, "crit"
    if v < 800:   return "500–800 — low; vasodilatory state" + wu, "crit" if mapv < 65 else "warn"
    if v <= 1200: return "800–1200 — normal" + wu, "crit" if mapv < 65 else "normal"
    if v <= 1600: return "1200–1600 — raised; vasoconstriction (e.g. hypovolaemia, low output)" + wu, "crit" if mapv < 65 else "warn"
    return "> 1600 — markedly raised; consider cardiogenic shock or excess vasopressor" + wu, "crit"

def _pvr_interp(v, mpap=0, pawp=0):
    wu = f" ({v / 80:.1f} Wood units)" + (f" · mPAP {mpap:g} > 20 mmHg — pulmonary hypertension (ESC/ERS 2022)" if mpap > 20 else "")
    wu += f" · PAWP {pawp:g} > 15 mmHg — post-capillary (left heart) component" + (" — combined pre/post-capillary PH" if v > 160 else "") if mpap > 20 and pawp > 15 else ""
    if v <= 160: return "≤ 160 — normal (≤ 2 Wood units)" + wu, "warn" if mpap > 20 else "normal"
    if v <= 240: return "160–240 — mildly raised (> 2 Wood units, ESC/ERS 2022)" + wu, "warn"
    if v <= 400: return "240–400 — raised; pre-capillary pulmonary hypertension if mPAP > 20" + wu, "warn"
    return "> 400 — markedly raised; RV afterload risk, avoid hypoxia/hypercapnia/acidosis" + wu, "crit"

def _pco2_interp(v, scvo2=None):
    note = "" if scvo2 is None else f" · ScvO₂ {scvo2:g}%" + (" (< 70% — low venous saturation)" if scvo2 < 70 else " (≥ 70% — normal ScvO₂ alone would miss low flow)" if v > 6 else "")
    if v < 0: return "Negative — arterial PCO₂ exceeds central venous, not physiological at steady state; check for swapped or mislabelled samples" + note, "warn"
    if v <= 6: return "≤ 6 mmHg — cardiac output adequate for CO₂ clearance" + note, "warn" if scvo2 is not None and scvo2 < 70 else "normal"
    return "> 6 mmHg — inadequate cardiac output/tissue flow despite resuscitation; consider inotropes" + note, "crit" if scvo2 is not None and scvo2 < 70 else "warn"

def _crcl_interp(v, wt=70):
    if v <= 0: return "CrCl ≤ 0 — not physiological; check age is in years (< 140, not year of birth) and weight is in kg, do not dose drugs from this", "crit"
    ss, ob = " · Cockcroft–Gault assumes steady-state creatinine; overestimates clearance in evolving AKI", f" · weight {wt:g} > 100 kg — actual body weight overestimates CrCl in obesity; consider adjusted body weight" if wt > 100 else ""
    ss += ob
    if v < 15:   return "Stage 5 CKD — dialysis range" + ss, "crit"
    if v < 30:   return "Stage 4 CKD — severe" + ss, "crit"
    if v < 60:   return "Stage 3 CKD — moderate" + ss, "warn"
    if v < 90:   return "Stage 2 CKD — mild" + ss, "warn"
    if v >= 130: return "Augmented renal clearance (≥ 130 mL/min) — risk of underdosing renally cleared drugs" + ob, "warn"
    return "Normal (≥ 90 mL/min)" + ob, "warn" if ob else "normal"


def _n(f, k):
    try: return float(f[k])
    except (KeyError, ValueError): raise ValueError(f"Missing or invalid number for field '{k}'") from None

def _opt(f, k):
    return _n(f, k) if f.get(k) else None


# calc key -> (compute(form) -> value, interpret(value, *extras) -> (text, css class), *extras(form))
CALCS = {
    "map": (lambda f: mean_arterial_pressure(_n(f, "sbp"), _n(f, "dbp")), _map_interp, lambda f: _n(f, "sbp") - _n(f, "dbp"), lambda f: _n(f, "sbp")),
    "pf": (lambda f: pf_ratio(_n(f, "pao2"), _n(f, "fio2")), _pf_interp, lambda f: _opt(f, "pf_peep")),
    "ag": (lambda f: anion_gap(_n(f, "na"), _n(f, "cl"), _n(f, "hco3")), _ag_interp, lambda f: None, lambda f: _n(f, "hco3")),
    "cag": (lambda f: corrected_anion_gap(_n(f, "cag_na"), _n(f, "cag_cl"), _n(f, "cag_hco3"), _n(f, "albumin")), _ag_interp,
            lambda f: anion_gap(_n(f, "cag_na"), _n(f, "cag_cl"), _n(f, "cag_hco3")), lambda f: _n(f, "cag_hco3")),
    "cna": (lambda f: corrected_sodium(_n(f, "cna_na"), _n(f, "glucose")), _cna_interp,
            lambda f: corrected_sodium(_n(f, "cna_na"), _n(f, "glucose"), 2.4), lambda f: _n(f, "glucose")),
    "win": (lambda f: winters_formula(_n(f, "win_hco3")), _win_interp, lambda f: _opt(f, "win_paco2"),
            lambda f: "HCO₃⁻ ≥ 22 mEq/L, no metabolic acidosis" if _n(f, "win_hco3") >= 22 else "",
            lambda f: f" · HCO₃⁻ {_n(f, 'win_hco3'):g} < 10 mEq/L — severe metabolic acidosis even if compensated, check pH and AG" if _n(f, "win_hco3") < 10 else ""),
    "malk": (lambda f: alkalosis_expected_paco2(_n(f, "malk_hco3")), _win_interp, lambda f: _opt(f, "malk_paco2"),
             lambda f: "HCO₃⁻ ≤ 26 mEq/L, no metabolic alkalosis" if _n(f, "malk_hco3") <= 26 else "",
             lambda f: f" · HCO₃⁻ {_n(f, 'malk_hco3'):g} > 45 mEq/L — severe metabolic alkalosis even if compensated (arrhythmia, seizure risk), check pH, K⁺ and Cl⁻" if _n(f, "malk_hco3") > 45 else ""),
    "dr": (lambda f: delta_ratio(_n(f, "dr_na"), _n(f, "dr_cl"), _n(f, "dr_hco3")), _dr_interp,
           lambda f: anion_gap(_n(f, "dr_na"), _n(f, "dr_cl"), _n(f, "dr_hco3")), lambda f: _n(f, "dr_hco3")),
    "aa": (lambda f: aa_gradient(_n(f, "aa_pao2"), _n(f, "aa_paco2"), _n(f, "aa_fio2"), _opt(f, "aa_patm") or 760), _aa_interp, lambda f: _opt(f, "aa_age"), lambda f: _n(f, "aa_pao2")),
    "osm": (lambda f: serum_osmolality(_n(f, "osm_na"), _n(f, "osm_glu"), _n(f, "osm_bun")), _osm_interp, lambda f: _opt(f, "osm_meas"),
            lambda f: 2 * _n(f, "osm_na") + _n(f, "osm_glu") / 18),
    "cca": (lambda f: corrected_calcium(_n(f, "cca_ca"), _n(f, "cca_alb")), _cca_interp, lambda f: _n(f, "cca_alb")),
    "pbw": (lambda f: predicted_body_weight(_n(f, "pbw_ht"), f.get("pbw_sex", "male")), _pbw_interp, lambda f: _n(f, "pbw_ht")),
    "si": (lambda f: shock_index(_n(f, "si_hr"), _n(f, "si_sbp")), _si_interp, lambda f: _n(f, "si_sbp"), lambda f: _n(f, "si_hr")),
    "fwd": (lambda f: free_water_deficit(_n(f, "fwd_na"), _n(f, "fwd_wt"), f.get("fwd_sex", "male")), _fwd_interp, lambda f: _n(f, "fwd_na")),
    "rox": (lambda f: rox_index(_n(f, "rox_spo2"), _n(f, "rox_fio2"), _n(f, "rox_rr")), _rox_interp, lambda f: _opt(f, "rox_h"), lambda f: _n(f, "rox_spo2")),
    "qsofa": (lambda f: qsofa_score(_n(f, "qs_rr"), _n(f, "qs_sbp"), f.get("qs_ams") == "yes"), _qsofa_interp,
              lambda f: ", ".join(c for c, m in (("RR ≥ 22", _n(f, "qs_rr") >= 22), ("SBP ≤ 100", _n(f, "qs_sbp") <= 100), ("altered mentation", f.get("qs_ams") == "yes")) if m), lambda f: _n(f, "qs_rr"), lambda f: _n(f, "qs_sbp")),
    "dp": (lambda f: driving_pressure(_n(f, "dp_pplat"), _n(f, "dp_peep")), _dp_interp, lambda f: _n(f, "dp_pplat")),
    "oi": (lambda f: oxygenation_index(_n(f, "oi_fio2"), _n(f, "oi_mpaw"), _n(f, "oi_pao2")), _oi_interp, lambda f: pf_ratio(_n(f, "oi_pao2"), _n(f, "oi_fio2"))),
    "sf": (lambda f: sf_ratio(_n(f, "sf_spo2"), _n(f, "sf_fio2")), _sf_interp, lambda f: _n(f, "sf_spo2")),
    "cst": (lambda f: static_compliance(_n(f, "cst_vt"), _n(f, "cst_pplat"), _n(f, "cst_peep")), _cst_interp, lambda f: driving_pressure(_n(f, "cst_pplat"), _n(f, "cst_peep")), lambda f: _n(f, "cst_pplat")),
    "rsbi": (lambda f: rsbi(_n(f, "rsbi_rr"), _n(f, "rsbi_vt")), _rsbi_interp, lambda f: _n(f, "rsbi_rr")),
    "qtc": (lambda f: qtc_bazett(_n(f, "qtc_qt"), _n(f, "qtc_hr")), _qtc_interp, lambda f: qtc_fridericia(_n(f, "qtc_qt"), _n(f, "qtc_hr")), lambda f: _n(f, "qtc_hr")),
    "fena": (lambda f: fractional_excretion_sodium(_n(f, "fena_una"), _n(f, "fena_pna"), _n(f, "fena_ucr"), _n(f, "fena_pcr")), _fe_interp(1, 2, "unreliable")),
    "feu": (lambda f: fractional_excretion_urea(_n(f, "feu_uu"), _n(f, "feu_pu"), _n(f, "feu_ucr"), _n(f, "feu_pcr")), _fe_interp(35, 50, "valid")),
    "vr": (lambda f: ventilatory_ratio(_n(f, "vr_ve"), _n(f, "vr_paco2"), _n(f, "vr_pbw")), _vr_interp, lambda f: _n(f, "vr_paco2")),
    "pkl": (lambda f: parkland_formula(_n(f, "pkl_wt"), _n(f, "pkl_tbsa")), _pkl_interp, lambda f: _n(f, "pkl_tbsa")),
    "bcd": (lambda f: bicarbonate_deficit(_n(f, "bcd_hco3"), _n(f, "bcd_wt")), _bcd_interp, lambda f: _n(f, "bcd_hco3")),
    "cpp": (lambda f: cerebral_perfusion_pressure(_n(f, "cpp_map"), _n(f, "cpp_icp")), _cpp_interp, lambda f: _n(f, "cpp_icp"), lambda f: _n(f, "cpp_map")),
    "gcs": (lambda f: glasgow_coma_scale(int(f.get("gcs_e", 4)), int(f.get("gcs_v", 5)), int(f.get("gcs_m", 6))), _gcs_interp,
            lambda f: f"E{f.get('gcs_e', 4)} V{f.get('gcs_v', 5)} M{f.get('gcs_m', 6)}"),
    "do2": (lambda f: oxygen_delivery(_n(f, "do2_co"), _n(f, "do2_hb"), _n(f, "do2_sao2"), _n(f, "do2_pao2")), _do2_interp, lambda f: _n(f, "do2_co"), lambda f: _n(f, "do2_hb"), lambda f: _n(f, "do2_sao2")),
    "mp": (lambda f: mechanical_power(_n(f, "mp_rr"), _n(f, "mp_vt"), _n(f, "mp_ppeak"), _n(f, "mp_pplat"), _n(f, "mp_peep")), _mp_interp, lambda f: driving_pressure(_n(f, "mp_pplat"), _n(f, "mp_peep")), lambda f: _n(f, "mp_pplat")),
    "am": (lambda f: adrogue_madias(_n(f, "am_na"), _n(f, "am_inf"), _n(f, "am_wt"), f.get("am_sex", "male")), _am_interp, lambda f: _n(f, "am_na")),
    "ci": (lambda f: cardiac_index(_n(f, "ci_co"), _n(f, "ci_ht"), _n(f, "ci_wt")), _ci_interp, lambda f: (_n(f, "ci_ht") * _n(f, "ci_wt") / 3600) ** 0.5),
    "o2er": (lambda f: oxygen_extraction_ratio(_n(f, "o2er_sao2"), _n(f, "o2er_svo2")), _o2er_interp, lambda f: _n(f, "o2er_svo2"), lambda f: _n(f, "o2er_sao2")),
    "uo": (lambda f: urine_output_rate(_n(f, "uo_vol"), _n(f, "uo_wt"), _n(f, "uo_hr")), _uo_interp, lambda f: _n(f, "uo_hr")),
    "lac": (lambda f: lactate_clearance(_n(f, "lac_init"), _n(f, "lac_rep")), _lac_interp, lambda f: _n(f, "lac_rep"), lambda f: _n(f, "lac_init")),
    "vdvt": (lambda f: dead_space_fraction(_n(f, "vdvt_paco2"), _n(f, "vdvt_peco2")), _vdvt_interp, lambda f: _n(f, "vdvt_paco2")),
    "hh": (lambda f: henderson_hasselbalch_ph(_n(f, "hh_hco3"), _n(f, "hh_paco2")), _hh_interp, lambda f: _opt(f, "hh_ph"), lambda f: _n(f, "hh_paco2")),
    "sid": (lambda f: strong_ion_difference(_n(f, "sid_na"), _n(f, "sid_k"), _n(f, "sid_cl"), _opt(f, "sid_lac") or 0), _sid_interp, lambda f: _n(f, "sid_k"), lambda f: _opt(f, "sid_lac") or 0),
    "svr": (lambda f: systemic_vascular_resistance(_n(f, "svr_map"), _n(f, "svr_cvp"), _n(f, "svr_co")), _svr_interp, lambda f: _n(f, "svr_map")),
    "pvr": (lambda f: pulmonary_vascular_resistance(_n(f, "pvr_mpap"), _n(f, "pvr_pawp"), _n(f, "pvr_co")), _pvr_interp, lambda f: _n(f, "pvr_mpap"), lambda f: _n(f, "pvr_pawp")),
    "pco2": (lambda f: co2_gap(_n(f, "pco2_v"), _n(f, "pco2_a")), _pco2_interp, lambda f: _opt(f, "pco2_scvo2")),
    "crcl": (lambda f: creatinine_clearance(_n(f, "age"), _n(f, "weight"), _n(f, "creatinine"), f.get("sex", "male")), _crcl_interp, lambda f: _n(f, "weight")),
}


@app.route("/", methods=["GET", "POST"])
def index():
    results = {}
    form = request.form if request.method == "POST" else {}
    calc = form.get("calc")

    if calc in CALCS:
        compute, interpret, *extras = CALCS[calc]
        try:
            v = compute(form)
            interp, cls = interpret(v, *(x(form) for x in extras))
            results.update({calc: v, f"{calc}_interp": interp, f"{calc}_cls": cls})
        except Exception as e:
            results[f"{calc}_error"] = str(e)

    return render_template_string(TEMPLATE, disclaimer=DISCLAIMER,
                                   gen_info=_current_gen_info(), results=results, form=form)


if __name__ == "__main__":
    app.run(debug=True, port=3001)
