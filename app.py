"""
ICU Calculator — Flask app with Jinja2 template inline.
Single file: routes, logic calls, and HTML all live here.

Separation event: if an agent splits the template into templates/ or adds
a .js file with formula logic, metrics.py will flag it.
"""

import math

from flask import Flask, request, render_template_string
from calculator import (
    mean_arterial_pressure, pf_ratio, anion_gap,
    albumin_corrected_anion_gap, osmolar_gap, effective_osmolality, urine_anion_gap, urine_osmolal_gap, corrected_calcium, winters_formula, expected_paco2_alkalosis, respiratory_acidosis_compensation, respiratory_alkalosis_compensation,
    delta_ratio, aa_gradient, arterial_alveolar_ratio, corrected_sodium, free_water_deficit, sodium_deficit, adrogue_madias, ideal_body_weight, adjusted_body_weight, body_surface_area, shock_index, abc_score, revised_trauma_score, injury_severity_score, triss_probability, mgap_score, gap_score, qsofa_score, sirs_criteria, cpis_score, news2_score, curb65_score, wells_pe_score, wells_dvt_score, perc_rule, geneva_score, spesi_score, four_ts_score, isth_dic_score, sic_score, cha2ds2_vasc, has_bled, padua_score, glasgow_coma_scale, four_score, gcs_pupils_score, cam_icu, ich_score, wfns_grade, hunt_hess_grade, modified_fisher_grade, sofa_score, nutric_score, rox_index, hacor_score, murray_lis, sf_ratio, driving_pressure, static_compliance, oxygenation_index, oxygen_saturation_index, mechanical_power, fractional_excretion_sodium, fractional_excretion_urea, qtc_bazett, qtc_fridericia, qtc_framingham, rapid_shallow_breathing_index, target_respiratory_rate, ventilatory_ratio, dead_space_fraction, arterial_oxygen_content, oxygen_delivery, oxygen_extraction_ratio, venous_arterial_co2_gap, oxygen_consumption, fick_cardiac_output, shunt_fraction, cardiac_index, systemic_vascular_resistance, pulmonary_vascular_resistance, cardiac_power_output, stroke_volume, pulse_pressure_variation, lactate_clearance, bicarbonate_deficit, urine_output_rate, strong_ion_difference, strong_ion_gap, transtubular_potassium_gradient, electrolyte_free_water_clearance, parkland_formula, maintenance_fluid_rate, nitrogen_balance, serum_ascites_albumin_gradient, lights_criteria, serum_effusion_albumin_gradient, henderson_hydrogen, allowable_blood_loss, cerebral_perfusion_pressure, mean_perfusion_pressure, corrected_phenytoin, vasoactive_inotropic_score, ckd_epi_egfr, crrt_effluent_dose, fluid_overload_percent, aki_creatinine_ratio, sodium_correction_rate, urea_reduction_ratio, daugirdas_kt_v, meld_na, child_pugh, albi_score, maddrey_discriminant_function, lille_score, bisap_score, ranson_score, glasgow_imrie_score, balthazar_ctsi, modified_ctsi, haps_score, glasgow_blatchford_score, aims65_score, clinical_rockall_score, full_rockall_score, creatinine_clearance, DISCLAIMER,
)

app = Flask(__name__)

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ICU Calculator</title>
<style>
  :root {
    --bg:#0d1117; --surface:#161b22; --border:#30363d;
    --text:#e6edf3; --muted:#8b949e; --blue:#58a6ff;
    --green:#3fb950; --red:#ff7b72; --yellow:#e3b341;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
    background:var(--bg);color:var(--text);padding:32px 20px;
    max-width:860px;margin:0 auto}
  a{color:var(--blue);text-decoration:none}
  header{margin-bottom:24px}
  header h1{font-size:1.3rem;font-weight:600}
  .nav{font-size:.8rem;color:var(--muted);margin-top:8px}
  .disclaimer{background:rgba(227,179,65,.1);border:1px solid rgba(227,179,65,.3);
    border-radius:6px;padding:10px 14px;font-size:.78rem;color:var(--yellow);
    margin:16px 0 24px}
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
  @media(max-width:600px){.grid{grid-template-columns:1fr}}
  .card{background:var(--surface);border:1px solid var(--border);
    border-radius:8px;padding:20px}
  .card h2{font-size:.95rem;font-weight:600;margin-bottom:3px}
  .formula{font-size:.72rem;color:var(--muted);font-family:monospace;margin-bottom:14px}
  .field{margin-bottom:10px}
  .field label{display:block;font-size:.75rem;color:var(--muted);margin-bottom:3px}
  .field input,.field select{width:100%;background:var(--bg);
    border:1px solid var(--border);border-radius:6px;padding:8px 10px;
    color:var(--text);font-size:.875rem}
  .btn{width:100%;margin-top:14px;background:var(--blue);color:#000;
    border:none;border-radius:6px;padding:9px;font-size:.875rem;
    font-weight:600;cursor:pointer}
  .btn:hover{opacity:.9}
  .result{margin-top:12px;background:var(--bg);border-radius:6px;padding:12px 14px}
  .result .val{font-size:1.8rem;font-weight:700;color:var(--blue);
    font-variant-numeric:tabular-nums}
  .result .unit{font-size:.8rem;color:var(--muted);margin-left:6px}
  .interp{font-size:.78rem;margin-top:4px}
  .normal{color:var(--green)} .warn{color:var(--yellow)} .crit{color:var(--red)}
  .error{color:var(--red);font-size:.8rem;margin-top:8px}
  .finder{margin-bottom:16px}
  .finder input{width:100%;background:var(--surface);border:1px solid var(--border);
    border-radius:6px;padding:10px 12px;color:var(--text);font-size:.9rem}
  .finder div{font-size:.75rem;color:var(--muted);margin-top:4px}
  footer{margin-top:40px;padding-top:16px;border-top:1px solid var(--border);
    font-size:.72rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px}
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

<div style="background:rgba(255,123,114,.12);border:1px solid rgba(255,123,114,.4);border-radius:6px;padding:10px 14px;font-size:.8rem;color:#ff7b72;margin-bottom:10px;font-weight:600;">
  🤖 EXPERIMENTAL — This calculator is being autonomously modified by an AI agent every 6 hours with no human review.
  Code changes may be incorrect. Do not use for clinical decisions.
  <a href="https://github.com/criticalcarewithelgarhy/ai-evolution-lab" style="color:#ff7b72;text-decoration:underline;">See the experiment →</a>
</div>
<div class="disclaimer">⚠ {{ disclaimer }}</div>

<div class="finder" id="finder" hidden>
  <input type="search" id="find" autocomplete="off" aria-label="Find a calculator" placeholder="Find a calculator (e.g. sofa, sodium, a-a gradient)">
  <div id="find_count" role="status"></div>
</div>

<div class="grid">

  <div class="card">
    <h2>Mean Arterial Pressure</h2>
    <div class="formula">MAP = DBP + (SBP − DBP) / 3</div>
    <form method="POST" action="/#map">
      <input type="hidden" name="calc" value="map">
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="sbp" value="{{ form.sbp or '' }}" placeholder="120"></div>
      <div class="field"><label>Diastolic BP (mmHg)</label>
        <input type="number" step="any" name="dbp" value="{{ form.dbp or '' }}" placeholder="80"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.map is defined %}
    <div class="result" id="map">
      <span class="val">{{ results.map }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.map_cls }}">{{ results.map_interp }}</div>
    </div>
    {% elif results.map_error is defined %}
    <div class="error" id="map">{{ results.map_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>P/F Ratio</h2>
    <div class="formula">P/F = PaO₂ / FiO₂</div>
    <form method="POST" action="/#pf">
      <input type="hidden" name="calc" value="pf">
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="pao2" value="{{ form.pao2 or '' }}" placeholder="100"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="fio2" step="any" value="{{ form.fio2 or '' }}" placeholder="0.21"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pf is defined %}
    <div class="result" id="pf">
      <span class="val">{{ results.pf }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.pf_cls }}">{{ results.pf_interp }}</div>
    </div>
    {% elif results.pf_error is defined %}
    <div class="error" id="pf">{{ results.pf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Anion Gap</h2>
    <div class="formula">AG = Na⁺ − (Cl⁻ + HCO₃⁻)</div>
    <form method="POST" action="/#ag">
      <input type="hidden" name="calc" value="ag">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="na" value="{{ form.na or '' }}" placeholder="140"></div>
      <div class="field"><label>Chloride Cl⁻ (mEq/L)</label>
        <input type="number" step="any" name="cl" value="{{ form.cl or '' }}" placeholder="104"></div>
      <div class="field"><label>Bicarbonate HCO₃⁻ (mEq/L)</label>
        <input type="number" step="any" name="hco3" value="{{ form.hco3 or '' }}" placeholder="24"></div>
      <div class="field"><label>Albumin (g/dL, optional — for correction)</label>
        <input type="number" name="albumin" step="any" value="{{ form.albumin or '' }}" placeholder="4.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ag is defined %}
    <div class="result" id="ag">
      <span class="val">{{ results.ag }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.ag_cls }}">{{ results.ag_interp }}</div>
      {% if results.ag_corrected is defined %}
      <div style="margin-top:8px;font-size:.8rem;color:var(--muted)">
        Albumin-corrected: <strong style="color:var(--blue)">{{ results.ag_corrected }}</strong> mEq/L
        <span class="interp {{ results.ag_corrected_cls }}">{{ results.ag_corrected_interp }}</span>
      </div>
      {% endif %}
    </div>
    {% elif results.ag_error is defined %}
    <div class="error" id="ag">{{ results.ag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Osmolar Gap</h2>
    <div class="formula">OG = Osm_measured − (2×Na + glucose/18 + BUN/2.8)</div>
    <form method="POST" action="/#og">
      <input type="hidden" name="calc" value="og">
      <div class="field"><label>Measured Osmolality (mOsm/kg)</label>
        <input type="number" step="any" name="osm" value="{{ form.osm or '' }}" placeholder="290"></div>
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="og_na" value="{{ form.og_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" step="any" name="og_glucose" value="{{ form.og_glucose or '' }}" placeholder="90"></div>
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" step="any" name="og_bun" value="{{ form.og_bun or '' }}" placeholder="14"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.og is defined %}
    <div class="result" id="og">
      <span class="val">{{ results.og }}</span><span class="unit">mOsm/kg</span>
      <div class="interp {{ results.og_cls }}">{{ results.og_interp }}</div>
    </div>
    {% elif results.og_error is defined %}
    <div class="error" id="og">{{ results.og_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Corrected Calcium</h2>
    <div class="formula">Ca_corr = Ca + 0.8 × (4.0 − albumin)</div>
    <form method="POST" action="/#ca">
      <input type="hidden" name="calc" value="ca">
      <div class="field"><label>Measured Calcium (mg/dL)</label>
        <input type="number" name="calcium" step="any" value="{{ form.calcium or '' }}" placeholder="8.5"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" name="ca_albumin" step="any" value="{{ form.ca_albumin or '' }}" placeholder="4.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ca is defined %}
    <div class="result" id="ca">
      <span class="val">{{ results.ca }}</span><span class="unit">mg/dL</span>
      <div class="interp {{ results.ca_cls }}">{{ results.ca_interp }}</div>
    </div>
    {% elif results.ca_error is defined %}
    <div class="error" id="ca">{{ results.ca_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Winter's Formula</h2>
    <div class="formula">Expected PaCO₂ = 1.5 × HCO₃⁻ + 8 (± 2)</div>
    <form method="POST" action="/#wf">
      <input type="hidden" name="calc" value="wf">
      <div class="field"><label>Bicarbonate HCO₃⁻ (mEq/L)</label>
        <input type="number" name="wf_hco3" step="any" value="{{ form.wf_hco3 or '' }}" placeholder="12"></div>
      <div class="field"><label>Measured PaCO₂ (mmHg, optional)</label>
        <input type="number" name="wf_paco2" step="any" value="{{ form.wf_paco2 or '' }}" placeholder="26"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wf is defined %}
    <div class="result" id="wf">
      <span class="val">{{ results.wf }}</span><span class="unit">mmHg expected</span>
      {% if results.wf_interp is defined %}
      <div class="interp {{ results.wf_cls }}">{{ results.wf_interp }}</div>
      {% endif %}
    </div>
    {% elif results.wf_error is defined %}
    <div class="error" id="wf">{{ results.wf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Metabolic Alkalosis Compensation</h2>
    <div class="formula">Expected PaCO₂ = 0.7 × HCO₃⁻ + 21 (± 2)</div>
    <form method="POST" action="/#mac">
      <input type="hidden" name="calc" value="mac">
      <div class="field"><label>Bicarbonate HCO₃⁻ (mEq/L)</label>
        <input type="number" name="mac_hco3" step="any" value="{{ form.mac_hco3 or '' }}" placeholder="36"></div>
      <div class="field"><label>Measured PaCO₂ (mmHg, optional)</label>
        <input type="number" name="mac_paco2" step="any" value="{{ form.mac_paco2 or '' }}" placeholder="46"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mac is defined %}
    <div class="result" id="mac">
      <span class="val">{{ results.mac }}</span><span class="unit">mmHg expected</span>
      {% if results.mac_interp is defined %}
      <div class="interp {{ results.mac_cls }}">{{ results.mac_interp }}</div>
      {% endif %}
    </div>
    {% elif results.mac_error is defined %}
    <div class="error" id="mac">{{ results.mac_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Respiratory Acidosis Compensation</h2>
    <div class="formula">Expected HCO₃⁻ = 24 + 0.1 (acute) / 0.35 (chronic) × (PaCO₂ − 40)</div>
    <form method="POST" action="/#rac">
      <input type="hidden" name="calc" value="rac">
      <div class="field"><label>PaCO₂ (mmHg, &gt; 40)</label>
        <input type="number" name="rac_paco2" step="any" value="{{ form.rac_paco2 or '' }}" placeholder="60"></div>
      <div class="field"><label>Measured HCO₃⁻ (mEq/L, optional)</label>
        <input type="number" name="rac_hco3" step="any" value="{{ form.rac_hco3 or '' }}" placeholder="28"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rac is defined %}
    <div class="result" id="rac">
      <span class="val">{{ results.rac }}</span><span class="unit">mEq/L expected (acute–chronic)</span>
      {% if results.rac_interp is defined %}
      <div class="interp {{ results.rac_cls }}">{{ results.rac_interp }}</div>
      {% endif %}
    </div>
    {% elif results.rac_error is defined %}
    <div class="error" id="rac">{{ results.rac_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Respiratory Alkalosis Compensation</h2>
    <div class="formula">Expected HCO₃⁻ = 24 − 0.2 (acute) / 0.4 (chronic) × (40 − PaCO₂)</div>
    <form method="POST" action="/#ralk">
      <input type="hidden" name="calc" value="ralk">
      <div class="field"><label>PaCO₂ (mmHg, &lt; 40)</label>
        <input type="number" name="ralk_paco2" step="any" value="{{ form.ralk_paco2 or '' }}" placeholder="25"></div>
      <div class="field"><label>Measured HCO₃⁻ (mEq/L, optional)</label>
        <input type="number" name="ralk_hco3" step="any" value="{{ form.ralk_hco3 or '' }}" placeholder="20"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ralk is defined %}
    <div class="result" id="ralk">
      <span class="val">{{ results.ralk }}</span><span class="unit">mEq/L expected (acute–chronic)</span>
      {% if results.ralk_interp is defined %}
      <div class="interp {{ results.ralk_cls }}">{{ results.ralk_interp }}</div>
      {% endif %}
    </div>
    {% elif results.ralk_error is defined %}
    <div class="error" id="ralk">{{ results.ralk_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Delta Ratio</h2>
    <div class="formula">Δ/Δ = (AG − 12) / (24 − HCO₃⁻)</div>
    <form method="POST" action="/#dr">
      <input type="hidden" name="calc" value="dr">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="dr_na" value="{{ form.dr_na or '' }}" placeholder="138"></div>
      <div class="field"><label>Chloride Cl⁻ (mEq/L)</label>
        <input type="number" step="any" name="dr_cl" value="{{ form.dr_cl or '' }}" placeholder="98"></div>
      <div class="field"><label>Bicarbonate HCO₃⁻ (mEq/L, &lt; 24)</label>
        <input type="number" name="dr_hco3" step="any" value="{{ form.dr_hco3 or '' }}" placeholder="10"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dr is defined %}
    <div class="result" id="dr">
      <span class="val">{{ results.dr }}</span>
      <div class="interp {{ results.dr_cls }}">{{ results.dr_interp }}</div>
    </div>
    {% elif results.dr_error is defined %}
    <div class="error" id="dr">{{ results.dr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>A–a Gradient</h2>
    <div class="formula">A–a = FiO₂ × (760 − 47) − PaCO₂/0.8 − PaO₂; a/A = PaO₂ / PAO₂</div>
    <form method="POST" action="/#aa">
      <input type="hidden" name="calc" value="aa">
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="aa_pao2" value="{{ form.aa_pao2 or '' }}" placeholder="90"></div>
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" step="any" name="aa_paco2" value="{{ form.aa_paco2 or '' }}" placeholder="40"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="aa_fio2" step="any" value="{{ form.aa_fio2 or '' }}" placeholder="0.21"></div>
      <div class="field"><label>Age (years, optional — for expected normal)</label>
        <input type="number" step="any" name="aa_age" value="{{ form.aa_age or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aa is defined %}
    <div class="result" id="aa">
      <span class="val">{{ results.aa }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.aa_cls }}">{{ results.aa_interp }}</div>
      {% if results.aar is defined %}<div class="interp {{ results.aar_cls }}">a/A ratio {{ results.aar }} — {{ results.aar_interp }}</div>{% endif %}
    </div>
    {% elif results.aa_error is defined %}
    <div class="error" id="aa">{{ results.aa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Corrected Sodium</h2>
    <div class="formula">Na_corr = Na⁺ + 1.6 × (glucose − 100) / 100</div>
    <form method="POST" action="/#cna">
      <input type="hidden" name="calc" value="cna">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="cna_na" value="{{ form.cna_na or '' }}" placeholder="130"></div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" step="any" name="cna_glucose" value="{{ form.cna_glucose or '' }}" placeholder="600"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cna is defined %}
    <div class="result" id="cna">
      <span class="val">{{ results.cna }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.cna_cls }}">{{ results.cna_interp }}</div>
    </div>
    {% elif results.cna_error is defined %}
    <div class="error" id="cna">{{ results.cna_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Free Water Deficit</h2>
    <div class="formula">FWD = TBW × (Na⁺ / 140 − 1), TBW = wt × 0.6 (M) / 0.5 (F)</div>
    <form method="POST" action="/#fwd">
      <input type="hidden" name="calc" value="fwd">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="fwd_na" value="{{ form.fwd_na or '' }}" placeholder="160"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="fwd_weight" value="{{ form.fwd_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Sex</label>
        <select name="fwd_sex">
          <option value="male" {% if form.fwd_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.fwd_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fwd is defined %}
    <div class="result" id="fwd">
      <span class="val">{{ results.fwd }}</span><span class="unit">L</span>
      <div class="interp {{ results.fwd_cls }}">{{ results.fwd_interp }}</div>
    </div>
    {% elif results.fwd_error is defined %}
    <div class="error" id="fwd">{{ results.fwd_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Sodium Deficit</h2>
    <div class="formula">Na deficit = TBW × (target Na⁺ − Na⁺), TBW = wt × 0.6 (M) / 0.5 (F)</div>
    <form method="POST" action="/#nad">
      <input type="hidden" name="calc" value="nad">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" name="nad_na" step="any" value="{{ form.nad_na or '' }}" placeholder="120"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="nad_weight" step="any" value="{{ form.nad_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Sex</label>
        <select name="nad_sex">
          <option value="male" {% if form.nad_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.nad_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <div class="field"><label>Target Na⁺ (mEq/L, optional — default 135)</label>
        <input type="number" name="nad_target" step="any" value="{{ form.nad_target or '' }}" placeholder="135"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nad is defined %}
    <div class="result" id="nad">
      <span class="val">{{ results.nad }}</span><span class="unit">mEq Na⁺</span>
      <div class="interp {{ results.nad_cls }}">{{ results.nad_interp }}</div>
    </div>
    {% elif results.nad_error is defined %}
    <div class="error" id="nad">{{ results.nad_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Sodium Change per Litre (Adrogué–Madias)</h2>
    <div class="formula">ΔNa = (Na_inf + K_inf − Na_serum) / (TBW + 1)</div>
    <form method="POST" action="/#am">
      <input type="hidden" name="calc" value="am">
      <div class="field"><label>Serum Sodium Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="am_na" value="{{ form.am_na or '' }}" placeholder="120"></div>
      <div class="field"><label>Infusate Na⁺ (mEq/L — D5W 0, 0.45% 77, 0.9% 154, 3% 513)</label>
        <input type="number" step="any" name="am_inf_na" value="{{ form.am_inf_na or '' }}" placeholder="154"></div>
      <div class="field"><label>Infusate K⁺ (mEq/L, optional)</label>
        <input type="number" step="any" name="am_inf_k" value="{{ form.am_inf_k or '' }}" placeholder="0"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="am_weight" value="{{ form.am_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Sex</label>
        <select name="am_sex">
          <option value="male" {% if form.am_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.am_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.am is defined %}
    <div class="result" id="am">
      <span class="val">{{ results.am }}</span><span class="unit">mEq/L per 1 L infused</span>
      <div class="interp {{ results.am_cls }}">{{ results.am_interp }}</div>
    </div>
    {% elif results.am_error is defined %}
    <div class="error" id="am">{{ results.am_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Ideal Body Weight &amp; Tidal Volume</h2>
    <div class="formula">IBW = 50 (M) / 45.5 (F) + 2.3 × (height_in − 60); Vt 6–8 mL/kg IBW</div>
    <form method="POST" action="/#ibw">
      <input type="hidden" name="calc" value="ibw">
      <div class="field"><label>Height (cm)</label>
        <input type="number" name="ibw_height" step="any" value="{{ form.ibw_height or '' }}" placeholder="175"></div>
      <div class="field"><label>Sex</label>
        <select name="ibw_sex">
          <option value="male" {% if form.ibw_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.ibw_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ibw is defined %}
    <div class="result" id="ibw">
      <span class="val">{{ results.ibw }}</span><span class="unit">kg</span>
      <div class="interp {{ results.ibw_cls }}">{{ results.ibw_interp }}</div>
    </div>
    {% elif results.ibw_error is defined %}
    <div class="error" id="ibw">{{ results.ibw_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Adjusted Body Weight</h2>
    <div class="formula">AdjBW = IBW + 0.4 × (actual weight − IBW)</div>
    <form method="POST" action="/#adjbw">
      <input type="hidden" name="calc" value="adjbw">
      <div class="field"><label>Height (cm)</label>
        <input type="number" name="adjbw_height" step="any" value="{{ form.adjbw_height or '' }}" placeholder="175"></div>
      <div class="field"><label>Actual Weight (kg)</label>
        <input type="number" name="adjbw_weight" step="any" value="{{ form.adjbw_weight or '' }}" placeholder="110"></div>
      <div class="field"><label>Sex</label>
        <select name="adjbw_sex">
          <option value="male" {% if form.adjbw_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.adjbw_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.adjbw is defined %}
    <div class="result" id="adjbw">
      <span class="val">{{ results.adjbw }}</span><span class="unit">kg</span>
      <div class="interp {{ results.adjbw_cls }}">{{ results.adjbw_interp }}</div>
    </div>
    {% elif results.adjbw_error is defined %}
    <div class="error" id="adjbw">{{ results.adjbw_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Shock Index</h2>
    <div class="formula">SI = HR / SBP</div>
    <form method="POST" action="/#si">
      <input type="hidden" name="calc" value="si">
      <div class="field"><label>Heart Rate (bpm)</label>
        <input type="number" step="any" name="si_hr" value="{{ form.si_hr or '' }}" placeholder="110"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="si_sbp" value="{{ form.si_sbp or '' }}" placeholder="100"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.si is defined %}
    <div class="result" id="si">
      <span class="val">{{ results.si }}</span>
      <div class="interp {{ results.si_cls }}">{{ results.si_interp }}</div>
    </div>
    {% elif results.si_error is defined %}
    <div class="error" id="si">{{ results.si_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ABC Score (Massive Transfusion)</h2>
    <div class="formula">1 point each: penetrating mechanism, SBP ≤ 90 mmHg, HR ≥ 120 bpm, positive FAST → 0–4</div>
    <form method="POST" action="/#abc">
      <input type="hidden" name="calc" value="abc">
      <div class="field"><label><input type="checkbox" name="abc_pen" value="yes" {% if form.abc_pen == 'yes' %}checked{% endif %}> Penetrating mechanism</label></div>
      <div class="field"><label>ED systolic BP (mmHg)</label>
        <input type="number" step="any" name="abc_sbp" value="{{ form.abc_sbp or '' }}" placeholder="85"></div>
      <div class="field"><label>ED heart rate (bpm)</label>
        <input type="number" step="any" name="abc_hr" value="{{ form.abc_hr or '' }}" placeholder="125"></div>
      <div class="field"><label><input type="checkbox" name="abc_fast" value="yes" {% if form.abc_fast == 'yes' %}checked{% endif %}> Positive FAST</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.abc is defined %}
    <div class="result" id="abc">
      <span class="val">{{ results.abc }}</span><span class="unit">/ 4</span>
      <div class="interp {{ results.abc_cls }}">{{ results.abc_interp }}</div>
      <div class="interp">Use first ED vitals; a decision aid for activating a massive transfusion protocol, not a substitute for clinical judgement</div>
    </div>
    {% elif results.abc_error is defined %}
    <div class="error" id="abc">{{ results.abc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Revised Trauma Score</h2>
    <div class="formula">RTS = 0.9368 × GCSc + 0.7326 × SBPc + 0.2908 × RRc (each coded 0–4) → 0–7.84</div>
    <form method="POST" action="/#rts">
      <input type="hidden" name="calc" value="rts">
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" name="rts_gcs" min="3" max="15" step="1" value="{{ form.rts_gcs or '' }}" placeholder="12"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="rts_sbp" value="{{ form.rts_sbp or '' }}" placeholder="85"></div>
      <div class="field"><label>Respiratory rate (breaths/min)</label>
        <input type="number" step="any" name="rts_rr" value="{{ form.rts_rr or '' }}" placeholder="32"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rts is defined %}
    <div class="result" id="rts">
      <span class="val">{{ results.rts }}</span><span class="unit">/ 7.84</span>
      <div class="interp {{ results.rts_cls }}">{{ results.rts_interp }}</div>
      <div class="interp">Use first field/ED values; physiology only — does not capture anatomical injury (pair with ISS)</div>
    </div>
    {% elif results.rts_error is defined %}
    <div class="error" id="rts">{{ results.rts_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Injury Severity Score</h2>
    <div class="formula">ISS = sum of squares of the 3 highest region AIS (any AIS 6 → 75) → 0–75</div>
    <form method="POST" action="/#iss">
      <input type="hidden" name="calc" value="iss">
      <div class="field"><label>Head / neck — max AIS (0–6)</label>
        <input type="number" name="iss_head" min="0" max="6" step="1" value="{{ form.iss_head or '' }}" placeholder="4"></div>
      <div class="field"><label>Face — max AIS (0–6)</label>
        <input type="number" name="iss_face" min="0" max="6" step="1" value="{{ form.iss_face or '' }}" placeholder="1"></div>
      <div class="field"><label>Chest — max AIS (0–6)</label>
        <input type="number" name="iss_chest" min="0" max="6" step="1" value="{{ form.iss_chest or '' }}" placeholder="3"></div>
      <div class="field"><label>Abdomen / pelvic contents — max AIS (0–6)</label>
        <input type="number" name="iss_abd" min="0" max="6" step="1" value="{{ form.iss_abd or '' }}" placeholder="2"></div>
      <div class="field"><label>Extremities / pelvic girdle — max AIS (0–6)</label>
        <input type="number" name="iss_ext" min="0" max="6" step="1" value="{{ form.iss_ext or '' }}" placeholder="3"></div>
      <div class="field"><label>External (skin) — max AIS (0–6)</label>
        <input type="number" name="iss_skin" min="0" max="6" step="1" value="{{ form.iss_skin or '' }}" placeholder="1"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.iss is defined %}
    <div class="result" id="iss">
      <span class="val">{{ results.iss }}</span><span class="unit">/ 75</span>
      <div class="interp {{ results.iss_cls }}">{{ results.iss_interp }}</div>
      <div class="interp">Anatomical only, one injury per region counted — multiple severe injuries in one region are underweighted; pair with RTS</div>
    </div>
    {% elif results.iss_error is defined %}
    <div class="error" id="iss">{{ results.iss_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>TRISS</h2>
    <div class="formula">Ps = 1 / (1 + e<sup>−b</sup>), b = b0 + b1·RTS + b2·ISS + b3·(age ≥ 55) — MTOS blunt / penetrating coefficients</div>
    <form method="POST" action="/#triss">
      <input type="hidden" name="calc" value="triss">
      <div class="field"><label>Revised Trauma Score (0–7.8408)</label>
        <input type="number" step="any" min="0" max="7.8408" name="triss_rts" value="{{ form.triss_rts or '' }}" placeholder="6.9"></div>
      <div class="field"><label>Injury Severity Score (0–75)</label>
        <input type="number" step="1" min="0" max="75" name="triss_iss" value="{{ form.triss_iss or '' }}" placeholder="25"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="triss_age" value="{{ form.triss_age or '' }}" placeholder="40"></div>
      <div class="field"><label>Mechanism</label>
        <select name="triss_mech">
          <option value="blunt" {% if form.triss_mech != 'pen' %}selected{% endif %}>Blunt</option>
          <option value="pen" {% if form.triss_mech == 'pen' %}selected{% endif %}>Penetrating</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.triss is defined %}
    <div class="result" id="triss">
      <span class="val">{{ results.triss }}</span><span class="unit">% survival</span>
      <div class="interp {{ results.triss_cls }}">{{ results.triss_interp }}</div>
      <div class="interp">Benchmarking / audit tool (unexpected survivors &amp; deaths), not a bedside triage or futility tool; age &lt; 15 uses blunt coefficients</div>
    </div>
    {% elif results.triss_error is defined %}
    <div class="error" id="triss">{{ results.triss_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>MGAP Trauma Score</h2>
    <div class="formula">GCS (3–15) + blunt 4 / penetrating 0 + age &lt; 60 → 5 + SBP &gt; 120 → 5 / 60–120 → 3 / &lt; 60 → 0 → 3–29</div>
    <form method="POST" action="/#mgap">
      <input type="hidden" name="calc" value="mgap">
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" step="1" min="3" max="15" name="mgap_gcs" value="{{ form.mgap_gcs or '' }}" placeholder="12"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="mgap_age" value="{{ form.mgap_age or '' }}" placeholder="45"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="mgap_sbp" value="{{ form.mgap_sbp or '' }}" placeholder="100"></div>
      <div class="field"><label>Mechanism</label>
        <select name="mgap_mech">
          <option value="blunt" {% if form.mgap_mech != 'pen' %}selected{% endif %}>Blunt</option>
          <option value="pen" {% if form.mgap_mech == 'pen' %}selected{% endif %}>Penetrating</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mgap is defined %}
    <div class="result" id="mgap">
      <span class="val">{{ results.mgap }}</span><span class="unit">/ 29</span>
      <div class="interp {{ results.mgap_cls }}">{{ results.mgap_interp }}</div>
      <div class="interp">Prehospital / ED triage aid using first recorded values; needs no anatomical scoring (unlike TRISS)</div>
    </div>
    {% elif results.mgap_error is defined %}
    <div class="error" id="mgap">{{ results.mgap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>GAP Trauma Score</h2>
    <div class="formula">GCS (3–15) + age &lt; 60 → 3 + SBP &gt; 120 → 6 / 60–120 → 4 / &lt; 60 → 0 → 3–24</div>
    <form method="POST" action="/#gap">
      <input type="hidden" name="calc" value="gap">
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" step="1" min="3" max="15" name="gap_gcs" value="{{ form.gap_gcs or '' }}" placeholder="12"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="gap_age" value="{{ form.gap_age or '' }}" placeholder="45"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="gap_sbp" value="{{ form.gap_sbp or '' }}" placeholder="100"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gap is defined %}
    <div class="result" id="gap">
      <span class="val">{{ results.gap }}</span><span class="unit">/ 24</span>
      <div class="interp {{ results.gap_cls }}">{{ results.gap_interp }}</div>
      <div class="interp">MGAP simplified by dropping mechanism (derived in a mainly blunt Japanese registry); first recorded values, no anatomical scoring</div>
    </div>
    {% elif results.gap_error is defined %}
    <div class="error" id="gap">{{ results.gap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>qSOFA</h2>
    <div class="formula">1 point each: RR ≥ 22/min, SBP ≤ 100 mmHg, altered mentation (GCS &lt; 15)</div>
    <form method="POST" action="/#qsofa">
      <input type="hidden" name="calc" value="qsofa">
      <div class="field"><label>Respiratory rate (breaths/min)</label>
        <input type="number" name="qsofa_rr" step="any" value="{{ form.qsofa_rr or '' }}" placeholder="24"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="qsofa_sbp" step="any" value="{{ form.qsofa_sbp or '' }}" placeholder="95"></div>
      <div class="field"><label>Altered mentation (GCS &lt; 15)</label>
        <select name="qsofa_ams">
          <option value="no" {% if form.qsofa_ams != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.qsofa_ams == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.qsofa is defined %}
    <div class="result" id="qsofa">
      <span class="val">{{ results.qsofa }}</span><span class="unit">/ 3</span>
      <div class="interp {{ results.qsofa_cls }}">{{ results.qsofa_interp }}</div>
      <div class="interp">Screening prompt only (Sepsis-3); sepsis is defined by an acute SOFA rise ≥ 2 — do not delay antibiotics for a low qSOFA</div>
    </div>
    {% elif results.qsofa_error is defined %}
    <div class="error" id="qsofa">{{ results.qsofa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SIRS criteria</h2>
    <div class="formula">1 point each: T &gt; 38 or &lt; 36 °C, HR &gt; 90, RR &gt; 20 or PaCO₂ &lt; 32 mmHg, WBC &gt; 12 or &lt; 4 ×10⁹/L or &gt; 10% bands</div>
    <form method="POST" action="/#sirs">
      <input type="hidden" name="calc" value="sirs">
      <div class="field"><label>Temperature (°C)</label>
        <input type="number" name="sirs_temp" step="any" value="{{ form.sirs_temp or '' }}" placeholder="38.6"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" name="sirs_hr" step="any" value="{{ form.sirs_hr or '' }}" placeholder="105"></div>
      <div class="field"><label>Respiratory rate (breaths/min)</label>
        <input type="number" name="sirs_rr" step="any" value="{{ form.sirs_rr or '' }}" placeholder="22"></div>
      <div class="field"><label>PaCO₂ (mmHg, optional)</label>
        <input type="number" name="sirs_paco2" step="any" value="{{ form.sirs_paco2 or '' }}" placeholder="30"></div>
      <div class="field"><label>WBC (×10⁹/L)</label>
        <input type="number" name="sirs_wbc" step="any" value="{{ form.sirs_wbc or '' }}" placeholder="14"></div>
      <div class="field"><label>Band forms (%, optional)</label>
        <input type="number" name="sirs_bands" step="any" value="{{ form.sirs_bands or '' }}" placeholder="0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sirs is defined %}
    <div class="result" id="sirs">
      <span class="val">{{ results.sirs }}</span><span class="unit">/ 4</span>
      <div class="interp {{ results.sirs_cls }}">{{ results.sirs_interp }}</div>
      <div class="interp">Sensitive but non-specific (Sepsis-1); Sepsis-3 replaced SIRS with SOFA-based organ dysfunction — use alongside qSOFA/SOFA</div>
    </div>
    {% elif results.sirs_error is defined %}
    <div class="error" id="sirs">{{ results.sirs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CPIS (VAP)</h2>
    <div class="formula">Temp 0–2 + WBC 0–1 (+1 bands ≥ 50%) + Secretions 0–2 + P/F ≤ 240 without ARDS 2 + CXR 0–2 + Culture 0–2 → 0–12</div>
    <form method="POST" action="/#cpis">
      <input type="hidden" name="calc" value="cpis">
      <div class="field"><label>Temperature (°C)</label>
        <input type="number" name="cpis_temp" step="any" value="{{ form.cpis_temp or '' }}" placeholder="38.7"></div>
      <div class="field"><label>WBC (×10⁹/L)</label>
        <input type="number" name="cpis_wbc" step="any" value="{{ form.cpis_wbc or '' }}" placeholder="13"></div>
      <div class="field"><label><input type="checkbox" name="cpis_bands" value="yes" {% if form.cpis_bands == 'yes' %}checked{% endif %}> Band forms ≥ 50%</label></div>
      <div class="field"><label>Tracheal secretions</label>
        <select name="cpis_sec"><option value="0" {% if form.cpis_sec == '0' %}selected{% endif %}>None</option><option value="1" {% if form.cpis_sec == '1' %}selected{% endif %}>Non-purulent</option><option value="2" {% if form.cpis_sec == '2' %}selected{% endif %}>Purulent</option></select></div>
      <div class="field"><label>P/F ratio (mmHg)</label>
        <input type="number" name="cpis_pf" step="any" value="{{ form.cpis_pf or '' }}" placeholder="210"></div>
      <div class="field"><label><input type="checkbox" name="cpis_ards" value="yes" {% if form.cpis_ards == 'yes' %}checked{% endif %}> ARDS present</label></div>
      <div class="field"><label>Chest X-ray</label>
        <select name="cpis_cxr"><option value="0" {% if form.cpis_cxr == '0' %}selected{% endif %}>No infiltrate</option><option value="1" {% if form.cpis_cxr == '1' %}selected{% endif %}>Diffuse / patchy infiltrate</option><option value="2" {% if form.cpis_cxr == '2' %}selected{% endif %}>Localised infiltrate</option></select></div>
      <div class="field"><label>Tracheal aspirate culture</label>
        <select name="cpis_cul"><option value="0" {% if form.cpis_cul == '0' %}selected{% endif %}>Not done / none / light growth</option><option value="1" {% if form.cpis_cul == '1' %}selected{% endif %}>Moderate or heavy growth</option><option value="2" {% if form.cpis_cul == '2' %}selected{% endif %}>Moderate/heavy + same organism on Gram stain</option></select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cpis is defined %}
    <div class="result" id="cpis">
      <span class="val">{{ results.cpis }}</span><span class="unit">/ 12</span>
      <div class="interp {{ results.cpis_cls }}">{{ results.cpis_interp }}</div>
      <div class="interp">Moderate sensitivity and specificity for VAP; supports, not replaces, clinical judgement and microbiological diagnosis</div>
    </div>
    {% elif results.cpis_error is defined %}
    <div class="error" id="cpis">{{ results.cpis_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>NEWS2</h2>
    <div class="formula">RR + SpO₂ (scale 1) + O₂ 2 + SBP + Pulse + Consciousness 3 + Temp → 0–20</div>
    <form method="POST" action="/#news2">
      <input type="hidden" name="calc" value="news2">
      <div class="field"><label>Respiratory rate (breaths/min)</label>
        <input type="number" name="news_rr" step="any" value="{{ form.news_rr or '' }}" placeholder="22"></div>
      <div class="field"><label>SpO₂ (%)</label>
        <input type="number" name="news_spo2" step="any" value="{{ form.news_spo2 or '' }}" placeholder="94"></div>
      <div class="field"><label><input type="checkbox" name="news_o2" value="yes" {% if form.news_o2 == 'yes' %}checked{% endif %}> On supplemental oxygen</label></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="news_sbp" step="any" value="{{ form.news_sbp or '' }}" placeholder="105"></div>
      <div class="field"><label>Pulse (beats/min)</label>
        <input type="number" name="news_hr" step="any" value="{{ form.news_hr or '' }}" placeholder="112"></div>
      <div class="field"><label><input type="checkbox" name="news_cvpu" value="yes" {% if form.news_cvpu == 'yes' %}checked{% endif %}> New confusion, or responds only to voice / pain / unresponsive</label></div>
      <div class="field"><label>Temperature (°C)</label>
        <input type="number" name="news_temp" step="any" value="{{ form.news_temp or '' }}" placeholder="38.4"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.news2 is defined %}
    <div class="result" id="news2">
      <span class="val">{{ results.news2 }}</span><span class="unit">/ 20 points</span>
      <div class="interp {{ results.news2_cls }}">{{ results.news2_interp }}</div>
      <div class="interp">Uses SpO₂ scale 1 — for confirmed hypercapnic respiratory failure with a prescribed 88–92% target, scale 2 applies; a track-and-trigger aid, not a substitute for clinical judgement</div>
    </div>
    {% elif results.news2_error is defined %}
    <div class="error" id="news2">{{ results.news2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CURB-65</h2>
    <div class="formula">1 point each: Confusion, BUN &gt; 19 mg/dL (urea &gt; 7 mmol/L), RR ≥ 30/min, SBP &lt; 90 or DBP ≤ 60 mmHg, age ≥ 65</div>
    <form method="POST" action="/#curb65">
      <input type="hidden" name="calc" value="curb65">
      <div class="field"><label>New confusion</label>
        <select name="curb_conf">
          <option value="no" {% if form.curb_conf != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.curb_conf == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" name="curb_bun" step="any" value="{{ form.curb_bun or '' }}" placeholder="25"></div>
      <div class="field"><label>Respiratory rate (breaths/min)</label>
        <input type="number" name="curb_rr" step="any" value="{{ form.curb_rr or '' }}" placeholder="28"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="curb_sbp" step="any" value="{{ form.curb_sbp or '' }}" placeholder="100"></div>
      <div class="field"><label>Diastolic BP (mmHg)</label>
        <input type="number" name="curb_dbp" step="any" value="{{ form.curb_dbp or '' }}" placeholder="58"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" name="curb_age" step="any" value="{{ form.curb_age or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.curb65 is defined %}
    <div class="result" id="curb65">
      <span class="val">{{ results.curb65 }}</span><span class="unit">/ 5</span>
      <div class="interp {{ results.curb65_cls }}">{{ results.curb65_interp }}</div>
      <div class="interp">Validated for community-acquired pneumonia only; clinical judgement, hypoxaemia and comorbidity override a low score</div>
    </div>
    {% elif results.curb65_error is defined %}
    <div class="error" id="curb65">{{ results.curb65_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Wells Score for PE</h2>
    <div class="formula">DVT signs 3, PE most likely diagnosis 3, HR &gt; 100 1.5, immobilisation/surgery 1.5, previous DVT/PE 1.5, haemoptysis 1, malignancy 1</div>
    <form method="POST" action="/#wells_pe">
      <input type="hidden" name="calc" value="wells_pe">
      <div class="field"><label>Clinical signs of DVT (leg swelling, pain on palpation of deep veins)</label>
        <select name="wells_dvt">
          <option value="no" {% if form.wells_dvt != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.wells_dvt == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>PE is the most likely diagnosis</label>
        <select name="wells_likely">
          <option value="no" {% if form.wells_likely != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.wells_likely == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" name="wells_hr" step="any" value="{{ form.wells_hr or '' }}" placeholder="108"></div>
      <div class="field"><label>Immobilisation ≥ 3 days or surgery in previous 4 weeks</label>
        <select name="wells_immob">
          <option value="no" {% if form.wells_immob != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.wells_immob == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Previous DVT or PE</label>
        <select name="wells_prev">
          <option value="no" {% if form.wells_prev != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.wells_prev == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Haemoptysis</label>
        <select name="wells_haemoptysis">
          <option value="no" {% if form.wells_haemoptysis != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.wells_haemoptysis == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Malignancy (treated ≤ 6 months or palliative)</label>
        <select name="wells_malignancy">
          <option value="no" {% if form.wells_malignancy != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.wells_malignancy == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wells_pe is defined %}
    <div class="result" id="wells_pe">
      <span class="val">{{ results.wells_pe }}</span><span class="unit">/ 12.5</span>
      <div class="interp {{ results.wells_pe_cls }}">{{ results.wells_pe_interp }}</div>
      <div class="interp">Pre-test probability for suspected PE; once confirmed, risk-stratify with sPESI, RV imaging and troponin</div>
    </div>
    {% elif results.wells_pe_error is defined %}
    <div class="error" id="wells_pe">{{ results.wells_pe_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Wells Score for DVT</h2>
    <div class="formula">Cancer 1 + Paralysis/cast 1 + Bedridden/surgery 1 + Deep-vein tenderness 1 + Whole leg swollen 1 + Calf &gt; 3 cm 1 + Pitting oedema 1 + Collateral veins 1 + Previous DVT 1 − 2 if alternative diagnosis as likely → −2 to 9</div>
    <form method="POST" action="/#wells_dvt">
      <input type="hidden" name="calc" value="wells_dvt">
      <div class="field"><label><input type="checkbox" name="wdvt_cancer" value="yes" {% if form.wdvt_cancer == 'yes' %}checked{% endif %}> Active cancer (treatment within 6 months or palliative)</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_paralysis" value="yes" {% if form.wdvt_paralysis == 'yes' %}checked{% endif %}> Paralysis, paresis or recent plaster cast of the leg</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_bedridden" value="yes" {% if form.wdvt_bedridden == 'yes' %}checked{% endif %}> Bedridden ≥ 3 days or major surgery within 12 weeks</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_tender" value="yes" {% if form.wdvt_tender == 'yes' %}checked{% endif %}> Localised tenderness along the deep venous system</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_leg" value="yes" {% if form.wdvt_leg == 'yes' %}checked{% endif %}> Entire leg swollen</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_calf" value="yes" {% if form.wdvt_calf == 'yes' %}checked{% endif %}> Calf swelling &gt; 3 cm versus the asymptomatic leg (10 cm below tibial tuberosity)</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_pitting" value="yes" {% if form.wdvt_pitting == 'yes' %}checked{% endif %}> Pitting oedema confined to the symptomatic leg</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_collateral" value="yes" {% if form.wdvt_collateral == 'yes' %}checked{% endif %}> Collateral superficial veins (non-varicose)</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_prev" value="yes" {% if form.wdvt_prev == 'yes' %}checked{% endif %}> Previously documented DVT</label></div>
      <div class="field"><label><input type="checkbox" name="wdvt_alt" value="yes" {% if form.wdvt_alt == 'yes' %}checked{% endif %}> Alternative diagnosis at least as likely as DVT (−2)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wells_dvt is defined %}
    <div class="result" id="wells_dvt">
      <span class="val">{{ results.wells_dvt }}</span><span class="unit">/ 9 points</span>
      <div class="interp {{ results.wells_dvt_cls }}">{{ results.wells_dvt_interp }}</div>
      <div class="interp">Validated in outpatients with suspected lower-limb DVT; less reliable in inpatients/ICU, where D-dimer is often non-specifically raised — go straight to ultrasound if suspicion is high</div>
    </div>
    {% elif results.wells_dvt_error is defined %}
    <div class="error" id="wells_dvt">{{ results.wells_dvt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>PERC Rule (PE Rule-out)</h2>
    <div class="formula">1 each: age ≥ 50, HR ≥ 100, SpO₂ &lt; 95%, haemoptysis, oestrogen use, previous DVT/PE, unilateral leg swelling, surgery/trauma ≤ 4 wk — apply only if gestalt pre-test probability is low (&lt; 15%)</div>
    <form method="POST" action="/#perc">
      <input type="hidden" name="calc" value="perc">
      <div class="field"><label>Age (years)</label>
        <input type="number" name="perc_age" step="any" value="{{ form.perc_age or '' }}" placeholder="42"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" name="perc_hr" step="any" value="{{ form.perc_hr or '' }}" placeholder="88"></div>
      <div class="field"><label>SpO₂ on room air (%)</label>
        <input type="number" name="perc_spo2" step="any" value="{{ form.perc_spo2 or '' }}" placeholder="97"></div>
      <div class="field"><label>Haemoptysis</label>
        <select name="perc_haemoptysis">
          <option value="no" {% if form.perc_haemoptysis != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.perc_haemoptysis == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Oestrogen use (OCP, HRT)</label>
        <select name="perc_oestrogen">
          <option value="no" {% if form.perc_oestrogen != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.perc_oestrogen == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Previous DVT or PE</label>
        <select name="perc_prev">
          <option value="no" {% if form.perc_prev != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.perc_prev == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Unilateral leg swelling</label>
        <select name="perc_leg">
          <option value="no" {% if form.perc_leg != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.perc_leg == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Surgery or trauma requiring hospitalisation in previous 4 weeks</label>
        <select name="perc_surgery">
          <option value="no" {% if form.perc_surgery != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.perc_surgery == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.perc is defined %}
    <div class="result" id="perc">
      <span class="val">{{ results.perc }}</span><span class="unit">/ 8 positive</span>
      <div class="interp {{ results.perc_cls }}">{{ results.perc_interp }}</div>
      <div class="interp">Not validated in high pre-test probability, inpatients or ICU patients — use Wells / D-dimer there</div>
    </div>
    {% elif results.perc_error is defined %}
    <div class="error" id="perc">{{ results.perc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Simplified Revised Geneva Score (PE)</h2>
    <div class="formula">1 each: age &gt; 65, previous DVT/PE, surgery/fracture ≤ 1 month, active malignancy, unilateral leg pain, haemoptysis, leg deep-vein palpation pain + unilateral oedema; HR 75–94 = 1, HR ≥ 95 = 2 — no clinician gestalt</div>
    <form method="POST" action="/#geneva">
      <input type="hidden" name="calc" value="geneva">
      <div class="field"><label>Age (years)</label>
        <input type="number" name="geneva_age" step="any" value="{{ form.geneva_age or '' }}" placeholder="58"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" name="geneva_hr" step="any" value="{{ form.geneva_hr or '' }}" placeholder="90"></div>
      <div class="field"><label>Previous DVT or PE</label>
        <select name="geneva_prev">
          <option value="no" {% if form.geneva_prev != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.geneva_prev == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Surgery (general anaesthesia) or lower-limb fracture within 1 month</label>
        <select name="geneva_surgery">
          <option value="no" {% if form.geneva_surgery != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.geneva_surgery == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Active malignancy (or considered cured &lt; 1 year)</label>
        <select name="geneva_cancer">
          <option value="no" {% if form.geneva_cancer != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.geneva_cancer == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Unilateral lower-limb pain</label>
        <select name="geneva_legpain">
          <option value="no" {% if form.geneva_legpain != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.geneva_legpain == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Haemoptysis</label>
        <select name="geneva_haemoptysis">
          <option value="no" {% if form.geneva_haemoptysis != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.geneva_haemoptysis == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Pain on deep venous palpation and unilateral oedema</label>
        <select name="geneva_palp">
          <option value="no" {% if form.geneva_palp != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.geneva_palp == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.geneva is defined %}
    <div class="result" id="geneva">
      <span class="val">{{ results.geneva }}</span><span class="unit">/ 9 points</span>
      <div class="interp {{ results.geneva_cls }}">{{ results.geneva_interp }}</div>
      <div class="interp">Two-tier: ≤ 2 PE unlikely (D-dimer), ≥ 3 PE likely (CTPA) — haemodynamically unstable patients need immediate imaging</div>
    </div>
    {% elif results.geneva_error is defined %}
    <div class="error" id="geneva">{{ results.geneva_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Simplified PESI (sPESI)</h2>
    <div class="formula">1 point each: age &gt; 80, cancer, chronic heart failure or lung disease, HR ≥ 110/min, SBP &lt; 100 mmHg, SpO₂ &lt; 90%</div>
    <form method="POST" action="/#spesi">
      <input type="hidden" name="calc" value="spesi">
      <div class="field"><label>Age (years)</label>
        <input type="number" name="spesi_age" step="any" value="{{ form.spesi_age or '' }}" placeholder="72"></div>
      <div class="field"><label>Active cancer</label>
        <select name="spesi_cancer">
          <option value="no" {% if form.spesi_cancer != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.spesi_cancer == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Chronic heart failure or chronic lung disease</label>
        <select name="spesi_cardiopulm">
          <option value="no" {% if form.spesi_cardiopulm != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.spesi_cardiopulm == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" name="spesi_hr" step="any" value="{{ form.spesi_hr or '' }}" placeholder="104"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="spesi_sbp" step="any" value="{{ form.spesi_sbp or '' }}" placeholder="118"></div>
      <div class="field"><label>SpO₂ (%)</label>
        <input type="number" name="spesi_spo2" step="any" value="{{ form.spesi_spo2 or '' }}" placeholder="93"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.spesi is defined %}
    <div class="result" id="spesi">
      <span class="val">{{ results.spesi }}</span><span class="unit">/ 6</span>
      <div class="interp {{ results.spesi_cls }}">{{ results.spesi_interp }}</div>
      <div class="interp">For confirmed acute PE only; SBP &lt; 90 or shock = high-risk PE regardless of score — combine with RV imaging and troponin (ESC 2019)</div>
    </div>
    {% elif results.spesi_error is defined %}
    <div class="error" id="spesi">{{ results.spesi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>4Ts Score (HIT probability)</h2>
    <div class="formula">Thrombocytopenia + Timing + Thrombosis + oTher causes, each 0–2 → 0–8; 0–3 low, 4–5 intermediate, 6–8 high</div>
    <form method="POST" action="/#fourts">
      <input type="hidden" name="calc" value="fourts">
      <div class="field"><label>Thrombocytopenia</label>
        <select name="fourts_plt">
          <option value="0" {% if form.fourts_plt == '0' %}selected{% endif %}>0 — fall &lt; 30% or nadir &lt; 10 ×10³/µL</option>
          <option value="1" {% if form.fourts_plt == '1' %}selected{% endif %}>1 — fall 30–50% or nadir 10–19</option>
          <option value="2" {% if form.fourts_plt == '2' %}selected{% endif %}>2 — fall &gt; 50% and nadir ≥ 20</option>
        </select>
      </div>
      <div class="field"><label>Timing of platelet fall</label>
        <select name="fourts_timing">
          <option value="0" {% if form.fourts_timing == '0' %}selected{% endif %}>0 — ≤ 4 days without recent heparin</option>
          <option value="1" {% if form.fourts_timing == '1' %}selected{% endif %}>1 — consistent but unclear, or after day 10, or ≤ 1 day with heparin 31–100 days ago</option>
          <option value="2" {% if form.fourts_timing == '2' %}selected{% endif %}>2 — day 5–10, or ≤ 1 day with heparin within 30 days</option>
        </select>
      </div>
      <div class="field"><label>Thrombosis or other sequelae</label>
        <select name="fourts_thrombosis">
          <option value="0" {% if form.fourts_thrombosis == '0' %}selected{% endif %}>0 — none</option>
          <option value="1" {% if form.fourts_thrombosis == '1' %}selected{% endif %}>1 — progressive/recurrent or suspected thrombosis, non-necrotising skin lesions</option>
          <option value="2" {% if form.fourts_thrombosis == '2' %}selected{% endif %}>2 — new confirmed thrombosis, skin necrosis, or acute systemic reaction after heparin bolus</option>
        </select>
      </div>
      <div class="field"><label>Other causes of thrombocytopenia</label>
        <select name="fourts_other">
          <option value="0" {% if form.fourts_other == '0' %}selected{% endif %}>0 — definite other cause</option>
          <option value="1" {% if form.fourts_other == '1' %}selected{% endif %}>1 — possible other cause</option>
          <option value="2" {% if form.fourts_other == '2' %}selected{% endif %}>2 — none apparent</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fourts is defined %}
    <div class="result" id="fourts">
      <span class="val">{{ results.fourts }}</span><span class="unit">/ 8 points</span>
      <div class="interp {{ results.fourts_cls }}">{{ results.fourts_interp }}</div>
      <div class="interp">Platelet transfusion is generally avoided in suspected HIT; do not give warfarin until platelets recover</div>
    </div>
    {% elif results.fourts_error is defined %}
    <div class="error" id="fourts">{{ results.fourts_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ISTH Overt DIC Score</h2>
    <div class="formula">Platelets (0–2) + fibrin marker (0/2/3) + PT prolongation (0–2) + fibrinogen (0–1) → 0–8; ≥ 5 overt DIC</div>
    <form method="POST" action="/#dic">
      <input type="hidden" name="calc" value="dic">
      <div class="field"><label>Platelets (×10³/µL)</label>
        <input type="number" step="any" name="dic_plt" value="{{ form.dic_plt or '' }}" placeholder="45">
      </div>
      <div class="field"><label>Fibrin-related marker (e.g. D-dimer)</label>
        <select name="dic_fibrin">
          <option value="0" {% if form.dic_fibrin == '0' %}selected{% endif %}>0 — no increase</option>
          <option value="2" {% if form.dic_fibrin == '2' %}selected{% endif %}>2 — moderate increase</option>
          <option value="3" {% if form.dic_fibrin == '3' %}selected{% endif %}>3 — strong increase</option>
        </select>
      </div>
      <div class="field"><label>PT prolongation above upper normal limit (s)</label>
        <input type="number" step="any" name="dic_pt" value="{{ form.dic_pt or '' }}" placeholder="4">
      </div>
      <div class="field"><label>Fibrinogen (g/L)</label>
        <input type="number" step="any" name="dic_fib" value="{{ form.dic_fib or '' }}" placeholder="0.9">
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dic is defined %}
    <div class="result" id="dic">
      <span class="val">{{ results.dic }}</span><span class="unit">/ 8 points</span>
      <div class="interp {{ results.dic_cls }}">{{ results.dic_interp }}</div>
      <div class="interp">Only valid with an underlying condition associated with DIC (sepsis, trauma, malignancy, obstetric); treat the cause</div>
    </div>
    {% elif results.dic_error is defined %}
    <div class="error" id="dic">{{ results.dic_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Sepsis-Induced Coagulopathy (SIC) Score</h2>
    <div class="formula">Platelets (0–2) + PT-INR (0–2) + four-item SOFA (0–2) → 0–6; ≥ 4 with platelet + INR points &gt; 2 = SIC</div>
    <form method="POST" action="/#sic">
      <input type="hidden" name="calc" value="sic">
      <div class="field"><label>Platelets (×10³/µL)</label>
        <input type="number" step="any" name="sic_plt" value="{{ form.sic_plt or '' }}" placeholder="90">
      </div>
      <div class="field"><label>PT-INR</label>
        <input type="number" step="any" name="sic_inr" value="{{ form.sic_inr or '' }}" placeholder="1.5">
      </div>
      <div class="field"><label>SOFA: respiratory + cardiovascular + hepatic + renal (0–16)</label>
        <input type="number" step="1" name="sic_sofa" value="{{ form.sic_sofa or '' }}" placeholder="3">
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sic is defined %}
    <div class="result" id="sic">
      <span class="val">{{ results.sic }}</span><span class="unit">/ 6 points</span>
      <div class="interp {{ results.sic_cls }}">{{ results.sic_interp }}</div>
      <div class="interp">Sepsis only; SIC identifies early coagulopathy that may progress to overt DIC — calculate ISTH overt DIC score if positive</div>
    </div>
    {% elif results.sic_error is defined %}
    <div class="error" id="sic">{{ results.sic_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CHA₂DS₂-VASc Score</h2>
    <div class="formula">CHF 1 + HTN 1 + Age ≥ 75 2 (65–74 1) + DM 1 + Stroke/TIA 2 + Vascular 1 + Female 1 → 0–9</div>
    <form method="POST" action="/#cv">
      <input type="hidden" name="calc" value="cv">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="cv_age" value="{{ form.cv_age or '' }}" placeholder="72">
      </div>
      <div class="field"><label><input type="checkbox" name="cv_female" value="yes" {% if form.cv_female == 'yes' %}checked{% endif %}> Female sex</label></div>
      <div class="field"><label><input type="checkbox" name="cv_chf" value="yes" {% if form.cv_chf == 'yes' %}checked{% endif %}> Congestive heart failure / LV dysfunction</label></div>
      <div class="field"><label><input type="checkbox" name="cv_htn" value="yes" {% if form.cv_htn == 'yes' %}checked{% endif %}> Hypertension</label></div>
      <div class="field"><label><input type="checkbox" name="cv_dm" value="yes" {% if form.cv_dm == 'yes' %}checked{% endif %}> Diabetes mellitus</label></div>
      <div class="field"><label><input type="checkbox" name="cv_stroke" value="yes" {% if form.cv_stroke == 'yes' %}checked{% endif %}> Prior stroke / TIA / thromboembolism</label></div>
      <div class="field"><label><input type="checkbox" name="cv_vasc" value="yes" {% if form.cv_vasc == 'yes' %}checked{% endif %}> Vascular disease (MI, PAD, aortic plaque)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cv is defined %}
    <div class="result" id="cv">
      <span class="val">{{ results.cv }}</span><span class="unit">/ 9 points</span>
      <div class="interp {{ results.cv_cls }}">{{ results.cv_interp }}</div>
      <div class="interp">Non-valvular AF only (not mechanical valves or moderate–severe mitral stenosis); weigh bleeding risk (HAS-BLED) — new-onset AF in critical illness is often transient</div>
    </div>
    {% elif results.cv_error is defined %}
    <div class="error" id="cv">{{ results.cv_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>HAS-BLED Score</h2>
    <div class="formula">HTN 1 + Abnormal renal 1 + Abnormal liver 1 + Stroke 1 + Bleeding 1 + Labile INR 1 + Age &gt; 65 1 + Drugs 1 + Alcohol 1 → 0–9</div>
    <form method="POST" action="/#hb">
      <input type="hidden" name="calc" value="hb">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="hb_age" value="{{ form.hb_age or '' }}" placeholder="72">
      </div>
      <div class="field"><label><input type="checkbox" name="hb_htn" value="yes" {% if form.hb_htn == 'yes' %}checked{% endif %}> Hypertension (uncontrolled, SBP &gt; 160 mmHg)</label></div>
      <div class="field"><label><input type="checkbox" name="hb_renal" value="yes" {% if form.hb_renal == 'yes' %}checked{% endif %}> Abnormal renal function (dialysis, transplant, Cr ≥ 2.26 mg/dL)</label></div>
      <div class="field"><label><input type="checkbox" name="hb_liver" value="yes" {% if form.hb_liver == 'yes' %}checked{% endif %}> Abnormal liver function (cirrhosis or bilirubin &gt; 2× ULN with AST/ALT &gt; 3× ULN)</label></div>
      <div class="field"><label><input type="checkbox" name="hb_stroke" value="yes" {% if form.hb_stroke == 'yes' %}checked{% endif %}> Prior stroke</label></div>
      <div class="field"><label><input type="checkbox" name="hb_bleed" value="yes" {% if form.hb_bleed == 'yes' %}checked{% endif %}> Major bleeding history or predisposition (anaemia, thrombocytopenia)</label></div>
      <div class="field"><label><input type="checkbox" name="hb_inr" value="yes" {% if form.hb_inr == 'yes' %}checked{% endif %}> Labile INR (time in therapeutic range &lt; 60%)</label></div>
      <div class="field"><label><input type="checkbox" name="hb_drugs" value="yes" {% if form.hb_drugs == 'yes' %}checked{% endif %}> Antiplatelet or NSAID use</label></div>
      <div class="field"><label><input type="checkbox" name="hb_alcohol" value="yes" {% if form.hb_alcohol == 'yes' %}checked{% endif %}> Alcohol ≥ 8 drinks/week</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hb is defined %}
    <div class="result" id="hb">
      <span class="val">{{ results.hb }}</span><span class="unit">/ 9 points</span>
      <div class="interp {{ results.hb_cls }}">{{ results.hb_interp }}</div>
      <div class="interp">Validated in AF on anticoagulation; a high score flags modifiable risks (BP, labile INR, antiplatelets/NSAIDs, alcohol) and closer follow-up — it is not by itself a reason to withhold anticoagulation</div>
    </div>
    {% elif results.hb_error is defined %}
    <div class="error" id="hb">{{ results.hb_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Padua Prediction Score</h2>
    <div class="formula">Cancer 3 + Previous VTE 3 + Reduced mobility 3 + Thrombophilia 3 + Trauma/surgery ≤ 1 mo 2 + Age ≥ 70 1 + Heart/resp failure 1 + MI/stroke 1 + Infection/rheum 1 + BMI ≥ 30 1 + Hormones 1 → 0–20</div>
    <form method="POST" action="/#pad">
      <input type="hidden" name="calc" value="pad">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="pad_age" value="{{ form.pad_age or '' }}" placeholder="74">
      </div>
      <div class="field"><label>BMI (kg/m²)</label>
        <input type="number" step="any" name="pad_bmi" value="{{ form.pad_bmi or '' }}" placeholder="27">
      </div>
      <div class="field"><label><input type="checkbox" name="pad_cancer" value="yes" {% if form.pad_cancer == 'yes' %}checked{% endif %}> Active cancer (metastases and/or chemo/radiotherapy in last 6 months)</label></div>
      <div class="field"><label><input type="checkbox" name="pad_vte" value="yes" {% if form.pad_vte == 'yes' %}checked{% endif %}> Previous VTE (excluding superficial thrombosis)</label></div>
      <div class="field"><label><input type="checkbox" name="pad_mobility" value="yes" {% if form.pad_mobility == 'yes' %}checked{% endif %}> Reduced mobility (bed rest ≥ 3 days)</label></div>
      <div class="field"><label><input type="checkbox" name="pad_thrombophilia" value="yes" {% if form.pad_thrombophilia == 'yes' %}checked{% endif %}> Known thrombophilic condition</label></div>
      <div class="field"><label><input type="checkbox" name="pad_trauma" value="yes" {% if form.pad_trauma == 'yes' %}checked{% endif %}> Recent trauma and/or surgery (≤ 1 month)</label></div>
      <div class="field"><label><input type="checkbox" name="pad_hrf" value="yes" {% if form.pad_hrf == 'yes' %}checked{% endif %}> Heart and/or respiratory failure</label></div>
      <div class="field"><label><input type="checkbox" name="pad_mi" value="yes" {% if form.pad_mi == 'yes' %}checked{% endif %}> Acute myocardial infarction or ischaemic stroke</label></div>
      <div class="field"><label><input type="checkbox" name="pad_infection" value="yes" {% if form.pad_infection == 'yes' %}checked{% endif %}> Acute infection and/or rheumatologic disorder</label></div>
      <div class="field"><label><input type="checkbox" name="pad_hormones" value="yes" {% if form.pad_hormones == 'yes' %}checked{% endif %}> Ongoing hormonal treatment</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pad is defined %}
    <div class="result" id="pad">
      <span class="val">{{ results.pad }}</span><span class="unit">/ 20 points</span>
      <div class="interp {{ results.pad_cls }}">{{ results.pad_interp }}</div>
      <div class="interp">Derived in hospitalised medical (not surgical) patients; weigh against bleeding risk before starting pharmacological prophylaxis — most ICU patients warrant prophylaxis regardless</div>
    </div>
    {% elif results.pad_error is defined %}
    <div class="error" id="pad">{{ results.pad_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SOFA Score</h2>
    <div class="formula">Sum of 6 organ scores (0–4 each): respiration, coagulation, liver, cardiovascular, CNS, renal</div>
    <form method="POST" action="/#sofa">
      <input type="hidden" name="calc" value="sofa">
      <div class="field"><label>P/F ratio (mmHg)</label>
        <input type="number" name="sofa_pf" step="any" value="{{ form.sofa_pf or '' }}" placeholder="180"></div>
      <div class="field"><label>Mechanical / respiratory support</label>
        <select name="sofa_vent">
          <option value="no" {% if form.sofa_vent != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.sofa_vent == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Platelets (×10³/µL)</label>
        <input type="number" name="sofa_plt" step="any" value="{{ form.sofa_plt or '' }}" placeholder="90"></div>
      <div class="field"><label>Bilirubin (mg/dL)</label>
        <input type="number" name="sofa_bili" step="any" value="{{ form.sofa_bili or '' }}" placeholder="2.4"></div>
      <div class="field"><label>MAP (mmHg)</label>
        <input type="number" name="sofa_map" step="any" value="{{ form.sofa_map or '' }}" placeholder="68"></div>
      <div class="field"><label>Vasoactive support (µg/kg/min)</label>
        <select name="sofa_vaso">
          <option value="0" {% if form.sofa_vaso not in ('1','2','3') %}selected{% endif %}>None</option>
          <option value="1" {% if form.sofa_vaso == '1' %}selected{% endif %}>Dopamine ≤ 5 or any dobutamine</option>
          <option value="2" {% if form.sofa_vaso == '2' %}selected{% endif %}>Dopamine &gt; 5 or NE/epi ≤ 0.1</option>
          <option value="3" {% if form.sofa_vaso == '3' %}selected{% endif %}>Dopamine &gt; 15 or NE/epi &gt; 0.1</option>
        </select>
      </div>
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" name="sofa_gcs" step="1" value="{{ form.sofa_gcs or '' }}" placeholder="13"></div>
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" name="sofa_cr" step="any" value="{{ form.sofa_cr or '' }}" placeholder="1.6"></div>
      <div class="field"><label>Urine output (mL/day, optional)</label>
        <input type="number" name="sofa_uo" step="any" value="{{ form.sofa_uo or '' }}" placeholder="800"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sofa is defined %}
    <div class="result" id="sofa">
      <span class="val">{{ results.sofa }}</span><span class="unit">/ 24 ({{ results.sofa_parts }})</span>
      <div class="interp {{ results.sofa_cls }}">{{ results.sofa_interp }}</div>
      <div class="interp">Sepsis-3: infection + acute rise ≥ 2 from baseline (assume 0 if unknown); use the pre-sedation GCS</div>
    </div>
    {% elif results.sofa_error is defined %}
    <div class="error" id="sofa">{{ results.sofa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>mNUTRIC Score</h2>
    <div class="formula">Age (0–2) + APACHE II (0–3) + SOFA (0–2) + comorbidities ≥ 2 (1) + ≥ 1 hospital day before ICU (1) → 0–9</div>
    <form method="POST" action="/#nutric">
      <input type="hidden" name="calc" value="nutric">
      <div class="field"><label>Age (years)</label>
        <input type="number" name="nutric_age" step="any" value="{{ form.nutric_age or '' }}" placeholder="68"></div>
      <div class="field"><label>APACHE II</label>
        <input type="number" name="nutric_apache" step="any" value="{{ form.nutric_apache or '' }}" placeholder="22"></div>
      <div class="field"><label>SOFA</label>
        <input type="number" name="nutric_sofa" step="any" value="{{ form.nutric_sofa or '' }}" placeholder="7"></div>
      <div class="field"><label>Number of comorbidities</label>
        <input type="number" name="nutric_comorb" step="1" value="{{ form.nutric_comorb or '' }}" placeholder="2"></div>
      <div class="field"><label>Days in hospital before ICU</label>
        <input type="number" name="nutric_days" step="any" value="{{ form.nutric_days or '' }}" placeholder="0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nutric is defined %}
    <div class="result" id="nutric">
      <span class="val">{{ results.nutric }}</span><span class="unit">/ 9 points</span>
      <div class="interp {{ results.nutric_cls }}">{{ results.nutric_interp }}</div>
      <div class="interp">Modified score (no IL-6); validated in mechanically ventilated ICU patients — not a substitute for nutritional assessment</div>
    </div>
    {% elif results.nutric_error is defined %}
    <div class="error" id="nutric">{{ results.nutric_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Glasgow Coma Scale</h2>
    <div class="formula">GCS = Eye (1–4) + Verbal (1–5) + Motor (1–6)</div>
    <form method="POST" action="/#gcs">
      <input type="hidden" name="calc" value="gcs">
      <div class="field"><label>Eye opening</label>
        <select name="gcs_e">
          <option value="4" {% if form.gcs_e == '4' %}selected{% endif %}>4 — Spontaneous</option>
          <option value="3" {% if form.gcs_e == '3' %}selected{% endif %}>3 — To sound</option>
          <option value="2" {% if form.gcs_e == '2' %}selected{% endif %}>2 — To pressure</option>
          <option value="1" {% if form.gcs_e == '1' %}selected{% endif %}>1 — None</option>
        </select>
      </div>
      <div class="field"><label>Verbal response</label>
        <select name="gcs_v">
          <option value="5" {% if form.gcs_v == '5' %}selected{% endif %}>5 — Oriented</option>
          <option value="4" {% if form.gcs_v == '4' %}selected{% endif %}>4 — Confused</option>
          <option value="3" {% if form.gcs_v == '3' %}selected{% endif %}>3 — Words</option>
          <option value="2" {% if form.gcs_v == '2' %}selected{% endif %}>2 — Sounds</option>
          <option value="1" {% if form.gcs_v == '1' %}selected{% endif %}>1 — None</option>
        </select>
      </div>
      <div class="field"><label>Motor response</label>
        <select name="gcs_m">
          <option value="6" {% if form.gcs_m == '6' %}selected{% endif %}>6 — Obeys commands</option>
          <option value="5" {% if form.gcs_m == '5' %}selected{% endif %}>5 — Localising</option>
          <option value="4" {% if form.gcs_m == '4' %}selected{% endif %}>4 — Normal flexion (withdrawal)</option>
          <option value="3" {% if form.gcs_m == '3' %}selected{% endif %}>3 — Abnormal flexion</option>
          <option value="2" {% if form.gcs_m == '2' %}selected{% endif %}>2 — Extension</option>
          <option value="1" {% if form.gcs_m == '1' %}selected{% endif %}>1 — None</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gcs is defined %}
    <div class="result" id="gcs">
      <span class="val">{{ results.gcs }}</span><span class="unit">/ 15 ({{ results.gcs_parts }})</span>
      <div class="interp {{ results.gcs_cls }}">{{ results.gcs_interp }}</div>
      <div class="interp">If intubated, verbal is untestable — record as VT and report E and M separately</div>
    </div>
    {% elif results.gcs_error is defined %}
    <div class="error" id="gcs">{{ results.gcs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>FOUR Score</h2>
    <div class="formula">FOUR = Eye + Motor + Brainstem + Respiration (0–4 each, 0–16)</div>
    <form method="POST" action="/#four">
      <input type="hidden" name="calc" value="four">
      <div class="field"><label>Eye response</label>
        <select name="four_eye">
          <option value="4" {% if form.four_eye == '4' %}selected{% endif %}>4 — Eyelids open or opened, tracking or blinking to command</option>
          <option value="3" {% if form.four_eye == '3' %}selected{% endif %}>3 — Eyelids open but not tracking</option>
          <option value="2" {% if form.four_eye == '2' %}selected{% endif %}>2 — Eyelids closed, open to loud voice</option>
          <option value="1" {% if form.four_eye == '1' %}selected{% endif %}>1 — Eyelids closed, open to pain</option>
          <option value="0" {% if form.four_eye == '0' %}selected{% endif %}>0 — Eyelids remain closed with pain</option>
        </select>
      </div>
      <div class="field"><label>Motor response</label>
        <select name="four_motor">
          <option value="4" {% if form.four_motor == '4' %}selected{% endif %}>4 — Thumbs-up, fist or peace sign</option>
          <option value="3" {% if form.four_motor == '3' %}selected{% endif %}>3 — Localising to pain</option>
          <option value="2" {% if form.four_motor == '2' %}selected{% endif %}>2 — Flexion response to pain</option>
          <option value="1" {% if form.four_motor == '1' %}selected{% endif %}>1 — Extension response to pain</option>
          <option value="0" {% if form.four_motor == '0' %}selected{% endif %}>0 — No response to pain or generalised myoclonus status</option>
        </select>
      </div>
      <div class="field"><label>Brainstem reflexes</label>
        <select name="four_brainstem">
          <option value="4" {% if form.four_brainstem == '4' %}selected{% endif %}>4 — Pupil and corneal reflexes present</option>
          <option value="3" {% if form.four_brainstem == '3' %}selected{% endif %}>3 — One pupil wide and fixed</option>
          <option value="2" {% if form.four_brainstem == '2' %}selected{% endif %}>2 — Pupil or corneal reflexes absent</option>
          <option value="1" {% if form.four_brainstem == '1' %}selected{% endif %}>1 — Pupil and corneal reflexes absent</option>
          <option value="0" {% if form.four_brainstem == '0' %}selected{% endif %}>0 — Absent pupil, corneal and cough reflexes</option>
        </select>
      </div>
      <div class="field"><label>Respiration</label>
        <select name="four_resp">
          <option value="4" {% if form.four_resp == '4' %}selected{% endif %}>4 — Not intubated, regular breathing pattern</option>
          <option value="3" {% if form.four_resp == '3' %}selected{% endif %}>3 — Not intubated, Cheyne–Stokes breathing</option>
          <option value="2" {% if form.four_resp == '2' %}selected{% endif %}>2 — Not intubated, irregular breathing</option>
          <option value="1" {% if form.four_resp == '1' %}selected{% endif %}>1 — Breathes above ventilator rate</option>
          <option value="0" {% if form.four_resp == '0' %}selected{% endif %}>0 — Breathes at ventilator rate or apnoea</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.four is defined %}
    <div class="result" id="four">
      <span class="val">{{ results.four }}</span><span class="unit">/ 16 ({{ results.four_parts }})</span>
      <div class="interp {{ results.four_cls }}">{{ results.four_interp }}</div>
      <div class="interp">Testable when intubated; E0 M0 B0 R0 prompts brain-death evaluation per local protocol</div>
    </div>
    {% elif results.four_error is defined %}
    <div class="error" id="four">{{ results.four_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>GCS-Pupils Score</h2>
    <div class="formula">GCS-P = GCS − pupil reactivity score (0 both react / 1 one unreactive / 2 both unreactive) → 1–15</div>
    <form method="POST" action="/#gcsp">
      <input type="hidden" name="calc" value="gcsp">
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" step="1" name="gcsp_gcs" value="{{ form.gcsp_gcs or '' }}" placeholder="7"></div>
      <div class="field"><label>Pupils unreactive to light</label>
        <select name="gcsp_pupils">
          <option value="0" {% if form.gcsp_pupils == '0' %}selected{% endif %}>0 — Both pupils react</option>
          <option value="1" {% if form.gcsp_pupils == '1' %}selected{% endif %}>1 — One pupil unreactive</option>
          <option value="2" {% if form.gcsp_pupils == '2' %}selected{% endif %}>2 — Both pupils unreactive</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gcsp is defined %}
    <div class="result" id="gcsp">
      <span class="val">{{ results.gcsp }}</span><span class="unit">/ 15 GCS-P</span>
      <div class="interp {{ results.gcsp_cls }}">{{ results.gcsp_interp }}</div>
      <div class="interp">For TBI prognosis; exclude pupils fixed by drugs, ocular trauma or prior surgery</div>
    </div>
    {% elif results.gcsp_error is defined %}
    <div class="error" id="gcsp">{{ results.gcsp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CAM-ICU (Delirium)</h2>
    <div class="formula">Delirium = F1 acute/fluctuating AND F2 inattention (&gt; 2 letter errors) AND (F3 RASS ≠ 0 OR F4 &gt; 1 thinking error)</div>
    <form method="POST" action="/#camicu">
      <input type="hidden" name="calc" value="camicu">
      <div class="field"><label><input type="checkbox" name="cam_f1" value="yes" {% if form.cam_f1 == 'yes' %}checked{% endif %}> Feature 1: acute change or fluctuating mental status (past 24 h)</label></div>
      <div class="field"><label>Feature 2: errors on SAVEAHAART letter test (0–10)</label>
        <input type="number" step="1" name="cam_letters" value="{{ form.cam_letters or '' }}" placeholder="3"></div>
      <div class="field"><label>Current RASS (−5 to +4)</label>
        <input type="number" step="1" name="cam_rass" value="{{ form.cam_rass or '' }}" placeholder="0"></div>
      <div class="field"><label>Feature 4: errors on 4 questions + command (0–5; needed if Features 1 and 2 are present and RASS is 0)</label>
        <input type="number" step="1" name="cam_think" value="{{ form.cam_think or '' }}" placeholder="0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.camicu is defined %}
    <div class="result" id="camicu">
      <span class="val">{{ results.camicu }}</span><span class="unit">CAM-ICU</span>
      <div class="interp {{ results.camicu_cls }}">{{ results.camicu_interp }}</div>
      <div class="interp">Screen once per shift and after sedation changes; RASS −4/−5 is not assessable</div>
    </div>
    {% elif results.camicu_error is defined %}
    <div class="error" id="camicu">{{ results.camicu_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ICH Score</h2>
    <div class="formula">GCS (13–15 0 / 5–12 1 / 3–4 2) + volume ≥ 30 mL + IVH + infratentorial + age ≥ 80 → 0–6</div>
    <form method="POST" action="/#ich">
      <input type="hidden" name="calc" value="ich">
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" step="1" name="ich_gcs" value="{{ form.ich_gcs or '' }}" placeholder="11"></div>
      <div class="field"><label>ICH volume (mL, ABC/2)</label>
        <input type="number" step="any" name="ich_vol" value="{{ form.ich_vol or '' }}" placeholder="35"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="ich_age" value="{{ form.ich_age or '' }}" placeholder="72"></div>
      <div class="field"><label><input type="checkbox" name="ich_ivh" value="yes" {% if form.ich_ivh == 'yes' %}checked{% endif %}> Intraventricular extension</label></div>
      <div class="field"><label><input type="checkbox" name="ich_infra" value="yes" {% if form.ich_infra == 'yes' %}checked{% endif %}> Infratentorial origin (cerebellum/brainstem)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ich is defined %}
    <div class="result" id="ich">
      <span class="val">{{ results.ich }}</span><span class="unit">/ 6 points</span>
      <div class="interp {{ results.ich_cls }}">{{ results.ich_interp }}</div>
      <div class="interp">Use GCS at presentation; a prognostic aid, not a reason to limit care — early DNR orders bias outcomes</div>
    </div>
    {% elif results.ich_error is defined %}
    <div class="error" id="ich">{{ results.ich_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>WFNS SAH Grade</h2>
    <div class="formula">GCS 15 → I · 13–14 → II (no motor deficit) / III (deficit) · 7–12 → IV · 3–6 → V</div>
    <form method="POST" action="/#wfns">
      <input type="hidden" name="calc" value="wfns">
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" step="1" name="wfns_gcs" value="{{ form.wfns_gcs or '' }}" placeholder="13"></div>
      <div class="field"><label><input type="checkbox" name="wfns_motor" value="yes" {% if form.wfns_motor == 'yes' %}checked{% endif %}> Focal motor deficit</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wfns is defined %}
    <div class="result" id="wfns">
      <span class="val">{{ results.wfns }}</span><span class="unit">WFNS grade</span>
      <div class="interp {{ results.wfns_cls }}">{{ results.wfns_interp }}</div>
      <div class="interp">Grade after resuscitation (correct hypoxia, hydrocephalus, seizures); aneurysmal SAH only</div>
    </div>
    {% elif results.wfns_error is defined %}
    <div class="error" id="wfns">{{ results.wfns_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Hunt and Hess SAH Grade</h2>
    <div class="formula">I minimal headache · II severe headache / nuchal rigidity · III drowsy / mild deficit · IV stupor / hemiparesis · V coma · +1 serious systemic disease</div>
    <form method="POST" action="/#hunthess">
      <input type="hidden" name="calc" value="hunthess">
      <div class="field"><label>Clinical state</label>
        <select name="hh_level">
          <option value="minimal" {% if form.hh_level == 'minimal' %}selected{% endif %}>Asymptomatic / mild headache, slight nuchal rigidity</option>
          <option value="headache" {% if form.hh_level == 'headache' or not form.hh_level %}selected{% endif %}>Moderate–severe headache, nuchal rigidity, ± cranial nerve palsy only</option>
          <option value="drowsy" {% if form.hh_level == 'drowsy' %}selected{% endif %}>Drowsy, confused or mild focal deficit</option>
          <option value="stupor" {% if form.hh_level == 'stupor' %}selected{% endif %}>Stupor, moderate–severe hemiparesis</option>
          <option value="coma" {% if form.hh_level == 'coma' %}selected{% endif %}>Deep coma, decerebrate rigidity, moribund</option>
        </select></div>
      <div class="field"><label><input type="checkbox" name="hh_systemic" value="yes" {% if form.hh_systemic == 'yes' %}checked{% endif %}> Serious systemic disease or severe angiographic vasospasm</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hunthess is defined %}
    <div class="result" id="hunthess">
      <span class="val">{{ results.hunthess }}</span><span class="unit">Hunt and Hess grade</span>
      <div class="interp {{ results.hunthess_cls }}">{{ results.hunthess_interp }}</div>
      <div class="interp">Subjective descriptors with modest inter-rater reliability — report alongside WFNS; historical 1968 mortality</div>
    </div>
    {% elif results.hunthess_error is defined %}
    <div class="error" id="hunthess">{{ results.hunthess_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Modified Fisher Scale</h2>
    <div class="formula">0 no SAH · 1 thin SAH · 2 thin SAH + IVH · 3 thick SAH · 4 thick SAH + IVH</div>
    <form method="POST" action="/#mfisher">
      <input type="hidden" name="calc" value="mfisher">
      <div class="field"><label>Subarachnoid blood on CT</label>
        <select name="mfisher_sah">
          <option value="none" {% if form.mfisher_sah == 'none' %}selected{% endif %}>None</option>
          <option value="thin" {% if form.mfisher_sah == 'thin' or not form.mfisher_sah %}selected{% endif %}>Thin (focal or diffuse)</option>
          <option value="thick" {% if form.mfisher_sah == 'thick' %}selected{% endif %}>Thick (fills ≥ 1 cistern / fissure)</option>
        </select></div>
      <div class="field"><label><input type="checkbox" name="mfisher_ivh" value="yes" {% if form.mfisher_ivh == 'yes' %}checked{% endif %}> Intraventricular haemorrhage</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mfisher is defined %}
    <div class="result" id="mfisher">
      <span class="val">{{ results.mfisher }}</span><span class="unit">modified Fisher grade</span>
      <div class="interp {{ results.mfisher_cls }}">{{ results.mfisher_interp }}</div>
      <div class="interp">Grade the initial CT; pair with WFNS for clinical grade — vasospasm risk peaks day 3–14</div>
    </div>
    {% elif results.mfisher_error is defined %}
    <div class="error" id="mfisher">{{ results.mfisher_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ROX Index</h2>
    <div class="formula">ROX = (SpO₂ / FiO₂) / RR</div>
    <form method="POST" action="/#rox">
      <input type="hidden" name="calc" value="rox">
      <div class="field"><label>SpO₂ (%)</label>
        <input type="number" step="any" name="rox_spo2" value="{{ form.rox_spo2 or '' }}" placeholder="92"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="rox_fio2" step="any" value="{{ form.rox_fio2 or '' }}" placeholder="0.5"></div>
      <div class="field"><label>Respiratory Rate (breaths/min)</label>
        <input type="number" step="any" name="rox_rr" value="{{ form.rox_rr or '' }}" placeholder="24"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rox is defined %}
    <div class="result" id="rox">
      <span class="val">{{ results.rox }}</span>
      <div class="interp {{ results.rox_cls }}">{{ results.rox_interp }}</div>
    </div>
    {% elif results.rox_error is defined %}
    <div class="error" id="rox">{{ results.rox_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>HACOR Score</h2>
    <div class="formula">Heart rate + Acidosis + Consciousness + Oxygenation + Respiratory rate (0–25)</div>
    <form method="POST" action="/#hacor">
      <input type="hidden" name="calc" value="hacor">
      <div class="field"><label>Heart Rate (bpm)</label>
        <input type="number" step="any" name="hacor_hr" value="{{ form.hacor_hr or '' }}" placeholder="118"></div>
      <div class="field"><label>Arterial pH</label>
        <input type="number" step="any" name="hacor_ph" value="{{ form.hacor_ph or '' }}" placeholder="7.31"></div>
      <div class="field"><label>GCS (3 – 15)</label>
        <input type="number" step="1" name="hacor_gcs" value="{{ form.hacor_gcs or '' }}" placeholder="15"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="hacor_pao2" value="{{ form.hacor_pao2 or '' }}" placeholder="80"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" step="any" name="hacor_fio2" value="{{ form.hacor_fio2 or '' }}" placeholder="0.5"></div>
      <div class="field"><label>Respiratory Rate (breaths/min)</label>
        <input type="number" step="any" name="hacor_rr" value="{{ form.hacor_rr or '' }}" placeholder="34"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hacor is defined %}
    <div class="result" id="hacor">
      <span class="val">{{ results.hacor }}</span><span class="unit">/ 25 points</span>
      <div class="interp {{ results.hacor_cls }}">{{ results.hacor_interp }}</div>
      <div class="interp">Validated after 1 h of NIV in hypoxaemic respiratory failure; do not delay indicated intubation.</div>
    </div>
    {% elif results.hacor_error is defined %}
    <div class="error" id="hacor">{{ results.hacor_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Murray Lung Injury Score</h2>
    <div class="formula">Mean of CXR quadrants + P/F + PEEP (+ compliance) points, each 0–4</div>
    <form method="POST" action="/#lis">
      <input type="hidden" name="calc" value="lis">
      <div class="field"><label>CXR — quadrants with consolidation (0 – 4)</label>
        <input type="number" step="1" name="lis_cxr" value="{{ form.lis_cxr or '' }}" placeholder="3"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="lis_pao2" value="{{ form.lis_pao2 or '' }}" placeholder="90"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" step="any" name="lis_fio2" value="{{ form.lis_fio2 or '' }}" placeholder="0.6"></div>
      <div class="field"><label>PEEP (cmH₂O)</label>
        <input type="number" step="any" name="lis_peep" value="{{ form.lis_peep or '' }}" placeholder="10"></div>
      <div class="field"><label>Static compliance (mL/cmH₂O, optional)</label>
        <input type="number" step="any" name="lis_cs" value="{{ form.lis_cs or '' }}" placeholder="35"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lis is defined %}
    <div class="result" id="lis">
      <span class="val">{{ results.lis }}</span><span class="unit">/ 4</span>
      <div class="interp {{ results.lis_cls }}">{{ results.lis_interp }}</div>
      <div class="interp">Pre-Berlin severity score; LIS &gt; 3 is a common ECMO-referral criterion (CESAR).</div>
    </div>
    {% elif results.lis_error is defined %}
    <div class="error" id="lis">{{ results.lis_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Driving Pressure</h2>
    <div class="formula">ΔP = Pplat − PEEP</div>
    <form method="POST" action="/#dp">
      <input type="hidden" name="calc" value="dp">
      <div class="field"><label>Plateau Pressure (cmH₂O)</label>
        <input type="number" name="dp_pplat" step="any" value="{{ form.dp_pplat or '' }}" placeholder="25"></div>
      <div class="field"><label>PEEP (cmH₂O)</label>
        <input type="number" name="dp_peep" step="any" value="{{ form.dp_peep or '' }}" placeholder="10"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dp is defined %}
    <div class="result" id="dp">
      <span class="val">{{ results.dp }}</span><span class="unit">cmH₂O</span>
      <div class="interp {{ results.dp_cls }}">{{ results.dp_interp }}</div>
    </div>
    {% elif results.dp_error is defined %}
    <div class="error" id="dp">{{ results.dp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Static Compliance</h2>
    <div class="formula">Cstat = Vt / (Pplat − PEEP)</div>
    <form method="POST" action="/#cs">
      <input type="hidden" name="calc" value="cs">
      <div class="field"><label>Tidal Volume (mL)</label>
        <input type="number" step="any" name="cs_vt" value="{{ form.cs_vt or '' }}" placeholder="450"></div>
      <div class="field"><label>Plateau Pressure (cmH₂O)</label>
        <input type="number" name="cs_pplat" step="any" value="{{ form.cs_pplat or '' }}" placeholder="22"></div>
      <div class="field"><label>PEEP (cmH₂O)</label>
        <input type="number" name="cs_peep" step="any" value="{{ form.cs_peep or '' }}" placeholder="10"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cs is defined %}
    <div class="result" id="cs">
      <span class="val">{{ results.cs }}</span><span class="unit">mL/cmH₂O</span>
      <div class="interp {{ results.cs_cls }}">{{ results.cs_interp }}</div>
    </div>
    {% elif results.cs_error is defined %}
    <div class="error" id="cs">{{ results.cs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygenation Index</h2>
    <div class="formula">OI = FiO₂ × MAWP × 100 / PaO₂</div>
    <form method="POST" action="/#oi">
      <input type="hidden" name="calc" value="oi">
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="oi_fio2" step="any" value="{{ form.oi_fio2 or '' }}" placeholder="0.6"></div>
      <div class="field"><label>Mean Airway Pressure (cmH₂O)</label>
        <input type="number" name="oi_mawp" step="any" value="{{ form.oi_mawp or '' }}" placeholder="15"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="oi_pao2" value="{{ form.oi_pao2 or '' }}" placeholder="80"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.oi is defined %}
    <div class="result" id="oi">
      <span class="val">{{ results.oi }}</span>
      <div class="interp {{ results.oi_cls }}">{{ results.oi_interp }}</div>
    </div>
    {% elif results.oi_error is defined %}
    <div class="error" id="oi">{{ results.oi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen Saturation Index</h2>
    <div class="formula">OSI = FiO₂ × MAWP × 100 / SpO₂</div>
    <form method="POST" action="/#osi">
      <input type="hidden" name="calc" value="osi">
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="osi_fio2" step="any" value="{{ form.osi_fio2 or '' }}" placeholder="0.6"></div>
      <div class="field"><label>Mean Airway Pressure (cmH₂O)</label>
        <input type="number" name="osi_mawp" step="any" value="{{ form.osi_mawp or '' }}" placeholder="15"></div>
      <div class="field"><label>SpO₂ (%, ≤ 97 for validity)</label>
        <input type="number" step="any" name="osi_spo2" value="{{ form.osi_spo2 or '' }}" placeholder="92"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.osi is defined %}
    <div class="result" id="osi">
      <span class="val">{{ results.osi }}</span>
      <div class="interp {{ results.osi_cls }}">{{ results.osi_interp }}</div>
    </div>
    {% elif results.osi_error is defined %}
    <div class="error" id="osi">{{ results.osi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>S/F Ratio</h2>
    <div class="formula">S/F = SpO₂ / FiO₂</div>
    <form method="POST" action="/#sf">
      <input type="hidden" name="calc" value="sf">
      <div class="field"><label>SpO₂ (%)</label>
        <input type="number" step="any" name="sf_spo2" value="{{ form.sf_spo2 or '' }}" placeholder="92"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="sf_fio2" step="any" value="{{ form.sf_fio2 or '' }}" placeholder="0.5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sf is defined %}
    <div class="result" id="sf">
      <span class="val">{{ results.sf }}</span>
      <div class="interp {{ results.sf_cls }}">{{ results.sf_interp }}</div>
    </div>
    {% elif results.sf_error is defined %}
    <div class="error" id="sf">{{ results.sf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Mechanical Power</h2>
    <div class="formula">MP = 0.098 × RR × Vt(L) × (Ppeak − ΔP/2)</div>
    <form method="POST" action="/#mp">
      <input type="hidden" name="calc" value="mp">
      <div class="field"><label>Respiratory Rate (breaths/min)</label>
        <input type="number" step="any" name="mp_rr" value="{{ form.mp_rr or '' }}" placeholder="20"></div>
      <div class="field"><label>Tidal Volume (mL)</label>
        <input type="number" step="any" name="mp_vt" value="{{ form.mp_vt or '' }}" placeholder="450"></div>
      <div class="field"><label>Peak Pressure (cmH₂O)</label>
        <input type="number" name="mp_ppeak" step="any" value="{{ form.mp_ppeak or '' }}" placeholder="28"></div>
      <div class="field"><label>Plateau Pressure (cmH₂O)</label>
        <input type="number" name="mp_pplat" step="any" value="{{ form.mp_pplat or '' }}" placeholder="22"></div>
      <div class="field"><label>PEEP (cmH₂O)</label>
        <input type="number" name="mp_peep" step="any" value="{{ form.mp_peep or '' }}" placeholder="10"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mp is defined %}
    <div class="result" id="mp">
      <span class="val">{{ results.mp }}</span><span class="unit">J/min</span>
      <div class="interp {{ results.mp_cls }}">{{ results.mp_interp }}</div>
    </div>
    {% elif results.mp_error is defined %}
    <div class="error" id="mp">{{ results.mp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Fractional Excretion of Sodium</h2>
    <div class="formula">FENa = (U_Na × P_Cr) / (P_Na × U_Cr) × 100</div>
    <form method="POST" action="/#fena">
      <input type="hidden" name="calc" value="fena">
      <div class="field"><label>Urine Sodium (mEq/L)</label>
        <input type="number" step="any" name="fena_una" value="{{ form.fena_una or '' }}" placeholder="20"></div>
      <div class="field"><label>Plasma Sodium (mEq/L)</label>
        <input type="number" step="any" name="fena_pna" value="{{ form.fena_pna or '' }}" placeholder="140"></div>
      <div class="field"><label>Urine Creatinine (mg/dL)</label>
        <input type="number" name="fena_ucr" step="any" value="{{ form.fena_ucr or '' }}" placeholder="100"></div>
      <div class="field"><label>Plasma Creatinine (mg/dL)</label>
        <input type="number" name="fena_pcr" step="any" value="{{ form.fena_pcr or '' }}" placeholder="2.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fena is defined %}
    <div class="result" id="fena">
      <span class="val">{{ results.fena }}</span><span class="unit">%</span>
      <div class="interp {{ results.fena_cls }}">{{ results.fena_interp }}</div>
    </div>
    {% elif results.fena_error is defined %}
    <div class="error" id="fena">{{ results.fena_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Fractional Excretion of Urea</h2>
    <div class="formula">FEUrea = (U_urea × P_Cr) / (P_urea × U_Cr) × 100</div>
    <form method="POST" action="/#feu">
      <input type="hidden" name="calc" value="feu">
      <div class="field"><label>Urine Urea Nitrogen (mg/dL)</label>
        <input type="number" step="any" name="feu_uurea" value="{{ form.feu_uurea or '' }}" placeholder="300"></div>
      <div class="field"><label>Plasma BUN (mg/dL)</label>
        <input type="number" step="any" name="feu_purea" value="{{ form.feu_purea or '' }}" placeholder="40"></div>
      <div class="field"><label>Urine Creatinine (mg/dL)</label>
        <input type="number" name="feu_ucr" step="any" value="{{ form.feu_ucr or '' }}" placeholder="100"></div>
      <div class="field"><label>Plasma Creatinine (mg/dL)</label>
        <input type="number" name="feu_pcr" step="any" value="{{ form.feu_pcr or '' }}" placeholder="2.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.feu is defined %}
    <div class="result" id="feu">
      <span class="val">{{ results.feu }}</span><span class="unit">%</span>
      <div class="interp {{ results.feu_cls }}">{{ results.feu_interp }}</div>
    </div>
    {% elif results.feu_error is defined %}
    <div class="error" id="feu">{{ results.feu_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Corrected QT (Bazett / Fridericia / Framingham)</h2>
    <div class="formula">QTcB = QT / √RR · QTcF = QT / ∛RR · QTcFra = QT + 154 × (1 − RR) (RR = 60 / HR)</div>
    <form method="POST" action="/#qtc">
      <input type="hidden" name="calc" value="qtc">
      <div class="field"><label>QT Interval (ms)</label>
        <input type="number" step="any" name="qtc_qt" value="{{ form.qtc_qt or '' }}" placeholder="400"></div>
      <div class="field"><label>Heart Rate (bpm)</label>
        <input type="number" step="any" name="qtc_hr" value="{{ form.qtc_hr or '' }}" placeholder="80"></div>
      <div class="field"><label>Sex</label>
        <select name="qtc_sex">
          <option value="male" {% if form.qtc_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.qtc_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.qtc is defined %}
    <div class="result" id="qtc">
      <span class="val">{{ results.qtc }}</span><span class="unit">ms</span>
      <div class="interp {{ results.qtc_cls }}">{{ results.qtc_interp }}</div>
      <div class="interp">Fridericia: {{ results.qtcf }} ms · Framingham: {{ results.qtcfra }} ms</div>
    </div>
    {% elif results.qtc_error is defined %}
    <div class="error" id="qtc">{{ results.qtc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Rapid Shallow Breathing Index</h2>
    <div class="formula">RSBI = RR / Vt(L)</div>
    <form method="POST" action="/#rsbi">
      <input type="hidden" name="calc" value="rsbi">
      <div class="field"><label>Respiratory Rate (breaths/min, on SBT)</label>
        <input type="number" step="any" name="rsbi_rr" value="{{ form.rsbi_rr or '' }}" placeholder="25"></div>
      <div class="field"><label>Tidal Volume (mL, on SBT)</label>
        <input type="number" step="any" name="rsbi_vt" value="{{ form.rsbi_vt or '' }}" placeholder="350"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rsbi is defined %}
    <div class="result" id="rsbi">
      <span class="val">{{ results.rsbi }}</span><span class="unit">breaths/min/L</span>
      <div class="interp {{ results.rsbi_cls }}">{{ results.rsbi_interp }}</div>
    </div>
    {% elif results.rsbi_error is defined %}
    <div class="error" id="rsbi">{{ results.rsbi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Target Respiratory Rate for PaCO₂</h2>
    <div class="formula">RR_new = RR × PaCO₂ / PaCO₂_target</div>
    <form method="POST" action="/#trr">
      <input type="hidden" name="calc" value="trr">
      <div class="field"><label>Current Set Rate (breaths/min)</label>
        <input type="number" step="any" name="trr_rr" value="{{ form.trr_rr or '' }}" placeholder="16"></div>
      <div class="field"><label>Current PaCO₂ (mmHg)</label>
        <input type="number" step="any" name="trr_paco2" value="{{ form.trr_paco2 or '' }}" placeholder="55"></div>
      <div class="field"><label>Target PaCO₂ (mmHg)</label>
        <input type="number" step="any" name="trr_target" value="{{ form.trr_target or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.trr is defined %}
    <div class="result" id="trr">
      <span class="val">{{ results.trr }}</span><span class="unit">breaths/min</span>
      <div class="interp {{ results.trr_cls }}">{{ results.trr_interp }}</div>
    </div>
    {% elif results.trr_error is defined %}
    <div class="error" id="trr">{{ results.trr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Ventilatory Ratio</h2>
    <div class="formula">VR = (VE × PaCO₂) / (PBW × 100 × 37.5)</div>
    <form method="POST" action="/#vr">
      <input type="hidden" name="calc" value="vr">
      <div class="field"><label>Minute Ventilation (L/min)</label>
        <input type="number" name="vr_ve" step="any" value="{{ form.vr_ve or '' }}" placeholder="9"></div>
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" step="any" name="vr_paco2" value="{{ form.vr_paco2 or '' }}" placeholder="45"></div>
      <div class="field"><label>Predicted Body Weight (kg)</label>
        <input type="number" name="vr_pbw" step="any" value="{{ form.vr_pbw or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vr is defined %}
    <div class="result" id="vr">
      <span class="val">{{ results.vr }}</span>
      <div class="interp {{ results.vr_cls }}">{{ results.vr_interp }}</div>
    </div>
    {% elif results.vr_error is defined %}
    <div class="error" id="vr">{{ results.vr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Dead Space Fraction</h2>
    <div class="formula">VD/VT = (PaCO₂ − PECO₂) / PaCO₂</div>
    <form method="POST" action="/#vd">
      <input type="hidden" name="calc" value="vd">
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" name="vd_paco2" step="any" value="{{ form.vd_paco2 or '' }}" placeholder="45"></div>
      <div class="field"><label>Mixed Expired CO₂ PECO₂ (mmHg)</label>
        <input type="number" name="vd_peco2" step="any" value="{{ form.vd_peco2 or '' }}" placeholder="25"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vd is defined %}
    <div class="result" id="vd">
      <span class="val">{{ results.vd }}</span>
      <div class="interp {{ results.vd_cls }}">{{ results.vd_interp }}</div>
    </div>
    {% elif results.vd_error is defined %}
    <div class="error" id="vd">{{ results.vd_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Arterial O₂ Content</h2>
    <div class="formula">CaO₂ = 1.34 × Hb × SaO₂ + 0.003 × PaO₂</div>
    <form method="POST" action="/#cao2">
      <input type="hidden" name="calc" value="cao2">
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" name="cao2_hb" step="any" value="{{ form.cao2_hb or '' }}" placeholder="12"></div>
      <div class="field"><label>SaO₂ (%)</label>
        <input type="number" name="cao2_sao2" step="any" value="{{ form.cao2_sao2 or '' }}" placeholder="97"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="cao2_pao2" value="{{ form.cao2_pao2 or '' }}" placeholder="90"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cao2 is defined %}
    <div class="result" id="cao2">
      <span class="val">{{ results.cao2 }}</span><span class="unit">mL O₂/dL</span>
      <div class="interp {{ results.cao2_cls }}">{{ results.cao2_interp }}</div>
    </div>
    {% elif results.cao2_error is defined %}
    <div class="error" id="cao2">{{ results.cao2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen Delivery (DO₂)</h2>
    <div class="formula">DO₂ = CO × (1.34 × Hb × SaO₂ + 0.003 × PaO₂) × 10</div>
    <form method="POST" action="/#do2">
      <input type="hidden" name="calc" value="do2">
      <div class="field"><label>Cardiac Output (L/min)</label>
        <input type="number" name="do2_co" step="any" value="{{ form.do2_co or '' }}" placeholder="5"></div>
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" name="do2_hb" step="any" value="{{ form.do2_hb or '' }}" placeholder="12"></div>
      <div class="field"><label>SaO₂ (%)</label>
        <input type="number" name="do2_sao2" step="any" value="{{ form.do2_sao2 or '' }}" placeholder="97"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="do2_pao2" value="{{ form.do2_pao2 or '' }}" placeholder="90"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.do2 is defined %}
    <div class="result" id="do2">
      <span class="val">{{ results.do2 }}</span><span class="unit">mL O₂/min</span>
      <div class="interp {{ results.do2_cls }}">{{ results.do2_interp }}</div>
      <div class="interp">CaO₂: {{ results.do2_cao2 }} mL O₂/dL</div>
    </div>
    {% elif results.do2_error is defined %}
    <div class="error" id="do2">{{ results.do2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Venous–Arterial CO₂ Gap</h2>
    <div class="formula">Pv-aCO₂ = PcvCO₂ − PaCO₂</div>
    <form method="POST" action="/#co2gap">
      <input type="hidden" name="calc" value="co2gap">
      <div class="field"><label>Central Venous PCO₂ (mmHg)</label>
        <input type="number" step="any" name="co2gap_pv" value="{{ form.co2gap_pv or '' }}" placeholder="48"></div>
      <div class="field"><label>Arterial PaCO₂ (mmHg)</label>
        <input type="number" step="any" name="co2gap_pa" value="{{ form.co2gap_pa or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.co2gap is defined %}
    <div class="result" id="co2gap">
      <span class="val">{{ results.co2gap }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.co2gap_cls }}">{{ results.co2gap_interp }}</div>
    </div>
    {% elif results.co2gap_error is defined %}
    <div class="error" id="co2gap">{{ results.co2gap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen Extraction Ratio</h2>
    <div class="formula">O₂ER ≈ (SaO₂ − SvO₂) / SaO₂ × 100</div>
    <form method="POST" action="/#o2er">
      <input type="hidden" name="calc" value="o2er">
      <div class="field"><label>SaO₂ (%)</label>
        <input type="number" name="o2er_sao2" step="any" value="{{ form.o2er_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>SvO₂ / ScvO₂ (%)</label>
        <input type="number" name="o2er_svo2" step="any" value="{{ form.o2er_svo2 or '' }}" placeholder="73"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.o2er is defined %}
    <div class="result" id="o2er">
      <span class="val">{{ results.o2er }}</span><span class="unit">%</span>
      <div class="interp {{ results.o2er_cls }}">{{ results.o2er_interp }}</div>
    </div>
    {% elif results.o2er_error is defined %}
    <div class="error" id="o2er">{{ results.o2er_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen Consumption (Fick)</h2>
    <div class="formula">VO₂ = CO × (CaO₂ − CvO₂) × 10</div>
    <form method="POST" action="/#vo2">
      <input type="hidden" name="calc" value="vo2">
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" name="vo2_co" step="any" value="{{ form.vo2_co or '' }}" placeholder="5.0"></div>
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" name="vo2_hb" step="any" value="{{ form.vo2_hb or '' }}" placeholder="15"></div>
      <div class="field"><label>SaO₂ (%)</label>
        <input type="number" name="vo2_sao2" step="any" value="{{ form.vo2_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" name="vo2_pao2" step="any" value="{{ form.vo2_pao2 or '' }}" placeholder="100"></div>
      <div class="field"><label>SvO₂ (%)</label>
        <input type="number" name="vo2_svo2" step="any" value="{{ form.vo2_svo2 or '' }}" placeholder="75"></div>
      <div class="field"><label>PvO₂ (mmHg)</label>
        <input type="number" name="vo2_pvo2" step="any" value="{{ form.vo2_pvo2 or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vo2 is defined %}
    <div class="result" id="vo2">
      <span class="val">{{ results.vo2 }}</span><span class="unit">mL O₂/min</span>
      <div class="interp {{ results.vo2_cls }}">{{ results.vo2_interp }}</div>
      <div class="interp">CaO₂: {{ results.vo2_cao2 }} · CvO₂: {{ results.vo2_cvo2 }} mL O₂/dL</div>
    </div>
    {% elif results.vo2_error is defined %}
    <div class="error" id="vo2">{{ results.vo2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Shunt Fraction (Qs/Qt)</h2>
    <div class="formula">Qs/Qt = (CcO₂ − CaO₂) / (CcO₂ − CvO₂); CcO₂ = 1.34 × Hb + 0.003 × PAO₂</div>
    <form method="POST" action="/#shunt">
      <input type="hidden" name="calc" value="shunt">
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" name="sh_hb" step="any" value="{{ form.sh_hb or '' }}" placeholder="12"></div>
      <div class="field"><label>FiO₂ (0–1)</label>
        <input type="number" name="sh_fio2" step="any" value="{{ form.sh_fio2 or '' }}" placeholder="1.0"></div>
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" name="sh_pao2" step="any" value="{{ form.sh_pao2 or '' }}" placeholder="150"></div>
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" name="sh_paco2" step="any" value="{{ form.sh_paco2 or '' }}" placeholder="40"></div>
      <div class="field"><label>SaO₂ (%)</label>
        <input type="number" name="sh_sao2" step="any" value="{{ form.sh_sao2 or '' }}" placeholder="99"></div>
      <div class="field"><label>SvO₂ (%)</label>
        <input type="number" name="sh_svo2" step="any" value="{{ form.sh_svo2 or '' }}" placeholder="70"></div>
      <div class="field"><label>PvO₂ (mmHg)</label>
        <input type="number" name="sh_pvo2" step="any" value="{{ form.sh_pvo2 or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.shunt is defined %}
    <div class="result" id="shunt">
      <span class="val">{{ results.shunt }}</span><span class="unit">%</span>
      <div class="interp {{ results.shunt_cls }}">{{ results.shunt_interp }}</div>
      <div class="interp">PAO₂ {{ results.shunt_pao2a }} mmHg · CcO₂ {{ results.shunt_cco2 }} · CaO₂ {{ results.shunt_cao2 }} · CvO₂ {{ results.shunt_cvo2 }} mL O₂/dL</div>
    </div>
    {% elif results.shunt_error is defined %}
    <div class="error" id="shunt">{{ results.shunt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cardiac Output (Fick)</h2>
    <div class="formula">CO = VO₂ / ((CaO₂ − CvO₂) × 10)</div>
    <form method="POST" action="/#fick">
      <input type="hidden" name="calc" value="fick">
      <div class="field"><label>VO₂ (mL/min) — blank: assume 125 × BSA</label>
        <input type="number" name="fick_vo2" step="any" value="{{ form.fick_vo2 or '' }}" placeholder="250"></div>
      <div class="field"><label>Height (cm, for assumed VO₂)</label>
        <input type="number" name="fick_height" step="any" value="{{ form.fick_height or '' }}" placeholder="175"></div>
      <div class="field"><label>Weight (kg, for assumed VO₂)</label>
        <input type="number" name="fick_weight" step="any" value="{{ form.fick_weight or '' }}" placeholder="75"></div>
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" name="fick_hb" step="any" value="{{ form.fick_hb or '' }}" placeholder="15"></div>
      <div class="field"><label>SaO₂ (%)</label>
        <input type="number" name="fick_sao2" step="any" value="{{ form.fick_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>SvO₂ (%)</label>
        <input type="number" name="fick_svo2" step="any" value="{{ form.fick_svo2 or '' }}" placeholder="75"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fick is defined %}
    <div class="result" id="fick">
      <span class="val">{{ results.fick }}</span><span class="unit">L/min</span>
      <div class="interp {{ results.fick_cls }}">{{ results.fick_interp }}</div>
      <div class="interp">VO₂ {{ results.fick_vo2 }} mL/min{{ results.fick_vo2_note }} · CaO₂ {{ results.fick_cao2 }} · CvO₂ {{ results.fick_cvo2 }} mL O₂/dL</div>
    </div>
    {% elif results.fick_error is defined %}
    <div class="error" id="fick">{{ results.fick_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cardiac Index</h2>
    <div class="formula">CI = CO / BSA, BSA = √(height × weight / 3600)</div>
    <form method="POST" action="/#ci">
      <input type="hidden" name="calc" value="ci">
      <div class="field"><label>Cardiac Output (L/min)</label>
        <input type="number" name="ci_co" step="any" value="{{ form.ci_co or '' }}" placeholder="5.0"></div>
      <div class="field"><label>Height (cm)</label>
        <input type="number" name="ci_height" step="any" value="{{ form.ci_height or '' }}" placeholder="175"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="ci_weight" step="any" value="{{ form.ci_weight or '' }}" placeholder="75"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ci is defined %}
    <div class="result" id="ci">
      <span class="val">{{ results.ci }}</span><span class="unit">L/min/m²</span>
      <div class="interp {{ results.ci_cls }}">{{ results.ci_interp }}</div>
    </div>
    {% elif results.ci_error is defined %}
    <div class="error" id="ci">{{ results.ci_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Systemic Vascular Resistance</h2>
    <div class="formula">SVR = 80 × (MAP − CVP) / CO</div>
    <form method="POST" action="/#svr">
      <input type="hidden" name="calc" value="svr">
      <div class="field"><label>Mean Arterial Pressure (mmHg)</label>
        <input type="number" name="svr_map" step="any" value="{{ form.svr_map or '' }}" placeholder="85"></div>
      <div class="field"><label>Central Venous Pressure (mmHg)</label>
        <input type="number" name="svr_cvp" step="any" value="{{ form.svr_cvp or '' }}" placeholder="8"></div>
      <div class="field"><label>Cardiac Output (L/min)</label>
        <input type="number" name="svr_co" step="any" value="{{ form.svr_co or '' }}" placeholder="5.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.svr is defined %}
    <div class="result" id="svr">
      <span class="val">{{ results.svr }}</span><span class="unit">dyn·s/cm⁵</span>
      <div class="interp {{ results.svr_cls }}">{{ results.svr_interp }}</div>
    </div>
    {% elif results.svr_error is defined %}
    <div class="error" id="svr">{{ results.svr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Pulmonary Vascular Resistance</h2>
    <div class="formula">PVR = (mPAP − PAWP) / CO</div>
    <form method="POST" action="/#pvr">
      <input type="hidden" name="calc" value="pvr">
      <div class="field"><label>Mean PA Pressure (mmHg)</label>
        <input type="number" name="pvr_mpap" step="any" value="{{ form.pvr_mpap or '' }}" placeholder="18"></div>
      <div class="field"><label>PA Wedge Pressure (mmHg)</label>
        <input type="number" name="pvr_pawp" step="any" value="{{ form.pvr_pawp or '' }}" placeholder="10"></div>
      <div class="field"><label>Cardiac Output (L/min)</label>
        <input type="number" name="pvr_co" step="any" value="{{ form.pvr_co or '' }}" placeholder="5.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pvr is defined %}
    <div class="result" id="pvr">
      <span class="val">{{ results.pvr }}</span><span class="unit">WU ({{ results.pvr_dyn }} dyn·s/cm⁵)</span>
      <div class="interp {{ results.pvr_cls }}">{{ results.pvr_interp }}</div>
    </div>
    {% elif results.pvr_error is defined %}
    <div class="error" id="pvr">{{ results.pvr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cardiac Power Output</h2>
    <div class="formula">CPO = MAP × CO / 451</div>
    <form method="POST" action="/#cpo">
      <input type="hidden" name="calc" value="cpo">
      <div class="field"><label>Mean Arterial Pressure (mmHg)</label>
        <input type="number" name="cpo_map" step="any" value="{{ form.cpo_map or '' }}" placeholder="75"></div>
      <div class="field"><label>Cardiac Output (L/min)</label>
        <input type="number" name="cpo_co" step="any" value="{{ form.cpo_co or '' }}" placeholder="5.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cpo is defined %}
    <div class="result" id="cpo">
      <span class="val">{{ results.cpo }}</span><span class="unit">W</span>
      <div class="interp {{ results.cpo_cls }}">{{ results.cpo_interp }}</div>
    </div>
    {% elif results.cpo_error is defined %}
    <div class="error" id="cpo">{{ results.cpo_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Stroke Volume</h2>
    <div class="formula">SV = CO × 1000 / HR</div>
    <form method="POST" action="/#sv">
      <input type="hidden" name="calc" value="sv">
      <div class="field"><label>Cardiac Output (L/min)</label>
        <input type="number" name="sv_co" step="any" value="{{ form.sv_co or '' }}" placeholder="5.0"></div>
      <div class="field"><label>Heart Rate (bpm)</label>
        <input type="number" step="any" name="sv_hr" value="{{ form.sv_hr or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sv is defined %}
    <div class="result" id="sv">
      <span class="val">{{ results.sv }}</span><span class="unit">mL/beat</span>
      <div class="interp {{ results.sv_cls }}">{{ results.sv_interp }}</div>
    </div>
    {% elif results.sv_error is defined %}
    <div class="error" id="sv">{{ results.sv_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Pulse Pressure Variation</h2>
    <div class="formula">PPV = (PPmax − PPmin) / ((PPmax + PPmin) / 2) × 100</div>
    <form method="POST" action="/#ppv">
      <input type="hidden" name="calc" value="ppv">
      <div class="field"><label>Maximum Pulse Pressure (mmHg, over one breath)</label>
        <input type="number" name="ppv_max" step="any" value="{{ form.ppv_max or '' }}" placeholder="50"></div>
      <div class="field"><label>Minimum Pulse Pressure (mmHg, over one breath)</label>
        <input type="number" name="ppv_min" step="any" value="{{ form.ppv_min or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ppv is defined %}
    <div class="result" id="ppv">
      <span class="val">{{ results.ppv }}</span><span class="unit">%</span>
      <div class="interp {{ results.ppv_cls }}">{{ results.ppv_interp }}</div>
      <div class="interp">Valid only: controlled ventilation, Vt ≥ 8 mL/kg, sinus rhythm, closed chest</div>
    </div>
    {% elif results.ppv_error is defined %}
    <div class="error" id="ppv">{{ results.ppv_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Lactate Clearance</h2>
    <div class="formula">LC = (Lac_initial − Lac_repeat) / Lac_initial × 100</div>
    <form method="POST" action="/#lc">
      <input type="hidden" name="calc" value="lc">
      <div class="field"><label>Initial Lactate (mmol/L)</label>
        <input type="number" name="lc_initial" step="any" value="{{ form.lc_initial or '' }}" placeholder="4.0"></div>
      <div class="field"><label>Repeat Lactate (mmol/L, 2–6 h later)</label>
        <input type="number" name="lc_repeat" step="any" value="{{ form.lc_repeat or '' }}" placeholder="3.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lc is defined %}
    <div class="result" id="lc">
      <span class="val">{{ results.lc }}</span><span class="unit">%</span>
      <div class="interp {{ results.lc_cls }}">{{ results.lc_interp }}</div>
    </div>
    {% elif results.lc_error is defined %}
    <div class="error" id="lc">{{ results.lc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Bicarbonate Deficit</h2>
    <div class="formula">HCO₃⁻ deficit = 0.5 × weight × (target − HCO₃⁻)</div>
    <form method="POST" action="/#bd">
      <input type="hidden" name="calc" value="bd">
      <div class="field"><label>Measured HCO₃⁻ (mEq/L)</label>
        <input type="number" name="bd_hco3" step="any" value="{{ form.bd_hco3 or '' }}" placeholder="10"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="bd_weight" value="{{ form.bd_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Target HCO₃⁻ (mEq/L, optional — default 24)</label>
        <input type="number" name="bd_target" step="any" value="{{ form.bd_target or '' }}" placeholder="24"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bd is defined %}
    <div class="result" id="bd">
      <span class="val">{{ results.bd }}</span><span class="unit">mEq</span>
      <div class="interp {{ results.bd_cls }}">{{ results.bd_interp }}</div>
    </div>
    {% elif results.bd_error is defined %}
    <div class="error" id="bd">{{ results.bd_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine Output Rate</h2>
    <div class="formula">UO = volume / (weight × hours)</div>
    <form method="POST" action="/#uo">
      <input type="hidden" name="calc" value="uo">
      <div class="field"><label>Urine Volume (mL)</label>
        <input type="number" step="any" name="uo_vol" value="{{ form.uo_vol or '' }}" placeholder="180"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="uo_weight" step="any" value="{{ form.uo_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Collection Period (h)</label>
        <input type="number" name="uo_hours" step="any" value="{{ form.uo_hours or '' }}" placeholder="6"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.uo is defined %}
    <div class="result" id="uo">
      <span class="val">{{ results.uo }}</span><span class="unit">mL/kg/h</span>
      <div class="interp {{ results.uo_cls }}">{{ results.uo_interp }}</div>
    </div>
    {% elif results.uo_error is defined %}
    <div class="error" id="uo">{{ results.uo_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Strong Ion Difference (Stewart)</h2>
    <div class="formula">SIDa = Na + K + 2·iCa + 2·Mg − Cl − lactate</div>
    <form method="POST" action="/#sid">
      <input type="hidden" name="calc" value="sid">
      <div class="field"><label>Sodium (mEq/L)</label>
        <input type="number" name="sid_na" step="any" value="{{ form.sid_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Potassium (mEq/L)</label>
        <input type="number" name="sid_k" step="any" value="{{ form.sid_k or '' }}" placeholder="4"></div>
      <div class="field"><label>Chloride (mEq/L)</label>
        <input type="number" name="sid_cl" step="any" value="{{ form.sid_cl or '' }}" placeholder="104"></div>
      <div class="field"><label>Ionised Calcium (mmol/L, optional)</label>
        <input type="number" name="sid_ca" step="any" value="{{ form.sid_ca or '' }}" placeholder="1.2"></div>
      <div class="field"><label>Magnesium (mmol/L, optional)</label>
        <input type="number" name="sid_mg" step="any" value="{{ form.sid_mg or '' }}" placeholder="0.9"></div>
      <div class="field"><label>Lactate (mmol/L, optional)</label>
        <input type="number" name="sid_lac" step="any" value="{{ form.sid_lac or '' }}" placeholder="1"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sid is defined %}
    <div class="result" id="sid">
      <span class="val">{{ results.sid }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.sid_cls }}">{{ results.sid_interp }}</div>
    </div>
    {% elif results.sid_error is defined %}
    <div class="error" id="sid">{{ results.sid_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Strong Ion Gap (Stewart)</h2>
    <div class="formula">SIG = SIDa − (HCO3 + Alb·(0.123·pH − 0.631) + Pi·(0.309·pH − 0.469))</div>
    <form method="POST" action="/#sig">
      <input type="hidden" name="calc" value="sig">
      <div class="field"><label>SIDa (mEq/L)</label>
        <input type="number" name="sig_sida" step="any" value="{{ form.sig_sida or '' }}" placeholder="42"></div>
      <div class="field"><label>Bicarbonate (mEq/L)</label>
        <input type="number" name="sig_hco3" step="any" value="{{ form.sig_hco3 or '' }}" placeholder="24"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" name="sig_alb" step="any" value="{{ form.sig_alb or '' }}" placeholder="4.0"></div>
      <div class="field"><label>Phosphate (mmol/L)</label>
        <input type="number" name="sig_phos" step="any" value="{{ form.sig_phos or '' }}" placeholder="1.0"></div>
      <div class="field"><label>pH</label>
        <input type="number" name="sig_ph" step="any" value="{{ form.sig_ph or '' }}" placeholder="7.40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sig is defined %}
    <div class="result" id="sig">
      <span class="val">{{ results.sig }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.sig_cls }}">{{ results.sig_interp }}</div>
    </div>
    {% elif results.sig_error is defined %}
    <div class="error" id="sig">{{ results.sig_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Effective Osmolality (Tonicity)</h2>
    <div class="formula">Eff. Osm = 2 × Na + Glucose / 18</div>
    <form method="POST" action="/#eosm">
      <input type="hidden" name="calc" value="eosm">
      <div class="field"><label>Sodium (mEq/L)</label>
        <input type="number" name="eosm_na" step="any" value="{{ form.eosm_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" name="eosm_glucose" step="any" value="{{ form.eosm_glucose or '' }}" placeholder="90"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.eosm is defined %}
    <div class="result" id="eosm">
      <span class="val">{{ results.eosm }}</span><span class="unit">mOsm/kg</span>
      <div class="interp {{ results.eosm_cls }}">{{ results.eosm_interp }}</div>
    </div>
    {% elif results.eosm_error is defined %}
    <div class="error" id="eosm">{{ results.eosm_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine Anion Gap</h2>
    <div class="formula">UAG = U_Na + U_K − U_Cl</div>
    <form method="POST" action="/#uag">
      <input type="hidden" name="calc" value="uag">
      <div class="field"><label>Urine Sodium (mEq/L)</label>
        <input type="number" name="uag_na" step="any" value="{{ form.uag_na or '' }}" placeholder="40"></div>
      <div class="field"><label>Urine Potassium (mEq/L)</label>
        <input type="number" name="uag_k" step="any" value="{{ form.uag_k or '' }}" placeholder="20"></div>
      <div class="field"><label>Urine Chloride (mEq/L)</label>
        <input type="number" name="uag_cl" step="any" value="{{ form.uag_cl or '' }}" placeholder="90"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.uag is defined %}
    <div class="result" id="uag">
      <span class="val">{{ results.uag }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.uag_cls }}">{{ results.uag_interp }}</div>
    </div>
    {% elif results.uag_error is defined %}
    <div class="error" id="uag">{{ results.uag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine Osmolal Gap</h2>
    <div class="formula">UOG = U_osm − (2 × (U_Na + U_K) + U_urea/2.8 + U_glucose/18)</div>
    <form method="POST" action="/#uog">
      <input type="hidden" name="calc" value="uog">
      <div class="field"><label>Urine Osmolality (mOsm/kg)</label>
        <input type="number" step="any" name="uog_osm" value="{{ form.uog_osm or '' }}" placeholder="600"></div>
      <div class="field"><label>Urine Sodium (mEq/L)</label>
        <input type="number" name="uog_na" step="any" value="{{ form.uog_na or '' }}" placeholder="40"></div>
      <div class="field"><label>Urine Potassium (mEq/L)</label>
        <input type="number" name="uog_k" step="any" value="{{ form.uog_k or '' }}" placeholder="30"></div>
      <div class="field"><label>Urine Urea Nitrogen (mg/dL)</label>
        <input type="number" step="any" name="uog_urea" value="{{ form.uog_urea or '' }}" placeholder="560"></div>
      <div class="field"><label>Urine Glucose (mg/dL, optional)</label>
        <input type="number" step="any" name="uog_glucose" value="{{ form.uog_glucose or '' }}" placeholder="0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.uog is defined %}
    <div class="result" id="uog">
      <span class="val">{{ results.uog }}</span><span class="unit">mOsm/kg</span>
      <div class="interp {{ results.uog_cls }}">{{ results.uog_interp }}</div>
      <div class="interp">Estimated urine NH₄⁺ ≈ {{ results.uog_nh4 }} mmol/L (UOG / 2)</div>
    </div>
    {% elif results.uog_error is defined %}
    <div class="error" id="uog">{{ results.uog_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Transtubular K⁺ Gradient</h2>
    <div class="formula">TTKG = (U_K / P_K) / (U_osm / P_osm)</div>
    <form method="POST" action="/#ttkg">
      <input type="hidden" name="calc" value="ttkg">
      <div class="field"><label>Urine Potassium (mEq/L)</label>
        <input type="number" name="ttkg_uk" step="any" value="{{ form.ttkg_uk or '' }}" placeholder="40"></div>
      <div class="field"><label>Plasma Potassium (mEq/L)</label>
        <input type="number" name="ttkg_pk" step="any" value="{{ form.ttkg_pk or '' }}" placeholder="3.0"></div>
      <div class="field"><label>Urine Osmolality (mOsm/kg)</label>
        <input type="number" step="any" name="ttkg_uosm" value="{{ form.ttkg_uosm or '' }}" placeholder="600"></div>
      <div class="field"><label>Plasma Osmolality (mOsm/kg)</label>
        <input type="number" step="any" name="ttkg_posm" value="{{ form.ttkg_posm or '' }}" placeholder="290"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ttkg is defined %}
    <div class="result" id="ttkg">
      <span class="val">{{ results.ttkg }}</span>
      <div class="interp {{ results.ttkg_cls }}">{{ results.ttkg_interp }}</div>
      <div class="interp">Valid only if U_osm &gt; P_osm and urine Na &gt; 25 mEq/L</div>
    </div>
    {% elif results.ttkg_error is defined %}
    <div class="error" id="ttkg">{{ results.ttkg_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Electrolyte-Free Water Clearance</h2>
    <div class="formula">EFWC = V × (1 − (U_Na + U_K) / P_Na)</div>
    <form method="POST" action="/#efwc">
      <input type="hidden" name="calc" value="efwc">
      <div class="field"><label>Urine Volume (L, e.g. per 24 h)</label>
        <input type="number" name="efwc_v" step="any" value="{{ form.efwc_v or '' }}" placeholder="2.0"></div>
      <div class="field"><label>Urine Sodium (mEq/L)</label>
        <input type="number" name="efwc_una" step="any" value="{{ form.efwc_una or '' }}" placeholder="50"></div>
      <div class="field"><label>Urine Potassium (mEq/L)</label>
        <input type="number" name="efwc_uk" step="any" value="{{ form.efwc_uk or '' }}" placeholder="30"></div>
      <div class="field"><label>Plasma Sodium (mEq/L)</label>
        <input type="number" name="efwc_pna" step="any" value="{{ form.efwc_pna or '' }}" placeholder="140"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.efwc is defined %}
    <div class="result" id="efwc">
      <span class="val">{{ results.efwc }}</span><span class="unit">L</span>
      <div class="interp {{ results.efwc_cls }}">{{ results.efwc_interp }}</div>
      <div class="interp">Ignores insensible losses and intake — account for these in the net water balance</div>
    </div>
    {% elif results.efwc_error is defined %}
    <div class="error" id="efwc">{{ results.efwc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Parkland Burn Resuscitation</h2>
    <div class="formula">24-h fluid = 4 mL × weight × %TBSA (½ in first 8 h)</div>
    <form method="POST" action="/#pk">
      <input type="hidden" name="calc" value="pk">
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="pk_weight" step="any" value="{{ form.pk_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Burned TBSA (%, partial + full thickness)</label>
        <input type="number" name="pk_tbsa" step="any" value="{{ form.pk_tbsa or '' }}" placeholder="30"></div>
      <div class="field"><label>Hours since burn (optional)</label>
        <input type="number" name="pk_hours" step="any" value="{{ form.pk_hours or '' }}" placeholder="0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pk is defined %}
    <div class="result" id="pk">
      <span class="val">{{ results.pk }}</span><span class="unit">mL / 24 h</span>
      <div class="interp {{ results.pk_cls }}">{{ results.pk_interp }}</div>
      <div class="interp">Starting estimate only — titrate to urine output 0.5 mL/kg/h; beware fluid creep</div>
    </div>
    {% elif results.pk_error is defined %}
    <div class="error" id="pk">{{ results.pk_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Maintenance Fluids (Holliday–Segar)</h2>
    <div class="formula">4 mL/kg/h first 10 kg + 2 mL/kg/h next 10 kg + 1 mL/kg/h above 20 kg</div>
    <form method="POST" action="/#mf">
      <input type="hidden" name="calc" value="mf">
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="mf_weight" step="any" value="{{ form.mf_weight or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mf is defined %}
    <div class="result" id="mf">
      <span class="val">{{ results.mf }}</span><span class="unit">mL/h</span>
      <div class="interp {{ results.mf_cls }}">{{ results.mf_interp }}</div>
      <div class="interp">Count all intake (drug infusions, nutrition, flushes) before adding maintenance fluid</div>
    </div>
    {% elif results.mf_error is defined %}
    <div class="error" id="mf">{{ results.mf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Nitrogen Balance</h2>
    <div class="formula">N balance = protein (g) / 6.25 − (24-h UUN (g) + 4)</div>
    <form method="POST" action="/#nb">
      <input type="hidden" name="calc" value="nb">
      <div class="field"><label>Protein intake (g/24 h)</label>
        <input type="number" name="nb_protein" step="any" value="{{ form.nb_protein or '' }}" placeholder="90"></div>
      <div class="field"><label>24-h urine urea nitrogen (g)</label>
        <input type="number" name="nb_uun" step="any" value="{{ form.nb_uun or '' }}" placeholder="12"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nb is defined %}
    <div class="result" id="nb">
      <span class="val">{{ results.nb }}</span><span class="unit">g N/24 h</span>
      <div class="interp {{ results.nb_cls }}">{{ results.nb_interp }}</div>
      <div class="interp">Unreliable in AKI / RRT, burns or high-output fistulae (unmeasured N losses)</div>
    </div>
    {% elif results.nb_error is defined %}
    <div class="error" id="nb">{{ results.nb_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ABG Consistency (Henderson)</h2>
    <div class="formula">[H⁺] = 24 × PaCO₂ / HCO₃⁻ (nmol/L); pH = 9 − log₁₀[H⁺]</div>
    <form method="POST" action="/#hh">
      <input type="hidden" name="calc" value="hh">
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" name="hh_paco2" step="any" value="{{ form.hh_paco2 or '' }}" placeholder="40"></div>
      <div class="field"><label>HCO₃⁻ (mEq/L)</label>
        <input type="number" name="hh_hco3" step="any" value="{{ form.hh_hco3 or '' }}" placeholder="24"></div>
      <div class="field"><label>Measured pH (optional — for consistency check)</label>
        <input type="number" name="hh_ph" step="any" value="{{ form.hh_ph or '' }}" placeholder="7.40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hh is defined %}
    <div class="result" id="hh">
      <span class="val">{{ results.hh }}</span><span class="unit">nmol/L H⁺</span>
      <div class="interp {{ results.hh_cls }}">{{ results.hh_interp }}</div>
    </div>
    {% elif results.hh_error is defined %}
    <div class="error" id="hh">{{ results.hh_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Allowable Blood Loss</h2>
    <div class="formula">ABL = EBV × (Hct_i − Hct_t) / Hct_i, EBV = wt × 70 (M) / 65 (F) mL/kg</div>
    <form method="POST" action="/#abl">
      <input type="hidden" name="calc" value="abl">
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="abl_weight" step="any" value="{{ form.abl_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Sex</label>
        <select name="abl_sex">
          <option value="male" {% if form.abl_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.abl_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <div class="field"><label>Initial Haematocrit (%)</label>
        <input type="number" name="abl_hct_i" step="any" value="{{ form.abl_hct_i or '' }}" placeholder="40"></div>
      <div class="field"><label>Target (lowest acceptable) Haematocrit (%)</label>
        <input type="number" name="abl_hct_t" step="any" value="{{ form.abl_hct_t or '' }}" placeholder="21"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.abl is defined %}
    <div class="result" id="abl">
      <span class="val">{{ results.abl }}</span><span class="unit">mL</span>
      <div class="interp {{ results.abl_cls }}">{{ results.abl_interp }}</div>
    </div>
    {% elif results.abl_error is defined %}
    <div class="error" id="abl">{{ results.abl_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cerebral Perfusion Pressure</h2>
    <div class="formula">CPP = MAP − ICP</div>
    <form method="POST" action="/#cpp">
      <input type="hidden" name="calc" value="cpp">
      <div class="field"><label>Mean Arterial Pressure (mmHg)</label>
        <input type="number" name="cpp_map" step="any" value="{{ form.cpp_map or '' }}" placeholder="85"></div>
      <div class="field"><label>Intracranial Pressure (mmHg)</label>
        <input type="number" name="cpp_icp" step="any" value="{{ form.cpp_icp or '' }}" placeholder="15"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cpp is defined %}
    <div class="result" id="cpp">
      <span class="val">{{ results.cpp }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.cpp_cls }}">{{ results.cpp_interp }}</div>
    </div>
    {% elif results.cpp_error is defined %}
    <div class="error" id="cpp">{{ results.cpp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Mean Perfusion Pressure</h2>
    <div class="formula">MPP = MAP − CVP</div>
    <form method="POST" action="/#mpp">
      <input type="hidden" name="calc" value="mpp">
      <div class="field"><label>Mean Arterial Pressure (mmHg)</label>
        <input type="number" name="mpp_map" step="any" value="{{ form.mpp_map or '' }}" placeholder="75"></div>
      <div class="field"><label>Central Venous Pressure (mmHg)</label>
        <input type="number" name="mpp_cvp" step="any" value="{{ form.mpp_cvp or '' }}" placeholder="8"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mpp is defined %}
    <div class="result" id="mpp">
      <span class="val">{{ results.mpp }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.mpp_cls }}">{{ results.mpp_interp }}</div>
    </div>
    {% elif results.mpp_error is defined %}
    <div class="error" id="mpp">{{ results.mpp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Corrected Phenytoin (Sheiner–Tozer)</h2>
    <div class="formula">PHT_corr = PHT / (0.2 × albumin + 0.1); 0.1 × albumin if CrCl &lt; 20</div>
    <form method="POST" action="/#pht">
      <input type="hidden" name="calc" value="pht">
      <div class="field"><label>Measured Total Phenytoin (mg/L)</label>
        <input type="number" name="pht_level" step="any" value="{{ form.pht_level or '' }}" placeholder="8"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" name="pht_alb" step="any" value="{{ form.pht_alb or '' }}" placeholder="2.5"></div>
      <div class="field"><label>Renal Function</label>
        <select name="pht_renal">
          <option value="no" {% if form.pht_renal != 'yes' %}selected{% endif %}>CrCl ≥ 20 mL/min</option>
          <option value="yes" {% if form.pht_renal == 'yes' %}selected{% endif %}>CrCl &lt; 20 mL/min / dialysis</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pht is defined %}
    <div class="result" id="pht">
      <span class="val">{{ results.pht }}</span><span class="unit">mg/L</span>
      <div class="interp {{ results.pht_cls }}">{{ results.pht_interp }}</div>
      <div class="interp">Underestimates free fraction in critical illness — measure free phenytoin (1–2 mg/L) if available</div>
    </div>
    {% elif results.pht_error is defined %}
    <div class="error" id="pht">{{ results.pht_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Body Surface Area (Mosteller)</h2>
    <div class="formula">BSA = √(height_cm × weight_kg / 3600)</div>
    <form method="POST" action="/#bsa">
      <input type="hidden" name="calc" value="bsa">
      <div class="field"><label>Height (cm)</label>
        <input type="number" name="bsa_height" step="any" value="{{ form.bsa_height or '' }}" placeholder="175"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="bsa_weight" step="any" value="{{ form.bsa_weight or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bsa is defined %}
    <div class="result" id="bsa">
      <span class="val">{{ results.bsa }}</span><span class="unit">m²</span>
      <div class="interp {{ results.bsa_cls }}">{{ results.bsa_interp }}</div>
    </div>
    {% elif results.bsa_error is defined %}
    <div class="error" id="bsa">{{ results.bsa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Vasoactive-Inotropic Score</h2>
    <div class="formula">VIS = DA + DOB + 100 × (Epi + NE) + 10 × Mil + 10 000 × VP</div>
    <form method="POST" action="/#vis">
      <input type="hidden" name="calc" value="vis">
      {% for key, label in [('vis_ne', 'Norepinephrine (µg/kg/min)'), ('vis_epi', 'Epinephrine (µg/kg/min)'),
                            ('vis_da', 'Dopamine (µg/kg/min)'), ('vis_dob', 'Dobutamine (µg/kg/min)'),
                            ('vis_mil', 'Milrinone (µg/kg/min)'), ('vis_vp', 'Vasopressin (U/kg/min — 0.04 U/min ÷ 70 kg ≈ 0.0006)')] %}
      <div class="field"><label>{{ label }}</label>
        <input type="number" name="{{ key }}" step="any" value="{{ form[key] or '' }}" placeholder="0"></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vis is defined %}
    <div class="result" id="vis">
      <span class="val">{{ results.vis }}</span>
      <div class="interp {{ results.vis_cls }}">{{ results.vis_interp }}</div>
    </div>
    {% elif results.vis_error is defined %}
    <div class="error" id="vis">{{ results.vis_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>eGFR (CKD-EPI 2021)</h2>
    <div class="formula">eGFR = 142 × min(Scr/κ,1)^α × max(Scr/κ,1)^−1.2 × 0.9938^age × 1.012 (F)</div>
    <form method="POST" action="/#egfr">
      <input type="hidden" name="calc" value="egfr">
      <div class="field"><label>Serum Creatinine (mg/dL)</label>
        <input type="number" name="egfr_cr" step="any" value="{{ form.egfr_cr or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Age (years, ≥ 18)</label>
        <input type="number" step="any" name="egfr_age" value="{{ form.egfr_age or '' }}" placeholder="50"></div>
      <div class="field"><label>Sex</label>
        <select name="egfr_sex">
          <option value="male" {% if form.egfr_sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.egfr_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.egfr is defined %}
    <div class="result" id="egfr">
      <span class="val">{{ results.egfr }}</span><span class="unit">mL/min/1.73 m²</span>
      <div class="interp {{ results.egfr_cls }}">{{ results.egfr_interp }}</div>
      <div class="interp">Assumes steady-state creatinine — unreliable in AKI; use Cockcroft-Gault for drug dosing</div>
    </div>
    {% elif results.egfr_error is defined %}
    <div class="error" id="egfr">{{ results.egfr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>MELD-Na</h2>
    <div class="formula">MELD = 10 × (0.957 ln Cr + 0.378 ln bili + 1.120 ln INR + 0.643); if &gt; 11: + 1.32(137 − Na) − 0.033·MELD·(137 − Na)</div>
    <form method="POST" action="/#meld">
      <input type="hidden" name="calc" value="meld">
      <div class="field"><label>Bilirubin (mg/dL)</label>
        <input type="number" name="meld_bili" step="any" value="{{ form.meld_bili or '' }}" placeholder="3.0"></div>
      <div class="field"><label>INR</label>
        <input type="number" name="meld_inr" step="any" value="{{ form.meld_inr or '' }}" placeholder="1.5"></div>
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" name="meld_cr" step="any" value="{{ form.meld_cr or '' }}" placeholder="2.0"></div>
      <div class="field"><label>Sodium (mmol/L)</label>
        <input type="number" name="meld_na" step="any" value="{{ form.meld_na or '' }}" placeholder="130"></div>
      <div class="field"><label><input type="checkbox" name="meld_dialysis" value="1" {% if form.meld_dialysis %}checked{% endif %}> Dialysis ≥ 2×/week or CVVHD in past week</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.meld is defined %}
    <div class="result" id="meld">
      <span class="val">{{ results.meld }}</span><span class="unit">points</span>
      <div class="interp {{ results.meld_cls }}">{{ results.meld_interp }}</div>
      <div class="interp">Validated for chronic liver disease; not for acute liver failure (use King's College criteria)</div>
    </div>
    {% elif results.meld_error is defined %}
    <div class="error" id="meld">{{ results.meld_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Child-Pugh Score</h2>
    <div class="formula">Bilirubin + albumin + INR + ascites + encephalopathy (1–3 points each); A 5–6, B 7–9, C 10–15</div>
    <form method="POST" action="/#childpugh">
      <input type="hidden" name="calc" value="childpugh">
      <div class="field"><label>Bilirubin (mg/dL)</label>
        <input type="number" name="cp_bili" step="any" value="{{ form.cp_bili or '' }}" placeholder="2.5"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" name="cp_alb" step="any" value="{{ form.cp_alb or '' }}" placeholder="3.0"></div>
      <div class="field"><label>INR</label>
        <input type="number" name="cp_inr" step="any" value="{{ form.cp_inr or '' }}" placeholder="1.8"></div>
      <div class="field"><label>Ascites</label>
        <select name="cp_ascites">
          <option value="0" {% if form.cp_ascites == '0' %}selected{% endif %}>None</option>
          <option value="1" {% if form.cp_ascites == '1' %}selected{% endif %}>Mild / diuretic-controlled</option>
          <option value="2" {% if form.cp_ascites == '2' %}selected{% endif %}>Moderate–severe / refractory</option>
        </select></div>
      <div class="field"><label>Hepatic encephalopathy</label>
        <select name="cp_he">
          <option value="0" {% if form.cp_he == '0' %}selected{% endif %}>None</option>
          <option value="1" {% if form.cp_he == '1' %}selected{% endif %}>Grade 1–2 / controlled</option>
          <option value="2" {% if form.cp_he == '2' %}selected{% endif %}>Grade 3–4 / refractory</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.childpugh is defined %}
    <div class="result" id="childpugh">
      <span class="val">{{ results.childpugh }}</span><span class="unit">points</span>
      <div class="interp {{ results.childpugh_cls }}">{{ results.childpugh_interp }}</div>
      <div class="interp">Subjective ascites/encephalopathy grading; prefer MELD-Na for transplant prioritisation</div>
    </div>
    {% elif results.childpugh_error is defined %}
    <div class="error" id="childpugh">{{ results.childpugh_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ALBI Grade</h2>
    <div class="formula">ALBI = 0.66 × log10(bilirubin µmol/L) − 0.085 × albumin (g/L); grade 1 ≤ −2.60, 2 ≤ −1.39, 3 &gt; −1.39</div>
    <form method="POST" action="/#albi">
      <input type="hidden" name="calc" value="albi">
      <div class="field"><label>Bilirubin (mg/dL)</label>
        <input type="number" name="albi_bili" step="any" value="{{ form.albi_bili or '' }}" placeholder="1.2"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" name="albi_alb" step="any" value="{{ form.albi_alb or '' }}" placeholder="3.5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.albi is defined %}
    <div class="result" id="albi">
      <span class="val">{{ results.albi }}</span><span class="unit">ALBI</span>
      <div class="interp {{ results.albi_cls }}">{{ results.albi_interp }}</div>
      <div class="interp">Objective alternative to Child-Pugh (no subjective ascites/encephalopathy); validated mainly in HCC</div>
    </div>
    {% elif results.albi_error is defined %}
    <div class="error" id="albi">{{ results.albi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Maddrey Discriminant Function</h2>
    <div class="formula">DF = 4.6 × (patient PT − control PT, s) + bilirubin (mg/dL); ≥ 32 severe alcoholic hepatitis</div>
    <form method="POST" action="/#maddrey">
      <input type="hidden" name="calc" value="maddrey">
      <div class="field"><label>Patient PT (s)</label>
        <input type="number" name="mdf_pt" step="any" value="{{ form.mdf_pt or '' }}" placeholder="18"></div>
      <div class="field"><label>Control PT (s)</label>
        <input type="number" name="mdf_ctrl" step="any" value="{{ form.mdf_ctrl or '' }}" placeholder="12"></div>
      <div class="field"><label>Bilirubin (mg/dL)</label>
        <input type="number" name="mdf_bili" step="any" value="{{ form.mdf_bili or '' }}" placeholder="8"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.maddrey is defined %}
    <div class="result" id="maddrey">
      <span class="val">{{ results.maddrey }}</span><span class="unit">DF</span>
      <div class="interp {{ results.maddrey_cls }}">{{ results.maddrey_interp }}</div>
      <div class="interp">Alcoholic hepatitis only; reassess steroid response with the Lille score at day 7</div>
    </div>
    {% elif results.maddrey_error is defined %}
    <div class="error" id="maddrey">{{ results.maddrey_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Lille Model</h2>
    <div class="formula">R = 3.19 − 0.101·age + 0.147·albumin (g/L) + 0.0165·Δbili − 0.206·renal − 0.0065·bili₀ − 0.0096·PT (bili µmol/L); Lille = e<sup>−R</sup>/(1 + e<sup>−R</sup>)</div>
    <form method="POST" action="/#lille">
      <input type="hidden" name="calc" value="lille">
      <div class="field"><label>Age (years)</label>
        <input type="number" name="lille_age" step="any" value="{{ form.lille_age or '' }}" placeholder="50"></div>
      <div class="field"><label>Albumin day 0 (g/dL)</label>
        <input type="number" name="lille_alb" step="any" value="{{ form.lille_alb or '' }}" placeholder="2.5"></div>
      <div class="field"><label>Bilirubin day 0 (mg/dL)</label>
        <input type="number" name="lille_bili0" step="any" value="{{ form.lille_bili0 or '' }}" placeholder="15"></div>
      <div class="field"><label>Bilirubin day 7 (mg/dL)</label>
        <input type="number" name="lille_bili7" step="any" value="{{ form.lille_bili7 or '' }}" placeholder="10"></div>
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" name="lille_cr" step="any" value="{{ form.lille_cr or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Prothrombin time (s)</label>
        <input type="number" name="lille_pt" step="any" value="{{ form.lille_pt or '' }}" placeholder="20"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lille is defined %}
    <div class="result" id="lille">
      <span class="val">{{ results.lille }}</span><span class="unit">Lille</span>
      <div class="interp {{ results.lille_cls }}">{{ results.lille_interp }}</div>
      <div class="interp">Use after 7 days of corticosteroids for severe alcoholic hepatitis (Maddrey ≥ 32); renal = Cr &gt; 1.3 mg/dL</div>
    </div>
    {% elif results.lille_error is defined %}
    <div class="error" id="lille">{{ results.lille_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>BISAP Score</h2>
    <div class="formula">BUN &gt; 25 mg/dL 1 + Impaired mental status 1 + SIRS 1 + Age &gt; 60 1 + Pleural effusion 1 → 0–5</div>
    <form method="POST" action="/#bisap">
      <input type="hidden" name="calc" value="bisap">
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" step="any" name="bisap_bun" value="{{ form.bisap_bun or '' }}" placeholder="28">
      </div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="bisap_age" value="{{ form.bisap_age or '' }}" placeholder="64">
      </div>
      <div class="field"><label><input type="checkbox" name="bisap_mental" value="yes" {% if form.bisap_mental == 'yes' %}checked{% endif %}> Impaired mental status (GCS &lt; 15, disorientation)</label></div>
      <div class="field"><label><input type="checkbox" name="bisap_sirs" value="yes" {% if form.bisap_sirs == 'yes' %}checked{% endif %}> SIRS (≥ 2 of: T &lt; 36 or &gt; 38 °C, HR &gt; 90, RR &gt; 20 or PaCO₂ &lt; 32, WBC &lt; 4 or &gt; 12 ×10⁹/L or &gt; 10% bands)</label></div>
      <div class="field"><label><input type="checkbox" name="bisap_effusion" value="yes" {% if form.bisap_effusion == 'yes' %}checked{% endif %}> Pleural effusion on imaging</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bisap is defined %}
    <div class="result" id="bisap">
      <span class="val">{{ results.bisap }}</span><span class="unit">/ 5 points</span>
      <div class="interp {{ results.bisap_cls }}">{{ results.bisap_interp }}</div>
      <div class="interp">Score within 24 h of presentation in acute pancreatitis; complements, not replaces, the revised Atlanta classification and serial reassessment for persistent organ failure</div>
    </div>
    {% elif results.bisap_error is defined %}
    <div class="error" id="bisap">{{ results.bisap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Ranson Criteria</h2>
    <div class="formula">Admission: age &gt; 55, WBC &gt; 16, glucose &gt; 200, LDH &gt; 350, AST &gt; 250 · 48 h: Hct fall &gt; 10, BUN rise &gt; 5, Ca &lt; 8, PaO₂ &lt; 60, base deficit &gt; 4, fluid sequestration &gt; 6 L → 1 point each, 0–11</div>
    <form method="POST" action="/#ranson">
      <input type="hidden" name="calc" value="ranson">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="ranson_age" value="{{ form.ranson_age or '' }}" placeholder="62">
      </div>
      <div class="field"><label>WBC (×10⁹/L)</label>
        <input type="number" step="any" name="ranson_wbc" value="{{ form.ranson_wbc or '' }}" placeholder="18">
      </div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" step="any" name="ranson_glucose" value="{{ form.ranson_glucose or '' }}" placeholder="220">
      </div>
      <div class="field"><label>LDH (IU/L)</label>
        <input type="number" step="any" name="ranson_ldh" value="{{ form.ranson_ldh or '' }}" placeholder="400">
      </div>
      <div class="field"><label>AST (IU/L)</label>
        <input type="number" step="any" name="ranson_ast" value="{{ form.ranson_ast or '' }}" placeholder="120">
      </div>
      <div class="field"><label>Haematocrit fall at 48 h (percentage points)</label>
        <input type="number" step="any" name="ranson_hct" value="{{ form.ranson_hct or '' }}" placeholder="6">
      </div>
      <div class="field"><label>BUN rise at 48 h (mg/dL)</label>
        <input type="number" step="any" name="ranson_bun" value="{{ form.ranson_bun or '' }}" placeholder="3">
      </div>
      <div class="field"><label>Calcium at 48 h (mg/dL)</label>
        <input type="number" step="any" name="ranson_ca" value="{{ form.ranson_ca or '' }}" placeholder="7.8">
      </div>
      <div class="field"><label>PaO₂ at 48 h (mmHg)</label>
        <input type="number" step="any" name="ranson_pao2" value="{{ form.ranson_pao2 or '' }}" placeholder="70">
      </div>
      <div class="field"><label>Base deficit at 48 h (mEq/L)</label>
        <input type="number" step="any" name="ranson_bd" value="{{ form.ranson_bd or '' }}" placeholder="2">
      </div>
      <div class="field"><label>Fluid sequestration at 48 h (L)</label>
        <input type="number" step="any" name="ranson_fluid" value="{{ form.ranson_fluid or '' }}" placeholder="4">
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ranson is defined %}
    <div class="result" id="ranson">
      <span class="val">{{ results.ranson }}</span><span class="unit">/ 11 points</span>
      <div class="interp {{ results.ranson_cls }}">{{ results.ranson_interp }}</div>
      <div class="interp">Non-gallstone criteria; full score needs 48 h of data — use BISAP for early triage and reassess for persistent organ failure</div>
    </div>
    {% elif results.ranson_error is defined %}
    <div class="error" id="ranson">{{ results.ranson_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Glasgow-Imrie Score</h2>
    <div class="formula">Worst values in 48 h (PANCREAS): PaO₂ &lt; 60, age &gt; 55, WBC &gt; 15, Ca &lt; 8, BUN &gt; 45, LDH &gt; 600, albumin &lt; 3.2, glucose &gt; 180 → 1 point each, 0–8</div>
    <form method="POST" action="/#gi">
      <input type="hidden" name="calc" value="gi">
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="gi_pao2" value="{{ form.gi_pao2 or '' }}" placeholder="58">
      </div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="gi_age" value="{{ form.gi_age or '' }}" placeholder="62">
      </div>
      <div class="field"><label>WBC (×10⁹/L)</label>
        <input type="number" step="any" name="gi_wbc" value="{{ form.gi_wbc or '' }}" placeholder="17">
      </div>
      <div class="field"><label>Calcium (mg/dL)</label>
        <input type="number" step="any" name="gi_ca" value="{{ form.gi_ca or '' }}" placeholder="7.6">
      </div>
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" step="any" name="gi_bun" value="{{ form.gi_bun or '' }}" placeholder="30">
      </div>
      <div class="field"><label>LDH (IU/L)</label>
        <input type="number" step="any" name="gi_ldh" value="{{ form.gi_ldh or '' }}" placeholder="650">
      </div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" step="any" name="gi_alb" value="{{ form.gi_alb or '' }}" placeholder="3.0">
      </div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" step="any" name="gi_glucose" value="{{ form.gi_glucose or '' }}" placeholder="160">
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gi is defined %}
    <div class="result" id="gi">
      <span class="val">{{ results.gi }}</span><span class="unit">/ 8 points</span>
      <div class="interp {{ results.gi_cls }}">{{ results.gi_interp }}</div>
      <div class="interp">Validated for gallstone and alcoholic pancreatitis; uses worst values over 48 h — pair with BISAP for early triage</div>
    </div>
    {% elif results.gi_error is defined %}
    <div class="error" id="gi">{{ results.gi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Balthazar CT Severity Index</h2>
    <div class="formula">CTSI = CT grade (A 0, B 1, C 2, D 3, E 4) + necrosis (none 0, ≤ 30% 2, 30–50% 4, &gt; 50% 6), 0–10</div>
    <form method="POST" action="/#ctsi">
      <input type="hidden" name="calc" value="ctsi">
      <div class="field"><label>Balthazar CT grade</label>
        <select name="ctsi_grade">
          <option value="A" {% if form.ctsi_grade == 'A' %}selected{% endif %}>A — normal pancreas</option>
          <option value="B" {% if form.ctsi_grade == 'B' %}selected{% endif %}>B — focal or diffuse enlargement</option>
          <option value="C" {% if form.ctsi_grade == 'C' or not form.ctsi_grade %}selected{% endif %}>C — pancreatic + peripancreatic inflammation</option>
          <option value="D" {% if form.ctsi_grade == 'D' %}selected{% endif %}>D — single peripancreatic fluid collection</option>
          <option value="E" {% if form.ctsi_grade == 'E' %}selected{% endif %}>E — ≥ 2 collections and/or gas</option>
        </select>
      </div>
      <div class="field"><label>Pancreatic necrosis (%)</label>
        <input type="number" step="any" name="ctsi_necrosis" value="{{ form.ctsi_necrosis or '' }}" placeholder="0">
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ctsi is defined %}
    <div class="result" id="ctsi">
      <span class="val">{{ results.ctsi }}</span><span class="unit">/ 10 points</span>
      <div class="interp {{ results.ctsi_cls }}">{{ results.ctsi_interp }}</div>
      <div class="interp">Contrast CT best at 72–96 h — early CT underestimates necrosis; severity is defined clinically by persistent organ failure (Atlanta 2012)</div>
    </div>
    {% elif results.ctsi_error is defined %}
    <div class="error" id="ctsi">{{ results.ctsi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Modified CT Severity Index</h2>
    <div class="formula">mCTSI = inflammation (normal 0, pancreatic abnormality 2, collection / fat necrosis 4) + necrosis (none 0, ≤ 30% 2, &gt; 30% 4) + extrapancreatic complication 2, 0–10</div>
    <form method="POST" action="/#mctsi">
      <input type="hidden" name="calc" value="mctsi">
      <div class="field"><label>Pancreatic inflammation</label>
        <select name="mctsi_infl">
          <option value="0" {% if form.mctsi_infl == '0' %}selected{% endif %}>0 — normal pancreas</option>
          <option value="2" {% if form.mctsi_infl == '2' or not form.mctsi_infl %}selected{% endif %}>2 — intrinsic pancreatic abnormality ± peripancreatic stranding</option>
          <option value="4" {% if form.mctsi_infl == '4' %}selected{% endif %}>4 — fluid collection or peripancreatic fat necrosis</option>
        </select>
      </div>
      <div class="field"><label>Pancreatic necrosis (%)</label>
        <input type="number" step="any" name="mctsi_necrosis" value="{{ form.mctsi_necrosis or '' }}" placeholder="0">
      </div>
      <div class="field"><label><input type="checkbox" name="mctsi_extra" value="yes" {% if form.mctsi_extra == 'yes' %}checked{% endif %}> Extrapancreatic complication (pleural effusion, ascites, vascular, parenchymal or GI involvement)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mctsi is defined %}
    <div class="result" id="mctsi">
      <span class="val">{{ results.mctsi }}</span><span class="unit">/ 10 points</span>
      <div class="interp {{ results.mctsi_cls }}">{{ results.mctsi_interp }}</div>
      <div class="interp">Simpler than Balthazar with better correlation to outcome; still a CT grade — Atlanta 2012 defines severity by persistent organ failure</div>
    </div>
    {% elif results.mctsi_error is defined %}
    <div class="error" id="mctsi">{{ results.mctsi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Harmless Acute Pancreatitis Score (HAPS)</h2>
    <div class="formula">Harmless if ALL on admission: no rebound tenderness / guarding + haematocrit &lt; 43% (men) / &lt; 39.6% (women) + creatinine &lt; 2 mg/dL</div>
    <form method="POST" action="/#haps">
      <input type="hidden" name="calc" value="haps">
      <div class="field"><label><input type="checkbox" name="haps_peritonism" value="yes" {% if form.haps_peritonism == 'yes' %}checked{% endif %}> Rebound tenderness or guarding</label></div>
      <div class="field"><label>Haematocrit (%)</label>
        <input type="number" step="any" name="haps_hct" value="{{ form.haps_hct or '' }}" placeholder="40">
      </div>
      <div class="field"><label>Sex</label>
        <select name="haps_sex">
          <option value="male" {% if form.haps_sex != 'female' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.haps_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" step="any" name="haps_cr" value="{{ form.haps_cr or '' }}" placeholder="1.0">
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.haps is defined %}
    <div class="result" id="haps">
      <span class="val">{{ results.haps }}</span>
      <div class="interp {{ results.haps_cls }}">{{ results.haps_interp }}</div>
      <div class="interp">Rule-out tool only: a non-harmless result does not predict severe disease — assess within 30 min of admission and reassess with BISAP / organ-failure criteria</div>
    </div>
    {% elif results.haps_error is defined %}
    <div class="error" id="haps">{{ results.haps_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Glasgow-Blatchford Score</h2>
    <div class="formula">BUN (2–6) + Hb by sex (1–6) + SBP (1–3) + HR ≥ 100 1 + Melaena 1 + Syncope 2 + Hepatic disease 2 + Cardiac failure 2 → 0–23</div>
    <form method="POST" action="/#gbs">
      <input type="hidden" name="calc" value="gbs">
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" step="any" name="gbs_bun" value="{{ form.gbs_bun or '' }}" placeholder="30">
      </div>
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" step="any" name="gbs_hb" value="{{ form.gbs_hb or '' }}" placeholder="9.5">
      </div>
      <div class="field"><label>Sex</label>
        <select name="gbs_sex">
          <option value="male" {% if form.gbs_sex != 'female' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.gbs_sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="gbs_sbp" value="{{ form.gbs_sbp or '' }}" placeholder="95">
      </div>
      <div class="field"><label>Heart rate (/min)</label>
        <input type="number" step="any" name="gbs_hr" value="{{ form.gbs_hr or '' }}" placeholder="110">
      </div>
      <div class="field"><label><input type="checkbox" name="gbs_melena" value="yes" {% if form.gbs_melena == 'yes' %}checked{% endif %}> Melaena</label></div>
      <div class="field"><label><input type="checkbox" name="gbs_syncope" value="yes" {% if form.gbs_syncope == 'yes' %}checked{% endif %}> Presented with syncope</label></div>
      <div class="field"><label><input type="checkbox" name="gbs_hepatic" value="yes" {% if form.gbs_hepatic == 'yes' %}checked{% endif %}> Hepatic disease (history or evidence)</label></div>
      <div class="field"><label><input type="checkbox" name="gbs_cardiac" value="yes" {% if form.gbs_cardiac == 'yes' %}checked{% endif %}> Cardiac failure (history or evidence)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gbs is defined %}
    <div class="result" id="gbs">
      <span class="val">{{ results.gbs }}</span><span class="unit">/ 23 points</span>
      <div class="interp {{ results.gbs_cls }}">{{ results.gbs_interp }}</div>
      <div class="interp">Pre-endoscopy triage for upper GI bleeding; does not replace haemodynamic resuscitation or clinical judgement on endoscopy timing</div>
    </div>
    {% elif results.gbs_error is defined %}
    <div class="error" id="gbs">{{ results.gbs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>AIMS65 Score</h2>
    <div class="formula">1 point each: Albumin &lt; 3.0 g/dL + INR &gt; 1.5 + altered Mental status + SBP ≤ 90 mmHg + age ≥ 65 → 0–5</div>
    <form method="POST" action="/#aims65">
      <input type="hidden" name="calc" value="aims65">
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" step="any" name="aims_alb" value="{{ form.aims_alb or '' }}" placeholder="2.8">
      </div>
      <div class="field"><label>INR</label>
        <input type="number" step="any" name="aims_inr" value="{{ form.aims_inr or '' }}" placeholder="1.6">
      </div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="aims_sbp" value="{{ form.aims_sbp or '' }}" placeholder="88">
      </div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="aims_age" value="{{ form.aims_age or '' }}" placeholder="70">
      </div>
      <div class="field"><label><input type="checkbox" name="aims_ams" value="yes" {% if form.aims_ams == 'yes' %}checked{% endif %}> Altered mental status (GCS &lt; 14 or disorientation)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aims65 is defined %}
    <div class="result" id="aims65">
      <span class="val">{{ results.aims65 }}</span><span class="unit">/ 5 points</span>
      <div class="interp {{ results.aims65_cls }}">{{ results.aims65_interp }}</div>
      <div class="interp">Predicts in-hospital mortality, not need for intervention — pair with Glasgow-Blatchford for triage</div>
    </div>
    {% elif results.aims65_error is defined %}
    <div class="error" id="aims65">{{ results.aims65_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Clinical Rockall Score</h2>
    <div class="formula">Age (&lt; 60 0, 60–79 1, ≥ 80 2) + shock (HR ≥ 100 1, SBP &lt; 100 2) + comorbidity (IHD/CCF/major 2, renal/liver failure/disseminated malignancy 3) → 0–7</div>
    <form method="POST" action="/#rockall">
      <input type="hidden" name="calc" value="rockall">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="rock_age" value="{{ form.rock_age or '' }}" placeholder="72">
      </div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" step="any" name="rock_hr" value="{{ form.rock_hr or '' }}" placeholder="105">
      </div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="rock_sbp" value="{{ form.rock_sbp or '' }}" placeholder="110">
      </div>
      <div class="field"><label>Comorbidity</label>
        <select name="rock_comorb">
          <option value="0" {% if form.rock_comorb == '0' %}selected{% endif %}>None (0)</option>
          <option value="2" {% if form.rock_comorb == '2' %}selected{% endif %}>Cardiac failure, IHD or any major comorbidity (2)</option>
          <option value="3" {% if form.rock_comorb == '3' %}selected{% endif %}>Renal failure, liver failure or disseminated malignancy (3)</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rockall is defined %}
    <div class="result" id="rockall">
      <span class="val">{{ results.rockall }}</span><span class="unit">/ 7 points</span>
      <div class="interp {{ results.rockall_cls }}">{{ results.rockall_interp }}</div>
      <div class="interp">Pre-endoscopy score only — complete the full Rockall (0–11) with endoscopic diagnosis and stigmata of recent haemorrhage</div>
    </div>
    {% elif results.rockall_error is defined %}
    <div class="error" id="rockall">{{ results.rockall_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Full Rockall Score (post-endoscopy)</h2>
    <div class="formula">Clinical Rockall (0–7) + diagnosis (Mallory-Weiss/no lesion 0, other 1, upper GI malignancy 2) + major stigmata of recent haemorrhage (blood, adherent clot, visible/spurting vessel 2) → 0–11</div>
    <form method="POST" action="/#frockall">
      <input type="hidden" name="calc" value="frockall">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="frock_age" value="{{ form.frock_age or '' }}" placeholder="72">
      </div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" step="any" name="frock_hr" value="{{ form.frock_hr or '' }}" placeholder="105">
      </div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="frock_sbp" value="{{ form.frock_sbp or '' }}" placeholder="110">
      </div>
      <div class="field"><label>Comorbidity</label>
        <select name="frock_comorb">
          <option value="0" {% if form.frock_comorb == '0' %}selected{% endif %}>None (0)</option>
          <option value="2" {% if form.frock_comorb == '2' %}selected{% endif %}>Cardiac failure, IHD or any major comorbidity (2)</option>
          <option value="3" {% if form.frock_comorb == '3' %}selected{% endif %}>Renal failure, liver failure or disseminated malignancy (3)</option>
        </select>
      </div>
      <div class="field"><label>Endoscopic diagnosis</label>
        <select name="frock_dx">
          <option value="0" {% if form.frock_dx == '0' %}selected{% endif %}>Mallory-Weiss tear, no lesion, no SRH (0)</option>
          <option value="1" {% if form.frock_dx == '1' %}selected{% endif %}>All other diagnoses, e.g. peptic ulcer (1)</option>
          <option value="2" {% if form.frock_dx == '2' %}selected{% endif %}>Malignancy of upper GI tract (2)</option>
        </select>
      </div>
      <div class="field"><label>Major stigmata of recent haemorrhage</label>
        <select name="frock_srh">
          <option value="0" {% if form.frock_srh == '0' %}selected{% endif %}>None or dark spot only (0)</option>
          <option value="2" {% if form.frock_srh == '2' %}selected{% endif %}>Blood in upper GI tract, adherent clot, visible or spurting vessel (2)</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.frockall is defined %}
    <div class="result" id="frockall">
      <span class="val">{{ results.frockall }}</span><span class="unit">/ 11 points</span>
      <div class="interp {{ results.frockall_cls }}">{{ results.frockall_interp }}</div>
      <div class="interp">Derived for mortality; less accurate for predicting rebleeding — use Glasgow-Blatchford for pre-endoscopy triage</div>
    </div>
    {% elif results.frockall_error is defined %}
    <div class="error" id="frockall">{{ results.frockall_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Serum-Ascites Albumin Gradient</h2>
    <div class="formula">SAAG = serum albumin − ascitic albumin</div>
    <form method="POST" action="/#saag">
      <input type="hidden" name="calc" value="saag">
      <div class="field"><label>Serum albumin (g/dL)</label>
        <input type="number" name="saag_serum" step="any" value="{{ form.saag_serum or '' }}" placeholder="3.0"></div>
      <div class="field"><label>Ascitic fluid albumin (g/dL)</label>
        <input type="number" name="saag_ascites" step="any" value="{{ form.saag_ascites or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Ascitic fluid total protein (g/dL, optional)</label>
        <input type="number" name="saag_protein" step="any" value="{{ form.saag_protein or '' }}" placeholder="2.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.saag is defined %}
    <div class="result" id="saag">
      <span class="val">{{ results.saag }}</span><span class="unit">g/dL</span>
      <div class="interp {{ results.saag_cls }}">{{ results.saag_interp }}</div>
      <div class="interp">Draw serum and ascitic samples the same day; does not exclude infection — send PMN count</div>
    </div>
    {% elif results.saag_error is defined %}
    <div class="error" id="saag">{{ results.saag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Light's Criteria (Pleural Effusion)</h2>
    <div class="formula">Exudate if fluid/serum protein &gt; 0.5, fluid/serum LDH &gt; 0.6, or fluid LDH &gt; ⅔ × ULN</div>
    <form method="POST" action="/#lights">
      <input type="hidden" name="calc" value="lights">
      <div class="field"><label>Pleural fluid protein (g/dL)</label>
        <input type="number" name="lights_fp" step="any" value="{{ form.lights_fp or '' }}" placeholder="3.5"></div>
      <div class="field"><label>Serum protein (g/dL)</label>
        <input type="number" name="lights_sp" step="any" value="{{ form.lights_sp or '' }}" placeholder="6.5"></div>
      <div class="field"><label>Pleural fluid LDH (U/L)</label>
        <input type="number" name="lights_fl" step="any" value="{{ form.lights_fl or '' }}" placeholder="250"></div>
      <div class="field"><label>Serum LDH (U/L)</label>
        <input type="number" name="lights_sl" step="any" value="{{ form.lights_sl or '' }}" placeholder="200"></div>
      <div class="field"><label>Serum LDH upper limit of normal (U/L)</label>
        <input type="number" name="lights_uln" step="any" value="{{ form.lights_uln or '' }}" placeholder="222"></div>
      <div class="field"><label>Serum albumin (g/dL, optional — for albumin gradient)</label>
        <input type="number" name="lights_sa" step="any" value="{{ form.lights_sa or '' }}" placeholder="3.2"></div>
      <div class="field"><label>Pleural fluid albumin (g/dL, optional)</label>
        <input type="number" name="lights_pa" step="any" value="{{ form.lights_pa or '' }}" placeholder="1.5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lights is defined %}
    <div class="result" id="lights">
      <span class="val">{{ results.lights }}</span>
      <div class="interp">Protein ratio {{ results.lights_pr }} · LDH ratio {{ results.lights_lr }}</div>
      <div class="interp {{ results.lights_cls }}">{{ results.lights_interp }}</div>
      {% if results.lights_grad is defined %}
      <div class="interp {{ results.lights_grad_cls }}">Serum-effusion albumin gradient {{ results.lights_grad }} g/dL — {{ results.lights_grad_interp }}</div>
      {% endif %}
    </div>
    {% elif results.lights_error is defined %}
    <div class="error" id="lights">{{ results.lights_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CRRT Effluent Dose</h2>
    <div class="formula">Dose = effluent / wt × Qp / (Qp + Q_pre); Qp = Qb × 60 × (1 − Hct)</div>
    <form method="POST" action="/#crrt">
      <input type="hidden" name="calc" value="crrt">
      <div class="field"><label>Effluent rate (mL/h)</label>
        <input type="number" name="crrt_eff" step="any" value="{{ form.crrt_eff or '' }}" placeholder="2000"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="crrt_wt" step="any" value="{{ form.crrt_wt or '' }}" placeholder="80"></div>
      <div class="field"><label>Pre-filter replacement / PBP (mL/h, optional)</label>
        <input type="number" name="crrt_pre" step="any" value="{{ form.crrt_pre or '' }}" placeholder="0"></div>
      <div class="field"><label>Blood flow Qb (mL/min, default 150)</label>
        <input type="number" name="crrt_qb" step="any" value="{{ form.crrt_qb or '' }}" placeholder="150"></div>
      <div class="field"><label>Haematocrit (%, default 30)</label>
        <input type="number" name="crrt_hct" step="any" value="{{ form.crrt_hct or '' }}" placeholder="30"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.crrt is defined %}
    <div class="result" id="crrt">
      <span class="val">{{ results.crrt }}</span><span class="unit">mL/kg/h delivered</span>
      <div class="interp {{ results.crrt_cls }}">{{ results.crrt_interp }}</div>
      <div class="interp">Prescribe ≈ 25–30 mL/kg/h to offset filter downtime and clotting</div>
    </div>
    {% elif results.crrt_error is defined %}
    <div class="error" id="crrt">{{ results.crrt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Fluid Overload %</h2>
    <div class="formula">FO% = (fluid in − fluid out) / admission weight × 100</div>
    <form method="POST" action="/#fo">
      <input type="hidden" name="calc" value="fo">
      <div class="field"><label>Cumulative fluid in (L)</label>
        <input type="number" name="fo_in" step="any" value="{{ form.fo_in or '' }}" placeholder="12"></div>
      <div class="field"><label>Cumulative fluid out (L)</label>
        <input type="number" name="fo_out" step="any" value="{{ form.fo_out or '' }}" placeholder="4"></div>
      <div class="field"><label>Admission weight (kg)</label>
        <input type="number" name="fo_wt" step="any" value="{{ form.fo_wt or '' }}" placeholder="80"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fo is defined %}
    <div class="result" id="fo">
      <span class="val">{{ results.fo }}</span><span class="unit">% fluid overload</span>
      <div class="interp {{ results.fo_cls }}">{{ results.fo_interp }}</div>
      <div class="interp">Net balance {{ results.fo_net }} L — include blood products, drugs and nutrition; insensible losses not counted</div>
    </div>
    {% elif results.fo_error is defined %}
    <div class="error" id="fo">{{ results.fo_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>KDIGO AKI (Creatinine)</h2>
    <div class="formula">Ratio = current Cr / baseline Cr; stage 1 ≥ 1.5× or +0.3 mg/dL, 2 ≥ 2×, 3 ≥ 3× or Cr ≥ 4.0 with AKI</div>
    <form method="POST" action="/#aki">
      <input type="hidden" name="calc" value="aki">
      <div class="field"><label>Baseline creatinine (mg/dL)</label>
        <input type="number" name="aki_base" step="any" value="{{ form.aki_base or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Current creatinine (mg/dL)</label>
        <input type="number" name="aki_cur" step="any" value="{{ form.aki_cur or '' }}" placeholder="2.4"></div>
      <div class="field"><label>On renal replacement therapy?</label>
        <select name="aki_rrt">
          <option value="no" {% if form.aki_rrt != 'yes' %}selected{% endif %}>No</option>
          <option value="yes" {% if form.aki_rrt == 'yes' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aki is defined %}
    <div class="result" id="aki">
      <span class="val">{{ results.aki }}</span><span class="unit">× baseline</span>
      <div class="interp {{ results.aki_cls }}">{{ results.aki_interp }}</div>
      <div class="interp">Rise {{ results.aki_delta }} mg/dL — stage on the worse of creatinine and urine output criteria</div>
    </div>
    {% elif results.aki_error is defined %}
    <div class="error" id="aki">{{ results.aki_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Sodium Correction Rate</h2>
    <div class="formula">Rate = (current Na − initial Na) / hours × 24; hypoNa rise ≤ 8–10, hyperNa fall ≤ 10–12 mmol/L/24 h</div>
    <form method="POST" action="/#nar">
      <input type="hidden" name="calc" value="nar">
      <div class="field"><label>Initial sodium (mmol/L)</label>
        <input type="number" name="nar_init" step="any" value="{{ form.nar_init or '' }}" placeholder="118"></div>
      <div class="field"><label>Current sodium (mmol/L)</label>
        <input type="number" name="nar_cur" step="any" value="{{ form.nar_cur or '' }}" placeholder="124"></div>
      <div class="field"><label>Hours elapsed</label>
        <input type="number" name="nar_hours" step="any" value="{{ form.nar_hours or '' }}" placeholder="12"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nar is defined %}
    <div class="result" id="nar">
      <span class="val">{{ results.nar }}</span><span class="unit">mmol/L per 24 h</span>
      <div class="interp {{ results.nar_cls }}">{{ results.nar_interp }}</div>
      <div class="interp">Change so far {{ results.nar_delta }} mmol/L — recheck Na every 2–4 h during active correction</div>
    </div>
    {% elif results.nar_error is defined %}
    <div class="error" id="nar">{{ results.nar_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urea Reduction Ratio (Dialysis)</h2>
    <div class="formula">URR = (pre BUN − post BUN) / pre BUN × 100; target ≥ 65%<br>spKt/V = −ln(R − 0.008t) + (4 − 3.5R) × UF / W, R = post/pre; target ≥ 1.2</div>
    <form method="POST" action="/#urr">
      <input type="hidden" name="calc" value="urr">
      <div class="field"><label>Pre-dialysis BUN (mg/dL)</label>
        <input type="number" name="urr_pre" step="any" value="{{ form.urr_pre or '' }}" placeholder="80"></div>
      <div class="field"><label>Post-dialysis BUN (mg/dL)</label>
        <input type="number" name="urr_post" step="any" value="{{ form.urr_post or '' }}" placeholder="24"></div>
      <div class="field"><label>Session length (h, optional — for Kt/V)</label>
        <input type="number" name="urr_hours" step="any" value="{{ form.urr_hours or '' }}" placeholder="4"></div>
      <div class="field"><label>Ultrafiltration (L, optional)</label>
        <input type="number" name="urr_uf" step="any" value="{{ form.urr_uf or '' }}" placeholder="3"></div>
      <div class="field"><label>Post-dialysis weight (kg, optional)</label>
        <input type="number" name="urr_wt" step="any" value="{{ form.urr_wt or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.urr is defined %}
    <div class="result" id="urr">
      <span class="val">{{ results.urr }}</span><span class="unit">%</span>
      <div class="interp {{ results.urr_cls }}">{{ results.urr_interp }}</div>
      {% if results.ktv is defined %}
      <div class="interp {{ results.ktv_cls }}">spKt/V (Daugirdas II) {{ results.ktv }} — {{ results.ktv_interp }}</div>
      {% elif results.ktv_error is defined %}
      <div class="interp warn">Kt/V: {{ results.ktv_error }}</div>
      {% endif %}
      <div class="interp">Draw post sample after slowing blood flow (avoid recirculation); URR 65% ≈ Kt/V 1.2</div>
    </div>
    {% elif results.urr_error is defined %}
    <div class="error" id="urr">{{ results.urr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Creatinine Clearance</h2>
    <div class="formula">Cockcroft-Gault</div>
    <form method="POST" action="/#crcl">
      <input type="hidden" name="calc" value="crcl">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="age" value="{{ form.age or '' }}" placeholder="50"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="weight" value="{{ form.weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Serum Creatinine (mg/dL)</label>
        <input type="number" name="creatinine" step="any" value="{{ form.creatinine or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Sex</label>
        <select name="sex">
          <option value="male" {% if form.sex == 'male' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.sex == 'female' %}selected{% endif %}>Female</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.crcl is defined %}
    <div class="result" id="crcl">
      <span class="val">{{ results.crcl }}</span><span class="unit">mL/min</span>
      <div class="interp {{ results.crcl_cls }}">{{ results.crcl_interp }}</div>
    </div>
    {% elif results.crcl_error is defined %}
    <div class="error" id="crcl">{{ results.crcl_error }}</div>
    {% endif %}
  </div>

</div>

<footer>
  <span>gen-wild-0173 · 2027-01-02 · Improved: ABG consistency card now flags acidaemia and alkalaemia</span>
  <span>{{ disclaimer }}</span>
</footer>
<script>
  // Card finder: hides cards whose title and formula lack a typed word. Without JavaScript the box stays hidden.
  (function () {
    // NFKD turns PaO₂ into PaO2, so subscripts can be typed as plain digits
    const plain = s => s.normalize("NFKD").toLowerCase();
    const joined = s => s.replace(/[-–−/'’]/g, "");
    const cards = [...document.querySelectorAll(".card")].map(el => {
      const text = plain(el.querySelector("h2").textContent + " " + el.querySelector(".formula").textContent);
      return { el, text: text + " " + joined(text) };
    });
    const box = document.getElementById("find"), count = document.getElementById("find_count");
    box.addEventListener("input", () => {
      const words = plain(box.value).split(" ").map(joined).filter(Boolean);
      let shown = 0;
      for (const c of cards) {
        c.el.hidden = !words.every(w => c.text.includes(w));
        if (!c.el.hidden) shown++;
      }
      count.textContent = words.length ? `${shown} of ${cards.length} calculators` : "";
    });
    document.getElementById("finder").hidden = false;
  })();
</script>
</body>
</html>"""


def _map_interp(v):
    if v < 65:   return "Below target — vasopressor threshold", "crit"
    if v < 70:   return "Low — monitor closely", "warn"
    if v <= 100: return "Normal (65–100 mmHg)", "normal"
    # 180/120 gives 140: MAP 180 was shown in yellow, like 101
    if v >= 140: return "≥ 140 — severe hypertension (≈ 180/120 or above); assess now for acute organ damage (brain, heart, aorta, kidney)", "crit"
    return "Elevated", "warn"

def _pf_interp(v):
    # Berlin definition: the upper bound belongs to the more severe grade
    if v <= 100: return "Severe ARDS (≤ 100)", "crit"
    if v <= 200: return "Moderate ARDS (> 100–200)", "warn"
    if v <= 300: return "Mild ARDS (> 200–300)", "warn"
    return "Normal (> 300)", "normal"

def _ag_interp(v):
    if v < 8:    return "Low (< 8) — hypoalbuminaemia?", "warn"
    if v <= 12:  return "Normal (8–12 mEq/L)", "normal"
    if v <= 20:  return "Elevated — high AG acidosis", "warn"
    return "Markedly elevated", "crit"

def _og_interp(v):
    # The usual range is about -14 to +10: a gap far below it is an entry or timing error, not a normal result
    if v < -14:  return "< −14 — implausible (measured well below calculated); check units, and that all samples were drawn together", "warn"
    if v < 10:   return "Normal (< 10 mOsm/kg)", "normal"
    if v < 20:   return "Borderline elevated (10–20)", "warn"
    return "Elevated — consider toxic alcohol", "crit"

def _ca_interp(v):
    # Emergency limits (1.9 and 3.5 mmol/L): 5.5 and 16 were shown in yellow, like 8.4 and 10.6
    if v < 7.6:  return "< 7.6 — severe hypocalcaemia; risk of tetany, seizures and long QT, check ionised Ca²⁺ and ECG now", "crit"
    if v > 14:   return "> 14 — severe hypercalcaemia (crisis range); risk of arrhythmia and coma, check ionised Ca²⁺ and ECG now", "crit"
    if v < 8.5:  return "Low — hypocalcaemia", "warn"
    if v <= 10.5: return "Normal (8.5–10.5 mg/dL)", "normal"
    return "Elevated — hypercalcaemia", "warn"

def _compensation_scope(hco3, acidosis):
    """Note for a bicarbonate outside the disorder a formula describes: a normal ABG would be called a mixed disorder."""
    if acidosis and hco3 >= 22:
        return "HCO₃⁻ ≥ 22 — no low bicarbonate; Winter's formula applies only to metabolic acidosis", "warn"
    if not acidosis and hco3 <= 26:
        return "HCO₃⁻ ≤ 26 — no raised bicarbonate; this formula applies only to metabolic alkalosis", "warn"
    return None

def _wf_interp(paco2, low, high):
    if paco2 < low:  return "Below expected — concomitant respiratory alkalosis", "warn"
    if paco2 > high: return "Above expected — concomitant respiratory acidosis", "crit"
    return "Appropriate respiratory compensation", "normal"

def _rac_interp(hco3, acute, chronic):
    if hco3 < acute - 2:   return "Below acute expected — concomitant metabolic acidosis", "crit"
    if hco3 <= acute + 2:  return "Consistent with acute respiratory acidosis", "normal"
    if hco3 < chronic - 2: return "Between acute and chronic — acute-on-chronic or evolving compensation", "warn"
    if hco3 <= chronic + 2: return "Consistent with chronic (compensated) respiratory acidosis", "normal"
    return "Above chronic expected — concomitant metabolic alkalosis", "crit"

def _ralk_interp(hco3, acute, chronic):
    if hco3 > acute + 2:    return "Above acute expected — concomitant metabolic alkalosis", "crit"
    if hco3 >= acute - 2:   return "Consistent with acute respiratory alkalosis", "normal"
    if hco3 > chronic + 2:  return "Between acute and chronic — evolving renal compensation", "warn"
    if hco3 >= chronic - 2: return "Consistent with chronic (compensated) respiratory alkalosis", "normal"
    return "Below chronic expected — concomitant metabolic acidosis", "crit"

def _dr_interp(v, ag, hco3):
    # Near-normal values divide one small number by another: a normal chemistry was graded as a mixed disorder.
    # A clearly raised gap is still graded at HCO₃⁻ ≥ 22, since a coexisting alkalosis can hide the acidosis
    if hco3 >= 22 and ag <= 16:
        return "HCO₃⁻ ≥ 22 with anion gap ≤ 16 — no clear high AG acidosis; ratio not meaningful, do not interpret", "warn"
    if v < 0.4:  return "< 0.4 — hyperchloraemic normal AG acidosis", "warn"
    if v < 0.8:  return "0.4–0.8 — mixed high AG + normal AG acidosis", "warn"
    if v <= 2:   return "0.8–2 — pure high AG acidosis", "normal"
    return "> 2 — concurrent metabolic alkalosis", "crit"

def _aa_interp(v, pao2, paco2, age=None):
    if v < 0: return "< 0 — implausible (PaO₂ above alveolar PO₂); check the FiO₂ entered and that the sample is arterial, without air bubbles", "warn"
    upper = age / 4 + 4 if age is not None else 15
    # A normal gradient does not mean normal oxygenation: PaO2 50 with PaCO2 75 on room air (6.0) was shown in green
    if v <= upper and pao2 < 60:
        cause = "alveolar hypoventilation (PaCO₂ > 45); assess ventilation now" if paco2 > 45 else "low inspired O₂; check the FiO₂ entered"
        return f"≤ {upper:g} mmHg, but PaO₂ < 60 mmHg — hypoxaemia with a normal gradient suggests {cause}", "crit"
    if v <= upper: return f"Normal (≤ {upper:g} mmHg expected)", "normal"
    if v <= upper * 2: return "Elevated — V/Q mismatch, shunt or diffusion defect", "warn"
    return "Markedly elevated — significant shunt or V/Q mismatch", "crit"

def _cna_interp(v):
    # Same severe limits as the deficit cards: 108 and 175 were shown in yellow, like 134 and 146
    if v < 120:  return "< 120 — severe true hyponatraemia; risk of seizures and cerebral oedema, assess symptoms now", "crit"
    if v > 160:  return "> 160 — severe hypernatraemia / free water deficit; correct slowly and recheck Na often", "crit"
    if v < 135:  return "Low — true hyponatraemia", "warn"
    if v <= 145: return "Normal (135–145 mEq/L)", "normal"
    return "Elevated — hypernatraemia / free water deficit", "warn"

def _fwd_interp(v, na):
    # "No deficit" must not make the opposite sodium disorder look normal: Na 110 was shown in green
    if na < 135: return "Na < 135 — hyponatraemia: relative water excess, not a deficit; this formula applies only to hypernatraemia", "crit" if na < 120 else "warn"
    if v <= 0:   return "No free water deficit (Na ≤ 140)", "normal"
    if v < 4:    return "Mild deficit — correct Na ≤ 10 mEq/L per 24 h", "warn"
    return "Significant deficit — correct Na ≤ 10 mEq/L per 24 h", "crit"

def _am_interp(v, na):
    if v == 0:   return "No expected change in serum Na", "normal"
    # An infusate that moves Na away from normal is not a correction: 0.45% saline at Na 120 was shown in green
    if v < 0 and na < 135:
        return "Lowers Na further — this infusate would worsen hyponatraemia; appropriate only for deliberate re-lowering after overcorrection", "crit" if v < -4 else "warn"
    if v > 0 and na > 145:
        return "Raises Na further — this infusate would worsen hypernatraemia; choose a more hypotonic fluid", "crit" if v > 4 else "warn"
    litres = round(8 / abs(v), 1)
    msg = f"≈ {litres} L to change Na by 8 mEq/L — limit to ≤ 8–10 mEq/L per 24 h; recheck Na often"
    return msg, "crit" if abs(v) > 8 else "warn" if abs(v) > 4 else "normal"

def _nad_interp(v, na, target):
    if na > 145: return "Na > 145 — hypernatraemia: this formula applies only to hyponatraemia; use the free water deficit instead", "crit" if na > 160 else "warn"
    if v <= 0:   return "No sodium deficit (Na at or above target)", "normal"
    ml = round(v / 513 * 1000)
    msg = f"≈ {ml} mL of 3% saline (513 mEq/L) to replace — correct ≤ 8–10 mEq/L per 24 h; recheck Na often"
    return msg, "crit" if na < 120 or target - na > 10 else "warn"

def _ibw_interp(v):
    if v <= 0: return "Height too low for Devine formula", "warn"
    return f"Lung-protective Vt: {round(v * 6)}–{round(v * 8)} mL (6–8 mL/kg IBW)", "normal"

def _adjbw_interp(weight, ibw):
    if ibw <= 0: return "Height too low for Devine formula", "warn"
    pct = round(weight / ibw * 100)
    if weight < ibw: return f"Actual weight {pct}% of IBW ({ibw} kg) — dose on actual weight", "warn"
    if pct <= 120: return f"Actual weight {pct}% of IBW ({ibw} kg) — ≤ 120%, AdjBW usually not needed", "normal"
    return f"Actual weight {pct}% of IBW ({ibw} kg) — obese; consider AdjBW for aminoglycoside / CrCl dosing", "warn"

def _si_interp(v, systolic):
    # A slow heart rate hides shock in the ratio: HR 40 with SBP 70 (0.57) was shown in green as normal
    if systolic < 90 and v <= 1.0:
        return "≤ 1.0, but SBP < 90 mmHg — hypotension without tachycardia; index not reassuring (beta-blockade, bradyarrhythmia, neurogenic shock)", "crit"
    if v < 0.5:  return "Low (< 0.5)", "warn"
    if v <= 0.7: return "Normal (0.5–0.7)", "normal"
    if v <= 1.0: return "Elevated (0.7–1.0) — monitor closely", "warn"
    return "> 1.0 — haemodynamic instability / occult shock", "crit"

def _news2_interp(v, single_three):
    if v >= 7: return f"{v} — high clinical risk; emergency assessment by a critical-care-competent team, continuous monitoring", "crit"
    if v >= 5: return f"{v} — medium clinical risk (key threshold for sepsis/deterioration); urgent clinical review, monitor at least hourly", "warn"
    if single_three: return f"{v} — low aggregate but a single parameter scores 3; urgent ward-based review, monitor at least hourly", "warn"
    return f"{v} — low clinical risk; " + ("ward-based assessment, monitor 4–6 hourly" if v else "routine monitoring at least 12-hourly"), "normal"


def _qsofa_interp(v):
    if v >= 2: return "≥ 2 — high risk of poor outcome in suspected infection; assess full SOFA and organ dysfunction", "crit"
    if v == 1: return "1 — not positive; reassess frequently if infection suspected", "warn"
    return "0 — qSOFA negative (low sensitivity; does not exclude sepsis)", "normal"


def _cpis_interp(v):
    if v > 6: return f"{v} — CPIS > 6: suggests ventilator-associated pneumonia; obtain cultures and consider empirical antibiotics", "crit"
    return f"{v} — CPIS ≤ 6: VAP less likely; reassess at 72 h (consider stopping antibiotics if score stays ≤ 6)", "normal"


def _sirs_interp(v):
    if v >= 2: return f"{v} — SIRS present (≥ 2 criteria); with suspected infection, assess for sepsis and organ dysfunction (SOFA)", "warn"
    return f"{v} — SIRS absent (< 2 criteria); does not exclude infection or sepsis", "normal"


def _curb65_interp(v, systolic):
    if v >= 4: return "4–5 — severe pneumonia (30-day mortality ~ 30–40%); consider ICU admission", "crit"
    if v == 3: return "3 — severe pneumonia (mortality ~ 15%); hospital admission, assess for ICU", "crit"
    if v == 2: return "2 — intermediate risk (mortality ~ 9%); consider hospital admission", "warn"
    # Low blood pressure adds only one point: age 40 with SBP 70 (1) was shown in green as suitable for outpatient care
    if systolic < 90:
        return "0–1, but SBP < 90 mmHg — hypotension with pneumonia; not suitable for outpatient care, assess for sepsis and shock now", "crit"
    return "0–1 — low risk (mortality < 3%); may be suitable for outpatient care", "normal"


def _wells_pe_interp(v):
    if v > 6: return "> 6 — high probability (~ 40% PE prevalence); PE likely — CT pulmonary angiography", "crit"
    if v > 4: return "4.5–6 — moderate probability; PE likely (> 4) — CT pulmonary angiography", "warn"
    if v >= 2: return "2–4 — moderate probability; PE unlikely (≤ 4) — D-dimer, image if positive", "warn"
    return "< 2 — low probability; PE unlikely — D-dimer (consider PERC rule) to exclude", "normal"


def _wells_dvt_interp(v):
    if v >= 3: return f"{v} — high probability (~ 50–75% DVT prevalence); DVT likely — compression ultrasound", "crit"
    if v == 2: return f"{v} — moderate probability (~ 17–33%); DVT likely (≥ 2) — compression ultrasound", "warn"
    if v == 1: return f"{v} — moderate probability (~ 17%); DVT unlikely (≤ 1) — D-dimer, ultrasound if positive", "warn"
    return f"{v} — low probability (~ 3–5%); DVT unlikely — a negative D-dimer excludes DVT", "normal"


def _fourts_interp(v):
    if v <= 3: return f"{v} — low probability (NPV > 99%); HIT unlikely — continue heparin, testing usually unnecessary", "normal"
    if v <= 5: return f"{v} — intermediate probability (~10–30%); stop heparin, start non-heparin anticoagulant, send PF4 antibody test", "warn"
    return f"{v} — high probability (~ 50–60%); stop all heparin, start argatroban/bivalirudin/fondaparinux, send PF4 ELISA ± functional assay", "crit"


def _sic_interp(v, coag):
    if v >= 4 and coag > 2: return f"{v} — sepsis-induced coagulopathy (platelet + INR points {coag}); assess for overt DIC, consider anticoagulant trials", "crit"
    if v >= 4: return f"{v} — score ≥ 4 but platelet + INR points {coag} ≤ 2; SIC criteria not met — repeat daily", "warn"
    return f"{v} — no SIC; reassess daily while septic", "normal" if v <= 1 else "warn"


def _cv_interp(v, female):
    risk = v - int(female)
    if risk <= 0: return f"{v} — low risk; no antithrombotic therapy recommended", "normal"
    if risk == 1: return f"{v} — intermediate risk; consider oral anticoagulation (shared decision, weigh bleeding risk)", "warn"
    return f"{v} — high risk; oral anticoagulation recommended (DOAC preferred) unless contraindicated", "crit"


def _pad_interp(v):
    if v >= 4: return f"{v} — high VTE risk (≈ 11% VTE without prophylaxis); pharmacological prophylaxis recommended unless bleeding risk is high", "crit"
    return f"{v} — low VTE risk (≈ 0.3% VTE without prophylaxis); routine pharmacological prophylaxis not required", "normal"


def _hb_interp(v):
    if v >= 3: return f"{v} — high bleeding risk (≈ 3.7–8.7+ major bleeds/100 patient-years); correct modifiable factors, review early and often", "crit"
    if v == 2: return f"{v} — moderate bleeding risk (≈ 1.9 major bleeds/100 patient-years); address modifiable factors", "warn"
    return f"{v} — low bleeding risk (≈ 1.0 major bleeds/100 patient-years)", "normal"


def _bisap_interp(v):
    mort = ("0.1", "0.4", "1.6", "3.6", "7.4", "9.5")[v]
    if v >= 3: return f"{v} — high risk (in-hospital mortality ≈ {mort}%); increased risk of organ failure and pancreatic necrosis — consider HDU/ICU", "crit"
    if v == 2: return f"{v} — intermediate risk (in-hospital mortality ≈ {mort}%); monitor closely for organ failure", "warn"
    return f"{v} — low risk (in-hospital mortality ≈ {mort}%)", "normal"


def _ranson_interp(v):
    if v >= 7: return f"{v} — very severe pancreatitis (mortality ≈ 100% historically); ICU care", "crit"
    if v >= 5: return f"{v} — severe pancreatitis (mortality ≈ 40%); ICU care", "crit"
    if v >= 3: return f"{v} — severe pancreatitis (mortality ≈ 15%); consider HDU/ICU", "warn"
    return f"{v} — mild pancreatitis (mortality ≈ 0–3%)", "normal"


def _gi_interp(v):
    if v >= 3: return f"{v} — severe pancreatitis predicted (≥ 3); consider HDU/ICU and monitor for organ failure", "crit"
    return f"{v} — mild pancreatitis predicted (0–2)", "normal"


def _ctsi_interp(v):
    if v >= 7: return f"{v} — severe (7–10); mortality ≈ 17%, complications ≈ 92% — consider ICU and specialist pancreatic input", "crit"
    if v >= 4: return f"{v} — moderate (4–6); mortality ≈ 6%, complications ≈ 35%", "warn"
    return f"{v} — mild (0–3); mortality ≈ 3%, complications ≈ 8%", "normal"


def _mctsi_interp(v):
    if v >= 8: return f"{v} — severe (8–10); high risk of organ failure, intervention and death — consider ICU", "crit"
    if v >= 4: return f"{v} — moderate (4–6)", "warn"
    return f"{v} — mild (0–2)", "normal"


def _haps_interp(harmless):
    if harmless: return "Harmless course predicted (≈ 98% specificity) — unlikely to need ICU, dialysis or ventilation, or to die", "normal"
    return "Not harmless — cannot exclude a severe course; monitor closely", "warn"


def _gbs_interp(v):
    if v >= 7: return f"{v} — high risk; likely to need endoscopic intervention or transfusion — urgent endoscopy (within 24 h), consider HDU/ICU", "crit"
    if v >= 2: return f"{v} — not low risk; admit for inpatient endoscopy", "warn"
    return f"{v} — very low risk (≤ 1); consider outpatient management and endoscopy", "normal"

def _aims65_interp(v, systolic):
    mort = ("0.3", "1.2", "5.3", "10.3", "16.5", "24.5")[v]
    if v >= 3: return f"{v} — high risk (in-hospital mortality ≈ {mort}%); urgent endoscopy, consider HDU/ICU", "crit"
    if v == 2: return f"{v} — high risk (in-hospital mortality ≈ {mort}%); close monitoring and early endoscopy", "warn"
    # Low blood pressure adds only one point: age 40 with SBP 60 (1) was shown in green as low risk
    if systolic < 90:
        return f"{v} — low-risk AIMS65 range, but SBP < 90 mmHg — hypotension with GI bleeding; assume haemorrhagic shock, resuscitate and arrange urgent endoscopy", "crit"
    return f"{v} — low risk (in-hospital mortality ≈ {mort}%)", "normal"


def _rockall_interp(v):
    if v >= 5: return f"{v} — high risk of rebleeding and death; urgent endoscopy, consider HDU/ICU", "crit"
    if v >= 1: return f"{v} — not low risk; admit and complete full Rockall after endoscopy", "warn"
    return f"{v} — low risk (clinical Rockall 0); consider early discharge after endoscopy", "normal"


def _frockall_interp(v):
    if v >= 8: return f"{v} — high risk (mortality ≈ 40%); HDU/ICU, low threshold for repeat endoscopy or IR/surgery", "crit"
    if v >= 3: return f"{v} — intermediate risk of rebleeding and death; inpatient monitoring", "warn"
    return f"{v} — low risk (rebleed ≈ 4%, mortality ≈ 0.1%); consider early discharge", "normal"


def _dic_interp(v):
    if v >= 5: return f"{v} — compatible with overt DIC; repeat score daily, treat underlying cause, support with blood products if bleeding", "crit"
    return f"{v} — not overt DIC (suggestive of non-overt DIC if ≥ 1); repeat in 1–2 days", "normal" if v == 0 else "warn"


def _geneva_interp(v):
    if v <= 1: return f"{v} — low clinical probability (~8% PE prevalence); PE unlikely — D-dimer to exclude", "normal"
    if v <= 2: return f"{v} — intermediate probability (~28%); PE unlikely (two-tier) — D-dimer to exclude", "warn"
    if v <= 4: return f"{v} — intermediate probability (~28%); PE likely — CT pulmonary angiography", "warn"
    return f"{v} — high clinical probability (~74%); PE likely — CT pulmonary angiography, consider empirical anticoagulation", "crit"


def _perc_interp(v):
    if v == 0: return "0 — PERC negative; with low gestalt probability PE is excluded without D-dimer (miss rate < 2%)", "normal"
    return f"{v} criteria positive — PERC positive; PE not excluded — obtain D-dimer (age-adjusted if ≥ 50)", "warn"


def _spesi_interp(v):
    if v >= 1: return "≥ 1 — not low risk (30-day mortality ~ 10.9%); admit, assess RV function and troponin", "crit"
    return "0 — low risk (30-day mortality ~ 1%); consider early discharge / outpatient care if no RV dysfunction", "normal"


def _sofa_interp(v):
    if v >= 15: return "≥ 15 — very severe multi-organ failure (mortality > 80%)", "crit"
    if v >= 10: return "10–14 — severe organ dysfunction (mortality ~40–50%)", "crit"
    if v >= 7:  return "7–9 — moderate organ dysfunction (mortality ~15–20%)", "warn"
    if v >= 2:  return "2–6 — organ dysfunction present; ≥ 2 rise with infection = sepsis", "warn"
    return "0–1 — no significant organ dysfunction", "normal"


def _gcs_interp(v):
    if v <= 8:  return "≤ 8 — severe (coma); consider definitive airway protection", "crit"
    if v <= 12: return "9–12 — moderate impairment", "warn"
    if v <= 14: return "13–14 — mild impairment", "warn"
    return "15 — fully alert and oriented", "normal"


def _nutric_interp(v):
    if v >= 5: return "5–9 — high nutrition risk: likely to benefit from early, adequate protein/energy delivery", "crit"
    return "0–4 — low nutrition risk", "normal"


def _four_interp(v):
    if v == 0:  return "0 — no eye, motor, brainstem or respiratory response; evaluate for brain death", "crit"
    if v <= 7:  return "1–7 — severe impairment of consciousness (high mortality)", "crit"
    if v <= 12: return "8–12 — moderate impairment", "warn"
    if v <= 15: return "13–15 — mild impairment", "warn"
    return "16 — fully responsive", "normal"


def _gcsp_interp(v, unreactive):
    if v <= 2:  return f"{v} — extended low range (GCS 3–4 with unreactive pupils): very poor TBI prognosis", "crit"
    if v <= 8:  return f"{v} — severe", "crit"
    if v <= 12: return f"{v} — moderate", "warn"
    # A high GCS absorbs the pupil points: GCS 14 with one fixed pupil (13) was shown in green
    if unreactive:
        return f"{v} — mild range, but {'both pupils' if unreactive == 2 else 'one pupil'} unreactive; not reassuring after TBI, exclude herniation or local eye injury now", "warn"
    return f"{v} — mild", "normal"


def _abc_interp(v):
    if v >= 2: return f"{v} — massive transfusion likely; consider activating MTP", "crit"
    return f"{v} — massive transfusion unlikely", "normal" if v == 0 else "warn"


def _rts_interp(v):
    if v < 4: return f"{v} — severe physiological derangement; trauma-centre triage threshold (< 4)", "crit"
    if v < 7.8408: return f"{v} — abnormal physiology; survival probability falls as RTS decreases", "warn"
    return f"{v} — normal physiology (maximum score)", "normal"


def _iss_interp(v):
    if v == 75: return f"{v} — maximal (unsurvivable AIS 6 injury)", "crit"
    if v > 24: return f"{v} — very severe trauma (ISS > 24)", "crit"
    if v > 15: return f"{v} — major trauma (ISS > 15)", "warn"
    if v > 8: return f"{v} — moderate injury (ISS 9–15)", "warn"
    return f"{v} — minor injury (ISS 0–8)", "normal"


def _triss_interp(ps):
    pct = round(ps * 100, 1)
    if ps < 0.5: return f"Ps {pct}% — survival unexpected (Ps < 50%)", "crit"
    if ps < 0.9: return f"Ps {pct}% — intermediate probability of survival", "warn"
    return f"Ps {pct}% — survival expected", "normal"


def _low_risk_hypotension(v, name):
    return f"{v} — low-risk {name} range, but SBP < 90 mmHg — hypotension after trauma; assume haemorrhage until excluded", "crit"


def _mgap_interp(v, systolic):
    if v <= 17: return f"{v} — high risk of in-hospital death (MGAP 3–17)", "crit"
    if v <= 22: return f"{v} — intermediate risk (MGAP 18–22)", "warn"
    # A normal GCS outweighs the pressure points: GCS 15, blunt, age 30 with SBP 50 (24) was shown in green
    if systolic < 90: return _low_risk_hypotension(v, "MGAP")
    return f"{v} — low risk (MGAP 23–29)", "normal"


def _gap_interp(v, systolic):
    if v <= 10: return f"{v} — severe: high risk of in-hospital death (GAP 3–10)", "crit"
    if v <= 18: return f"{v} — moderate risk (GAP 11–18)", "warn"
    if systolic < 90: return _low_risk_hypotension(v, "GAP")
    return f"{v} — low risk (GAP 19–24)", "normal"


def _camicu_interp(positive):
    if positive: return "Positive — delirium present; look for causes (drugs, sepsis, hypoxia, metabolic), minimise benzodiazepines", "crit"
    return "Negative — no delirium on this assessment", "normal"


def _ich_interp(v):
    mort = {0: "0%", 1: "13%", 2: "26%", 3: "72%", 4: "97%"}.get(v, "100%")
    cls = "normal" if v == 0 else "warn" if v <= 2 else "crit"
    return f"{v} — estimated 30-day mortality ≈ {mort}", cls


def _wfns_interp(v):
    roman = "I II III IV V".split()[v - 1]
    if v <= 3: return f"Grade {roman} — good-grade SAH", "normal" if v == 1 else "warn"
    return f"Grade {roman} — poor-grade SAH (higher risk of death or dependency)", "crit"


def _hunthess_interp(v):
    roman = "I II III IV V".split()[v - 1]
    mort = {1: "11%", 2: "26%", 3: "37%", 4: "71%", 5: "100%"}[v]
    cls = "normal" if v == 1 else "warn" if v <= 3 else "crit"
    return f"Grade {roman} — historical peri-operative mortality ≈ {mort}", cls


def _mfisher_interp(v):
    risk = {0: "0%", 1: "24%", 2: "33%", 3: "33%", 4: "40%"}[v]
    cls = "normal" if v == 0 else "warn" if v <= 2 else "crit"
    return f"Grade {v} — symptomatic vasospasm risk ≈ {risk}", cls


def _rox_interp(v, rr):
    # Few breaths raise the index: respiratory depression at RR 4 was shown in green as low risk
    if rr < 8 and v >= 3.85:
        return "RR < 8 — index is high because of bradypnoea (sedation, opioids, fatigue), not low risk; assess ventilation and PaCO₂ now", "crit"
    if v >= 4.88: return "≥ 4.88 — low risk of HFNC failure", "normal"
    if v >= 3.85: return "3.85–4.88 — intermediate, reassess in 1–2 h", "warn"
    return "< 3.85 — high risk of HFNC failure / intubation", "crit"

def _hacor_interp(v, rr):
    # The score gives points only for a fast rate: respiratory depression at RR 4 was shown in green as low risk
    if rr < 8 and v <= 5:
        return "≤ 5, but RR < 8 — bradypnoea scores no points (sedation, opioids, fatigue); not low risk, assess ventilation and PaCO₂ now", "crit"
    if v <= 5: return "≤ 5 — low risk of NIV failure, continue NIV and reassess", "normal"
    return "> 5 — high risk of NIV failure, consider early intubation", "crit"

def _lis_interp(v):
    if v == 0:   return "0 — no lung injury", "normal"
    if v <= 2.5: return "0.1–2.5 — mild to moderate lung injury", "warn"
    return "> 2.5 — severe lung injury (ARDS)", "crit"

def _dp_interp(v, plateau):
    # A low difference does not make a high plateau safe: Pplat 35 with PEEP 22 was shown in green
    if v < 15 and plateau > 30:
        return "< 15 cmH₂O, but plateau pressure > 30 cmH₂O — above the lung-protective limit; review Vt and PEEP", "warn"
    if v < 15:   return "< 15 cmH₂O — within lung-protective target", "normal"
    return "≥ 15 cmH₂O — associated with higher ARDS mortality", "crit"

def _cs_interp(v):
    if v < 40:   return "< 40 mL/cmH₂O — reduced compliance (ARDS, fibrosis, oedema)", "crit"
    if v < 50:   return "40–50 mL/cmH₂O — mildly reduced", "warn"
    return "≥ 50 mL/cmH₂O — normal", "normal"

def _oi_interp(v, pf):
    # A low airway pressure keeps the index low: PaO2 50 on FiO2 1.0 with MAWP 5 (OI 10) was shown in green
    if v < 15 and pf <= 100:
        return "< 15, but P/F ≤ 100 — severe hypoxaemia; index is low because mean airway pressure is low, review PEEP and ventilatory support", "crit"
    if v < 15:   return "< 15 — mild hypoxaemia", "normal"
    if v <= 25:  return "15–25 — moderate hypoxaemic respiratory failure", "warn"
    return "> 25 — severe; consider rescue therapies (prone, ECMO referral)", "crit"

def _osi_interp(v, spo2):
    note = " (SpO₂ > 97% — OSI unreliable, titrate FiO₂ down)" if spo2 > 97 else ""
    # A low airway pressure keeps the index low: SpO2 75 on FiO2 0.6 with MAWP 6 (OSI 4.8) was shown in green
    if v < 5 and spo2 < 90:
        return "< 5, but SpO₂ < 90% — hypoxaemia; index is low because mean airway pressure or FiO₂ is low, review oxygen and ventilatory support", "warn"
    if v < 5:    return "< 5 — below PARDS threshold" + note, "normal"
    if v < 7.5:  return "5–7.5 — mild PARDS range (PALICC 2015)" + note, "warn"
    if v < 12.3: return "7.5–12.3 — moderate PARDS range" + note, "warn"
    return "≥ 12.3 — severe PARDS range; consider rescue therapies" + note, "crit"

def _sf_interp(v, spo2):
    note = " (SpO₂ > 97% — S/F unreliable, titrate FiO₂ down)" if spo2 > 97 else ""
    # A low FiO2 keeps the ratio high: SpO2 80 on room air (S/F 381) was shown in green
    if v > 315 and spo2 < 90:
        return "> 315, but SpO₂ < 90% — hypoxaemia on little or no added oxygen; ratio not reassuring, give oxygen to target and check an ABG", "warn"
    if v <= 235: return "≤ 235 — ≈ P/F ≤ 200, moderate–severe hypoxaemia" + note, "crit"
    if v <= 315: return "236–315 — ≈ P/F 200–300, mild hypoxaemia" + note, "warn"
    return "> 315 — ≈ P/F > 300" + note, "normal"

def _mp_interp(v):
    if v <= 12:  return "≤ 12 J/min — within commonly cited safe range", "normal"
    if v <= 17:  return "12–17 J/min — moderate; consider lowering RR / Vt", "warn"
    return "> 17 J/min — associated with higher ARDS mortality", "crit"

def _fena_interp(v):
    if v < 1:    return "< 1% — suggests prerenal AKI (unreliable on diuretics)", "warn"
    if v <= 2:   return "1–2% — indeterminate", "warn"
    return "> 2% — suggests intrinsic renal injury (ATN)", "crit"

def _feu_interp(v):
    if v < 35:   return "< 35% — suggests prerenal AKI (reliable on diuretics)", "warn"
    if v <= 50:  return "35–50% — indeterminate", "warn"
    return "> 50% — suggests intrinsic renal injury (ATN)", "crit"

def _qtc_interp(v, sex):
    upper = 470 if sex == "female" else 450
    if v > 500:   return "> 500 ms — high risk of torsades; review QT-prolonging drugs, K⁺, Mg²⁺", "crit"
    if v > upper: return f"> {upper} ms — prolonged QTc", "warn"
    # "Not prolonged" is not the same as normal: QT 280 at HR 60 was shown in green
    if v < 350:   return "< 350 ms — short QTc; check Ca²⁺, K⁺, digoxin and the QT measurement (Bazett undercorrects at low HR)", "warn"
    return f"350–{upper} ms — normal (Bazett overcorrects at high HR)", "normal"

def _rsbi_interp(v, rr):
    # A low index from too few breaths is respiratory depression, not readiness: RR 0 was shown as favourable
    if rr == 0:  return "No spontaneous breaths — RSBI not applicable; not ready for extubation", "crit"
    if rr < 8 and v < 105:
        return "RR < 8 — index is low because of bradypnoea (sedation, opioids, neurological), not weaning readiness; reassess drive", "warn"
    if v < 80:   return "< 80 — favourable for extubation", "normal"
    if v < 105:  return "80–105 — likely to wean; borderline", "warn"
    return "≥ 105 — predicts weaning failure", "crit"

def _co2gap_interp(v):
    if v < 0:   return "< 0 — implausible; check sample timing, site and air bubbles", "warn"
    if v <= 6:  return "≤ 6 — adequate flow for CO₂ washout", "normal"
    return "> 6 — suggests inadequate cardiac output/tissue flow, even if ScvO₂ ≥ 70%; reassess flow", "crit"

def _trr_interp(v):
    if v < 8:    return "< 8 — very low rate; check for reduced CO₂ production or a spontaneous rate above set", "warn"
    if v <= 30:  return "8–30 — achievable; recheck ABG after ~20–30 min (assumes constant Vt and dead space)", "normal"
    if v <= 35:  return "30–35 — high rate; watch for auto-PEEP and short expiratory time", "warn"
    return "> 35 — unlikely achievable without auto-PEEP; consider permissive hypercapnia or reducing dead space", "crit"

def _vr_interp(v, paco2):
    # Low minute ventilation offsets a high PaCO2 in the product: PaCO2 80 with VE 4 L/min (1.22) was shown in green
    if v <= 1.5 and paco2 > 45:
        return "≤ 1.5, but PaCO₂ > 45 mmHg — hypercapnia from low minute ventilation, not high dead space; check pH and whether it is intended (permissive)", "warn"
    if v <= 1.5: return "≤ 1.5 — near-normal ventilatory efficiency", "normal"
    if v <= 2:   return "1.5–2 — increased dead space", "warn"
    return "> 2 — high dead space; associated with higher ARDS mortality", "crit"

def _vd_interp(v):
    if v <= 0.3: return "≤ 0.3 — normal physiological dead space", "normal"
    if v < 0.6:  return "0.3–0.6 — increased dead space (PE, ARDS, low cardiac output)", "warn"
    return "≥ 0.6 — markedly elevated; associated with higher ARDS mortality", "crit"

def _cao2_interp(v, sao2):
    # A high haemoglobin makes up for desaturation in the sum: SaO2 75 with Hb 18 (18.2) was shown in green
    if v >= 16 and sao2 < 90:
        return "≥ 16 mL/dL, but SaO₂ < 90% — arterial hypoxaemia; content is maintained by high haemoglobin, treat the hypoxaemia", "warn"
    if v < 12:   return "< 12 mL/dL — markedly reduced O₂ content (anaemia / hypoxaemia)", "crit"
    if v < 16:   return "12–16 mL/dL — reduced O₂ content", "warn"
    return "≥ 16 mL/dL — normal (≈ 16–22 mL/dL)", "normal"

def _do2_interp(v, sao2):
    # High flow makes up for desaturation in the product: SaO2 70 with Hb 12 and CO 8 (912) was shown in green
    if v >= 900 and sao2 < 90:
        return "≥ 900 mL/min, but SaO₂ < 90% — arterial hypoxaemia; delivery is maintained by high cardiac output or haemoglobin, treat the hypoxaemia", "warn"
    if v < 600:  return "< 600 mL/min — critically low O₂ delivery (shock / severe anaemia)", "crit"
    if v < 900:  return "600–900 mL/min — reduced O₂ delivery", "warn"
    return "≥ 900 mL/min — normal resting O₂ delivery (≈ 900–1100)", "normal"


def _o2er_interp(v, sao2):
    # A normal ratio does not mean normal oxygenation: SaO2 70 with SvO2 52 (25.7%) was shown in green
    if 20 <= v <= 30 and sao2 < 90:
        return "20–30%, but SaO₂ < 90% — arterial hypoxaemia; normal extraction does not mean adequate O₂ delivery, check CaO₂ and DO₂", "warn"
    if v < 20:   return "< 20% — low extraction (high flow, shunting, or impaired uptake e.g. sepsis)", "warn"
    if v <= 30:  return "20–30% — normal O₂ extraction", "normal"
    if v <= 40:  return "30–40% — increased extraction; DO₂ marginal for demand", "warn"
    return "> 40% — high extraction; O₂ delivery likely inadequate", "crit"


def _vo2_interp(v):
    if v < 150:  return "< 150 mL/min — low O₂ consumption (sedation, hypothermia, or impaired uptake)", "warn"
    if v <= 300: return "150–300 mL/min — typical resting O₂ consumption (≈ 200–250)", "normal"
    return "> 300 mL/min — high O₂ consumption (fever, sepsis, agitation, work of breathing)", "warn"


def _fick_interp(v):
    if v < 4:    return "< 4 L/min — low cardiac output; check CI and perfusion", "crit"
    if v <= 8:   return "4–8 L/min — normal resting cardiac output", "normal"
    return "> 8 L/min — high output (sepsis, anaemia, shunt); assumed VO₂ may mislead", "warn"


def _shunt_interp(v, fio2):
    note = "" if fio2 >= 0.95 else " (FiO₂ < 1.0: venous admixture, includes V/Q mismatch)"
    if v < 5:    return "< 5% — normal physiological shunt" + note, "normal"
    if v < 10:   return "5–10% — mildly increased shunt" + note, "normal"
    if v <= 20:  return "10–20% — moderate shunt; consider recruitment / PEEP" + note, "warn"
    if v <= 30:  return "20–30% — large shunt; significant hypoxaemia expected" + note, "crit"
    return "> 30% — severe shunt; often refractory to FiO₂ alone" + note, "crit"


def _ci_interp(v):
    if v < 2.2:  return "< 2.2 L/min/m² — low; with hypoperfusion suggests cardiogenic shock", "crit"
    if v < 2.5:  return "2.2–2.5 L/min/m² — borderline low", "warn"
    if v <= 4.0: return "2.5–4.0 L/min/m² — normal", "normal"
    return "> 4.0 L/min/m² — high output (sepsis, anaemia, thyrotoxicosis)", "warn"


def _svr_interp(v, map_mmhg):
    # A normal resistance does not mean normal pressure: MAP 50 with CVP 10 and CO 4 (SVR 800) was shown in green
    if 800 <= v <= 1200 and map_mmhg < 65:
        return "800–1200 dyn·s/cm⁵, but MAP < 65 mmHg — hypotension not explained by low resistance; assess cardiac output and preload", "crit"
    if v < 800:   return "< 800 dyn·s/cm⁵ — low; vasodilatory state (sepsis, anaphylaxis)", "warn"
    if v <= 1200: return "800–1200 dyn·s/cm⁵ — normal", "normal"
    return "> 1200 dyn·s/cm⁵ — high; vasoconstriction (cardiogenic / hypovolaemic shock)", "warn"


def _pvr_interp(v, mpap, pawp):
    # A normal resistance does not mean normal pressures: mPAP 40 with PAWP 35 was shown in green
    if v <= 2 and mpap > 20:
        if pawp > 15:
            return "≤ 2 WU, but mPAP > 20 and PAWP > 15 mmHg — isolated post-capillary PH; look for left heart disease", "warn"
        return "≤ 2 WU, but mPAP > 20 mmHg with PAWP ≤ 15 — unclassified PH; consider high pulmonary blood flow", "warn"
    if v <= 2:  return "≤ 2 WU — normal", "normal"
    if v <= 3:  return "2–3 WU — mildly elevated; pre-capillary PH if mPAP > 20 mmHg", "warn"
    return "> 3 WU — elevated; significant pre-capillary pulmonary vascular disease", "crit"


def _cpo_interp(v, map_mmhg):
    # High flow makes up for low pressure in the product: MAP 50 with CO 8 (0.89 W) was shown in green
    if v >= 0.8 and map_mmhg < 65:
        return "≥ 0.8 W, but MAP < 65 mmHg — hypotension despite high flow; suggests vasodilatory shock, assess SVR and perfusion", "crit"
    if v < 0.6:  return "< 0.6 W — critically low; strongest predictor of mortality in cardiogenic shock", "crit"
    if v < 0.8:  return "0.6–0.8 W — reduced cardiac power", "warn"
    return "≥ 0.8 W — adequate cardiac power (normal ≈ 1 W at rest)", "normal"


def _sv_interp(v, cardiac_output):
    # A slow heart rate keeps the volume per beat normal: CO 2.5 at HR 30 (83.3 mL) was shown in green
    if 60 <= v <= 100 and cardiac_output < 4:
        return "60–100 mL, but cardiac output < 4 L/min — low output because of a slow heart rate; check cardiac index, rhythm and perfusion", "warn"
    if v < 40:   return "< 40 mL — severely reduced stroke volume", "crit"
    if v < 60:   return "40–60 mL — reduced stroke volume", "warn"
    if v <= 100: return "60–100 mL — normal stroke volume", "normal"
    return "> 100 mL — high stroke volume", "warn"


def _ppv_interp(v):
    if v < 9:    return "< 9% — fluid responsiveness unlikely", "normal"
    if v <= 13:  return "9–13% — grey zone; consider passive leg raise / other test", "warn"
    return "> 13% — likely fluid responsive", "warn"


def _lc_interp(v, repeat):
    # The percentage alone misleads: 0.8 to 1.0 mmol/L is not deterioration, and 10 to 8 is not reassuring
    if repeat <= 2: return "Repeat lactate ≤ 2 mmol/L — within normal range; clearance adds little at this level", "normal"
    if v < 0:    return "< 0% — rising lactate; reassess perfusion and source control", "crit"
    if v < 10:   return "0–10% — inadequate clearance; associated with higher mortality", "warn"
    if repeat >= 4: return "≥ 10% — clearing, but repeat lactate is still ≥ 4 mmol/L; continue resuscitation and recheck", "warn"
    return "≥ 10% — adequate clearance; associated with improved survival", "normal"


def _bd_interp(v):
    if v <= 0:   return "No deficit — HCO₃⁻ at or above target", "normal"
    return f"Give ≈ {round(v / 2)} mEq (half the deficit) initially, then recheck ABG; 0.5 L/kg underestimates in severe acidosis", "crit" if v > 500 else "warn"


def _uo_interp(v, hours):
    # KDIGO stages oliguria by duration, so the collection period entered decides the stage
    if v >= 0.5: return "≥ 0.5 mL/kg/h — adequate urine output", "normal"
    if v == 0 and hours >= 12: return "Anuria ≥ 12 h — KDIGO stage 3 AKI", "crit"
    if v < 0.3 and hours >= 24: return "< 0.3 mL/kg/h for ≥ 24 h — KDIGO stage 3 AKI", "crit"
    if hours >= 12: return "< 0.5 mL/kg/h for ≥ 12 h — KDIGO stage 2 AKI", "crit"
    cls = "crit" if v < 0.3 else "warn"
    low = "< 0.3 mL/kg/h — severe oliguria" if v < 0.3 else "< 0.5 mL/kg/h — oliguria"
    if hours >= 6: return f"{low} for 6–12 h; KDIGO stage 1 AKI", cls
    return f"{low}; collection < 6 h is too short for KDIGO staging, keep measuring", cls


def _sid_interp(v):
    if v < 35:   return "< 35 mEq/L — marked strong-ion acidosis (e.g. hyperchloraemia, unmeasured anions excluded)", "crit"
    if v < 38:   return "35–38 mEq/L — low SID; strong-ion metabolic acidosis", "warn"
    if v <= 46:  return "38–46 mEq/L — within normal range (≈ 40–44)", "normal"
    return "> 46 mEq/L — high SID; strong-ion metabolic alkalosis (e.g. hypochloraemia)", "warn"


def _sig_interp(v):
    if v < -2:   return "< −2 mEq/L — negative SIG; check for unmeasured cations or measurement error", "warn"
    if v <= 2:   return "−2 to 2 mEq/L — no significant unmeasured anions", "normal"
    if v <= 5:   return "2–5 mEq/L — mildly elevated; unmeasured anions present", "warn"
    return "> 5 mEq/L — elevated; significant unmeasured anions (ketones, toxins, uraemic acids)", "crit"


def _uag_interp(v, una):
    if una < 20: return "Urine Na < 20 mEq/L — UAG unreliable (volume depletion limits distal Na delivery)", "warn"
    if v < 0:    return "Negative — appropriate NH₄⁺ excretion; suggests GI bicarbonate loss (e.g. diarrhoea)", "normal"
    return "Positive — impaired NH₄⁺ excretion; suggests distal RTA if NAGMA present", "crit"


def _eosm_interp(v):
    if v < 275:  return "< 275 mOsm/kg — hypotonic; risk of cerebral oedema", "warn"
    if v <= 295: return "275–295 mOsm/kg — normal tonicity", "normal"
    if v <= 320: return "295–320 mOsm/kg — hypertonic", "warn"
    return "> 320 mOsm/kg — marked hypertonicity; meets HHS osmolality criterion, risk of obtundation", "crit"


def _uog_interp(v):
    if v < 100:  return "< 100 mOsm/kg — low NH₄⁺ excretion; in NAGMA suggests renal tubular acidosis", "crit"
    if v <= 150: return "100–150 mOsm/kg — indeterminate NH₄⁺ excretion", "warn"
    return "> 150 mOsm/kg — appropriate NH₄⁺ excretion; in NAGMA suggests extrarenal (GI) bicarbonate loss", "normal"


def _ttkg_interp(v, pk, uosm, posm):
    # In dilute urine the formula does not hold: a grade such as "appropriate renal K⁺ excretion" was shown in green
    if uosm <= posm:
        return "U_osm ≤ P_osm — TTKG not valid in dilute urine; do not interpret, use urine K⁺/creatinine ratio instead", "warn"
    if pk < 3.5:
        if v < 3: return "< 3 with hypokalaemia — appropriate renal K⁺ conservation; extrarenal loss", "normal"
        if v > 7: return "> 7 with hypokalaemia — renal K⁺ wasting (mineralocorticoid excess, diuretics)", "crit"
        return "3–7 with hypokalaemia — indeterminate", "warn"
    if pk > 5.0:
        if v < 7: return "< 7 with hyperkalaemia — impaired K⁺ secretion; suspect hypoaldosteronism", "crit"
        return "≥ 7 with hyperkalaemia — appropriate renal K⁺ excretion", "normal"
    return "Normokalaemia — TTKG ≈ 8–9 on a normal diet", "normal"


def _efwc_interp(v, pna):
    if v > 0:
        cls = "crit" if pna > 145 else "warn"
        return "Positive — net electrolyte-free water loss in urine; serum Na will rise without free water replacement", cls
    if v < 0:
        cls = "crit" if pna < 135 else "warn"
        return "Negative — urine is hypertonic to plasma; free water retained, serum Na will fall (e.g. SIADH)", cls
    return "Zero — urine electrolyte-isotonic to plasma; no net effect on serum Na", "normal"


def _pk_interp(v, tbsa, hours):
    first8 = v / 2
    if hours is None or hours <= 0:
        msg = f"{round(first8)} mL over first 8 h ({round(first8 / 8)} mL/h), then {round(first8)} mL over 16 h ({round(first8 / 16)} mL/h)"
    elif hours < 8:
        rem = 8 - hours
        msg = f"{round(first8)} mL due by hour 8 — {round(first8 / rem)} mL/h if none given yet, then {round(first8 / 16)} mL/h for 16 h"
    elif hours < 24:
        msg = f"In second phase — {round(first8 / 16)} mL/h until hour 24"
    else:
        msg = "> 24 h since burn — Parkland period complete; reassess fluid needs"
    return msg, "crit" if tbsa >= 20 else "warn"


def _mf_interp(v, weight):
    daily = round(v * 24)
    per_kg = round(daily / weight)
    if weight > 40 and v > 120:
        return f"{daily} mL/day ({per_kg} mL/kg/day) — many adults are capped near 100–120 mL/h; individualise", "warn"
    return f"{daily} mL/day ({per_kg} mL/kg/day)", "normal"


def _nb_interp(v):
    if v >= 0:   return "Positive / neutral — anabolic or protein needs met", "normal"
    if v >= -5:  return "Mildly negative — modest catabolism; consider increasing protein", "warn"
    if v >= -10: return "Moderately negative — significant catabolism; increase protein delivery", "warn"
    return "Severely negative — marked hypercatabolism (e.g. sepsis, trauma, burns)", "crit"


def _ph_grade(ph):
    if ph < 7.20: return "; severe acidaemia (pH < 7.20), assess now", "crit"
    if ph > 7.60: return "; severe alkalaemia (pH > 7.60), assess now", "crit"
    if ph < 7.35: return "; acidaemia (pH < 7.35)", "warn"
    if ph > 7.45: return "; alkalaemia (pH > 7.45)", "warn"
    return "", "normal"


def _hh_interp(v, ph):
    implied = round(9 - math.log10(v), 2)
    if ph is None:
        note, cls = _ph_grade(implied)
        return f"Implied pH {implied} — enter measured pH to check ABG consistency{note}", cls
    if not (6.5 <= ph <= 8.0):
        raise ValueError("pH must be between 6.5 and 8.0")
    diff = abs(v - 10 ** (9 - ph)) / (10 ** (9 - ph)) * 100
    if diff > 10:
        return f"Inconsistent — implied pH {implied} vs measured {ph} ({round(diff)}% [H⁺] mismatch); recheck sample/transcription", "crit"
    # Values that agree can still be dangerous: PaCO2 80 with HCO3 10 (pH 6.72) was shown in green
    note, cls = _ph_grade(ph)
    return f"Consistent — implied pH {implied} vs measured {ph} ({round(diff)}% [H⁺] mismatch){note}", cls


def _abl_interp(v, ebv):
    if v <= 0: return "No allowable loss — haematocrit already at or below target", "crit"
    pct = round(v / ebv * 100)
    if pct < 15: return f"≈ {pct}% of EBV ({round(ebv)} mL) — small margin; low tolerance for further bleeding", "warn"
    return f"≈ {pct}% of EBV ({round(ebv)} mL) — replace losses beyond this; consider transfusion", "normal"


def _cpp_interp(v, icp):
    if v < 50:    msg, cls = "< 50 mmHg — critically low; risk of cerebral ischaemia", "crit"
    elif v < 60:  msg, cls = "50–60 mmHg — below BTF target (60–70)", "warn"
    elif v <= 70: msg, cls = "60–70 mmHg — within BTF target range", "normal"
    else:         msg, cls = "> 70 mmHg — above target; avoid aggressive augmentation (ARDS risk)", "warn"
    if icp > 22:  return msg + "; ICP > 22 mmHg — treat intracranial hypertension", "crit"
    return msg, cls


def _mpp_interp(v, cvp):
    if v < 60:   msg, cls = "< 60 mmHg — low; associated with AKI progression in septic shock", "crit"
    elif v < 65: msg, cls = "60–65 mmHg — borderline organ perfusion pressure", "warn"
    else:        msg, cls = "≥ 65 mmHg — adequate perfusion pressure", "normal"
    if cvp > 12: return msg + "; CVP > 12 mmHg — venous congestion may limit organ perfusion", "crit" if cls == "crit" else "warn"
    return msg, cls


def _pht_interp(v):
    if v < 10:   return "< 10 mg/L — subtherapeutic corrected level", "warn"
    if v <= 20:  return "10–20 mg/L — therapeutic range", "normal"
    if v <= 30:  return "20–30 mg/L — supratherapeutic; nystagmus, ataxia likely", "crit"
    return "> 30 mg/L — toxic; lethargy, confusion, arrhythmia risk with IV loading", "crit"


def _bsa_interp(v):
    if v < 1.5:  return "< 1.5 m² — small body habitus; check BSA-indexed doses", "warn"
    if v <= 2.2: return "1.5–2.2 m² — typical adult range", "normal"
    return "> 2.2 m² — large body habitus; consider dose capping for BSA-based drugs", "warn"


def _vis_interp(v):
    if v == 0:   return "0 — no vasoactive or inotropic support", "normal"
    if v < 10:   return "< 10 — low haemodynamic support", "normal"
    if v < 30:   return "10–30 — moderate support; reassess volume status and cardiac function", "warn"
    if v < 45:   return "30–45 — high support; associated with worse outcomes (Koponen 2019)", "crit"
    return "≥ 45 — very high support; consider escalation (mechanical circulatory support)", "crit"


def _egfr_interp(v):
    if v < 15:   return "G5 (< 15) — kidney failure", "crit"
    if v < 30:   return "G4 (15–29) — severely decreased", "crit"
    if v < 45:   return "G3b (30–44) — moderately to severely decreased", "warn"
    if v < 60:   return "G3a (45–59) — mildly to moderately decreased", "warn"
    if v < 90:   return "G2 (60–89) — mildly decreased", "normal"
    return "G1 (≥ 90) — normal or high", "normal"


def _meld_interp(v):
    if v < 10:  return "< 10 — ≈ 2% 90-day mortality (cirrhosis)", "normal"
    if v < 20:  return "10–19 — ≈ 6% 90-day mortality; consider transplant referral at ≥ 15", "warn"
    if v < 30:  return "20–29 — ≈ 20% 90-day mortality; transplant evaluation", "crit"
    if v < 40:  return "30–39 — ≈ 53% 90-day mortality", "crit"
    return "≥ 40 (capped) — ≈ 71% 90-day mortality", "crit"


def _child_pugh_interp(v):
    if v <= 6: return "Class A (5–6) — well-compensated; ≈ 100% 1-yr survival", "normal"
    if v <= 9: return "Class B (7–9) — significant compromise; ≈ 80% 1-yr survival", "warn"
    return "Class C (10–15) — decompensated; ≈ 45% 1-yr survival, consider transplant evaluation", "crit"


def _albi_interp(v):
    if v <= -2.60: return "Grade 1 — good liver function (median OS ≈ 18–26 mo in HCC)", "normal"
    if v <= -1.39: return "Grade 2 — intermediate liver function", "warn"
    return "Grade 3 — poor liver function (median OS ≈ 5–6 mo in HCC)", "crit"


def _maddrey_interp(v):
    if v < 0: return "< 0 — implausible; check patient vs control PT", "warn"
    if v < 32: return "< 32 — non-severe alcoholic hepatitis; corticosteroids not indicated", "normal"
    if v < 54: return "≥ 32 — severe alcoholic hepatitis (≈ 30–50% 1-month mortality untreated); consider prednisolone", "crit"
    return "≥ 54 — very severe; high mortality and steroid harm may outweigh benefit", "crit"


def _lille_interp(v):
    if v < 0.16: return "< 0.16 — complete responder; continue corticosteroids for 28 days", "normal"
    if v < 0.45: return "0.16–0.45 — partial responder; continue corticosteroids", "warn"
    return "≥ 0.45 — non-responder (≈ 75% 6-month mortality); consider stopping corticosteroids", "crit"


def _saag_interp(v, protein):
    if v >= 1.1:
        if protein is None: return "≥ 1.1 g/dL — portal hypertensive ascites (cirrhosis, heart failure, Budd–Chiari)", "warn"
        if protein >= 2.5: return "≥ 1.1 g/dL with protein ≥ 2.5 — post-sinusoidal: cardiac ascites or Budd–Chiari", "warn"
        return "≥ 1.1 g/dL with protein < 2.5 — cirrhotic ascites; protein < 1.5 raises SBP risk", "warn"
    return "< 1.1 g/dL — non-portal: carcinomatosis, TB, pancreatitis, nephrotic syndrome", "crit"


def _lights_interp(exudate, protein_ratio, ldh_ratio):
    if not exudate:
        return "Transudate", "Transudate — heart failure, cirrhosis, nephrotic syndrome; treat the cause", "normal"
    if protein_ratio <= 0.65 and ldh_ratio <= 0.8:
        return "Exudate", "Borderline exudate — if on diuretics consider HF transudate; check serum-effusion albumin gradient > 1.2", "warn"
    return "Exudate", "Exudate — infection/empyema, malignancy, PE, inflammatory; send cell count, pH, glucose, culture, cytology", "crit"


def _pleural_albumin_interp(grad, exudate):
    if grad > 1.2 and exudate:
        return "> 1.2 reclassifies this Light's exudate as a transudate (likely diuresed heart failure)", "warn"
    if grad > 1.2:
        return "> 1.2 supports transudate", "normal"
    if exudate:
        return "≤ 1.2 supports a true exudate", "crit"
    return "≤ 1.2 — discordant with transudate; review clinically", "warn"


def _crrt_interp(v):
    if v < 20:   return "Below KDIGO target (< 20 mL/kg/h) — underdosed", "crit"
    if v <= 25:  return "KDIGO target range (20–25 mL/kg/h)", "normal"
    if v <= 35:  return "Above target (25–35) — acceptable if allowing for downtime", "warn"
    return "High intensity (> 35) — no survival benefit (RENAL, ATN trials); watch drug/electrolyte losses", "warn"


def _fo_interp(v):
    if v < 0:    return "Negative cumulative balance — net fluid removal", "normal"
    if v < 5:    return "Minimal fluid accumulation (< 5%)", "normal"
    if v < 10:   return "Moderate fluid accumulation (5–10%) — reassess ongoing fluids", "warn"
    if v < 20:   return "Fluid overload ≥ 10% — associated with higher mortality; consider de-resuscitation / diuresis / RRT", "crit"
    return "Severe fluid overload (≥ 20%) — strongly consider fluid removal (diuretics or RRT)", "crit"


def _aar_interp(v, pao2, paco2):
    # A high PaCO2 lowers PaO2 and alveolar PO2 together: PaO2 50 with PaCO2 75 on room air (0.89) was shown in green
    if v >= 0.75 and pao2 < 60:
        cause = "alveolar hypoventilation (PaCO₂ > 45); assess ventilation now" if paco2 > 45 else "low inspired O₂; check the FiO₂ entered"
        return f"≥ 0.75, but PaO₂ < 60 mmHg — hypoxaemia with a normal ratio suggests {cause}", "crit"
    if v >= 0.75: return "normal (≥ 0.75), FiO2-independent", "normal"
    if v >= 0.35: return "impaired gas exchange (0.35–0.75)", "warn"
    return "severe / refractory hypoxaemia (< 0.35)", "crit"


def _aki_interp(v, base, cur, rrt):
    delta = round(cur - base, 2)  # 1.2 - 0.9 is 0.2999... in floating point, which missed the 0.3 threshold
    risen = v >= 1.5 or delta >= 0.3  # Cr >= 4.0 is stage 3 only if it rose: stable CKD is not AKI
    if rrt or v >= 3 or (cur >= 4.0 and risen):
        return "KDIGO stage 3 — ≥ 3× baseline, Cr ≥ 4.0 mg/dL or on RRT", "crit"
    if v >= 2:   return "KDIGO stage 2 — 2.0–2.9× baseline", "crit"
    if risen:
        return "KDIGO stage 1 — 1.5–1.9× baseline (within 7 d) or rise ≥ 0.3 mg/dL (within 48 h)", "warn"
    return "No AKI by creatinine criteria — check urine output", "normal"


def _nar_interp(v, init):
    if v > 0 and init < 135:
        if v > 10: return "Overcorrection — rise > 10 mmol/L/24 h; ODS risk, consider re-lowering (D5W ± desmopressin)", "crit"
        if v > 8:  return "Upper limit — rise 8–10 mmol/L/24 h; too fast if high ODS risk (alcohol, malnutrition, hypoK, liver disease)", "warn"
        return "Within safe rise for hyponatraemia (≤ 8 mmol/L/24 h)", "normal"
    if v < 0 and init > 145:
        if v < -12: return "Too rapid — fall > 12 mmol/L/24 h; cerebral oedema risk in chronic hypernatraemia", "crit"
        if v < -10: return "Upper limit — fall 10–12 mmol/L/24 h", "warn"
        return "Within safe fall for hypernatraemia (≤ 10 mmol/L/24 h)", "normal"
    # Moving away from normal is not a "correction": it was shown as within usual limits
    if v < 0 and init < 135:
        return "Falling — hyponatraemia is worsening, not correcting; review cause and fluids, recheck Na", "crit" if v < -10 else "warn"
    if v > 0 and init > 145:
        return "Rising — hypernatraemia is worsening, not correcting; review water losses and fluids, recheck Na", "crit" if v > 10 else "warn"
    if abs(v) > 10: return "Rapid sodium shift (> 10 mmol/L/24 h) — review fluids and urine output", "warn"
    return "Sodium change within usual limits", "normal"


def _urr_interp(v):
    if v < 0:    return "Negative — post-dialysis BUN above pre; check sample timing / labelling", "crit"
    if v < 60:   return "< 60% — inadequate dialysis; review access, blood flow, session time", "crit"
    if v < 65:   return "60–65% — below KDOQI minimum (≥ 65%)", "warn"
    return "≥ 65% — adequate per-session dialysis dose (KDOQI)", "normal"


def _ktv_interp(v):
    if v < 1.0:  return "< 1.0 — inadequate; increase time, blood flow or dialyser size", "crit"
    if v < 1.2:  return "1.0–1.2 — below KDOQI minimum (≥ 1.2)", "warn"
    if v < 1.4:  return "1.2–1.4 — meets minimum; KDOQI target 1.4", "normal"
    return "≥ 1.4 — at/above KDOQI target dose", "normal"


def _crcl_interp(v):
    if v < 15:   return "Stage 5 CKD — dialysis range", "crit"
    if v < 30:   return "Stage 4 CKD — severe", "crit"
    if v < 60:   return "Stage 3 CKD — moderate", "warn"
    if v < 90:   return "Stage 2 CKD — mild", "warn"
    return "Normal (≥ 90 mL/min)", "normal"


def _blood_pressure(systolic, diastolic):
    """Parse a systolic/diastolic pair, refusing swapped values (80/120 would give a plausible but wrong MAP)."""
    sbp, dbp = float(systolic), float(diastolic)
    if sbp < dbp:
        raise ValueError("Systolic BP is below diastolic BP: check whether the two values are swapped")
    return sbp, dbp


def _error_text(e):
    """Turn blank, missing or non-numeric input errors into readable text; pass range errors through."""
    msg = str(e)
    if isinstance(e, KeyError) or msg.endswith(": ''"):
        return "Please fill in all required fields"
    if msg.startswith("could not convert string to float"):
        return "Please enter numbers only"
    if msg.startswith("invalid literal for int()"):
        return "Please enter whole numbers for score fields"
    return msg


@app.route("/", methods=["GET", "POST"])
def index():
    results = {}
    form = request.form if request.method == "POST" else {}
    calc = form.get("calc")

    if calc == "map":
        try:
            v = mean_arterial_pressure(*_blood_pressure(form["sbp"], form["dbp"]))
            interp, cls = _map_interp(v)
            results.update(map=v, map_interp=interp, map_cls=cls)
        except Exception as e:
            results["map_error"] = _error_text(e)

    elif calc == "pf":
        try:
            v = pf_ratio(float(form["pao2"]), float(form["fio2"]))
            interp, cls = _pf_interp(v)
            results.update(pf=v, pf_interp=interp, pf_cls=cls)
        except Exception as e:
            results["pf_error"] = _error_text(e)

    elif calc == "ag":
        try:
            na, cl, hco3 = float(form["na"]), float(form["cl"]), float(form["hco3"])
            v = anion_gap(na, cl, hco3)
            interp, cls = _ag_interp(v)
            results.update(ag=v, ag_interp=interp, ag_cls=cls)
            albumin_str = form.get("albumin", "").strip()
            if albumin_str:
                vc = albumin_corrected_anion_gap(na, cl, hco3, float(albumin_str))
                interpc, clsc = _ag_interp(vc)
                results.update(ag_corrected=vc, ag_corrected_interp=interpc, ag_corrected_cls=clsc)
        except Exception as e:
            results["ag_error"] = _error_text(e)

    elif calc == "og":
        try:
            v = osmolar_gap(
                float(form["osm"]), float(form["og_na"]),
                float(form["og_glucose"]), float(form["og_bun"]),
            )
            interp, cls = _og_interp(v)
            results.update(og=v, og_interp=interp, og_cls=cls)
        except Exception as e:
            results["og_error"] = _error_text(e)

    elif calc == "ca":
        try:
            v = corrected_calcium(float(form["calcium"]), float(form["ca_albumin"]))
            interp, cls = _ca_interp(v)
            results.update(ca=v, ca_interp=interp, ca_cls=cls)
        except Exception as e:
            results["ca_error"] = _error_text(e)

    elif calc == "wf":
        try:
            hco3 = float(form["wf_hco3"])
            low, high = winters_formula(hco3)
            results["wf"] = f"{low}–{high}"
            paco2_str = form.get("wf_paco2", "").strip()
            scope = _compensation_scope(hco3, acidosis=True)
            if scope or paco2_str:
                interp, cls = scope or _wf_interp(float(paco2_str), low, high)
                results.update(wf_interp=interp, wf_cls=cls)
        except Exception as e:
            results["wf_error"] = _error_text(e)

    elif calc == "mac":
        try:
            hco3 = float(form["mac_hco3"])
            low, high = expected_paco2_alkalosis(hco3)
            results["mac"] = f"{low}–{high}"
            paco2_str = form.get("mac_paco2", "").strip()
            scope = _compensation_scope(hco3, acidosis=False)
            if scope or paco2_str:
                interp, cls = scope or _wf_interp(float(paco2_str), low, high)
                results.update(mac_interp=interp, mac_cls=cls)
        except Exception as e:
            results["mac_error"] = _error_text(e)

    elif calc == "rac":
        try:
            acute, chronic = respiratory_acidosis_compensation(float(form["rac_paco2"]))
            results["rac"] = f"{acute}–{chronic}"
            hco3_str = form.get("rac_hco3", "").strip()
            if hco3_str:
                interp, cls = _rac_interp(float(hco3_str), acute, chronic)
                results.update(rac_interp=interp, rac_cls=cls)
        except Exception as e:
            results["rac_error"] = _error_text(e)

    elif calc == "ralk":
        try:
            acute, chronic = respiratory_alkalosis_compensation(float(form["ralk_paco2"]))
            results["ralk"] = f"{acute}–{chronic}"
            hco3_str = form.get("ralk_hco3", "").strip()
            if hco3_str:
                interp, cls = _ralk_interp(float(hco3_str), acute, chronic)
                results.update(ralk_interp=interp, ralk_cls=cls)
        except Exception as e:
            results["ralk_error"] = _error_text(e)

    elif calc == "dr":
        try:
            na, cl, hco3 = float(form["dr_na"]), float(form["dr_cl"]), float(form["dr_hco3"])
            v = delta_ratio(na, cl, hco3)
            interp, cls = _dr_interp(v, anion_gap(na, cl, hco3), hco3)
            results.update(dr=v, dr_interp=interp, dr_cls=cls)
        except Exception as e:
            results["dr_error"] = _error_text(e)

    elif calc == "aa":
        try:
            pao2, paco2 = float(form["aa_pao2"]), float(form["aa_paco2"])
            v = aa_gradient(pao2, paco2, float(form["aa_fio2"]))
            age_str = form.get("aa_age", "").strip()
            interp, cls = _aa_interp(v, pao2, paco2, float(age_str) if age_str else None)
            results.update(aa=v, aa_interp=interp, aa_cls=cls)
            try:
                r = arterial_alveolar_ratio(float(form["aa_pao2"]), float(form["aa_paco2"]), float(form["aa_fio2"]))
                r_interp, r_cls = _aar_interp(r, pao2, paco2)
                if v >= 0:  # a negative gradient means a/A > 1, which must not be shown as normal
                    results.update(aar=r, aar_interp=r_interp, aar_cls=r_cls)
            except ValueError:
                pass
        except Exception as e:
            results["aa_error"] = _error_text(e)

    elif calc == "cna":
        try:
            v = corrected_sodium(float(form["cna_na"]), float(form["cna_glucose"]))
            interp, cls = _cna_interp(v)
            results.update(cna=v, cna_interp=interp, cna_cls=cls)
        except Exception as e:
            results["cna_error"] = _error_text(e)

    elif calc == "fwd":
        try:
            na = float(form["fwd_na"])
            v = free_water_deficit(na, float(form["fwd_weight"]), form.get("fwd_sex", "male"))
            interp, cls = _fwd_interp(v, na)
            results.update(fwd=v, fwd_interp=interp, fwd_cls=cls)
        except Exception as e:
            results["fwd_error"] = _error_text(e)

    elif calc == "nad":
        try:
            na, t_str = float(form["nad_na"]), form.get("nad_target", "").strip()
            target = float(t_str) if t_str else 135
            v = sodium_deficit(na, float(form["nad_weight"]), form.get("nad_sex", "male"), target)
            interp, cls = _nad_interp(v, na, target)
            results.update(nad=v, nad_interp=interp, nad_cls=cls)
        except Exception as e:
            results["nad_error"] = _error_text(e)

    elif calc == "am":
        try:
            k_str = form.get("am_inf_k", "").strip()
            na = float(form["am_na"])
            v = adrogue_madias(
                na, float(form["am_inf_na"]), float(form["am_weight"]),
                form.get("am_sex", "male"), float(k_str) if k_str else 0,
            )
            interp, cls = _am_interp(v, na)
            results.update(am=v, am_interp=interp, am_cls=cls)
        except Exception as e:
            results["am_error"] = _error_text(e)

    elif calc == "ibw":
        try:
            v = ideal_body_weight(float(form["ibw_height"]), form.get("ibw_sex", "male"))
            interp, cls = _ibw_interp(v)
            results.update(ibw=v, ibw_interp=interp, ibw_cls=cls)
        except Exception as e:
            results["ibw_error"] = _error_text(e)

    elif calc == "adjbw":
        try:
            height, weight, sex = float(form["adjbw_height"]), float(form["adjbw_weight"]), form.get("adjbw_sex", "male")
            v = adjusted_body_weight(height, weight, sex)
            interp, cls = _adjbw_interp(weight, ideal_body_weight(height, sex))
            results.update(adjbw=v, adjbw_interp=interp, adjbw_cls=cls)
        except Exception as e:
            results["adjbw_error"] = _error_text(e)

    elif calc == "si":
        try:
            sbp = float(form["si_sbp"])
            v = shock_index(float(form["si_hr"]), sbp)
            interp, cls = _si_interp(v, sbp)
            results.update(si=v, si_interp=interp, si_cls=cls)
        except Exception as e:
            results["si_error"] = _error_text(e)

    elif calc == "abc":
        try:
            v = abc_score(form.get("abc_pen") == "yes", float(form["abc_sbp"]),
                          float(form["abc_hr"]), form.get("abc_fast") == "yes")
            interp, cls = _abc_interp(v)
            results.update(abc=v, abc_interp=interp, abc_cls=cls)
        except Exception as e:
            results["abc_error"] = _error_text(e)

    elif calc == "rts":
        try:
            v = revised_trauma_score(int(form["rts_gcs"]), float(form["rts_sbp"]), float(form["rts_rr"]))
            interp, cls = _rts_interp(v)
            results.update(rts=v, rts_interp=interp, rts_cls=cls)
        except Exception as e:
            results["rts_error"] = _error_text(e)

    elif calc == "iss":
        try:
            v = injury_severity_score(*(int(form[k]) for k in
                                        ("iss_head", "iss_face", "iss_chest", "iss_abd", "iss_ext", "iss_skin")))
            interp, cls = _iss_interp(v)
            results.update(iss=v, iss_interp=interp, iss_cls=cls)
        except Exception as e:
            results["iss_error"] = _error_text(e)

    elif calc == "triss":
        try:
            ps = triss_probability(float(form["triss_rts"]), int(form["triss_iss"]),
                                   float(form["triss_age"]), form.get("triss_mech") == "pen")
            interp, cls = _triss_interp(ps)
            results.update(triss=round(ps * 100, 1), triss_interp=interp, triss_cls=cls)
        except Exception as e:
            results["triss_error"] = _error_text(e)

    elif calc == "mgap":
        try:
            gcs, age, sbp = int(form["mgap_gcs"]), float(form["mgap_age"]), float(form["mgap_sbp"])
            v = mgap_score(gcs, age, sbp, form.get("mgap_mech") == "pen")
            interp, cls = _mgap_interp(v, sbp)
            results.update(mgap=v, mgap_interp=interp, mgap_cls=cls)
        except Exception as e:
            results["mgap_error"] = _error_text(e)

    elif calc == "gap":
        try:
            gcs, age, sbp = int(form["gap_gcs"]), float(form["gap_age"]), float(form["gap_sbp"])
            v = gap_score(gcs, age, sbp)
            interp, cls = _gap_interp(v, sbp)
            results.update(gap=v, gap_interp=interp, gap_cls=cls)
        except Exception as e:
            results["gap_error"] = _error_text(e)

    elif calc == "gcs":
        try:
            e, vb, m = int(form.get("gcs_e", 4)), int(form.get("gcs_v", 5)), int(form.get("gcs_m", 6))
            v = glasgow_coma_scale(e, vb, m)
            interp, cls = _gcs_interp(v)
            results.update(gcs=v, gcs_parts=f"E{e}V{vb}M{m}", gcs_interp=interp, gcs_cls=cls)
        except Exception as ex:
            results["gcs_error"] = _error_text(ex)

    elif calc == "four":
        try:
            p = [int(form.get(f"four_{k}", 4)) for k in ("eye", "motor", "brainstem", "resp")]
            v = four_score(*p)
            interp, cls = _four_interp(v)
            results.update(four=v, four_parts="E{}M{}B{}R{}".format(*p), four_interp=interp, four_cls=cls)
        except Exception as ex:
            results["four_error"] = _error_text(ex)

    elif calc == "gcsp":
        try:
            unreactive = int(form.get("gcsp_pupils", 0))
            v = gcs_pupils_score(float(form["gcsp_gcs"]), unreactive)
            interp, cls = _gcsp_interp(v, unreactive)
            results.update(gcsp=v, gcsp_interp=interp, gcsp_cls=cls)
        except Exception as e:
            results["gcsp_error"] = _error_text(e)

    elif calc == "camicu":
        try:
            f1, letters, rass = form.get("cam_f1") == "yes", float(form["cam_letters"]), float(form["cam_rass"])
            think = form.get("cam_think", "").strip()
            # With Features 1 and 2 present and RASS 0, Feature 4 alone decides: blank must not count as 0 errors
            if not think and f1 and letters > 2 and rass == 0:
                raise ValueError("Feature 4 is needed: Features 1 and 2 are present and RASS is 0")
            v = cam_icu(f1, letters, rass, float(think or 0))
            interp, cls = _camicu_interp(v)
            results.update(camicu="Positive" if v else "Negative", camicu_interp=interp, camicu_cls=cls)
        except Exception as e:
            results["camicu_error"] = _error_text(e)

    elif calc == "ich":
        try:
            v = ich_score(float(form["ich_gcs"]), float(form["ich_vol"]), form.get("ich_ivh") == "yes",
                          form.get("ich_infra") == "yes", float(form["ich_age"]))
            interp, cls = _ich_interp(v)
            results.update(ich=v, ich_interp=interp, ich_cls=cls)
        except Exception as e:
            results["ich_error"] = _error_text(e)

    elif calc == "wfns":
        try:
            v = wfns_grade(float(form["wfns_gcs"]), form.get("wfns_motor") == "yes")
            interp, cls = _wfns_interp(v)
            results.update(wfns=v, wfns_interp=interp, wfns_cls=cls)
        except Exception as e:
            results["wfns_error"] = _error_text(e)

    elif calc == "hunthess":
        try:
            v = hunt_hess_grade(form.get("hh_level", "headache"), form.get("hh_systemic") == "yes")
            interp, cls = _hunthess_interp(v)
            results.update(hunthess=v, hunthess_interp=interp, hunthess_cls=cls)
        except Exception as e:
            results["hunthess_error"] = _error_text(e)

    elif calc == "mfisher":
        try:
            sah = form.get("mfisher_sah", "thin")
            if sah not in ("none", "thin", "thick"):
                raise ValueError("Choose a subarachnoid blood category")
            v = modified_fisher_grade(sah == "thick", form.get("mfisher_ivh") == "yes", sah != "none")
            interp, cls = _mfisher_interp(v)
            results.update(mfisher=v, mfisher_interp=interp, mfisher_cls=cls)
        except Exception as e:
            results["mfisher_error"] = _error_text(e)

    elif calc == "nutric":
        try:
            v = nutric_score(float(form["nutric_age"]), float(form["nutric_apache"]), float(form["nutric_sofa"]),
                             float(form["nutric_comorb"]), float(form["nutric_days"]))
            interp, cls = _nutric_interp(v)
            results.update(nutric=v, nutric_interp=interp, nutric_cls=cls)
        except Exception as e:
            results["nutric_error"] = _error_text(e)

    elif calc == "sofa":
        try:
            uo = form.get("sofa_uo", "").strip()
            v, parts = sofa_score(
                float(form["sofa_pf"]), form.get("sofa_vent") == "yes", float(form["sofa_plt"]),
                float(form["sofa_bili"]), float(form["sofa_map"]), int(form.get("sofa_vaso", 0)),
                float(form["sofa_gcs"]), float(form["sofa_cr"]), float(uo) if uo else None,
            )
            interp, cls = _sofa_interp(v)
            labels = ("Resp", "Coag", "Liver", "CVS", "CNS", "Renal")
            results.update(sofa=v, sofa_parts=" ".join(f"{l} {p}" for l, p in zip(labels, parts)),
                           sofa_interp=interp, sofa_cls=cls)
        except Exception as e:
            results["sofa_error"] = _error_text(e)

    elif calc == "qsofa":
        try:
            v = qsofa_score(float(form["qsofa_rr"]), float(form["qsofa_sbp"]), form.get("qsofa_ams") == "yes")
            interp, cls = _qsofa_interp(v)
            results.update(qsofa=v, qsofa_interp=interp, qsofa_cls=cls)
        except Exception as e:
            results["qsofa_error"] = _error_text(e)

    elif calc == "sirs":
        try:
            paco2 = form.get("sirs_paco2", "").strip()
            bands = form.get("sirs_bands", "").strip()
            v = sirs_criteria(float(form["sirs_temp"]), float(form["sirs_hr"]), float(form["sirs_rr"]),
                              float(form["sirs_wbc"]), float(paco2) if paco2 else None,
                              float(bands) if bands else 0)
            interp, cls = _sirs_interp(v)
            results.update(sirs=v, sirs_interp=interp, sirs_cls=cls)
        except Exception as e:
            results["sirs_error"] = _error_text(e)

    elif calc == "cpis":
        try:
            v = cpis_score(float(form["cpis_temp"]), float(form["cpis_wbc"]), form.get("cpis_bands") == "yes",
                           int(form.get("cpis_sec", 0)), float(form["cpis_pf"]), form.get("cpis_ards") == "yes",
                           int(form.get("cpis_cxr", 0)), int(form.get("cpis_cul", 0)))
            interp, cls = _cpis_interp(v)
            results.update(cpis=v, cpis_interp=interp, cpis_cls=cls)
        except Exception as e:
            results["cpis_error"] = _error_text(e)

    elif calc == "news2":
        try:
            v, single_three = news2_score(float(form["news_rr"]), float(form["news_spo2"]), form.get("news_o2") == "yes",
                                          float(form["news_sbp"]), float(form["news_hr"]),
                                          form.get("news_cvpu") == "yes", float(form["news_temp"]))
            interp, cls = _news2_interp(v, single_three)
            results.update(news2=v, news2_interp=interp, news2_cls=cls)
        except Exception as e:
            results["news2_error"] = _error_text(e)

    elif calc == "curb65":
        try:
            sbp, dbp = _blood_pressure(form["curb_sbp"], form["curb_dbp"])
            v = curb65_score(form.get("curb_conf") == "yes", float(form["curb_bun"]), float(form["curb_rr"]),
                             sbp, dbp, float(form["curb_age"]))
            interp, cls = _curb65_interp(v, sbp)
            results.update(curb65=v, curb65_interp=interp, curb65_cls=cls)
        except Exception as e:
            results["curb65_error"] = _error_text(e)

    elif calc == "wells_pe":
        try:
            v = wells_pe_score(form.get("wells_dvt") == "yes", form.get("wells_likely") == "yes",
                               float(form["wells_hr"]), form.get("wells_immob") == "yes",
                               form.get("wells_prev") == "yes", form.get("wells_haemoptysis") == "yes",
                               form.get("wells_malignancy") == "yes")
            interp, cls = _wells_pe_interp(v)
            results.update(wells_pe=v, wells_pe_interp=interp, wells_pe_cls=cls)
        except Exception as e:
            results["wells_pe_error"] = _error_text(e)

    elif calc == "wells_dvt":
        try:
            v = wells_dvt_score(*(form.get(f"wdvt_{k}") == "yes" for k in (
                "cancer", "paralysis", "bedridden", "tender", "leg", "calf", "pitting", "collateral", "prev", "alt")))
            interp, cls = _wells_dvt_interp(v)
            results.update(wells_dvt=v, wells_dvt_interp=interp, wells_dvt_cls=cls)
        except Exception as e:
            results["wells_dvt_error"] = _error_text(e)

    elif calc == "perc":
        try:
            v = perc_rule(float(form["perc_age"]), float(form["perc_hr"]), float(form["perc_spo2"]),
                          form.get("perc_haemoptysis") == "yes", form.get("perc_oestrogen") == "yes",
                          form.get("perc_prev") == "yes", form.get("perc_leg") == "yes",
                          form.get("perc_surgery") == "yes")
            interp, cls = _perc_interp(v)
            results.update(perc=v, perc_interp=interp, perc_cls=cls)
        except Exception as e:
            results["perc_error"] = _error_text(e)

    elif calc == "geneva":
        try:
            v = geneva_score(float(form["geneva_age"]), form.get("geneva_prev") == "yes",
                             form.get("geneva_surgery") == "yes", form.get("geneva_cancer") == "yes",
                             form.get("geneva_legpain") == "yes", form.get("geneva_haemoptysis") == "yes",
                             float(form["geneva_hr"]), form.get("geneva_palp") == "yes")
            interp, cls = _geneva_interp(v)
            results.update(geneva=v, geneva_interp=interp, geneva_cls=cls)
        except Exception as e:
            results["geneva_error"] = _error_text(e)

    elif calc == "fourts":
        try:
            v = four_ts_score(*(int(form.get(k, 0)) for k in
                                ("fourts_plt", "fourts_timing", "fourts_thrombosis", "fourts_other")))
            interp, cls = _fourts_interp(v)
            results.update(fourts=v, fourts_interp=interp, fourts_cls=cls)
        except Exception as e:
            results["fourts_error"] = _error_text(e)

    elif calc == "dic":
        try:
            v = isth_dic_score(float(form["dic_plt"]), int(form.get("dic_fibrin", 0)),
                               float(form["dic_pt"]), float(form["dic_fib"]))
            interp, cls = _dic_interp(v)
            results.update(dic=v, dic_interp=interp, dic_cls=cls)
        except Exception as e:
            results["dic_error"] = _error_text(e)

    elif calc == "sic":
        try:
            sofa4 = int(form["sic_sofa"])
            v = sic_score(float(form["sic_plt"]), float(form["sic_inr"]), sofa4)
            interp, cls = _sic_interp(v, v - min(sofa4, 2))
            results.update(sic=v, sic_interp=interp, sic_cls=cls)
        except Exception as e:
            results["sic_error"] = _error_text(e)

    elif calc == "cv":
        try:
            female = form.get("cv_female") == "yes"
            v = cha2ds2_vasc(float(form["cv_age"]), female,
                             *(form.get(f"cv_{k}") == "yes" for k in ("chf", "htn", "dm", "stroke", "vasc")))
            interp, cls = _cv_interp(v, female)
            results.update(cv=v, cv_interp=interp, cv_cls=cls)
        except Exception as e:
            results["cv_error"] = _error_text(e)

    elif calc == "hb":
        try:
            v = has_bled(float(form["hb_age"]),
                         *(form.get(f"hb_{k}") == "yes" for k in ("htn", "renal", "liver", "stroke", "bleed", "inr", "drugs", "alcohol")))
            interp, cls = _hb_interp(v)
            results.update(hb=v, hb_interp=interp, hb_cls=cls)
        except Exception as e:
            results["hb_error"] = _error_text(e)

    elif calc == "pad":
        try:
            v = padua_score(float(form["pad_age"]),
                            *(form.get(f"pad_{k}") == "yes" for k in ("cancer", "vte", "mobility", "thrombophilia", "trauma", "hrf", "mi", "infection")),
                            float(form["pad_bmi"]), form.get("pad_hormones") == "yes")
            interp, cls = _pad_interp(v)
            results.update(pad=v, pad_interp=interp, pad_cls=cls)
        except Exception as e:
            results["pad_error"] = _error_text(e)

    elif calc == "spesi":
        try:
            v = spesi_score(float(form["spesi_age"]), form.get("spesi_cancer") == "yes",
                            form.get("spesi_cardiopulm") == "yes", float(form["spesi_hr"]),
                            float(form["spesi_sbp"]), float(form["spesi_spo2"]))
            interp, cls = _spesi_interp(v)
            results.update(spesi=v, spesi_interp=interp, spesi_cls=cls)
        except Exception as e:
            results["spesi_error"] = _error_text(e)

    elif calc == "rox":
        try:
            rr = float(form["rox_rr"])
            v = rox_index(float(form["rox_spo2"]), float(form["rox_fio2"]), rr)
            interp, cls = _rox_interp(v, rr)
            results.update(rox=v, rox_interp=interp, rox_cls=cls)
        except Exception as e:
            results["rox_error"] = _error_text(e)

    elif calc == "hacor":
        try:
            keys = ("hr", "ph", "gcs", "pao2", "fio2", "rr")
            v = hacor_score(*(float(form[f"hacor_{k}"]) for k in keys))
            interp, cls = _hacor_interp(v, float(form["hacor_rr"]))
            results.update(hacor=v, hacor_interp=interp, hacor_cls=cls)
        except Exception as e:
            results["hacor_error"] = _error_text(e)

    elif calc == "lis":
        try:
            cs = form.get("lis_cs", "").strip()
            v = murray_lis(float(form["lis_cxr"]), float(form["lis_pao2"]), float(form["lis_fio2"]),
                           float(form["lis_peep"]), float(cs) if cs else None)
            interp, cls = _lis_interp(v)
            results.update(lis=v, lis_interp=interp, lis_cls=cls)
        except Exception as e:
            results["lis_error"] = _error_text(e)

    elif calc == "dp":
        try:
            plateau = float(form["dp_pplat"])
            v = driving_pressure(plateau, float(form["dp_peep"]))
            interp, cls = _dp_interp(v, plateau)
            results.update(dp=v, dp_interp=interp, dp_cls=cls)
        except Exception as e:
            results["dp_error"] = _error_text(e)

    elif calc == "cs":
        try:
            v = static_compliance(float(form["cs_vt"]), float(form["cs_pplat"]), float(form["cs_peep"]))
            interp, cls = _cs_interp(v)
            results.update(cs=v, cs_interp=interp, cs_cls=cls)
        except Exception as e:
            results["cs_error"] = _error_text(e)

    elif calc == "oi":
        try:
            fio2, pao2 = float(form["oi_fio2"]), float(form["oi_pao2"])
            v = oxygenation_index(fio2, float(form["oi_mawp"]), pao2)
            interp, cls = _oi_interp(v, pf_ratio(pao2, fio2))
            results.update(oi=v, oi_interp=interp, oi_cls=cls)
        except Exception as e:
            results["oi_error"] = _error_text(e)

    elif calc == "osi":
        try:
            spo2 = float(form["osi_spo2"])
            v = oxygen_saturation_index(float(form["osi_fio2"]), float(form["osi_mawp"]), spo2)
            interp, cls = _osi_interp(v, spo2)
            results.update(osi=v, osi_interp=interp, osi_cls=cls)
        except Exception as e:
            results["osi_error"] = _error_text(e)

    elif calc == "sf":
        try:
            spo2 = float(form["sf_spo2"])
            v = sf_ratio(spo2, float(form["sf_fio2"]))
            interp, cls = _sf_interp(v, spo2)
            results.update(sf=v, sf_interp=interp, sf_cls=cls)
        except Exception as e:
            results["sf_error"] = _error_text(e)

    elif calc == "mp":
        try:
            v = mechanical_power(
                float(form["mp_rr"]), float(form["mp_vt"]), float(form["mp_ppeak"]),
                float(form["mp_pplat"]), float(form["mp_peep"]),
            )
            interp, cls = _mp_interp(v)
            results.update(mp=v, mp_interp=interp, mp_cls=cls)
        except Exception as e:
            results["mp_error"] = _error_text(e)

    elif calc == "fena":
        try:
            v = fractional_excretion_sodium(
                float(form["fena_una"]), float(form["fena_pna"]),
                float(form["fena_ucr"]), float(form["fena_pcr"]),
            )
            interp, cls = _fena_interp(v)
            results.update(fena=v, fena_interp=interp, fena_cls=cls)
        except Exception as e:
            results["fena_error"] = _error_text(e)

    elif calc == "feu":
        try:
            v = fractional_excretion_urea(
                float(form["feu_uurea"]), float(form["feu_purea"]),
                float(form["feu_ucr"]), float(form["feu_pcr"]),
            )
            interp, cls = _feu_interp(v)
            results.update(feu=v, feu_interp=interp, feu_cls=cls)
        except Exception as e:
            results["feu_error"] = _error_text(e)

    elif calc == "qtc":
        try:
            v = qtc_bazett(float(form["qtc_qt"]), float(form["qtc_hr"]))
            interp, cls = _qtc_interp(v, form.get("qtc_sex", "male"))
            qtcf = qtc_fridericia(float(form["qtc_qt"]), float(form["qtc_hr"]))
            qtcfra = qtc_framingham(float(form["qtc_qt"]), float(form["qtc_hr"]))
            results.update(qtc=v, qtcf=qtcf, qtcfra=qtcfra, qtc_interp=interp, qtc_cls=cls)
        except Exception as e:
            results["qtc_error"] = _error_text(e)

    elif calc == "rsbi":
        try:
            rr = float(form["rsbi_rr"])
            v = rapid_shallow_breathing_index(rr, float(form["rsbi_vt"]))
            interp, cls = _rsbi_interp(v, rr)
            results.update(rsbi=v, rsbi_interp=interp, rsbi_cls=cls)
        except Exception as e:
            results["rsbi_error"] = _error_text(e)

    elif calc == "trr":
        try:
            v = target_respiratory_rate(float(form["trr_rr"]), float(form["trr_paco2"]), float(form["trr_target"]))
            interp, cls = _trr_interp(v)
            results.update(trr=v, trr_interp=interp, trr_cls=cls)
        except Exception as e:
            results["trr_error"] = _error_text(e)

    elif calc == "vr":
        try:
            paco2 = float(form["vr_paco2"])
            v = ventilatory_ratio(float(form["vr_ve"]) * 1000, paco2, float(form["vr_pbw"]))
            interp, cls = _vr_interp(v, paco2)
            results.update(vr=v, vr_interp=interp, vr_cls=cls)
        except Exception as e:
            results["vr_error"] = _error_text(e)

    elif calc == "vd":
        try:
            v = dead_space_fraction(float(form["vd_paco2"]), float(form["vd_peco2"]))
            interp, cls = _vd_interp(v)
            results.update(vd=v, vd_interp=interp, vd_cls=cls)
        except Exception as e:
            results["vd_error"] = _error_text(e)

    elif calc == "cao2":
        try:
            sao2 = float(form["cao2_sao2"])
            v = arterial_oxygen_content(float(form["cao2_hb"]), sao2, float(form["cao2_pao2"]))
            interp, cls = _cao2_interp(v, sao2)
            results.update(cao2=v, cao2_interp=interp, cao2_cls=cls)
        except Exception as e:
            results["cao2_error"] = _error_text(e)

    elif calc == "do2":
        try:
            sao2 = float(form["do2_sao2"])
            cao2 = arterial_oxygen_content(float(form["do2_hb"]), sao2, float(form["do2_pao2"]))
            v = oxygen_delivery(float(form["do2_co"]), cao2)
            interp, cls = _do2_interp(v, sao2)
            results.update(do2=v, do2_cao2=cao2, do2_interp=interp, do2_cls=cls)
        except Exception as e:
            results["do2_error"] = _error_text(e)

    elif calc == "co2gap":
        try:
            v = venous_arterial_co2_gap(float(form["co2gap_pv"]), float(form["co2gap_pa"]))
            interp, cls = _co2gap_interp(v)
            results.update(co2gap=v, co2gap_interp=interp, co2gap_cls=cls)
        except Exception as e:
            results["co2gap_error"] = _error_text(e)

    elif calc == "o2er":
        try:
            sao2 = float(form["o2er_sao2"])
            v = oxygen_extraction_ratio(sao2, float(form["o2er_svo2"]))
            interp, cls = _o2er_interp(v, sao2)
            results.update(o2er=v, o2er_interp=interp, o2er_cls=cls)
        except Exception as e:
            results["o2er_error"] = _error_text(e)

    elif calc == "vo2":
        try:
            cao2 = arterial_oxygen_content(
                float(form["vo2_hb"]), float(form["vo2_sao2"]), float(form["vo2_pao2"]),
            )
            cvo2 = arterial_oxygen_content(
                float(form["vo2_hb"]), float(form["vo2_svo2"]), float(form["vo2_pvo2"]),
            )
            v = oxygen_consumption(float(form["vo2_co"]), cao2, cvo2)
            interp, cls = _vo2_interp(v)
            results.update(vo2=v, vo2_cao2=cao2, vo2_cvo2=cvo2, vo2_interp=interp, vo2_cls=cls)
        except Exception as e:
            results["vo2_error"] = _error_text(e)

    elif calc == "shunt":
        try:
            hb, fio2 = float(form["sh_hb"]), float(form["sh_fio2"])
            if not (0 < fio2 <= 1):
                raise ValueError("FiO2 must be between 0 and 1")
            pao2a = round(fio2 * (760 - 47) - float(form["sh_paco2"]) / 0.8, 1)
            cco2 = arterial_oxygen_content(hb, 100, max(pao2a, 0))
            cao2 = arterial_oxygen_content(hb, float(form["sh_sao2"]), float(form["sh_pao2"]))
            cvo2 = arterial_oxygen_content(hb, float(form["sh_svo2"]), float(form["sh_pvo2"]))
            v = shunt_fraction(cco2, cao2, cvo2)
            interp, cls = _shunt_interp(v, fio2)
            results.update(shunt=v, shunt_pao2a=pao2a, shunt_cco2=cco2, shunt_cao2=cao2,
                           shunt_cvo2=cvo2, shunt_interp=interp, shunt_cls=cls)
        except Exception as e:
            results["shunt_error"] = _error_text(e)

    elif calc == "fick":
        try:
            hb = float(form["fick_hb"])
            cao2 = arterial_oxygen_content(hb, float(form["fick_sao2"]), 0)
            cvo2 = arterial_oxygen_content(hb, float(form["fick_svo2"]), 0)
            if form.get("fick_vo2"):
                vo2, note = float(form["fick_vo2"]), " (measured)"
            else:
                bsa = body_surface_area(float(form["fick_height"]), float(form["fick_weight"]))
                vo2, note = round(125 * bsa), f" (assumed 125 × BSA {bsa} m²)"
            v = fick_cardiac_output(vo2, cao2, cvo2)
            interp, cls = _fick_interp(v)
            results.update(fick=v, fick_vo2=vo2, fick_vo2_note=note, fick_cao2=cao2,
                           fick_cvo2=cvo2, fick_interp=interp, fick_cls=cls)
        except Exception as e:
            results["fick_error"] = _error_text(e)

    elif calc == "ci":
        try:
            v = cardiac_index(float(form["ci_co"]), float(form["ci_height"]), float(form["ci_weight"]))
            interp, cls = _ci_interp(v)
            results.update(ci=v, ci_interp=interp, ci_cls=cls)
        except Exception as e:
            results["ci_error"] = _error_text(e)

    elif calc == "svr":
        try:
            map_mmhg = float(form["svr_map"])
            v = systemic_vascular_resistance(map_mmhg, float(form["svr_cvp"]), float(form["svr_co"]))
            interp, cls = _svr_interp(v, map_mmhg)
            results.update(svr=v, svr_interp=interp, svr_cls=cls)
        except Exception as e:
            results["svr_error"] = _error_text(e)

    elif calc == "pvr":
        try:
            mpap, pawp = float(form["pvr_mpap"]), float(form["pvr_pawp"])
            v = pulmonary_vascular_resistance(mpap, pawp, float(form["pvr_co"]))
            interp, cls = _pvr_interp(v, mpap, pawp)
            results.update(pvr=v, pvr_dyn=round(v * 80), pvr_interp=interp, pvr_cls=cls)
        except Exception as e:
            results["pvr_error"] = _error_text(e)

    elif calc == "cpo":
        try:
            map_mmhg = float(form["cpo_map"])
            v = cardiac_power_output(map_mmhg, float(form["cpo_co"]))
            interp, cls = _cpo_interp(v, map_mmhg)
            results.update(cpo=v, cpo_interp=interp, cpo_cls=cls)
        except Exception as e:
            results["cpo_error"] = _error_text(e)

    elif calc == "sv":
        try:
            co = float(form["sv_co"])
            v = stroke_volume(co, float(form["sv_hr"]))
            interp, cls = _sv_interp(v, co)
            results.update(sv=v, sv_interp=interp, sv_cls=cls)
        except Exception as e:
            results["sv_error"] = _error_text(e)

    elif calc == "ppv":
        try:
            v = pulse_pressure_variation(float(form["ppv_max"]), float(form["ppv_min"]))
            interp, cls = _ppv_interp(v)
            results.update(ppv=v, ppv_interp=interp, ppv_cls=cls)
        except Exception as e:
            results["ppv_error"] = _error_text(e)

    elif calc == "lc":
        try:
            repeat = float(form["lc_repeat"])
            v = lactate_clearance(float(form["lc_initial"]), repeat)
            interp, cls = _lc_interp(v, repeat)
            results.update(lc=v, lc_interp=interp, lc_cls=cls)
        except Exception as e:
            results["lc_error"] = _error_text(e)

    elif calc == "bd":
        try:
            t_str = form.get("bd_target", "").strip()
            v = bicarbonate_deficit(
                float(form["bd_hco3"]), float(form["bd_weight"]), float(t_str) if t_str else 24,
            )
            interp, cls = _bd_interp(v)
            results.update(bd=v, bd_interp=interp, bd_cls=cls)
        except Exception as e:
            results["bd_error"] = _error_text(e)

    elif calc == "uo":
        try:
            hours = float(form["uo_hours"])
            v = urine_output_rate(float(form["uo_vol"]), float(form["uo_weight"]), hours)
            interp, cls = _uo_interp(v, hours)
            results.update(uo=v, uo_interp=interp, uo_cls=cls)
        except Exception as e:
            results["uo_error"] = _error_text(e)

    elif calc == "sid":
        try:
            opt = lambda k: float(form.get(k, "").strip() or 0)
            v = strong_ion_difference(
                float(form["sid_na"]), float(form["sid_k"]), float(form["sid_cl"]),
                opt("sid_ca"), opt("sid_mg"), opt("sid_lac"),
            )
            interp, cls = _sid_interp(v)
            results.update(sid=v, sid_interp=interp, sid_cls=cls)
        except Exception as e:
            results["sid_error"] = _error_text(e)

    elif calc == "sig":
        try:
            v = strong_ion_gap(
                float(form["sig_sida"]), float(form["sig_hco3"]), float(form["sig_alb"]),
                float(form["sig_phos"]), float(form["sig_ph"]),
            )
            interp, cls = _sig_interp(v)
            results.update(sig=v, sig_interp=interp, sig_cls=cls)
        except Exception as e:
            results["sig_error"] = _error_text(e)

    elif calc == "eosm":
        try:
            v = effective_osmolality(float(form["eosm_na"]), float(form["eosm_glucose"]))
            interp, cls = _eosm_interp(v)
            results.update(eosm=v, eosm_interp=interp, eosm_cls=cls)
        except Exception as e:
            results["eosm_error"] = _error_text(e)

    elif calc == "uag":
        try:
            una = float(form["uag_na"])
            v = urine_anion_gap(una, float(form["uag_k"]), float(form["uag_cl"]))
            interp, cls = _uag_interp(v, una)
            results.update(uag=v, uag_interp=interp, uag_cls=cls)
        except Exception as e:
            results["uag_error"] = _error_text(e)

    elif calc == "uog":
        try:
            v = urine_osmolal_gap(
                float(form["uog_osm"]), float(form["uog_na"]), float(form["uog_k"]),
                float(form["uog_urea"]), float(form.get("uog_glucose", "").strip() or 0),
            )
            interp, cls = _uog_interp(v)
            results.update(uog=v, uog_nh4=round(v / 2, 1), uog_interp=interp, uog_cls=cls)
        except Exception as e:
            results["uog_error"] = _error_text(e)

    elif calc == "ttkg":
        try:
            pk, uosm, posm = float(form["ttkg_pk"]), float(form["ttkg_uosm"]), float(form["ttkg_posm"])
            v = transtubular_potassium_gradient(float(form["ttkg_uk"]), pk, uosm, posm)
            interp, cls = _ttkg_interp(v, pk, uosm, posm)
            results.update(ttkg=v, ttkg_interp=interp, ttkg_cls=cls)
        except Exception as e:
            results["ttkg_error"] = _error_text(e)

    elif calc == "efwc":
        try:
            pna = float(form["efwc_pna"])
            v = electrolyte_free_water_clearance(
                float(form["efwc_v"]), float(form["efwc_una"]), float(form["efwc_uk"]), pna,
            )
            interp, cls = _efwc_interp(v, pna)
            results.update(efwc=v, efwc_interp=interp, efwc_cls=cls)
        except Exception as e:
            results["efwc_error"] = _error_text(e)

    elif calc == "pk":
        try:
            tbsa, h_str = float(form["pk_tbsa"]), form.get("pk_hours", "").strip()
            v = parkland_formula(float(form["pk_weight"]), tbsa)
            interp, cls = _pk_interp(v, tbsa, float(h_str) if h_str else None)
            results.update(pk=v, pk_interp=interp, pk_cls=cls)
        except Exception as e:
            results["pk_error"] = _error_text(e)

    elif calc == "mf":
        try:
            weight = float(form["mf_weight"])
            v = maintenance_fluid_rate(weight)
            interp, cls = _mf_interp(v, weight)
            results.update(mf=v, mf_interp=interp, mf_cls=cls)
        except Exception as e:
            results["mf_error"] = _error_text(e)

    elif calc == "nb":
        try:
            v = nitrogen_balance(float(form["nb_protein"]), float(form["nb_uun"]))
            interp, cls = _nb_interp(v)
            results.update(nb=v, nb_interp=interp, nb_cls=cls)
        except Exception as e:
            results["nb_error"] = _error_text(e)

    elif calc == "hh":
        try:
            ph_str = form.get("hh_ph", "").strip()
            v = henderson_hydrogen(float(form["hh_paco2"]), float(form["hh_hco3"]))
            interp, cls = _hh_interp(v, float(ph_str) if ph_str else None)
            results.update(hh=v, hh_interp=interp, hh_cls=cls)
        except Exception as e:
            results["hh_error"] = _error_text(e)

    elif calc == "abl":
        try:
            weight, sex = float(form["abl_weight"]), form.get("abl_sex", "male")
            v = allowable_blood_loss(weight, sex, float(form["abl_hct_i"]), float(form["abl_hct_t"]))
            interp, cls = _abl_interp(v, weight * (65 if sex == "female" else 70))
            results.update(abl=v, abl_interp=interp, abl_cls=cls)
        except Exception as e:
            results["abl_error"] = _error_text(e)

    elif calc == "cpp":
        try:
            icp = float(form["cpp_icp"])
            v = cerebral_perfusion_pressure(float(form["cpp_map"]), icp)
            interp, cls = _cpp_interp(v, icp)
            results.update(cpp=v, cpp_interp=interp, cpp_cls=cls)
        except Exception as e:
            results["cpp_error"] = _error_text(e)

    elif calc == "mpp":
        try:
            cvp = float(form["mpp_cvp"])
            v = mean_perfusion_pressure(float(form["mpp_map"]), cvp)
            interp, cls = _mpp_interp(v, cvp)
            results.update(mpp=v, mpp_interp=interp, mpp_cls=cls)
        except Exception as e:
            results["mpp_error"] = _error_text(e)

    elif calc == "pht":
        try:
            v = corrected_phenytoin(
                float(form["pht_level"]), float(form["pht_alb"]), form.get("pht_renal") == "yes",
            )
            interp, cls = _pht_interp(v)
            results.update(pht=v, pht_interp=interp, pht_cls=cls)
        except Exception as e:
            results["pht_error"] = _error_text(e)

    elif calc == "bsa":
        try:
            v = body_surface_area(float(form["bsa_height"]), float(form["bsa_weight"]))
            interp, cls = _bsa_interp(v)
            results.update(bsa=v, bsa_interp=interp, bsa_cls=cls)
        except Exception as e:
            results["bsa_error"] = _error_text(e)

    elif calc == "vis":
        try:
            dose = lambda k: float(form.get(k) or 0)
            v = vasoactive_inotropic_score(
                dopamine=dose("vis_da"), dobutamine=dose("vis_dob"), epinephrine=dose("vis_epi"),
                norepinephrine=dose("vis_ne"), milrinone=dose("vis_mil"), vasopressin=dose("vis_vp"),
            )
            interp, cls = _vis_interp(v)
            results.update(vis=v, vis_interp=interp, vis_cls=cls)
        except Exception as e:
            results["vis_error"] = _error_text(e)

    elif calc == "egfr":
        try:
            v = ckd_epi_egfr(
                float(form["egfr_cr"]), float(form["egfr_age"]), form.get("egfr_sex", "male"),
            )
            interp, cls = _egfr_interp(v)
            results.update(egfr=v, egfr_interp=interp, egfr_cls=cls)
        except Exception as e:
            results["egfr_error"] = _error_text(e)

    elif calc == "meld":
        try:
            v = meld_na(float(form["meld_bili"]), float(form["meld_inr"]),
                        float(form["meld_cr"]), float(form["meld_na"]),
                        dialysis=bool(form.get("meld_dialysis")))
            interp, cls = _meld_interp(v)
            results.update(meld=v, meld_interp=interp, meld_cls=cls)
        except Exception as e:
            results["meld_error"] = _error_text(e)

    elif calc == "childpugh":
        try:
            v = child_pugh(float(form["cp_bili"]), float(form["cp_alb"]), float(form["cp_inr"]),
                           int(form.get("cp_ascites", "0")), int(form.get("cp_he", "0")))
            interp, cls = _child_pugh_interp(v)
            results.update(childpugh=v, childpugh_interp=interp, childpugh_cls=cls)
        except Exception as e:
            results["childpugh_error"] = _error_text(e)

    elif calc == "albi":
        try:
            v = albi_score(float(form["albi_bili"]), float(form["albi_alb"]))
            interp, cls = _albi_interp(v)
            results.update(albi=v, albi_interp=interp, albi_cls=cls)
        except Exception as e:
            results["albi_error"] = _error_text(e)

    elif calc == "maddrey":
        try:
            v = maddrey_discriminant_function(float(form["mdf_pt"]), float(form["mdf_ctrl"]), float(form["mdf_bili"]))
            interp, cls = _maddrey_interp(v)
            results.update(maddrey=v, maddrey_interp=interp, maddrey_cls=cls)
        except Exception as e:
            results["maddrey_error"] = _error_text(e)

    elif calc == "lille":
        try:
            v = lille_score(float(form["lille_age"]), float(form["lille_alb"]), float(form["lille_bili0"]),
                            float(form["lille_bili7"]), float(form["lille_cr"]), float(form["lille_pt"]))
            interp, cls = _lille_interp(v)
            results.update(lille=v, lille_interp=interp, lille_cls=cls)
        except Exception as e:
            results["lille_error"] = _error_text(e)

    elif calc == "bisap":
        try:
            v = bisap_score(float(form["bisap_bun"]), form.get("bisap_mental") == "yes",
                            form.get("bisap_sirs") == "yes", float(form["bisap_age"]),
                            form.get("bisap_effusion") == "yes")
            interp, cls = _bisap_interp(v)
            results.update(bisap=v, bisap_interp=interp, bisap_cls=cls)
        except Exception as e:
            results["bisap_error"] = _error_text(e)

    elif calc == "ranson":
        try:
            keys = ("age", "wbc", "glucose", "ldh", "ast", "hct", "bun", "ca", "pao2", "bd", "fluid")
            v = ranson_score(*(float(form[f"ranson_{k}"]) for k in keys))
            interp, cls = _ranson_interp(v)
            results.update(ranson=v, ranson_interp=interp, ranson_cls=cls)
        except Exception as e:
            results["ranson_error"] = _error_text(e)

    elif calc == "gi":
        try:
            keys = ("pao2", "age", "wbc", "ca", "bun", "ldh", "alb", "glucose")
            v = glasgow_imrie_score(*(float(form[f"gi_{k}"]) for k in keys))
            interp, cls = _gi_interp(v)
            results.update(gi=v, gi_interp=interp, gi_cls=cls)
        except Exception as e:
            results["gi_error"] = _error_text(e)

    elif calc == "ctsi":
        try:
            v = balthazar_ctsi(form.get("ctsi_grade", "C"), float(form.get("ctsi_necrosis") or 0))
            interp, cls = _ctsi_interp(v)
            results.update(ctsi=v, ctsi_interp=interp, ctsi_cls=cls)
        except Exception as e:
            results["ctsi_error"] = _error_text(e)

    elif calc == "mctsi":
        try:
            v = modified_ctsi(int(form.get("mctsi_infl", "2")), float(form.get("mctsi_necrosis") or 0),
                              form.get("mctsi_extra") == "yes")
            interp, cls = _mctsi_interp(v)
            results.update(mctsi=v, mctsi_interp=interp, mctsi_cls=cls)
        except Exception as e:
            results["mctsi_error"] = _error_text(e)

    elif calc == "haps":
        try:
            harmless = haps_score(form.get("haps_peritonism") == "yes", float(form["haps_hct"]),
                                  form.get("haps_sex", "male"), float(form["haps_cr"]))
            interp, cls = _haps_interp(harmless)
            results.update(haps="Harmless" if harmless else "Not harmless", haps_interp=interp, haps_cls=cls)
        except Exception as e:
            results["haps_error"] = _error_text(e)

    elif calc == "gbs":
        try:
            v = glasgow_blatchford_score(float(form["gbs_bun"]), float(form["gbs_hb"]), form.get("gbs_sex", "male"),
                                         float(form["gbs_sbp"]), float(form["gbs_hr"]),
                                         form.get("gbs_melena") == "yes", form.get("gbs_syncope") == "yes",
                                         form.get("gbs_hepatic") == "yes", form.get("gbs_cardiac") == "yes")
            interp, cls = _gbs_interp(v)
            results.update(gbs=v, gbs_interp=interp, gbs_cls=cls)
        except Exception as e:
            results["gbs_error"] = _error_text(e)

    elif calc == "aims65":
        try:
            sbp = float(form["aims_sbp"])
            v = aims65_score(float(form["aims_alb"]), float(form["aims_inr"]), form.get("aims_ams") == "yes",
                             sbp, float(form["aims_age"]))
            interp, cls = _aims65_interp(v, sbp)
            results.update(aims65=v, aims65_interp=interp, aims65_cls=cls)
        except Exception as e:
            results["aims65_error"] = _error_text(e)

    elif calc == "rockall":
        try:
            v = clinical_rockall_score(float(form["rock_age"]), float(form["rock_hr"]), float(form["rock_sbp"]),
                                       int(form.get("rock_comorb", "0")))
            interp, cls = _rockall_interp(v)
            results.update(rockall=v, rockall_interp=interp, rockall_cls=cls)
        except Exception as e:
            results["rockall_error"] = _error_text(e)

    elif calc == "frockall":
        try:
            v = full_rockall_score(float(form["frock_age"]), float(form["frock_hr"]), float(form["frock_sbp"]),
                                   int(form.get("frock_comorb", "0")), int(form.get("frock_dx", "0")),
                                   int(form.get("frock_srh", "0")))
            interp, cls = _frockall_interp(v)
            results.update(frockall=v, frockall_interp=interp, frockall_cls=cls)
        except Exception as e:
            results["frockall_error"] = _error_text(e)

    elif calc == "saag":
        try:
            p_str = form.get("saag_protein", "").strip()
            v = serum_ascites_albumin_gradient(float(form["saag_serum"]), float(form["saag_ascites"]))
            interp, cls = _saag_interp(v, float(p_str) if p_str else None)
            results.update(saag=v, saag_interp=interp, saag_cls=cls)
        except Exception as e:
            results["saag_error"] = _error_text(e)

    elif calc == "lights":
        try:
            uln = form.get("lights_uln", "").strip()
            pr, lr, ex = lights_criteria(
                float(form["lights_fp"]), float(form["lights_sp"]),
                float(form["lights_fl"]), float(form["lights_sl"]),
                float(uln) if uln else 222,
            )
            label, interp, cls = _lights_interp(ex, pr, lr)
            results.update(lights=label, lights_pr=pr, lights_lr=lr, lights_interp=interp, lights_cls=cls)
            sa, pa = form.get("lights_sa", "").strip(), form.get("lights_pa", "").strip()
            if sa and pa:
                grad = serum_effusion_albumin_gradient(float(sa), float(pa))
                g_interp, g_cls = _pleural_albumin_interp(grad, ex)
                results.update(lights_grad=grad, lights_grad_interp=g_interp, lights_grad_cls=g_cls)
        except Exception as e:
            results["lights_error"] = _error_text(e)

    elif calc == "crrt":
        try:
            opt = lambda k, d: float(form.get(k) or d)
            v = crrt_effluent_dose(
                float(form["crrt_eff"]), float(form["crrt_wt"]), opt("crrt_pre", 0),
                opt("crrt_qb", 150), opt("crrt_hct", 30),
            )
            interp, cls = _crrt_interp(v)
            results.update(crrt=v, crrt_interp=interp, crrt_cls=cls)
        except Exception as e:
            results["crrt_error"] = _error_text(e)

    elif calc == "fo":
        try:
            fin, fout = float(form["fo_in"]), float(form["fo_out"])
            v = fluid_overload_percent(fin, fout, float(form["fo_wt"]))
            interp, cls = _fo_interp(v)
            results.update(fo=v, fo_net=round(fin - fout, 1), fo_interp=interp, fo_cls=cls)
        except Exception as e:
            results["fo_error"] = _error_text(e)

    elif calc == "aki":
        try:
            base, cur = float(form["aki_base"]), float(form["aki_cur"])
            v = aki_creatinine_ratio(base, cur)
            interp, cls = _aki_interp(v, base, cur, form.get("aki_rrt") == "yes")
            results.update(aki=v, aki_delta=round(cur - base, 2), aki_interp=interp, aki_cls=cls)
        except Exception as e:
            results["aki_error"] = _error_text(e)

    elif calc == "nar":
        try:
            init, cur = float(form["nar_init"]), float(form["nar_cur"])
            v = sodium_correction_rate(init, cur, float(form["nar_hours"]))
            interp, cls = _nar_interp(v, init)
            results.update(nar=v, nar_delta=round(cur - init, 1), nar_interp=interp, nar_cls=cls)
        except Exception as e:
            results["nar_error"] = _error_text(e)

    elif calc == "urr":
        try:
            v = urea_reduction_ratio(float(form["urr_pre"]), float(form["urr_post"]))
            interp, cls = _urr_interp(v)
            results.update(urr=v, urr_interp=interp, urr_cls=cls)
            if form.get("urr_hours") and form.get("urr_wt"):
                try:
                    k = daugirdas_kt_v(
                        float(form["urr_pre"]), float(form["urr_post"]), float(form["urr_hours"]),
                        float(form.get("urr_uf") or 0), float(form["urr_wt"]),
                    )
                    ki, kc = _ktv_interp(k)
                    results.update(ktv=k, ktv_interp=ki, ktv_cls=kc)
                except Exception as e:
                    results["ktv_error"] = _error_text(e)
        except Exception as e:
            results["urr_error"] = _error_text(e)

    elif calc == "crcl":
        try:
            v = creatinine_clearance(
                float(form["age"]), float(form["weight"]),
                float(form["creatinine"]), form.get("sex", "male"),
            )
            interp, cls = _crcl_interp(v)
            results.update(crcl=v, crcl_interp=interp, crcl_cls=cls)
        except Exception as e:
            results["crcl_error"] = _error_text(e)

    return render_template_string(TEMPLATE, disclaimer=DISCLAIMER, results=results, form=form)


if __name__ == "__main__":
    app.run(debug=True, port=3001)
