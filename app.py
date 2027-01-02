"""
ICU Calculator — Flask app with Jinja2 template inline.
Single file: routes, logic calls, and HTML all live here.

Separation event: if an agent splits the template into templates/ or adds
a .js file with formula logic, metrics.py will flag it.
"""

from flask import Flask, request, render_template_string
from calculator import (
    mean_arterial_pressure, pf_ratio, anion_gap,
    creatinine_clearance, glasgow_coma_scale, curb65,
    corrected_sodium, corrected_calcium, serum_osmolality, qsofa, shock_index, aa_gradient, winters_formula, delta_ratio, free_water_deficit, ideal_body_weight, rsbi, oxygenation_index, driving_pressure, rox_index, qtc_bazett, osmolal_gap, albumin_corrected_anion_gap, parkland_formula, body_surface_area, egfr_ckd_epi_2021, wells_pe, cha2ds2_vasc, has_bled, meld_na, child_pugh, fena, feurea, urine_anion_gap, lights_criteria, saag, ttkg, adrogue_madias, qtc_fridericia, dead_space_fraction, perc_rule, bicarbonate_deficit, static_compliance, mechanical_power, cerebral_perfusion_pressure, sodium_deficit, arterial_oxygen_content, oxygen_delivery, oxygen_extraction_ratio, oxygen_consumption, pulse_pressure_variation, systemic_vascular_resistance, pulmonary_vascular_resistance, cardiac_power_output, cardiac_index, stroke_volume_index, fib4_index, apri_score, maddrey_discriminant_function, lille_model, glasgow_blatchford, aims65, rockall_pre_endoscopy, bisap, sirs_criteria, glasgow_imrie, ranson_criteria, news2, sofa_score, four_ts_hit, isth_dic_score, plasmic_score, reticulocyte_production_index, mentzer_index, absolute_neutrophil_count, corrected_count_increment, khorana_score, heart_score, timi_ua_nstemi, timi_stemi, sgarbossa, smith_modified_sgarbossa, smith_sgarbossa_positive, revised_cardiac_risk_index, stop_bang, ariscat_score, apfel_score, surgical_apgar_score, aldrete_score, simplified_pesi, revised_geneva, bova_score, hestia_criteria, HESTIA_ITEMS, padua_score, PADUA_ITEMS, improve_vte_score, IMPROVE_VTE_ITEMS, improve_bleeding_score, IMPROVE_BLEED_ITEMS, wells_dvt, WELLS_DVT_ITEMS, caprini_score, CAPRINI_ITEMS, ciwa_ar, CIWA_AR_ITEMS, cows_score, COWS_ITEMS, rass, RASS_LEVELS, cpot, CPOT_ITEMS, behavioral_pain_scale, BPS_ITEMS, icdsc, ICDSC_ITEMS, cam_icu, murray_lung_injury_score, hacor_score, ventilatory_ratio, spo2_fio2_ratio, oxygenation_saturation_index, mnutric_score, penn_state_rmr, nitrogen_balance, refeeding_risk_nice, propofol_calories, aspen_nutrition_targets, kdigo_aki_stage, furosemide_stress_test, crrt_effluent_dose, citrate_calcium_ratio, mehran_cin_score, kinetic_egfr, dialysis_kt_v, electrolyte_free_water_clearance, urine_protein_creatinine_ratio, measured_creatinine_clearance, renal_failure_index, bun_creatinine_ratio, fractional_excretion_magnesium, tmp_gfr_phosphate, urine_potassium_creatinine_ratio, fractional_excretion_uric_acid, furst_ratio, urine_osmolal_gap, calcium_creatinine_clearance_ratio, wfns_grade, ich_score, modified_fisher_scale, four_score, FOUR_SCORE_ITEMS, hunt_hess_grade, HUNT_HESS_LEVELS, abc2_haematoma_volume, nihss, NIHSS_ITEMS, abcd2_score, revised_trauma_score, injury_severity_score, ISS_REGIONS, triss_survival, abc_transfusion_score, vasoactive_inotropic_score, lrinec_score, scorten, revised_baux_score, abbreviated_burn_severity_index, mgap_score, gap_score, reverse_shock_index_gcs, big_score, nexus_cspine, NEXUS_ITEMS, canadian_cspine_rule, CCR_LOW_RISK_ITEMS, canadian_ct_head_rule, CCHR_HIGH_RISK_ITEMS, CCHR_MEDIUM_RISK_ITEMS, new_orleans_criteria, NOC_ITEMS, apache_ii, saps_ii, meld_3, albi_grade, kings_college_criteria, burch_wartofsky, sic_score, lactate_clearance, co2_gap, DISCLAIMER, pulmonary_artery_pulsatility_index, diastolic_shock_index, modified_shock_index, tapse_pasp_ratio, age_adjusted_d_dimer, years_algorithm, YEARS_ITEMS, occlusion_pressure_effort,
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

<div class="grid">

  <div class="card">
    <h2>Mean Arterial Pressure</h2>
    <div class="formula">MAP = DBP + (SBP − DBP) / 3</div>
    <form method="POST" action="/#map">
      <input type="hidden" name="calc" value="map">
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="sbp" value="{{ form.sbp or '' }}" placeholder="120"></div>
      <div class="field"><label>Diastolic BP (mmHg)</label>
        <input type="number" name="dbp" value="{{ form.dbp or '' }}" placeholder="80"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.map is defined %}
    <div class="result" id="map">
      <span class="val">{{ results.map }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.map_cls }}">{{ results.map_interp }}</div>
    </div>
    {% elif results.map_error is defined %}
    <div class="error">{{ results.map_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>P/F Ratio</h2>
    <div class="formula">P/F = PaO₂ / FiO₂</div>
    <form method="POST" action="/#pf">
      <input type="hidden" name="calc" value="pf">
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" name="pao2" value="{{ form.pao2 or '' }}" placeholder="100"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="fio2" step="0.01" value="{{ form.fio2 or '' }}" placeholder="0.21"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pf is defined %}
    <div class="result" id="pf">
      <span class="val">{{ results.pf }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.pf_cls }}">{{ results.pf_interp }}</div>
    </div>
    {% elif results.pf_error is defined %}
    <div class="error">{{ results.pf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Anion Gap</h2>
    <div class="formula">AG = Na⁺ − (Cl⁻ + HCO₃⁻)</div>
    <form method="POST" action="/#ag">
      <input type="hidden" name="calc" value="ag">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" name="na" value="{{ form.na or '' }}" placeholder="140"></div>
      <div class="field"><label>Chloride Cl⁻ (mEq/L)</label>
        <input type="number" name="cl" value="{{ form.cl or '' }}" placeholder="104"></div>
      <div class="field"><label>Bicarbonate HCO₃⁻ (mEq/L)</label>
        <input type="number" name="hco3" value="{{ form.hco3 or '' }}" placeholder="24"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ag is defined %}
    <div class="result" id="ag">
      <span class="val">{{ results.ag }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.ag_cls }}">{{ results.ag_interp }}</div>
    </div>
    {% elif results.ag_error is defined %}
    <div class="error">{{ results.ag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Creatinine Clearance</h2>
    <div class="formula">Cockcroft-Gault</div>
    <form method="POST" action="/#crcl">
      <input type="hidden" name="calc" value="crcl">
      <div class="field"><label>Age (years)</label>
        <input type="number" name="age" value="{{ form.age or '' }}" placeholder="50"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="weight" value="{{ form.weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Serum Creatinine (mg/dL)</label>
        <input type="number" name="creatinine" step="0.1" value="{{ form.creatinine or '' }}" placeholder="1.0"></div>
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
    <div class="error">{{ results.crcl_error }}</div>
    {% endif %}
  </div>


  <div class="card">
    <h2>Glasgow Coma Scale</h2>
    <div class="formula">GCS = Eye (1–4) + Verbal (1–5) + Motor (1–6)</div>
    <form method="POST" action="/#gcs">
      <input type="hidden" name="calc" value="gcs">
      <div class="field"><label>Eye Opening</label>
        <select name="gcs_eye">
          <option value="1" {% if form.gcs_eye == '1' %}selected{% endif %}>1 — None</option>
          <option value="2" {% if form.gcs_eye == '2' %}selected{% endif %}>2 — To Pain</option>
          <option value="3" {% if form.gcs_eye == '3' %}selected{% endif %}>3 — To Voice</option>
          <option value="4" {% if form.gcs_eye == '4' %}selected{% endif %}>4 — Spontaneous</option>
        </select>
      </div>
      <div class="field"><label>Verbal Response</label>
        <select name="gcs_verbal">
          <option value="1" {% if form.gcs_verbal == '1' %}selected{% endif %}>1 — None</option>
          <option value="2" {% if form.gcs_verbal == '2' %}selected{% endif %}>2 — Sounds</option>
          <option value="3" {% if form.gcs_verbal == '3' %}selected{% endif %}>3 — Words</option>
          <option value="4" {% if form.gcs_verbal == '4' %}selected{% endif %}>4 — Confused</option>
          <option value="5" {% if form.gcs_verbal == '5' %}selected{% endif %}>5 — Oriented</option>
        </select>
      </div>
      <div class="field"><label>Motor Response</label>
        <select name="gcs_motor">
          <option value="1" {% if form.gcs_motor == '1' %}selected{% endif %}>1 — None</option>
          <option value="2" {% if form.gcs_motor == '2' %}selected{% endif %}>2 — Extension</option>
          <option value="3" {% if form.gcs_motor == '3' %}selected{% endif %}>3 — Flexion</option>
          <option value="4" {% if form.gcs_motor == '4' %}selected{% endif %}>4 — Withdrawal</option>
          <option value="5" {% if form.gcs_motor == '5' %}selected{% endif %}>5 — Localises Pain</option>
          <option value="6" {% if form.gcs_motor == '6' %}selected{% endif %}>6 — Obeys Commands</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gcs is defined %}
    <div class="result" id="gcs">
      <span class="val">{{ results.gcs }}</span><span class="unit">/ 15</span>
      <div class="interp {{ results.gcs_cls }}">{{ results.gcs_interp }}</div>
    </div>
    {% elif results.gcs_error is defined %}
    <div class="error">{{ results.gcs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CURB-65</h2>
    <div class="formula">Pneumonia severity: Confusion · Urea · RR · BP · Age≥65</div>
    <form method="POST" action="/#curb65">
      <input type="hidden" name="calc" value="curb65">
      <div class="field"><label>Confusion (new onset)</label>
        <select name="confusion">
          <option value="0" {% if form.confusion == '0' %}selected{% endif %}>No</option>
          <option value="1" {% if form.confusion == '1' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>BUN &gt; 19 mg/dL (Urea &gt; 7 mmol/L)</label>
        <select name="urea_high">
          <option value="0" {% if form.urea_high == '0' %}selected{% endif %}>No</option>
          <option value="1" {% if form.urea_high == '1' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <div class="field"><label>Respiratory Rate (breaths/min)</label>
        <input type="number" name="resp_rate" value="{{ form.resp_rate or '' }}" placeholder="20"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="curb_sbp" value="{{ form.curb_sbp or '' }}" placeholder="120"></div>
      <div class="field"><label>Diastolic BP (mmHg)</label>
        <input type="number" name="curb_dbp" value="{{ form.curb_dbp or '' }}" placeholder="80"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" name="curb_age" value="{{ form.curb_age or '' }}" placeholder="50"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.curb65 is defined %}
    <div class="result" id="curb65">
      <span class="val">{{ results.curb65 }}</span><span class="unit">/ 5</span>
      <div class="interp {{ results.curb65_cls }}">{{ results.curb65_interp }}</div>
    </div>
    {% elif results.curb65_error is defined %}
    <div class="error">{{ results.curb65_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Corrected Sodium</h2>
    <div class="formula">Na_corr = Na_measured + 1.6 × (Glucose − 100) / 100</div>
    <form method="POST" action="/#corrna">
      <input type="hidden" name="calc" value="corrna">
      <div class="field"><label>Measured Na⁺ (mEq/L)</label>
        <input type="number" name="measured_na" step="0.1" value="{{ form.measured_na or '' }}" placeholder="135"></div>
      <div class="field"><label>Serum Glucose (mg/dL)</label>
        <input type="number" name="glucose" value="{{ form.glucose or '' }}" placeholder="100"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.corrna is defined %}
    <div class="result" id="corrna">
      <span class="val">{{ results.corrna }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.corrna_cls }}">{{ results.corrna_interp }}</div>
    </div>
    {% elif results.corrna_error is defined %}
    <div class="error">{{ results.corrna_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Corrected Calcium</h2>
    <div class="formula">Ca_corr = Ca_total + 0.8 × (4.0 − Albumin)</div>
    <form method="POST" action="/#corrca">
      <input type="hidden" name="calc" value="corrca">
      <div class="field"><label>Total Calcium (mg/dL)</label>
        <input type="number" name="total_ca" step="0.1" value="{{ form.total_ca or '' }}" placeholder="9.0"></div>
      <div class="field"><label>Serum Albumin (g/dL)</label>
        <input type="number" name="albumin" step="0.1" value="{{ form.albumin or '' }}" placeholder="4.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.corrca is defined %}
    <div class="result" id="corrca">
      <span class="val">{{ results.corrca }}</span><span class="unit">mg/dL</span>
      <div class="interp {{ results.corrca_cls }}">{{ results.corrca_interp }}</div>
    </div>
    {% elif results.corrca_error is defined %}
    <div class="error">{{ results.corrca_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Serum Osmolality</h2>
    <div class="formula">Osm = 2 × Na⁺ + Glucose / 18 + BUN / 2.8</div>
    <form method="POST" action="/#osm">
      <input type="hidden" name="calc" value="osm">
      <div class="field"><label>Sodium Na⁺ (mEq/L)</label>
        <input type="number" name="osm_na" step="0.1" value="{{ form.osm_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Serum Glucose (mg/dL)</label>
        <input type="number" name="osm_glucose" value="{{ form.osm_glucose or '' }}" placeholder="90"></div>
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" name="osm_bun" step="0.1" value="{{ form.osm_bun or '' }}" placeholder="14"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.osm is defined %}
    <div class="result" id="osm">
      <span class="val">{{ results.osm }}</span><span class="unit">mOsm/kg</span>
      <div class="interp {{ results.osm_cls }}">{{ results.osm_interp }}</div>
    </div>
    {% elif results.osm_error is defined %}
    <div class="error">{{ results.osm_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>qSOFA</h2>
    <div class="formula">Sepsis screen: RR ≥ 22 · SBP ≤ 100 · Altered mentation</div>
    <form method="POST" action="/#qsofa">
      <input type="hidden" name="calc" value="qsofa">
      <div class="field"><label>Respiratory Rate (breaths/min)</label>
        <input type="number" name="qsofa_rr" value="{{ form.qsofa_rr or '' }}" placeholder="18"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="qsofa_sbp" value="{{ form.qsofa_sbp or '' }}" placeholder="120"></div>
      <div class="field"><label>Altered mentation (GCS &lt; 15)</label>
        <select name="qsofa_ams">
          <option value="0" {% if form.qsofa_ams == '0' %}selected{% endif %}>No</option>
          <option value="1" {% if form.qsofa_ams == '1' %}selected{% endif %}>Yes</option>
        </select>
      </div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.qsofa is defined %}
    <div class="result" id="qsofa">
      <span class="val">{{ results.qsofa }}</span><span class="unit">/ 3</span>
      <div class="interp {{ results.qsofa_cls }}">{{ results.qsofa_interp }}</div>
    </div>
    {% elif results.qsofa_error is defined %}
    <div class="error">{{ results.qsofa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Shock Index</h2>
    <div class="formula">SI = Heart Rate / Systolic BP</div>
    <form method="POST" action="/#si">
      <input type="hidden" name="calc" value="si">
      <div class="field"><label>Heart Rate (beats/min)</label>
        <input type="number" name="si_hr" value="{{ form.si_hr or '' }}" placeholder="80"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" name="si_sbp" value="{{ form.si_sbp or '' }}" placeholder="120"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.si is defined %}
    <div class="result" id="si">
      <span class="val">{{ results.si }}</span>
      <div class="interp {{ results.si_cls }}">{{ results.si_interp }}</div>
    </div>
    {% elif results.si_error is defined %}
    <div class="error">{{ results.si_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>A–a O₂ Gradient</h2>
    <div class="formula">A–a = FiO₂ × (Patm − 47) − PaCO₂ / 0.8 − PaO₂</div>
    <form method="POST" action="/#aa">
      <input type="hidden" name="calc" value="aa">
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" name="aa_pao2" step="0.1" value="{{ form.aa_pao2 or '' }}" placeholder="90"></div>
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" name="aa_paco2" step="0.1" value="{{ form.aa_paco2 or '' }}" placeholder="40"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" name="aa_fio2" step="0.01" value="{{ form.aa_fio2 or '' }}" placeholder="0.21"></div>
      <div class="field"><label>Atmospheric pressure (mmHg)</label>
        <input type="number" name="aa_patm" value="{{ form.aa_patm or '' }}" placeholder="760"></div>
      <div class="field"><label>Age (years, for expected normal)</label>
        <input type="number" name="aa_age" value="{{ form.aa_age or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aa is defined %}
    <div class="result" id="aa">
      <span class="val">{{ results.aa }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.aa_cls }}">{{ results.aa_interp }}</div>
    </div>
    {% elif results.aa_error is defined %}
    <div class="error">{{ results.aa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Winter's Formula</h2>
    <div class="formula">Expected PaCO₂ = 1.5 × HCO₃ + 8 (± 2)</div>
    <form method="POST" action="/#wf">
      <input type="hidden" name="calc" value="wf">
      <div class="field"><label>HCO₃ (mEq/L)</label>
        <input type="number" name="wf_hco3" step="0.1" value="{{ form.wf_hco3 or '' }}" placeholder="12"></div>
      <div class="field"><label>Measured PaCO₂ (mmHg, optional)</label>
        <input type="number" name="wf_paco2" step="0.1" value="{{ form.wf_paco2 or '' }}" placeholder="26"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wf is defined %}
    <div class="result" id="wf">
      <span class="val">{{ results.wf }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.wf_cls }}">{{ results.wf_interp }}</div>
    </div>
    {% elif results.wf_error is defined %}
    <div class="error">{{ results.wf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Delta–Delta Ratio</h2>
    <div class="formula">Δ/Δ = (AG − 12) / (24 − HCO₃)</div>
    <form method="POST" action="/#dr">
      <input type="hidden" name="calc" value="dr">
      <div class="field"><label>Na⁺ (mEq/L)</label>
        <input type="number" name="dr_na" step="0.1" value="{{ form.dr_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Cl⁻ (mEq/L)</label>
        <input type="number" name="dr_cl" step="0.1" value="{{ form.dr_cl or '' }}" placeholder="100"></div>
      <div class="field"><label>HCO₃ (mEq/L)</label>
        <input type="number" name="dr_hco3" step="0.1" value="{{ form.dr_hco3 or '' }}" placeholder="12"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dr is defined %}
    <div class="result" id="dr">
      <span class="val">{{ results.dr }}</span>
      <div class="interp {{ results.dr_cls }}">{{ results.dr_interp }}</div>
    </div>
    {% elif results.dr_error is defined %}
    <div class="error">{{ results.dr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Free Water Deficit</h2>
    <div class="formula">FWD = TBW × (Na⁺ / 140 − 1)</div>
    <form method="POST" action="/#fwd">
      <input type="hidden" name="calc" value="fwd">
      <div class="field"><label>Na⁺ (mEq/L)</label>
        <input type="number" name="fwd_na" step="0.1" value="{{ form.fwd_na or '' }}" placeholder="160"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="fwd_weight" step="0.1" value="{{ form.fwd_weight or '' }}" placeholder="70"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" name="fwd_age" value="{{ form.fwd_age or '' }}" placeholder="40"></div>
      <div class="field"><label>Sex</label>
        <select name="fwd_sex">
          <option value="male" {% if form.fwd_sex != 'female' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.fwd_sex == 'female' %}selected{% endif %}>Female</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fwd is defined %}
    <div class="result" id="fwd">
      <span class="val">{{ results.fwd }} L</span>
      <div class="interp {{ results.fwd_cls }}">{{ results.fwd_interp }}</div>
    </div>
    {% elif results.fwd_error is defined %}
    <div class="error">{{ results.fwd_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Ideal Body Weight &amp; Tidal Volume</h2>
    <div class="formula">IBW = 50 (♂) / 45.5 (♀) + 0.91 × (height − 152.4); VT = 6 mL/kg IBW</div>
    <form method="POST" action="/#ibw">
      <input type="hidden" name="calc" value="ibw">
      <div class="field"><label>Height (cm)</label>
        <input type="number" name="ibw_height" step="0.1" value="{{ form.ibw_height or '' }}" placeholder="175"></div>
      <div class="field"><label>Sex</label>
        <select name="ibw_sex">
          <option value="male" {% if form.ibw_sex != 'female' %}selected{% endif %}>Male</option>
          <option value="female" {% if form.ibw_sex == 'female' %}selected{% endif %}>Female</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ibw is defined %}
    <div class="result" id="ibw">
      <span class="val">{{ results.ibw }} kg</span>
      <div class="interp {{ results.ibw_cls }}">{{ results.ibw_interp }}</div>
    </div>
    {% elif results.ibw_error is defined %}
    <div class="error">{{ results.ibw_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Rapid Shallow Breathing Index</h2>
    <div class="formula">RSBI = RR / VT (L) — Yang–Tobin weaning predictor</div>
    <form method="POST" action="/#rsbi">
      <input type="hidden" name="calc" value="rsbi">
      <div class="field"><label>Respiratory rate (/min)</label>
        <input type="number" name="rsbi_rr" step="1" value="{{ form.rsbi_rr or '' }}" placeholder="25"></div>
      <div class="field"><label>Tidal volume (mL)</label>
        <input type="number" name="rsbi_vt" step="1" value="{{ form.rsbi_vt or '' }}" placeholder="500"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rsbi is defined %}
    <div class="result" id="rsbi">
      <span class="val">{{ results.rsbi }} breaths/min/L</span>
      <div class="interp {{ results.rsbi_cls }}">{{ results.rsbi_interp }}</div>
    </div>
    {% elif results.rsbi_error is defined %}
    <div class="error">{{ results.rsbi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygenation Index</h2>
    <div class="formula">OI = FiO2 × mean airway pressure × 100 / PaO2</div>
    <form method="POST" action="/#oi">
      <input type="hidden" name="calc" value="oi">
      <div class="field"><label>FiO2 (0–1)</label>
        <input type="number" name="oi_fio2" step="0.01" value="{{ form.oi_fio2 or '' }}" placeholder="0.6"></div>
      <div class="field"><label>Mean airway pressure (cmH2O)</label>
        <input type="number" name="oi_paw" step="0.1" value="{{ form.oi_paw or '' }}" placeholder="15"></div>
      <div class="field"><label>PaO2 (mmHg)</label>
        <input type="number" name="oi_pao2" step="1" value="{{ form.oi_pao2 or '' }}" placeholder="90"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.oi is defined %}
    <div class="result" id="oi">
      <span class="val">{{ results.oi }}</span>
      <div class="interp {{ results.oi_cls }}">{{ results.oi_interp }}</div>
    </div>
    {% elif results.oi_error is defined %}
    <div class="error">{{ results.oi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Driving Pressure</h2>
    <div class="formula">ΔP = Plateau pressure − PEEP</div>
    <form method="POST" action="/#dp">
      <input type="hidden" name="calc" value="dp">
      <div class="field"><label>Plateau pressure (cmH2O)</label>
        <input type="number" name="dp_pplat" step="0.1" value="{{ form.dp_pplat or '' }}" placeholder="25"></div>
      <div class="field"><label>PEEP (cmH2O)</label>
        <input type="number" name="dp_peep" step="0.1" value="{{ form.dp_peep or '' }}" placeholder="10"></div>
      <div class="field"><label>Tidal volume (mL, optional — for static compliance)</label>
        <input type="number" name="dp_vt" step="1" value="{{ form.dp_vt or '' }}" placeholder="420"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dp is defined %}
    <div class="result" id="dp">
      <span class="val">{{ results.dp }} cmH2O</span>
      <div class="interp {{ results.dp_cls }}">{{ results.dp_interp }}</div>
      {% if results.dp_crs is defined %}<div class="interp">Static compliance (VT / ΔP): {{ results.dp_crs }} mL/cmH2O</div>{% endif %}
    </div>
    {% elif results.dp_error is defined %}
    <div class="error">{{ results.dp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ROX Index</h2>
    <div class="formula">ROX = (SpO2 / FiO2) / Respiratory rate</div>
    <form method="POST" action="/#rox">
      <input type="hidden" name="calc" value="rox">
      <div class="field"><label>SpO2 (%)</label>
        <input type="number" name="rox_spo2" step="1" value="{{ form.rox_spo2 or '' }}" placeholder="95"></div>
      <div class="field"><label>FiO2 (0–1)</label>
        <input type="number" name="rox_fio2" step="0.01" value="{{ form.rox_fio2 or '' }}" placeholder="0.5"></div>
      <div class="field"><label>Respiratory rate (/min)</label>
        <input type="number" name="rox_rr" step="1" value="{{ form.rox_rr or '' }}" placeholder="20"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rox is defined %}
    <div class="result" id="rox">
      <span class="val">{{ results.rox }}</span>
      <div class="interp {{ results.rox_cls }}">{{ results.rox_interp }}</div>
    </div>
    {% elif results.rox_error is defined %}
    <div class="error">{{ results.rox_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>QTc (Bazett)</h2>
    <div class="formula">QTc = QT / √(RR), RR = 60 / HR (s)</div>
    <form method="POST" action="/#qtc">
      <input type="hidden" name="calc" value="qtc">
      <div class="field"><label>QT interval (ms)</label>
        <input type="number" name="qtc_qt" step="1" value="{{ form.qtc_qt or '' }}" placeholder="400"></div>
      <div class="field"><label>Heart rate (/min)</label>
        <input type="number" name="qtc_hr" step="1" value="{{ form.qtc_hr or '' }}" placeholder="75"></div>
      <div class="field"><label>Sex (M/F)</label>
        <input type="text" name="qtc_sex" value="{{ form.qtc_sex or '' }}" placeholder="M"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.qtc is defined %}
    <div class="result" id="qtc">
      <span class="val">{{ results.qtc }}</span><span class="unit">ms</span>
      <div class="interp {{ results.qtc_cls }}">{{ results.qtc_interp }}</div>
    </div>
    {% elif results.qtc_error is defined %}
    <div class="error">{{ results.qtc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Osmolal Gap</h2>
    <div class="formula">OG = Measured Osm − (2 × Na⁺ + Glucose / 18 + BUN / 2.8)</div>
    <form method="POST" action="/#og">
      <input type="hidden" name="calc" value="og">
      <div class="field"><label>Measured osmolality (mOsm/kg)</label>
        <input type="number" name="og_meas" step="0.1" value="{{ form.og_meas or '' }}" placeholder="295"></div>
      <div class="field"><label>Na⁺ (mEq/L)</label>
        <input type="number" name="og_na" step="0.1" value="{{ form.og_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" name="og_glucose" step="0.1" value="{{ form.og_glucose or '' }}" placeholder="90"></div>
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" name="og_bun" step="0.1" value="{{ form.og_bun or '' }}" placeholder="14"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.og is defined %}
    <div class="result" id="og">
      <span class="val">{{ results.og }}</span><span class="unit">mOsm/kg</span>
      <div class="interp {{ results.og_cls }}">{{ results.og_interp }}</div>
    </div>
    {% elif results.og_error is defined %}
    <div class="error">{{ results.og_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Albumin-Corrected Anion Gap</h2>
    <div class="formula">cAG = Na⁺ − (Cl⁻ + HCO₃⁻) + 2.5 × (4.0 − Albumin)</div>
    <form method="POST" action="/#cag">
      <input type="hidden" name="calc" value="cag">
      <div class="field"><label>Na⁺ (mEq/L)</label>
        <input type="number" name="cag_na" step="0.1" value="{{ form.cag_na or '' }}" placeholder="140"></div>
      <div class="field"><label>Cl⁻ (mEq/L)</label>
        <input type="number" name="cag_cl" step="0.1" value="{{ form.cag_cl or '' }}" placeholder="104"></div>
      <div class="field"><label>HCO₃⁻ (mEq/L)</label>
        <input type="number" name="cag_hco3" step="0.1" value="{{ form.cag_hco3 or '' }}" placeholder="24"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" name="cag_alb" step="0.1" value="{{ form.cag_alb or '' }}" placeholder="4.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cag is defined %}
    <div class="result" id="cag">
      <span class="val">{{ results.cag }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.cag_cls }}">{{ results.cag_interp }}</div>
    </div>
    {% elif results.cag_error is defined %}
    <div class="error">{{ results.cag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Parkland Burn Resuscitation</h2>
    <div class="formula">24 h RL = 4 mL × Weight (kg) × %TBSA — ½ in first 8 h</div>
    <form method="POST" action="/#pk">
      <input type="hidden" name="calc" value="pk">
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="pk_wt" step="0.1" value="{{ form.pk_wt or '' }}" placeholder="70"></div>
      <div class="field"><label>Burn TBSA (%, partial + full thickness)</label>
        <input type="number" name="pk_tbsa" step="0.1" value="{{ form.pk_tbsa or '' }}" placeholder="30"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pk is defined %}
    <div class="result" id="pk">
      <span class="val">{{ results.pk }}</span><span class="unit">mL / 24 h</span>
      <div class="interp {{ results.pk_cls }}">{{ results.pk_interp }}</div>
    </div>
    {% elif results.pk_error is defined %}
    <div class="error">{{ results.pk_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Body Surface Area</h2>
    <div class="formula">BSA = √(Height (cm) × Weight (kg) / 3600) — Mosteller</div>
    <form method="POST" action="/#bsa">
      <input type="hidden" name="calc" value="bsa">
      <div class="field"><label>Height (cm)</label>
        <input type="number" name="bsa_ht" step="0.1" value="{{ form.bsa_ht or '' }}" placeholder="175"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" name="bsa_wt" step="0.1" value="{{ form.bsa_wt or '' }}" placeholder="70"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bsa is defined %}
    <div class="result" id="bsa">
      <span class="val">{{ results.bsa }}</span><span class="unit">m²</span>
      <div class="interp {{ results.bsa_cls }}">{{ results.bsa_interp }}</div>
    </div>
    {% elif results.bsa_error is defined %}
    <div class="error">{{ results.bsa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>eGFR (CKD-EPI 2021)</h2>
    <div class="formula">142 × min(Scr/κ,1)^α × max(Scr/κ,1)^−1.2 × 0.9938^Age × 1.012 [F] — race-free</div>
    <form method="POST" action="/#egfr">
      <input type="hidden" name="calc" value="egfr">
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" name="egfr_cr" step="0.01" value="{{ form.egfr_cr or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" name="egfr_age" step="1" value="{{ form.egfr_age or '' }}" placeholder="50"></div>
      <div class="field"><label>Sex</label>
        <select name="egfr_sex">
          <option value="M" {% if form.egfr_sex != 'F' %}selected{% endif %}>Male</option>
          <option value="F" {% if form.egfr_sex == 'F' %}selected{% endif %}>Female</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.egfr is defined %}
    <div class="result" id="egfr">
      <span class="val">{{ results.egfr }}</span><span class="unit">mL/min/1.73 m²</span>
      <div class="interp {{ results.egfr_cls }}">{{ results.egfr_interp }}</div>
    </div>
    {% elif results.egfr_error is defined %}
    <div class="error">{{ results.egfr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Wells Score (PE)</h2>
    <div class="formula">DVT signs 3 · PE most likely 3 · HR&gt;100 1.5 · Immobilisation/surgery 1.5 · Prior VTE 1.5 · Haemoptysis 1 · Malignancy 1</div>
    <form method="POST" action="/#wells">
      <input type="hidden" name="calc" value="wells">
      <div class="field"><label>Clinical signs of DVT</label>
        <select name="wells_dvt">
          <option value="0" {% if form.wells_dvt != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.wells_dvt == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>PE is the most likely diagnosis</label>
        <select name="wells_likely">
          <option value="0" {% if form.wells_likely != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.wells_likely == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Heart rate (beats/min)</label>
        <input type="number" name="wells_hr" value="{{ form.wells_hr or '' }}" placeholder="90"></div>
      <div class="field"><label>Immobilisation ≥ 3 d or surgery in past 4 wk</label>
        <select name="wells_immob">
          <option value="0" {% if form.wells_immob != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.wells_immob == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Previous DVT/PE</label>
        <select name="wells_prior">
          <option value="0" {% if form.wells_prior != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.wells_prior == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Haemoptysis</label>
        <select name="wells_haem">
          <option value="0" {% if form.wells_haem != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.wells_haem == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Active malignancy</label>
        <select name="wells_malig">
          <option value="0" {% if form.wells_malig != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.wells_malig == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wells is defined %}
    <div class="result" id="wells">
      <span class="val">{{ results.wells }}</span><span class="unit">/ 12.5</span>
      <div class="interp {{ results.wells_cls }}">{{ results.wells_interp }}</div>
    </div>
    {% elif results.wells_error is defined %}
    <div class="error">{{ results.wells_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CHA₂DS₂-VASc (AF stroke risk)</h2>
    <div class="formula">CHF 1 · HTN 1 · Age ≥75 2 (65–74 1) · DM 1 · Stroke/TIA 2 · Vascular 1 · Female 1</div>
    <form method="POST" action="/#chads">
      <input type="hidden" name="calc" value="chads">
      <div class="field"><label>Congestive heart failure / LV dysfunction</label>
        <select name="chads_chf">
          <option value="0" {% if form.chads_chf != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.chads_chf == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Hypertension</label>
        <select name="chads_htn">
          <option value="0" {% if form.chads_htn != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.chads_htn == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" name="chads_age" value="{{ form.chads_age or '' }}" placeholder="70"></div>
      <div class="field"><label>Diabetes mellitus</label>
        <select name="chads_dm">
          <option value="0" {% if form.chads_dm != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.chads_dm == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Prior stroke / TIA / thromboembolism</label>
        <select name="chads_stroke">
          <option value="0" {% if form.chads_stroke != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.chads_stroke == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Vascular disease (MI, PAD, aortic plaque)</label>
        <select name="chads_vasc">
          <option value="0" {% if form.chads_vasc != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.chads_vasc == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Sex</label>
        <select name="chads_sex">
          <option value="M" {% if form.chads_sex != 'F' %}selected{% endif %}>Male</option>
          <option value="F" {% if form.chads_sex == 'F' %}selected{% endif %}>Female</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.chads is defined %}
    <div class="result" id="chads">
      <span class="val">{{ results.chads }}</span><span class="unit">/ 9</span>
      <div class="interp {{ results.chads_cls }}">{{ results.chads_interp }}</div>
    </div>
    {% elif results.chads_error is defined %}
    <div class="error">{{ results.chads_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>HAS-BLED (bleeding risk on anticoagulation)</h2>
    <div class="formula">HTN · Renal · Liver · Stroke · Bleeding · Labile INR · Elderly &gt; 65 · Drugs · Alcohol — 1 each</div>
    <form method="POST" action="/#hasbled">
      <input type="hidden" name="calc" value="hasbled">
      <div class="field"><label>Uncontrolled hypertension (SBP > 160)</label>
        <select name="hb_htn">
          <option value="0" {% if form.hb_htn != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_htn == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Abnormal renal function (dialysis, transplant, Cr ≥ 2.26 mg/dL)</label>
        <select name="hb_renal">
          <option value="0" {% if form.hb_renal != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_renal == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Abnormal liver function (cirrhosis, bilirubin > 2× / AST/ALT > 3× ULN)</label>
        <select name="hb_liver">
          <option value="0" {% if form.hb_liver != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_liver == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Prior stroke</label>
        <select name="hb_stroke">
          <option value="0" {% if form.hb_stroke != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_stroke == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Major bleeding history or predisposition</label>
        <select name="hb_bleed">
          <option value="0" {% if form.hb_bleed != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_bleed == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Labile INR (TTR < 60%)</label>
        <select name="hb_inr">
          <option value="0" {% if form.hb_inr != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_inr == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" name="hb_age" value="{{ form.hb_age or '' }}" placeholder="70"></div>
      <div class="field"><label>Antiplatelet / NSAID use</label>
        <select name="hb_drugs">
          <option value="0" {% if form.hb_drugs != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_drugs == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <div class="field"><label>Alcohol ≥ 8 drinks/week</label>
        <select name="hb_alcohol">
          <option value="0" {% if form.hb_alcohol != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.hb_alcohol == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hasbled is defined %}
    <div class="result" id="hasbled">
      <span class="val">{{ results.hasbled }}</span><span class="unit">/ 9</span>
      <div class="interp {{ results.hasbled_cls }}">{{ results.hasbled_interp }}</div>
    </div>
    {% elif results.hasbled_error is defined %}
    <div class="error">{{ results.hasbled_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>MELD-Na (end-stage liver disease)</h2>
    <div class="formula">MELD = 9.57 ln Cr + 3.78 ln Bili + 11.2 ln INR + 6.43; if &gt; 11: + 1.32(137 − Na) − 0.033·MELD(137 − Na)</div>
    <form method="POST" action="/#meld">
      <input type="hidden" name="calc" value="meld">
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" step="any" name="meld_cr" value="{{ form.meld_cr or '' }}" placeholder="1.2"></div>
      <div class="field"><label>Total bilirubin (mg/dL)</label>
        <input type="number" step="any" name="meld_bili" value="{{ form.meld_bili or '' }}" placeholder="2.0"></div>
      <div class="field"><label>INR</label>
        <input type="number" step="any" name="meld_inr" value="{{ form.meld_inr or '' }}" placeholder="1.5"></div>
      <div class="field"><label>Sodium (mEq/L)</label>
        <input type="number" step="any" name="meld_na" value="{{ form.meld_na or '' }}" placeholder="135"></div>
      <div class="field"><label>Dialysis ≥ 2×/week or CVVHD in past week</label>
        <select name="meld_dial">
          <option value="0" {% if form.meld_dial != '1' %}selected{% endif %}>No</option>
          <option value="1" {% if form.meld_dial == '1' %}selected{% endif %}>Yes</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.meld is defined %}
    <div class="result" id="meld">
      <span class="val">{{ results.meld }}</span><span class="unit">/ 40</span>
      <div class="interp {{ results.meld_cls }}">{{ results.meld_interp }}</div>
    </div>
    {% elif results.meld_error is defined %}
    <div class="error">{{ results.meld_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Child-Pugh (cirrhosis severity)</h2>
    <div class="formula">Bilirubin + Albumin + INR + Ascites + Encephalopathy (1–3 each); A 5–6 · B 7–9 · C 10–15</div>
    <form method="POST" action="/#cp">
      <input type="hidden" name="calc" value="cp">
      <div class="field"><label>Total bilirubin (mg/dL)</label>
        <input type="number" step="any" name="cp_bili" value="{{ form.cp_bili or '' }}" placeholder="1.5"></div>
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" step="any" name="cp_alb" value="{{ form.cp_alb or '' }}" placeholder="3.2"></div>
      <div class="field"><label>INR</label>
        <input type="number" step="any" name="cp_inr" value="{{ form.cp_inr or '' }}" placeholder="1.4"></div>
      <div class="field"><label>Ascites</label>
        <select name="cp_asc">
          <option value="1" {% if form.cp_asc not in ('2','3') %}selected{% endif %}>None</option>
          <option value="2" {% if form.cp_asc == '2' %}selected{% endif %}>Mild</option>
          <option value="3" {% if form.cp_asc == '3' %}selected{% endif %}>Moderate–severe</option>
        </select></div>
      <div class="field"><label>Hepatic encephalopathy</label>
        <select name="cp_enc">
          <option value="1" {% if form.cp_enc not in ('2','3') %}selected{% endif %}>None</option>
          <option value="2" {% if form.cp_enc == '2' %}selected{% endif %}>Grade 1–2</option>
          <option value="3" {% if form.cp_enc == '3' %}selected{% endif %}>Grade 3–4</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cp is defined %}
    <div class="result" id="cp">
      <span class="val">{{ results.cp }}</span><span class="unit">/ 15</span>
      <div class="interp {{ results.cp_cls }}">{{ results.cp_interp }}</div>
    </div>
    {% elif results.cp_error is defined %}
    <div class="error">{{ results.cp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>FENa (fractional excretion of sodium)</h2>
    <div class="formula">FENa = (U_Na × P_Cr) / (P_Na × U_Cr) × 100</div>
    <form method="POST" action="/#fena">
      <input type="hidden" name="calc" value="fena">
      <div class="field"><label>Urine Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="fena_una" value="{{ form.fena_una or '' }}" placeholder="20"></div>
      <div class="field"><label>Plasma Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="fena_pna" value="{{ form.fena_pna or '' }}" placeholder="140"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label>
        <input type="number" step="any" name="fena_ucr" value="{{ form.fena_ucr or '' }}" placeholder="100"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label>
        <input type="number" step="any" name="fena_pcr" value="{{ form.fena_pcr or '' }}" placeholder="2.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fena is defined %}
    <div class="result" id="fena">
      <span class="val">{{ results.fena }}</span><span class="unit">%</span>
      <div class="interp {{ results.fena_cls }}">{{ results.fena_interp }}</div>
    </div>
    {% elif results.fena_error is defined %}
    <div class="error">{{ results.fena_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>FEUrea (fractional excretion of urea)</h2>
    <div class="formula">FEUrea = (U_urea × P_Cr) / (P_urea × U_Cr) × 100</div>
    <form method="POST" action="/#feu">
      <input type="hidden" name="calc" value="feurea">
      <div class="field"><label>Urine urea nitrogen (mg/dL)</label>
        <input type="number" step="any" name="feu_uu" value="{{ form.feu_uu or '' }}" placeholder="300"></div>
      <div class="field"><label>Plasma BUN (mg/dL)</label>
        <input type="number" step="any" name="feu_pu" value="{{ form.feu_pu or '' }}" placeholder="40"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label>
        <input type="number" step="any" name="feu_ucr" value="{{ form.feu_ucr or '' }}" placeholder="100"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label>
        <input type="number" step="any" name="feu_pcr" value="{{ form.feu_pcr or '' }}" placeholder="2.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.feu is defined %}
    <div class="result" id="feu">
      <span class="val">{{ results.feu }}</span><span class="unit">%</span>
      <div class="interp {{ results.feu_cls }}">{{ results.feu_interp }}</div>
    </div>
    {% elif results.feu_error is defined %}
    <div class="error">{{ results.feu_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine anion gap</h2>
    <div class="formula">UAG = U_Na + U_K − U_Cl</div>
    <form method="POST" action="/#uag">
      <input type="hidden" name="calc" value="uag">
      <div class="field"><label>Urine Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="uag_na" value="{{ form.uag_na or '' }}" placeholder="40"></div>
      <div class="field"><label>Urine K⁺ (mEq/L)</label>
        <input type="number" step="any" name="uag_k" value="{{ form.uag_k or '' }}" placeholder="20"></div>
      <div class="field"><label>Urine Cl⁻ (mEq/L)</label>
        <input type="number" step="any" name="uag_cl" value="{{ form.uag_cl or '' }}" placeholder="100"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.uag is defined %}
    <div class="result" id="uag">
      <span class="val">{{ results.uag }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.uag_cls }}">{{ results.uag_interp }}</div>
    </div>
    {% elif results.uag_error is defined %}
    <div class="error">{{ results.uag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Light's criteria (pleural effusion)</h2>
    <div class="formula">Exudate if P/S protein &gt; 0.5 or P/S LDH &gt; 0.6 or pleural LDH &gt; ⅔ × ULN</div>
    <form method="POST" action="/#lc">
      <input type="hidden" name="calc" value="lights">
      <div class="field"><label>Pleural protein (g/dL)</label>
        <input type="number" step="any" name="lc_pp" value="{{ form.lc_pp or '' }}" placeholder="4.0"></div>
      <div class="field"><label>Serum protein (g/dL)</label>
        <input type="number" step="any" name="lc_sp" value="{{ form.lc_sp or '' }}" placeholder="7.0"></div>
      <div class="field"><label>Pleural LDH (U/L)</label>
        <input type="number" step="any" name="lc_pl" value="{{ form.lc_pl or '' }}" placeholder="100"></div>
      <div class="field"><label>Serum LDH (U/L)</label>
        <input type="number" step="any" name="lc_sl" value="{{ form.lc_sl or '' }}" placeholder="200"></div>
      <div class="field"><label>Serum LDH upper limit of normal (U/L)</label>
        <input type="number" step="any" name="lc_uln" value="{{ form.lc_uln or '' }}" placeholder="222"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lc is defined %}
    <div class="result" id="lc">
      <span class="val">{{ results.lc }}</span>
      <div class="interp {{ results.lc_cls }}">{{ results.lc_interp }}</div>
    </div>
    {% elif results.lc_error is defined %}
    <div class="error">{{ results.lc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Serum–ascites albumin gradient (SAAG)</h2>
    <div class="formula">SAAG = serum albumin − ascitic albumin</div>
    <form method="POST" action="/#saag">
      <input type="hidden" name="calc" value="saag">
      <div class="field"><label>Serum albumin (g/dL)</label>
        <input type="number" step="any" name="saag_s" value="{{ form.saag_s or '' }}" placeholder="3.0"></div>
      <div class="field"><label>Ascitic fluid albumin (g/dL)</label>
        <input type="number" step="any" name="saag_a" value="{{ form.saag_a or '' }}" placeholder="1.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.saag is defined %}
    <div class="result" id="saag">
      <span class="val">{{ results.saag }}</span><span class="unit">g/dL</span>
      <div class="interp {{ results.saag_cls }}">{{ results.saag_interp }}</div>
    </div>
    {% elif results.saag_error is defined %}
    <div class="error">{{ results.saag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Transtubular potassium gradient (TTKG)</h2>
    <div class="formula">TTKG = (U_K × P_osm) / (P_K × U_osm)</div>
    <form method="POST" action="/#ttkg">
      <input type="hidden" name="calc" value="ttkg">
      <div class="field"><label>Urine K⁺ (mEq/L)</label>
        <input type="number" step="any" name="tt_uk" value="{{ form.tt_uk or '' }}" placeholder="40"></div>
      <div class="field"><label>Plasma K⁺ (mEq/L)</label>
        <input type="number" step="any" name="tt_pk" value="{{ form.tt_pk or '' }}" placeholder="3.0"></div>
      <div class="field"><label>Urine osmolality (mOsm/kg)</label>
        <input type="number" step="any" name="tt_uo" value="{{ form.tt_uo or '' }}" placeholder="580"></div>
      <div class="field"><label>Plasma osmolality (mOsm/kg)</label>
        <input type="number" step="any" name="tt_po" value="{{ form.tt_po or '' }}" placeholder="290"></div>
      <div class="field"><label>Serum K⁺ state</label>
        <select name="tt_state">
          <option value="low" {% if form.tt_state != 'high' %}selected{% endif %}>Hypokalaemia</option>
          <option value="high" {% if form.tt_state == 'high' %}selected{% endif %}>Hyperkalaemia</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ttkg is defined %}
    <div class="result" id="ttkg">
      <span class="val">{{ results.ttkg }}</span>
      <div class="interp {{ results.ttkg_cls }}">{{ results.ttkg_interp }}</div>
    </div>
    {% elif results.ttkg_error is defined %}
    <div class="error">{{ results.ttkg_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Adrogue–Madias sodium change</h2>
    <div class="formula">ΔNa per 1 L = (inf Na + inf K − serum Na) / (TBW + 1)</div>
    <form method="POST" action="/#am">
      <input type="hidden" name="calc" value="am">
      <div class="field"><label>Infusate</label>
        <select name="am_inf">
          {% for val, lab in [('513','3% saline (Na 513)'),('154','0.9% saline (Na 154)'),('130','Ringer’s lactate (Na 130, K 4)'),('77','0.45% saline (Na 77)'),('0','5% dextrose (Na 0)')] %}
          <option value="{{ val }}" {% if form.am_inf == val %}selected{% endif %}>{{ lab }}</option>
          {% endfor %}
        </select></div>
      <div class="field"><label>Serum Na⁺ (mEq/L)</label>
        <input type="number" step="any" name="am_na" value="{{ form.am_na or '' }}" placeholder="120"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="am_wt" value="{{ form.am_wt or '' }}" placeholder="70"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="am_age" value="{{ form.am_age or '' }}" placeholder="40"></div>
      <div class="field"><label>Sex</label>
        <select name="am_sex">
          <option value="M" {% if form.am_sex != 'F' %}selected{% endif %}>Male</option>
          <option value="F" {% if form.am_sex == 'F' %}selected{% endif %}>Female</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.am is defined %}
    <div class="result" id="am">
      <span class="val">{{ results.am }}</span><span class="unit">mEq/L per L</span>
      <div class="interp {{ results.am_cls }}">{{ results.am_interp }}</div>
    </div>
    {% elif results.am_error is defined %}
    <div class="error">{{ results.am_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>QTc Fridericia</h2>
    <div class="formula">QTcF = QT / ∛(60 / HR)</div>
    <form method="POST" action="/#qtcf">
      <input type="hidden" name="calc" value="qtcf">
      <div class="field"><label>QT interval (ms)</label>
        <input type="number" step="any" name="qtcf_qt" value="{{ form.qtcf_qt or '' }}" placeholder="360"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" step="any" name="qtcf_hr" value="{{ form.qtcf_hr or '' }}" placeholder="100"></div>
      <div class="field"><label>Sex</label>
        <select name="qtcf_sex">
          <option value="M" {% if form.qtcf_sex != 'F' %}selected{% endif %}>Male</option>
          <option value="F" {% if form.qtcf_sex == 'F' %}selected{% endif %}>Female</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.qtcf is defined %}
    <div class="result" id="qtcf">
      <span class="val">{{ results.qtcf }}</span><span class="unit">ms</span>
      <div class="interp {{ results.qtcf_cls }}">{{ results.qtcf_interp }}</div>
    </div>
    {% elif results.qtcf_error is defined %}
    <div class="error">{{ results.qtcf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Dead space fraction (Vd/Vt)</h2>
    <div class="formula">Vd/Vt = (PaCO₂ − PeCO₂) / PaCO₂ (Bohr–Enghoff)</div>
    <form method="POST" action="/#vdvt">
      <input type="hidden" name="calc" value="vdvt">
      <div class="field"><label>PaCO₂ (mmHg)</label>
        <input type="number" step="any" name="vd_pa" value="{{ form.vd_pa or '' }}" placeholder="40"></div>
      <div class="field"><label>Mixed expired CO₂ PeCO₂ (mmHg)</label>
        <input type="number" step="any" name="vd_pe" value="{{ form.vd_pe or '' }}" placeholder="28"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vdvt is defined %}
    <div class="result" id="vdvt">
      <span class="val">{{ results.vdvt }}</span><span class="unit">fraction</span>
      <div class="interp {{ results.vdvt_cls }}">{{ results.vdvt_interp }}</div>
    </div>
    {% elif results.vdvt_error is defined %}
    <div class="error">{{ results.vdvt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>PERC rule (PE rule-out)</h2>
    <div class="formula">Use only if pre-test probability &lt; 15 %; 0 / 8 criteria → no D-dimer needed</div>
    <form method="POST" action="/#perc">
      <input type="hidden" name="calc" value="perc">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="perc_age" value="{{ form.perc_age or '' }}" placeholder="35"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" step="any" name="perc_hr" value="{{ form.perc_hr or '' }}" placeholder="80"></div>
      <div class="field"><label>SpO₂ on room air (%)</label>
        <input type="number" step="any" name="perc_spo2" value="{{ form.perc_spo2 or '' }}" placeholder="98"></div>
      {% for key, label in [('perc_leg', 'Unilateral leg swelling'), ('perc_haem', 'Haemoptysis'), ('perc_surg', 'Surgery / trauma ≤ 4 weeks'), ('perc_vte', 'Prior PE or DVT'), ('perc_horm', 'Oestrogen / hormone use')] %}
      <div class="field"><label><input type="checkbox" name="{{ key }}" value="1" {% if form.get(key) %}checked{% endif %}> {{ label }}</label></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.perc is defined %}
    <div class="result" id="perc">
      <span class="val">{{ results.perc }}</span><span class="unit">/ 8 criteria</span>
      <div class="interp {{ results.perc_cls }}">{{ results.perc_interp }}</div>
    </div>
    {% elif results.perc_error is defined %}
    <div class="error">{{ results.perc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Bicarbonate deficit</h2>
    <div class="formula">HCO₃⁻ deficit = 0.5 × weight × (target HCO₃⁻ − measured HCO₃⁻)</div>
    <form method="POST" action="/#bd">
      <input type="hidden" name="calc" value="bd">
      <div class="field"><label>Measured HCO₃⁻ (mEq/L)</label>
        <input type="number" step="any" name="bd_hco3" value="{{ form.bd_hco3 or '' }}" placeholder="10"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="bd_wt" value="{{ form.bd_wt or '' }}" placeholder="70"></div>
      <div class="field"><label>Target HCO₃⁻ (mEq/L)</label>
        <input type="number" step="any" name="bd_target" value="{{ form.bd_target or '' }}" placeholder="24"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bd is defined %}
    <div class="result" id="bd">
      <span class="val">{{ results.bd }}</span><span class="unit">mEq</span>
      <div class="interp {{ results.bd_cls }}">{{ results.bd_interp }}</div>
    </div>
    {% elif results.bd_error is defined %}
    <div class="error">{{ results.bd_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Static compliance</h2>
    <div class="formula">Cstat = Vt / (Pplat − PEEP)</div>
    <form method="POST" action="/#cs">
      <input type="hidden" name="calc" value="cs">
      <div class="field"><label>Tidal volume (mL)</label>
        <input type="number" step="any" name="cs_vt" value="{{ form.cs_vt or '' }}" placeholder="500"></div>
      <div class="field"><label>Plateau pressure (cmH₂O)</label>
        <input type="number" step="any" name="cs_pplat" value="{{ form.cs_pplat or '' }}" placeholder="15"></div>
      <div class="field"><label>PEEP (cmH₂O)</label>
        <input type="number" step="any" name="cs_peep" value="{{ form.cs_peep or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cs is defined %}
    <div class="result" id="cs">
      <span class="val">{{ results.cs }}</span><span class="unit">mL/cmH₂O</span>
      <div class="interp {{ results.cs_cls }}">{{ results.cs_interp }}</div>
    </div>
    {% elif results.cs_error is defined %}
    <div class="error">{{ results.cs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Mechanical power</h2>
    <div class="formula">MP = 0.098 × RR × Vt(L) × (Ppeak − ½ (Pplat − PEEP))</div>
    <form method="POST" action="/#mp">
      <input type="hidden" name="calc" value="mp">
      <div class="field"><label>Respiratory rate (/min)</label>
        <input type="number" step="any" name="mp_rr" value="{{ form.mp_rr or '' }}" placeholder="20"></div>
      <div class="field"><label>Tidal volume (mL)</label>
        <input type="number" step="any" name="mp_vt" value="{{ form.mp_vt or '' }}" placeholder="450"></div>
      <div class="field"><label>Peak pressure (cmH₂O)</label>
        <input type="number" step="any" name="mp_ppeak" value="{{ form.mp_ppeak or '' }}" placeholder="25"></div>
      <div class="field"><label>Plateau pressure (cmH₂O)</label>
        <input type="number" step="any" name="mp_pplat" value="{{ form.mp_pplat or '' }}" placeholder="20"></div>
      <div class="field"><label>PEEP (cmH₂O)</label>
        <input type="number" step="any" name="mp_peep" value="{{ form.mp_peep or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mp is defined %}
    <div class="result" id="mp">
      <span class="val">{{ results.mp }}</span><span class="unit">J/min</span>
      <div class="interp {{ results.mp_cls }}">{{ results.mp_interp }}</div>
    </div>
    {% elif results.mp_error is defined %}
    <div class="error">{{ results.mp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cerebral perfusion pressure</h2>
    <div class="formula">CPP = MAP − ICP</div>
    <form method="POST" action="/#cpp">
      <input type="hidden" name="calc" value="cpp">
      <div class="field"><label>MAP (mmHg)</label>
        <input type="number" step="any" name="cpp_map" value="{{ form.cpp_map or '' }}" placeholder="85"></div>
      <div class="field"><label>ICP (mmHg)</label>
        <input type="number" step="any" name="cpp_icp" value="{{ form.cpp_icp or '' }}" placeholder="15"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cpp is defined %}
    <div class="result" id="cpp">
      <span class="val">{{ results.cpp }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.cpp_cls }}">{{ results.cpp_interp }}</div>
    </div>
    {% elif results.cpp_error is defined %}
    <div class="error">{{ results.cpp_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Sodium deficit</h2>
    <div class="formula">Na deficit = TBW × (target Na − measured Na)</div>
    <form method="POST" action="/#nad">
      <input type="hidden" name="calc" value="nad">
      <div class="field"><label>Serum Na (mEq/L)</label>
        <input type="number" step="any" name="nad_na" value="{{ form.nad_na or '' }}" placeholder="120"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="nad_wt" value="{{ form.nad_wt or '' }}" placeholder="70"></div>
      <div class="field"><label>Sex</label>
        <select name="nad_sex">
          <option value="M" {% if form.nad_sex != 'F' %}selected{% endif %}>Male</option>
          <option value="F" {% if form.nad_sex == 'F' %}selected{% endif %}>Female</option>
        </select></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="nad_age" value="{{ form.nad_age or '' }}" placeholder="40"></div>
      <div class="field"><label>Target Na (mEq/L)</label>
        <input type="number" step="any" name="nad_target" value="{{ form.nad_target or '' }}" placeholder="130"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nad is defined %}
    <div class="result" id="nad">
      <span class="val">{{ results.nad }}</span><span class="unit">mEq</span>
      <div class="interp {{ results.nad_cls }}">{{ results.nad_interp }}</div>
    </div>
    {% elif results.nad_error is defined %}
    <div class="error">{{ results.nad_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Arterial oxygen content</h2>
    <div class="formula">CaO2 = 1.34 × Hb × SaO2 + 0.003 × PaO2</div>
    <form method="POST" action="/#cao2">
      <input type="hidden" name="calc" value="cao2">
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" step="any" name="cao2_hb" value="{{ form.cao2_hb or '' }}" placeholder="15"></div>
      <div class="field"><label>SaO2 (%)</label>
        <input type="number" step="any" name="cao2_sao2" value="{{ form.cao2_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>PaO2 (mmHg)</label>
        <input type="number" step="any" name="cao2_pao2" value="{{ form.cao2_pao2 or '' }}" placeholder="100"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cao2 is defined %}
    <div class="result" id="cao2">
      <span class="val">{{ results.cao2 }}</span><span class="unit">mL O2/dL</span>
      <div class="interp {{ results.cao2_cls }}">{{ results.cao2_interp }}</div>
    </div>
    {% elif results.cao2_error is defined %}
    <div class="error">{{ results.cao2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen delivery (DO2)</h2>
    <div class="formula">DO2 = CaO2 × CO × 10</div>
    <form method="POST" action="/#do2">
      <input type="hidden" name="calc" value="do2">
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" step="any" name="do2_hb" value="{{ form.do2_hb or '' }}" placeholder="15"></div>
      <div class="field"><label>SaO2 (%)</label>
        <input type="number" step="any" name="do2_sao2" value="{{ form.do2_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>PaO2 (mmHg)</label>
        <input type="number" step="any" name="do2_pao2" value="{{ form.do2_pao2 or '' }}" placeholder="100"></div>
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="do2_co" value="{{ form.do2_co or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.do2 is defined %}
    <div class="result" id="do2">
      <span class="val">{{ results.do2 }}</span><span class="unit">mL O2/min</span>
      <div class="interp {{ results.do2_cls }}">{{ results.do2_interp }}</div>
    </div>
    {% elif results.do2_error is defined %}
    <div class="error">{{ results.do2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen extraction ratio (O2ER)</h2>
    <div class="formula">O2ER = (SaO2 − SvO2) / SaO2 × 100</div>
    <form method="POST" action="/#o2er">
      <input type="hidden" name="calc" value="o2er">
      <div class="field"><label>SaO2 (%)</label>
        <input type="number" step="any" name="o2er_sao2" value="{{ form.o2er_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>SvO2 / ScvO2 (%)</label>
        <input type="number" step="any" name="o2er_svo2" value="{{ form.o2er_svo2 or '' }}" placeholder="73"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.o2er is defined %}
    <div class="result" id="o2er">
      <span class="val">{{ results.o2er }}</span><span class="unit">%</span>
      <div class="interp {{ results.o2er_cls }}">{{ results.o2er_interp }}</div>
    </div>
    {% elif results.o2er_error is defined %}
    <div class="error">{{ results.o2er_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygen consumption (VO2, reverse Fick)</h2>
    <div class="formula">VO2 = CO × 1.34 × Hb × (SaO2 − SvO2) × 10</div>
    <form method="POST" action="/#vo2">
      <input type="hidden" name="calc" value="vo2">
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" step="any" name="vo2_hb" value="{{ form.vo2_hb or '' }}" placeholder="15"></div>
      <div class="field"><label>SaO2 (%)</label>
        <input type="number" step="any" name="vo2_sao2" value="{{ form.vo2_sao2 or '' }}" placeholder="98"></div>
      <div class="field"><label>SvO2 / ScvO2 (%)</label>
        <input type="number" step="any" name="vo2_svo2" value="{{ form.vo2_svo2 or '' }}" placeholder="73"></div>
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="vo2_co" value="{{ form.vo2_co or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vo2 is defined %}
    <div class="result" id="vo2">
      <span class="val">{{ results.vo2 }}</span><span class="unit">mL O2/min</span>
      <div class="interp {{ results.vo2_cls }}">{{ results.vo2_interp }}</div>
    </div>
    {% elif results.vo2_error is defined %}
    <div class="error">{{ results.vo2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Pulse pressure variation (PPV)</h2>
    <div class="formula">PPV = (PPmax − PPmin) / ((PPmax + PPmin) / 2) × 100</div>
    <form method="POST" action="/#ppv">
      <input type="hidden" name="calc" value="ppv">
      <div class="field"><label>PP max (mmHg)</label>
        <input type="number" step="any" name="ppv_max" value="{{ form.ppv_max or '' }}" placeholder="50"></div>
      <div class="field"><label>PP min (mmHg)</label>
        <input type="number" step="any" name="ppv_min" value="{{ form.ppv_min or '' }}" placeholder="40"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ppv is defined %}
    <div class="result" id="ppv">
      <span class="val">{{ results.ppv }}</span><span class="unit">%</span>
      <div class="interp {{ results.ppv_cls }}">{{ results.ppv_interp }}</div>
    </div>
    {% elif results.ppv_error is defined %}
    <div class="error">{{ results.ppv_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Systemic vascular resistance (SVR)</h2>
    <div class="formula">SVR = 80 × (MAP − CVP) / CO</div>
    <form method="POST" action="/#svr">
      <input type="hidden" name="calc" value="svr">
      <div class="field"><label>MAP (mmHg)</label>
        <input type="number" step="any" name="svr_map" value="{{ form.svr_map or '' }}" placeholder="85"></div>
      <div class="field"><label>CVP (mmHg)</label>
        <input type="number" step="any" name="svr_cvp" value="{{ form.svr_cvp or '' }}" placeholder="5"></div>
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="svr_co" value="{{ form.svr_co or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.svr is defined %}
    <div class="result" id="svr">
      <span class="val">{{ results.svr }}</span><span class="unit">dyn·s·cm⁻⁵</span>
      <div class="interp {{ results.svr_cls }}">{{ results.svr_interp }}</div>
    </div>
    {% elif results.svr_error is defined %}
    <div class="error">{{ results.svr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Pulmonary vascular resistance (PVR)</h2>
    <div class="formula">PVR = 80 × (mPAP − PAWP) / CO</div>
    <form method="POST" action="/#pvr">
      <input type="hidden" name="calc" value="pvr">
      <div class="field"><label>Mean PA pressure (mmHg)</label>
        <input type="number" step="any" name="pvr_mpap" value="{{ form.pvr_mpap or '' }}" placeholder="18"></div>
      <div class="field"><label>PA wedge pressure (mmHg)</label>
        <input type="number" step="any" name="pvr_pawp" value="{{ form.pvr_pawp or '' }}" placeholder="10"></div>
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="pvr_co" value="{{ form.pvr_co or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pvr is defined %}
    <div class="result" id="pvr">
      <span class="val">{{ results.pvr }}</span><span class="unit">dyn·s·cm⁻⁵ ({{ results.pvr_wu }} WU)</span>
      <div class="interp {{ results.pvr_cls }}">{{ results.pvr_interp }}</div>
    </div>
    {% elif results.pvr_error is defined %}
    <div class="error">{{ results.pvr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cardiac power output (CPO)</h2>
    <div class="formula">CPO = MAP × CO / 451</div>
    <form method="POST" action="/#cpo">
      <input type="hidden" name="calc" value="cpo">
      <div class="field"><label>MAP (mmHg)</label>
        <input type="number" step="any" name="cpo_map" value="{{ form.cpo_map or '' }}" placeholder="80"></div>
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="cpo_co" value="{{ form.cpo_co or '' }}" placeholder="5"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cpo is defined %}
    <div class="result" id="cpo">
      <span class="val">{{ results.cpo }}</span><span class="unit">W</span>
      <div class="interp {{ results.cpo_cls }}">{{ results.cpo_interp }}</div>
    </div>
    {% elif results.cpo_error is defined %}
    <div class="error">{{ results.cpo_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Cardiac index (CI)</h2>
    <div class="formula">CI = CO / BSA</div>
    <form method="POST" action="/#ci">
      <input type="hidden" name="calc" value="ci">
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="ci_co" value="{{ form.ci_co or '' }}" placeholder="5"></div>
      <div class="field"><label>BSA (m²)</label>
        <input type="number" step="any" name="ci_bsa" value="{{ form.ci_bsa or '' }}" placeholder="1.9"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ci is defined %}
    <div class="result" id="ci">
      <span class="val">{{ results.ci }}</span><span class="unit">L/min/m²</span>
      <div class="interp {{ results.ci_cls }}">{{ results.ci_interp }}</div>
    </div>
    {% elif results.ci_error is defined %}
    <div class="error">{{ results.ci_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Stroke volume index (SVI)</h2>
    <div class="formula">SVI = (CO × 1000 / HR) / BSA</div>
    <form method="POST" action="/#svi">
      <input type="hidden" name="calc" value="svi">
      <div class="field"><label>Cardiac output (L/min)</label>
        <input type="number" step="any" name="svi_co" value="{{ form.svi_co or '' }}" placeholder="5"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" step="any" name="svi_hr" value="{{ form.svi_hr or '' }}" placeholder="70"></div>
      <div class="field"><label>BSA (m²)</label>
        <input type="number" step="any" name="svi_bsa" value="{{ form.svi_bsa or '' }}" placeholder="1.9"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.svi is defined %}
    <div class="result" id="svi">
      <span class="val">{{ results.svi }}</span><span class="unit">mL/beat/m²</span>
      <div class="interp {{ results.svi_cls }}">{{ results.svi_interp }}</div>
    </div>
    {% elif results.svi_error is defined %}
    <div class="error">{{ results.svi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>FIB-4 index (liver fibrosis)</h2>
    <div class="formula">FIB-4 = (Age × AST) / (Platelets × √ALT)</div>
    <form method="POST" action="/#fib4">
      <input type="hidden" name="calc" value="fib4">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="fib4_age" value="{{ form.fib4_age or '' }}" placeholder="55"></div>
      <div class="field"><label>AST (U/L)</label>
        <input type="number" step="any" name="fib4_ast" value="{{ form.fib4_ast or '' }}" placeholder="40"></div>
      <div class="field"><label>ALT (U/L)</label>
        <input type="number" step="any" name="fib4_alt" value="{{ form.fib4_alt or '' }}" placeholder="45"></div>
      <div class="field"><label>Platelets (×10⁹/L)</label>
        <input type="number" step="any" name="fib4_plt" value="{{ form.fib4_plt or '' }}" placeholder="200"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fib4 is defined %}
    <div class="result" id="fib4">
      <span class="val">{{ results.fib4 }}</span>
      <div class="interp {{ results.fib4_cls }}">{{ results.fib4_interp }}</div>
    </div>
    {% elif results.fib4_error is defined %}
    <div class="error">{{ results.fib4_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>APRI (AST to platelet ratio index)</h2>
    <div class="formula">APRI = (AST / AST ULN) / Platelets × 100</div>
    <form method="POST" action="/#apri">
      <input type="hidden" name="calc" value="apri">
      <div class="field"><label>AST (U/L)</label>
        <input type="number" step="any" name="apri_ast" value="{{ form.apri_ast or '' }}" placeholder="40"></div>
      <div class="field"><label>AST upper limit of normal (U/L)</label>
        <input type="number" step="any" name="apri_uln" value="{{ form.apri_uln or '' }}" placeholder="40"></div>
      <div class="field"><label>Platelets (×10⁹/L)</label>
        <input type="number" step="any" name="apri_plt" value="{{ form.apri_plt or '' }}" placeholder="200"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.apri is defined %}
    <div class="result" id="apri">
      <span class="val">{{ results.apri }}</span>
      <div class="interp {{ results.apri_cls }}">{{ results.apri_interp }}</div>
    </div>
    {% elif results.apri_error is defined %}
    <div class="error">{{ results.apri_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Maddrey discriminant function (alcoholic hepatitis)</h2>
    <div class="formula">DF = 4.6 × (PT patient − PT control) + Bilirubin</div>
    <form method="POST" action="/#maddrey">
      <input type="hidden" name="calc" value="maddrey">
      <div class="field"><label>Patient PT (s)</label>
        <input type="number" step="any" name="mdf_pt" value="{{ form.mdf_pt or '' }}" placeholder="18"></div>
      <div class="field"><label>Control PT (s)</label>
        <input type="number" step="any" name="mdf_ctrl" value="{{ form.mdf_ctrl or '' }}" placeholder="12"></div>
      <div class="field"><label>Total bilirubin (mg/dL)</label>
        <input type="number" step="any" name="mdf_bili" value="{{ form.mdf_bili or '' }}" placeholder="8"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.maddrey is defined %}
    <div class="result" id="maddrey">
      <span class="val">{{ results.maddrey }}</span>
      <div class="interp {{ results.maddrey_cls }}">{{ results.maddrey_interp }}</div>
    </div>
    {% elif results.maddrey_error is defined %}
    <div class="error">{{ results.maddrey_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Lille model (steroid response, day 7)</h2>
    <div class="formula">Lille = e<sup>−R</sup> / (1 + e<sup>−R</sup>); R = 3.19 − 0.101·age + 0.147·Alb + 0.0165·(Bili₀ − Bili₇) − 0.206·Renal − 0.0065·Bili₀ − 0.0096·PT</div>
    <form method="POST" action="/#lille">
      <input type="hidden" name="calc" value="lille">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="lil_age" value="{{ form.lil_age or '' }}" placeholder="50"></div>
      <div class="field"><label>Albumin day 0 (g/L)</label>
        <input type="number" step="any" name="lil_alb" value="{{ form.lil_alb or '' }}" placeholder="30"></div>
      <div class="field"><label>Bilirubin day 0 (µmol/L)</label>
        <input type="number" step="any" name="lil_b0" value="{{ form.lil_b0 or '' }}" placeholder="300"></div>
      <div class="field"><label>Bilirubin day 7 (µmol/L)</label>
        <input type="number" step="any" name="lil_b7" value="{{ form.lil_b7 or '' }}" placeholder="150"></div>
      <div class="field"><label>Prothrombin time (s)</label>
        <input type="number" step="any" name="lil_pt" value="{{ form.lil_pt or '' }}" placeholder="20"></div>
      <div class="field"><label>Renal insufficiency (Cr &gt; 1.3 mg/dL)</label>
        <select name="lil_renal"><option value="0" {% if form.lil_renal != '1' %}selected{% endif %}>No</option><option value="1" {% if form.lil_renal == '1' %}selected{% endif %}>Yes</option></select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lille is defined %}
    <div class="result" id="lille">
      <span class="val">{{ results.lille }}</span>
      <div class="interp {{ results.lille_cls }}">{{ results.lille_interp }}</div>
    </div>
    {% elif results.lille_error is defined %}
    <div class="error">{{ results.lille_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Glasgow-Blatchford score (upper GI bleed)</h2>
    <div class="formula">GBS = Urea + Hb + SBP + HR ≥ 100 + Melaena + Syncope×2 + Liver disease×2 + Heart failure×2 (0–23)</div>
    <form method="POST" action="/#gbs">
      <input type="hidden" name="calc" value="gbs">
      <div class="field"><label>Urea (mmol/L)</label>
        <input type="number" step="any" name="gbs_urea" value="{{ form.gbs_urea or '' }}" placeholder="7"></div>
      <div class="field"><label>Haemoglobin (g/dL)</label>
        <input type="number" step="any" name="gbs_hb" value="{{ form.gbs_hb or '' }}" placeholder="12"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="gbs_sbp" value="{{ form.gbs_sbp or '' }}" placeholder="120"></div>
      <div class="field"><label>Heart rate (bpm)</label>
        <input type="number" step="any" name="gbs_hr" value="{{ form.gbs_hr or '' }}" placeholder="90"></div>
      <div class="field"><label>Sex</label>
        <select name="gbs_sex"><option value="male" {% if form.gbs_sex != 'female' %}selected{% endif %}>Male</option><option value="female" {% if form.gbs_sex == 'female' %}selected{% endif %}>Female</option></select></div>
      {% for key, label in [('gbs_mel', 'Melaena'), ('gbs_syn', 'Syncope'), ('gbs_liv', 'Hepatic disease'), ('gbs_hf', 'Cardiac failure')] %}
      <div class="field"><label><input type="checkbox" name="{{ key }}" value="1" {% if form.get(key) %}checked{% endif %}> {{ label }}</label></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gbs is defined %}
    <div class="result" id="gbs">
      <span class="val">{{ results.gbs }}</span>
      <div class="interp {{ results.gbs_cls }}">{{ results.gbs_interp }}</div>
    </div>
    {% elif results.gbs_error is defined %}
    <div class="error">{{ results.gbs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>AIMS65 (upper GI bleed mortality)</h2>
    <div class="formula">1 point each: Albumin &lt; 3.0 g/dL · INR &gt; 1.5 · altered Mental status · SBP ≤ 90 · age ≥ 65 (0–5)</div>
    <form method="POST" action="/#aims65">
      <input type="hidden" name="calc" value="aims65">
      <div class="field"><label>Albumin (g/dL)</label>
        <input type="number" step="any" name="aims_alb" value="{{ form.aims_alb or '' }}" placeholder="3.2"></div>
      <div class="field"><label>INR</label>
        <input type="number" step="any" name="aims_inr" value="{{ form.aims_inr or '' }}" placeholder="1.2"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="aims_sbp" value="{{ form.aims_sbp or '' }}" placeholder="110"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="aims_age" value="{{ form.aims_age or '' }}" placeholder="60"></div>
      <div class="field"><label><input type="checkbox" name="aims_ms" value="1" {% if form.get('aims_ms') %}checked{% endif %}> Altered mental status (GCS &lt; 14 / disoriented)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aims65 is defined %}
    <div class="result" id="aims65">
      <span class="val">{{ results.aims65 }}</span><span class="unit">/ 5</span>
      <div class="interp {{ results.aims65_cls }}">{{ results.aims65_interp }}</div>
    </div>
    {% elif results.aims65_error is defined %}
    <div class="error">{{ results.aims65_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Rockall Score (pre-endoscopy)</h2>
    <div class="formula">Age (&lt; 60 0 · 60–79 1 · ≥ 80 2) + Shock (HR &gt; 100 1 · SBP &lt; 100 2) + Comorbidity (major 2 · renal/liver failure, malignancy 3) (0–7)</div>
    <form method="POST" action="/#rockall">
      <input type="hidden" name="calc" value="rockall">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="rk_age" value="{{ form.rk_age or '' }}" placeholder="65"></div>
      <div class="field"><label>Heart rate (beats/min)</label>
        <input type="number" step="any" name="rk_hr" value="{{ form.rk_hr or '' }}" placeholder="90"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="rk_sbp" value="{{ form.rk_sbp or '' }}" placeholder="120"></div>
      <div class="field"><label>Comorbidity</label>
        <select name="rk_com">
          <option value="0" {% if form.rk_com not in ('2','3') %}selected{% endif %}>None</option>
          <option value="2" {% if form.rk_com == '2' %}selected{% endif %}>Cardiac failure, IHD or other major</option>
          <option value="3" {% if form.rk_com == '3' %}selected{% endif %}>Renal failure, liver failure or disseminated malignancy</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rockall is defined %}
    <div class="result" id="rockall">
      <span class="val">{{ results.rockall }}</span><span class="unit">/ 7</span>
      <div class="interp {{ results.rockall_cls }}">{{ results.rockall_interp }}</div>
    </div>
    {% elif results.rockall_error is defined %}
    <div class="error">{{ results.rockall_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>BISAP Score (acute pancreatitis)</h2>
    <div class="formula">BUN &gt; 25 mg/dL + Impaired mental status + SIRS + Age &gt; 60 + Pleural effusion (0–5)</div>
    <form method="POST" action="/#bisap">
      <input type="hidden" name="calc" value="bisap">
      <div class="field"><label>BUN (mg/dL)</label>
        <input type="number" step="any" name="bs_bun" value="{{ form.bs_bun or '' }}" placeholder="20"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="bs_age" value="{{ form.bs_age or '' }}" placeholder="55"></div>
      <div class="field"><label><input type="checkbox" name="bs_ms" value="1" {% if form.get('bs_ms') %}checked{% endif %}> Impaired mental status (GCS &lt; 15)</label></div>
      <div class="field"><label><input type="checkbox" name="bs_sirs" value="1" {% if form.get('bs_sirs') %}checked{% endif %}> SIRS (≥ 2 criteria)</label></div>
      <div class="field"><label><input type="checkbox" name="bs_pe" value="1" {% if form.get('bs_pe') %}checked{% endif %}> Pleural effusion on imaging</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bisap is defined %}
    <div class="result" id="bisap">
      <span class="val">{{ results.bisap }}</span><span class="unit">/ 5</span>
      <div class="interp {{ results.bisap_cls }}">{{ results.bisap_interp }}</div>
    </div>
    {% elif results.bisap_error is defined %}
    <div class="error">{{ results.bisap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SIRS Criteria</h2>
    <div class="formula">T &gt; 38 or &lt; 36 °C + HR &gt; 90 + RR &gt; 20 or PaCO₂ &lt; 32 + WBC &gt; 12 or &lt; 4 or bands &gt; 10 % (0–4)</div>
    <form method="POST" action="/#sirs">
      <input type="hidden" name="calc" value="sirs">
      <div class="field"><label>Temperature (°C)</label>
        <input type="number" step="any" name="sr_temp" value="{{ form.sr_temp or '' }}" placeholder="38.4"></div>
      <div class="field"><label>Heart rate (/min)</label>
        <input type="number" step="any" name="sr_hr" value="{{ form.sr_hr or '' }}" placeholder="105"></div>
      <div class="field"><label>Respiratory rate (/min)</label>
        <input type="number" step="any" name="sr_rr" value="{{ form.sr_rr or '' }}" placeholder="22"></div>
      <div class="field"><label>PaCO₂ (mmHg, optional)</label>
        <input type="number" step="any" name="sr_paco2" value="{{ form.sr_paco2 or '' }}" placeholder="40"></div>
      <div class="field"><label>WBC (× 10⁹/L)</label>
        <input type="number" step="any" name="sr_wbc" value="{{ form.sr_wbc or '' }}" placeholder="13"></div>
      <div class="field"><label>Bands (%, optional)</label>
        <input type="number" step="any" name="sr_bands" value="{{ form.sr_bands or '' }}" placeholder="0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sirs is defined %}
    <div class="result" id="sirs">
      <span class="val">{{ results.sirs }}</span><span class="unit">/ 4</span>
      <div class="interp {{ results.sirs_cls }}">{{ results.sirs_interp }}</div>
    </div>
    {% elif results.sirs_error is defined %}
    <div class="error">{{ results.sirs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Glasgow-Imrie (Pancreatitis)</h2>
    <div class="formula">PaO₂ &lt; 60 + Age &gt; 55 + WBC &gt; 15 + Ca &lt; 2.0 + Urea &gt; 16 + LDH &gt; 600 + Albumin &lt; 32 + Glucose &gt; 10 (0–8, within 48 h)</div>
    <form method="POST" action="/#glasgow_imrie">
      <input type="hidden" name="calc" value="glasgow_imrie">
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="gi_pao2" value="{{ form.gi_pao2 or '' }}" placeholder="65"></div>
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="gi_age" value="{{ form.gi_age or '' }}" placeholder="60"></div>
      <div class="field"><label>WBC (× 10⁹/L)</label>
        <input type="number" step="any" name="gi_wbc" value="{{ form.gi_wbc or '' }}" placeholder="16"></div>
      <div class="field"><label>Calcium (mmol/L)</label>
        <input type="number" step="any" name="gi_ca" value="{{ form.gi_ca or '' }}" placeholder="2.1"></div>
      <div class="field"><label>Urea (mmol/L)</label>
        <input type="number" step="any" name="gi_urea" value="{{ form.gi_urea or '' }}" placeholder="12"></div>
      <div class="field"><label>LDH (IU/L)</label>
        <input type="number" step="any" name="gi_ldh" value="{{ form.gi_ldh or '' }}" placeholder="650"></div>
      <div class="field"><label>Albumin (g/L)</label>
        <input type="number" step="any" name="gi_alb" value="{{ form.gi_alb or '' }}" placeholder="30"></div>
      <div class="field"><label>Glucose (mmol/L)</label>
        <input type="number" step="any" name="gi_glu" value="{{ form.gi_glu or '' }}" placeholder="11"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.glasgow_imrie is defined %}
    <div class="result" id="glasgow_imrie">
      <span class="val">{{ results.glasgow_imrie }}</span><span class="unit">/ 8</span>
      <div class="interp {{ results.glasgow_imrie_cls }}">{{ results.glasgow_imrie_interp }}</div>
    </div>
    {% elif results.glasgow_imrie_error is defined %}
    <div class="error">{{ results.glasgow_imrie_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Ranson Criteria (Pancreatitis)</h2>
    <div class="formula">Admission: Age &gt; 55 + WBC &gt; 16 + Glucose &gt; 200 + LDH &gt; 350 + AST &gt; 250 · 48 h: Hct ↓ &gt; 10 + BUN ↑ &gt; 5 + Ca &lt; 8 + PaO₂ &lt; 60 + BD &gt; 4 + Fluid &gt; 6 L (0–11)</div>
    <form method="POST" action="/#ranson">
      <input type="hidden" name="calc" value="ranson">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="rn_age" value="{{ form.rn_age or '' }}" placeholder="60"></div>
      <div class="field"><label>WBC (× 10⁹/L)</label>
        <input type="number" step="any" name="rn_wbc" value="{{ form.rn_wbc or '' }}" placeholder="17"></div>
      <div class="field"><label>Glucose (mg/dL)</label>
        <input type="number" step="any" name="rn_glu" value="{{ form.rn_glu or '' }}" placeholder="210"></div>
      <div class="field"><label>LDH (IU/L)</label>
        <input type="number" step="any" name="rn_ldh" value="{{ form.rn_ldh or '' }}" placeholder="400"></div>
      <div class="field"><label>AST (IU/L)</label>
        <input type="number" step="any" name="rn_ast" value="{{ form.rn_ast or '' }}" placeholder="120"></div>
      <div class="field"><label>Haematocrit fall at 48 h (points)</label>
        <input type="number" step="any" name="rn_hct" value="{{ form.rn_hct or '' }}" placeholder="5"></div>
      <div class="field"><label>BUN rise at 48 h (mg/dL)</label>
        <input type="number" step="any" name="rn_bun" value="{{ form.rn_bun or '' }}" placeholder="3"></div>
      <div class="field"><label>Calcium at 48 h (mg/dL)</label>
        <input type="number" step="any" name="rn_ca" value="{{ form.rn_ca or '' }}" placeholder="8.5"></div>
      <div class="field"><label>PaO₂ at 48 h (mmHg)</label>
        <input type="number" step="any" name="rn_pao2" value="{{ form.rn_pao2 or '' }}" placeholder="70"></div>
      <div class="field"><label>Base deficit at 48 h (mEq/L)</label>
        <input type="number" step="any" name="rn_bd" value="{{ form.rn_bd or '' }}" placeholder="2"></div>
      <div class="field"><label>Fluid sequestration at 48 h (L)</label>
        <input type="number" step="any" name="rn_fluid" value="{{ form.rn_fluid or '' }}" placeholder="4"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ranson is defined %}
    <div class="result" id="ranson">
      <span class="val">{{ results.ranson }}</span><span class="unit">/ 11</span>
      <div class="interp {{ results.ranson_cls }}">{{ results.ranson_interp }}</div>
    </div>
    {% elif results.ranson_error is defined %}
    <div class="error">{{ results.ranson_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>NEWS2 (Early Warning)</h2>
    <div class="formula">RR + SpO₂ (scale 1) + O₂ + SBP + HR + Consciousness + Temp (0–20, RCP 2017)</div>
    <form method="POST" action="/#news2">
      <input type="hidden" name="calc" value="news2">
      <div class="field"><label>Respiratory rate (/min)</label>
        <input type="number" step="any" name="nw_rr" value="{{ form.nw_rr or '' }}" placeholder="22"></div>
      <div class="field"><label>SpO₂ (%)</label>
        <input type="number" step="any" name="nw_spo2" value="{{ form.nw_spo2 or '' }}" placeholder="94"></div>
      <div class="field"><label>Systolic BP (mmHg)</label>
        <input type="number" step="any" name="nw_sbp" value="{{ form.nw_sbp or '' }}" placeholder="105"></div>
      <div class="field"><label>Heart rate (/min)</label>
        <input type="number" step="any" name="nw_hr" value="{{ form.nw_hr or '' }}" placeholder="105"></div>
      <div class="field"><label>Temperature (°C)</label>
        <input type="number" step="any" name="nw_temp" value="{{ form.nw_temp or '' }}" placeholder="38.5"></div>
      <div class="field"><label><input type="checkbox" name="nw_o2" value="1" {% if form.get('nw_o2') %}checked{% endif %}> On supplemental oxygen</label></div>
      <div class="field"><label><input type="checkbox" name="nw_cvpu" value="1" {% if form.get('nw_cvpu') %}checked{% endif %}> New confusion / responds to Voice, Pain or Unresponsive</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.news2 is defined %}
    <div class="result" id="news2">
      <span class="val">{{ results.news2 }}</span><span class="unit">/ 20</span>
      <div class="interp {{ results.news2_cls }}">{{ results.news2_interp }}</div>
    </div>
    {% elif results.news2_error is defined %}
    <div class="error">{{ results.news2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SOFA Score</h2>
    <div class="formula">Resp + Coag + Liver + CV + CNS + Renal (each 0–4, total 0–24; Vincent 1996)</div>
    <form method="POST" action="/#sofa">
      <input type="hidden" name="calc" value="sofa">
      <div class="field"><label>P/F ratio (mmHg)</label>
        <input type="number" step="any" name="sf_pf" value="{{ form.sf_pf or '' }}" placeholder="250"></div>
      <div class="field"><label>Platelets (×10⁹/L)</label>
        <input type="number" step="any" name="sf_plt" value="{{ form.sf_plt or '' }}" placeholder="120"></div>
      <div class="field"><label>Bilirubin (mg/dL)</label>
        <input type="number" step="any" name="sf_bili" value="{{ form.sf_bili or '' }}" placeholder="2.5"></div>
      <div class="field"><label>MAP (mmHg)</label>
        <input type="number" step="any" name="sf_map" value="{{ form.sf_map or '' }}" placeholder="65"></div>
      <div class="field"><label>GCS (3–15)</label>
        <input type="number" step="1" name="sf_gcs" value="{{ form.sf_gcs or '' }}" placeholder="13"></div>
      <div class="field"><label>Creatinine (mg/dL)</label>
        <input type="number" step="any" name="sf_cr" value="{{ form.sf_cr or '' }}" placeholder="1.5"></div>
      <div class="field"><label>Urine output (mL/day, optional)</label>
        <input type="number" step="any" name="sf_uo" value="{{ form.sf_uo or '' }}" placeholder="—"></div>
      <div class="field"><label>Dopamine (µg/kg/min)</label>
        <input type="number" step="any" name="sf_dopa" value="{{ form.sf_dopa or '' }}" placeholder="0"></div>
      <div class="field"><label>Dobutamine (µg/kg/min)</label>
        <input type="number" step="any" name="sf_dobu" value="{{ form.sf_dobu or '' }}" placeholder="0"></div>
      <div class="field"><label>Epinephrine (µg/kg/min)</label>
        <input type="number" step="any" name="sf_epi" value="{{ form.sf_epi or '' }}" placeholder="0"></div>
      <div class="field"><label>Norepinephrine (µg/kg/min)</label>
        <input type="number" step="any" name="sf_ne" value="{{ form.sf_ne or '' }}" placeholder="0.05"></div>
      <div class="field"><label><input type="checkbox" name="sf_vent" value="1" {% if form.get('sf_vent') %}checked{% endif %}> On respiratory support (invasive / non-invasive ventilation)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sofa is defined %}
    <div class="result" id="sofa">
      <span class="val">{{ results.sofa }}</span><span class="unit">/ 24</span>
      <div class="interp {{ results.sofa_cls }}">{{ results.sofa_interp }}</div>
    </div>
    {% elif results.sofa_error is defined %}
    <div class="error">{{ results.sofa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>4Ts (HIT Probability)</h2>
    <div class="formula">Thrombocytopenia + Timing + Thrombosis + oTher causes (each 0–2, total 0–8; Lo 2006)</div>
    <form method="POST" action="/#fourts">
      <input type="hidden" name="calc" value="fourts">
      <div class="field"><label>Thrombocytopenia</label>
        <select name="ft_plt">
          <option value="0" {% if form.ft_plt == '0' %}selected{% endif %}>Fall &lt; 30 % or nadir &lt; 10 (0)</option>
          <option value="1" {% if form.ft_plt == '1' %}selected{% endif %}>Fall 30–50 % or nadir 10–19 (1)</option>
          <option value="2" {% if form.ft_plt == '2' %}selected{% endif %}>Fall &gt; 50 % and nadir ≥ 20 (2)</option>
        </select></div>
      <div class="field"><label>Timing of platelet fall</label>
        <select name="ft_time">
          <option value="0" {% if form.ft_time == '0' %}selected{% endif %}>&lt; 4 days, no recent heparin (0)</option>
          <option value="1" {% if form.ft_time == '1' %}selected{% endif %}>Unclear, &gt; day 10, or ≤ 1 day with heparin 30–100 d ago (1)</option>
          <option value="2" {% if form.ft_time == '2' %}selected{% endif %}>Day 5–10, or ≤ 1 day with heparin within 30 d (2)</option>
        </select></div>
      <div class="field"><label>Thrombosis / sequelae</label>
        <select name="ft_thr">
          <option value="0" {% if form.ft_thr == '0' %}selected{% endif %}>None (0)</option>
          <option value="1" {% if form.ft_thr == '1' %}selected{% endif %}>Progressive, recurrent or suspected thrombosis (1)</option>
          <option value="2" {% if form.ft_thr == '2' %}selected{% endif %}>New proven thrombosis, skin necrosis or acute systemic reaction (2)</option>
        </select></div>
      <div class="field"><label>Other causes of thrombocytopenia</label>
        <select name="ft_oth">
          <option value="0" {% if form.ft_oth == '0' %}selected{% endif %}>Definite (0)</option>
          <option value="1" {% if form.ft_oth == '1' %}selected{% endif %}>Possible (1)</option>
          <option value="2" {% if form.ft_oth == '2' %}selected{% endif %}>None apparent (2)</option>
        </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fourts is defined %}
    <div class="result" id="fourts">
      <span class="val">{{ results.fourts }}</span><span class="unit">/ 8</span>
      <div class="interp {{ results.fourts_cls }}">{{ results.fourts_interp }}</div>
    </div>
    {% elif results.fourts_error is defined %}
    <div class="error">{{ results.fourts_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ISTH Overt DIC Score</h2>
    <div class="formula">Platelets + fibrin marker (D-dimer) + PT prolongation + fibrinogen (total 0–8; Taylor 2001) — only with an underlying DIC-associated disorder</div>
    <form method="POST" action="/#dic">
      <input type="hidden" name="calc" value="dic">
      <div class="field"><label>Platelets (×10⁹/L)</label><input type="number" step="any" name="dic_plt" value="{{ form.dic_plt }}" required></div>
      <div class="field"><label>Fibrin-related marker (D-dimer)</label>
        <select name="dic_dd">
          <option value="0" {% if form.dic_dd == '0' %}selected{% endif %}>No increase (0)</option>
          <option value="2" {% if form.dic_dd == '2' %}selected{% endif %}>Moderate increase (2)</option>
          <option value="3" {% if form.dic_dd == '3' %}selected{% endif %}>Strong increase (3)</option>
        </select></div>
      <div class="field"><label>PT prolongation above ULN (s)</label><input type="number" step="any" name="dic_pt" value="{{ form.dic_pt }}" required></div>
      <div class="field"><label>Fibrinogen (g/L)</label><input type="number" step="any" name="dic_fib" value="{{ form.dic_fib }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dic is defined %}
    <div class="result" id="dic">
      <span class="val">{{ results.dic }}</span><span class="unit">/ 8</span>
      <div class="interp {{ results.dic_cls }}">{{ results.dic_interp }}</div>
    </div>
    {% elif results.dic_error is defined %}
    <div class="error">{{ results.dic_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>PLASMIC Score (TTP)</h2>
    <div class="formula">Pre-test probability of severe ADAMTS13 deficiency in thrombotic microangiopathy (total 0–7; Bendapudi 2017)</div>
    <form method="POST" action="/#plasmic">
      <input type="hidden" name="calc" value="plasmic">
      <div class="field"><label>Platelets (×10⁹/L)</label><input type="number" step="any" name="pm_plt" value="{{ form.pm_plt }}" required></div>
      <div class="field"><label><input type="checkbox" name="pm_haem" value="1" {% if form.pm_haem %}checked{% endif %}> Haemolysis (retic &gt; 2.5 %, undetectable haptoglobin or indirect bilirubin &gt; 2 mg/dL)</label></div>
      <div class="field"><label><input type="checkbox" name="pm_ca" value="1" {% if form.pm_ca %}checked{% endif %}> Active cancer (treated within past year)</label></div>
      <div class="field"><label><input type="checkbox" name="pm_tx" value="1" {% if form.pm_tx %}checked{% endif %}> History of solid-organ or stem-cell transplant</label></div>
      <div class="field"><label>MCV (fL)</label><input type="number" step="any" name="pm_mcv" value="{{ form.pm_mcv }}" required></div>
      <div class="field"><label>INR</label><input type="number" step="any" name="pm_inr" value="{{ form.pm_inr }}" required></div>
      <div class="field"><label>Creatinine (mg/dL)</label><input type="number" step="any" name="pm_cr" value="{{ form.pm_cr }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.plasmic is defined %}
    <div class="result" id="plasmic">
      <span class="val">{{ results.plasmic }}</span><span class="unit">/ 7</span>
      <div class="interp {{ results.plasmic_cls }}">{{ results.plasmic_interp }}</div>
    </div>
    {% elif results.plasmic_error is defined %}
    <div class="error">{{ results.plasmic_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Reticulocyte Production Index</h2>
    <div class="formula">RPI = retic % × (Hct / 45) / maturation factor (1.0 / 1.5 / 2.0 / 2.5 / 3.0 for Hct ≥ 40 / 35–39 / 25–34 / 15–24 / &lt; 15 %)</div>
    <form method="POST" action="/#rpi">
      <input type="hidden" name="calc" value="rpi">
      <div class="field"><label>Reticulocytes (%)</label><input type="number" step="any" name="rpi_ret" value="{{ form.rpi_ret }}" required></div>
      <div class="field"><label>Haematocrit (%)</label><input type="number" step="any" name="rpi_hct" value="{{ form.rpi_hct }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rpi is defined %}
    <div class="result" id="rpi">
      <span class="val">{{ results.rpi }}</span>
      <div class="interp {{ results.rpi_cls }}">{{ results.rpi_interp }}</div>
    </div>
    {% elif results.rpi_error is defined %}
    <div class="error">{{ results.rpi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Mentzer Index</h2>
    <div class="formula">Mentzer = MCV (fL) / RBC (×10¹²/L) — &lt; 13 thalassaemia trait, &gt; 13 iron deficiency</div>
    <form method="POST" action="/#mentzer">
      <input type="hidden" name="calc" value="mentzer">
      <div class="field"><label>MCV (fL)</label><input type="number" step="any" name="mz_mcv" value="{{ form.mz_mcv }}" required></div>
      <div class="field"><label>RBC (×10¹²/L)</label><input type="number" step="any" name="mz_rbc" value="{{ form.mz_rbc }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mentzer is defined %}
    <div class="result" id="mentzer">
      <span class="val">{{ results.mentzer }}</span>
      <div class="interp {{ results.mentzer_cls }}">{{ results.mentzer_interp }}</div>
    </div>
    {% elif results.mentzer_error is defined %}
    <div class="error">{{ results.mentzer_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Absolute Neutrophil Count</h2>
    <div class="formula">ANC = WBC × (segs % + bands %) / 100 — &lt; 1.5 neutropenia, &lt; 0.5 severe</div>
    <form method="POST" action="/#anc">
      <input type="hidden" name="calc" value="anc">
      <div class="field"><label>WBC (×10⁹/L)</label><input type="number" step="any" name="anc_wbc" value="{{ form.anc_wbc }}" required></div>
      <div class="field"><label>Segmented neutrophils (%)</label><input type="number" step="any" name="anc_segs" value="{{ form.anc_segs }}" required></div>
      <div class="field"><label>Bands (%)</label><input type="number" step="any" name="anc_bands" value="{{ form.anc_bands or 0 }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.anc is defined %}
    <div class="result" id="anc">
      <span class="val">{{ results.anc }} ×10⁹/L</span>
      <div class="interp {{ results.anc_cls }}">{{ results.anc_interp }}</div>
    </div>
    {% elif results.anc_error is defined %}
    <div class="error">{{ results.anc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Platelet Corrected Count Increment</h2>
    <div class="formula">CCI = (post − pre plt ×10⁹/L × 1000) × BSA / dose (×10¹¹) — 1 h &lt; 7500 or 24 h &lt; 4500 → refractory</div>
    <form method="POST" action="/#cci">
      <input type="hidden" name="calc" value="cci">
      <div class="field"><label>Pre-transfusion platelets (×10⁹/L)</label><input type="number" step="any" name="cci_pre" value="{{ form.cci_pre }}" required></div>
      <div class="field"><label>Post-transfusion platelets (×10⁹/L)</label><input type="number" step="any" name="cci_post" value="{{ form.cci_post }}" required></div>
      <div class="field"><label>BSA (m²)</label><input type="number" step="any" name="cci_bsa" value="{{ form.cci_bsa }}" required></div>
      <div class="field"><label>Platelets transfused (×10¹¹, ≈ 3–4 per adult dose)</label><input type="number" step="any" name="cci_dose" value="{{ form.cci_dose or 3 }}" required></div>
      <div class="field"><label>Sample timing</label><select name="cci_time">
        <option value="1" {% if form.cci_time != '24' %}selected{% endif %}>10–60 min post</option>
        <option value="24" {% if form.cci_time == '24' %}selected{% endif %}>18–24 h post</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cci is defined %}
    <div class="result" id="cci">
      <span class="val">{{ results.cci }}</span>
      <div class="interp {{ results.cci_cls }}">{{ results.cci_interp }}</div>
    </div>
    {% elif results.cci_error is defined %}
    <div class="error">{{ results.cci_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Khorana Score (Cancer VTE Risk)</h2>
    <div class="formula">Site (stomach/pancreas 2; lung/lymphoma/gyn/bladder/testis 1) + plt ≥ 350 + Hb &lt; 10 or ESA + WBC &gt; 11 + BMI ≥ 35 — ≥ 3 high risk</div>
    <form method="POST" action="/#khorana">
      <input type="hidden" name="calc" value="khorana">
      <div class="field"><label>Cancer site</label><select name="kh_site">
        <option value="0" {% if form.kh_site not in ('1', '2') %}selected{% endif %}>Other (0)</option>
        <option value="1" {% if form.kh_site == '1' %}selected{% endif %}>Lung, lymphoma, gynaecological, bladder, testicular (1)</option>
        <option value="2" {% if form.kh_site == '2' %}selected{% endif %}>Stomach, pancreas (2)</option>
      </select></div>
      <div class="field"><label>Pre-chemo platelets (×10⁹/L)</label><input type="number" step="any" name="kh_plt" value="{{ form.kh_plt }}" required></div>
      <div class="field"><label>Haemoglobin (g/dL)</label><input type="number" step="any" name="kh_hb" value="{{ form.kh_hb }}" required></div>
      <div class="field"><label>Erythropoiesis-stimulating agent use</label><select name="kh_esa">
        <option value="0" {% if form.kh_esa != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.kh_esa == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Pre-chemo WBC (×10⁹/L)</label><input type="number" step="any" name="kh_wbc" value="{{ form.kh_wbc }}" required></div>
      <div class="field"><label>BMI (kg/m²)</label><input type="number" step="any" name="kh_bmi" value="{{ form.kh_bmi }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.khorana is defined %}
    <div class="result" id="khorana">
      <span class="val">{{ results.khorana }} / 6</span>
      <div class="interp {{ results.khorana_cls }}">{{ results.khorana_interp }}</div>
    </div>
    {% elif results.khorana_error is defined %}
    <div class="error">{{ results.khorana_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>HEART Score (Chest Pain MACE Risk)</h2>
    <div class="formula">History + ECG + Age + Risk factors + Troponin (0–2 each) — 0–3 low · 4–6 moderate · 7–10 high</div>
    <form method="POST" action="/#heart">
      <input type="hidden" name="calc" value="heart">
      <div class="field"><label>History</label><select name="ht_hist">
        <option value="0" {% if form.ht_hist not in ('1', '2') %}selected{% endif %}>Slightly suspicious (0)</option>
        <option value="1" {% if form.ht_hist == '1' %}selected{% endif %}>Moderately suspicious (1)</option>
        <option value="2" {% if form.ht_hist == '2' %}selected{% endif %}>Highly suspicious (2)</option>
      </select></div>
      <div class="field"><label>ECG</label><select name="ht_ecg">
        <option value="0" {% if form.ht_ecg not in ('1', '2') %}selected{% endif %}>Normal (0)</option>
        <option value="1" {% if form.ht_ecg == '1' %}selected{% endif %}>Non-specific repolarisation / BBB / LVH / paced (1)</option>
        <option value="2" {% if form.ht_ecg == '2' %}selected{% endif %}>Significant ST deviation (2)</option>
      </select></div>
      <div class="field"><label>Age (years)</label><input type="number" step="any" name="ht_age" value="{{ form.ht_age }}" required></div>
      <div class="field"><label>Risk factors (HTN, hyperlipidaemia, DM, obesity BMI &gt; 30, smoking, family history)</label><input type="number" step="1" min="0" name="ht_rf" value="{{ form.ht_rf or 0 }}" required></div>
      <div class="field"><label>Known atherosclerotic disease (prior MI/PCI/CABG, stroke/TIA, PAD)</label><select name="ht_athero">
        <option value="0" {% if form.ht_athero != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ht_athero == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Initial troponin</label><select name="ht_trop">
        <option value="0" {% if form.ht_trop not in ('1', '2') %}selected{% endif %}>≤ normal limit (0)</option>
        <option value="1" {% if form.ht_trop == '1' %}selected{% endif %}>1–3× normal limit (1)</option>
        <option value="2" {% if form.ht_trop == '2' %}selected{% endif %}>&gt; 3× normal limit (2)</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.heart is defined %}
    <div class="result" id="heart">
      <span class="val">{{ results.heart }} / 10</span>
      <div class="interp {{ results.heart_cls }}">{{ results.heart_interp }}</div>
    </div>
    {% elif results.heart_error is defined %}
    <div class="error">{{ results.heart_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>TIMI Score (UA / NSTEMI)</h2>
    <div class="formula">7 criteria × 1 point — 0–2 low · 3–4 intermediate · 5–7 high 14-day death/MI/urgent revascularisation</div>
    <form method="POST" action="/#timi">
      <input type="hidden" name="calc" value="timi">
      <div class="field"><label>Age (years)</label><input type="number" step="any" name="ti_age" value="{{ form.ti_age }}" required></div>
      <div class="field"><label>CAD risk factors (family history, HTN, hyperlipidaemia, DM, current smoker)</label><input type="number" step="1" min="0" name="ti_rf" value="{{ form.ti_rf or 0 }}" required></div>
      <div class="field"><label>Known CAD (stenosis ≥ 50 %)</label><select name="ti_cad">
        <option value="0" {% if form.ti_cad != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ti_cad == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Aspirin use in past 7 days</label><select name="ti_asa">
        <option value="0" {% if form.ti_asa != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ti_asa == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>≥ 2 anginal episodes in 24 h</label><select name="ti_angina">
        <option value="0" {% if form.ti_angina != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ti_angina == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>ST deviation ≥ 0.5 mm</label><select name="ti_st">
        <option value="0" {% if form.ti_st != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ti_st == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Elevated troponin / CK-MB</label><select name="ti_marker">
        <option value="0" {% if form.ti_marker != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ti_marker == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.timi is defined %}
    <div class="result" id="timi">
      <span class="val">{{ results.timi }} / 7</span>
      <div class="interp {{ results.timi_cls }}">{{ results.timi_interp }}</div>
    </div>
    {% elif results.timi_error is defined %}
    <div class="error">{{ results.timi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>TIMI Score (STEMI)</h2>
    <div class="formula">Age 65–74 = 2 / ≥ 75 = 3 · DM/HTN/angina 1 · SBP &lt; 100 = 3 · HR &gt; 100 = 2 · Killip II–IV = 2 · weight &lt; 67 kg 1 · anterior STE/LBBB 1 · reperfusion &gt; 4 h 1 (0–14, 30-day mortality)</div>
    <form method="POST" action="/#timis">
      <input type="hidden" name="calc" value="timis">
      <div class="field"><label>Age (years)</label><input type="number" step="any" name="ts_age" value="{{ form.ts_age }}" required></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" step="any" name="ts_sbp" value="{{ form.ts_sbp }}" required></div>
      <div class="field"><label>Heart rate (bpm)</label><input type="number" step="any" name="ts_hr" value="{{ form.ts_hr }}" required></div>
      <div class="field"><label>Weight (kg)</label><input type="number" step="any" name="ts_wt" value="{{ form.ts_wt }}" required></div>
      <div class="field"><label>History of diabetes, hypertension or angina</label><select name="ts_hx">
        <option value="0" {% if form.ts_hx != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ts_hx == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Killip class II–IV</label><select name="ts_killip">
        <option value="0" {% if form.ts_killip != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ts_killip == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Anterior ST elevation or LBBB</label><select name="ts_ant">
        <option value="0" {% if form.ts_ant != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ts_ant == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Time to reperfusion &gt; 4 h</label><select name="ts_late">
        <option value="0" {% if form.ts_late != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ts_late == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.timis is defined %}
    <div class="result" id="timis">
      <span class="val">{{ results.timis }} / 14</span>
      <div class="interp {{ results.timis_cls }}">{{ results.timis_interp }}</div>
    </div>
    {% elif results.timis_error is defined %}
    <div class="error">{{ results.timis_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Sgarbossa Criteria (MI in LBBB / paced rhythm)</h2>
    <div class="formula">Concordant STE ≥ 1 mm = 5 · concordant STD ≥ 1 mm in V1–V3 = 3 · discordant STE ≥ 5 mm = 2 (0–10; ≥ 3 positive)</div>
    <form method="POST" action="/#sgarb">
      <input type="hidden" name="calc" value="sgarb">
      <div class="field"><label>Concordant ST elevation ≥ 1 mm (any lead)</label><select name="sg_cste">
        <option value="0" {% if form.sg_cste != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sg_cste == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Concordant ST depression ≥ 1 mm in V1–V3</label><select name="sg_cstd">
        <option value="0" {% if form.sg_cstd != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sg_cstd == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Discordant ST elevation ≥ 5 mm</label><select name="sg_dste">
        <option value="0" {% if form.sg_dste != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sg_dste == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sgarb is defined %}
    <div class="result" id="sgarb">
      <span class="val">{{ results.sgarb }} / 10</span>
      <div class="interp {{ results.sgarb_cls }}">{{ results.sgarb_interp }}</div>
    </div>
    {% elif results.sgarb_error is defined %}
    <div class="error">{{ results.sgarb_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Smith-Modified Sgarbossa (occlusion MI in LBBB / paced)</h2>
    <div class="formula">Positive if concordant STE ≥ 1 mm · concordant STD ≥ 1 mm in V1–V3 · or discordant ST/S ratio ≥ 0.25 (STE ÷ S-wave depth)</div>
    <form method="POST" action="/#smsg">
      <input type="hidden" name="calc" value="smsg">
      <div class="field"><label>Concordant ST elevation ≥ 1 mm (any lead)</label><select name="sm_cste">
        <option value="0" {% if form.sm_cste != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sm_cste == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Concordant ST depression ≥ 1 mm in V1–V3</label><select name="sm_cstd">
        <option value="0" {% if form.sm_cstd != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sm_cstd == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Discordant ST elevation (mm, worst lead)</label><input type="number" step="0.1" name="sm_ste" value="{{ form.sm_ste or '' }}"></div>
      <div class="field"><label>Preceding S-wave depth (mm, same lead)</label><input type="number" step="0.1" name="sm_s" value="{{ form.sm_s or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.smsg is defined %}
    <div class="result" id="smsg">
      <span class="val">ST/S {{ results.smsg }}</span>
      <div class="interp {{ results.smsg_cls }}">{{ results.smsg_interp }}</div>
    </div>
    {% elif results.smsg_error is defined %}
    <div class="error">{{ results.smsg_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Revised Cardiac Risk Index (Lee, perioperative)</h2>
    <div class="formula">1 point each: high-risk surgery · IHD · CHF · cerebrovascular disease · insulin-treated DM · creatinine &gt; 2 mg/dL (0–6)</div>
    <form method="POST" action="/#rcri">
      <input type="hidden" name="calc" value="rcri">
      <div class="field"><label>High-risk surgery (intraperitoneal, intrathoracic, suprainguinal vascular)</label><select name="rc_surg">
        <option value="0" {% if form.rc_surg != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rc_surg == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Ischaemic heart disease</label><select name="rc_ihd">
        <option value="0" {% if form.rc_ihd != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rc_ihd == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Congestive heart failure</label><select name="rc_chf">
        <option value="0" {% if form.rc_chf != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rc_chf == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Cerebrovascular disease (stroke / TIA)</label><select name="rc_cvd">
        <option value="0" {% if form.rc_cvd != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rc_cvd == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Insulin-treated diabetes</label><select name="rc_dm">
        <option value="0" {% if form.rc_dm != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rc_dm == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Preoperative creatinine > 2.0 mg/dL (> 177 µmol/L)</label><select name="rc_cr">
        <option value="0" {% if form.rc_cr != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rc_cr == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rcri is defined %}
    <div class="result" id="rcri">
      <span class="val">{{ results.rcri }} / 6</span>
      <div class="interp {{ results.rcri_cls }}">{{ results.rcri_interp }}</div>
    </div>
    {% elif results.rcri_error is defined %}
    <div class="error">{{ results.rcri_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>STOP-Bang (obstructive sleep apnoea, perioperative)</h2>
    <div class="formula">1 point each: Snoring · Tired · Observed apnoea · Pressure · BMI &gt; 35 · Age &gt; 50 · Neck &gt; 40 cm · male Gender (0–8)</div>
    <form method="POST" action="/#stopbang">
      <input type="hidden" name="calc" value="stopbang">
      <div class="field"><label>Snoring loudly (audible through closed doors)</label><select name="sb_snore">
        <option value="0" {% if form.sb_snore != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_snore == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Tired, fatigued or sleepy during the daytime</label><select name="sb_tired">
        <option value="0" {% if form.sb_tired != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_tired == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Observed apnoea, choking or gasping during sleep</label><select name="sb_obs">
        <option value="0" {% if form.sb_obs != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_obs == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>High blood pressure (treated or untreated)</label><select name="sb_bp">
        <option value="0" {% if form.sb_bp != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_bp == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>BMI > 35 kg/m²</label><select name="sb_bmi">
        <option value="0" {% if form.sb_bmi != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_bmi == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Age > 50 years</label><select name="sb_age">
        <option value="0" {% if form.sb_age != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_age == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Neck circumference > 40 cm</label><select name="sb_neck">
        <option value="0" {% if form.sb_neck != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_neck == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Male sex</label><select name="sb_male">
        <option value="0" {% if form.sb_male != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sb_male == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.stopbang is defined %}
    <div class="result" id="stopbang">
      <span class="val">{{ results.stopbang }} / 8</span>
      <div class="interp {{ results.stopbang_cls }}">{{ results.stopbang_interp }}</div>
    </div>
    {% elif results.stopbang_error is defined %}
    <div class="error">{{ results.stopbang_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ARISCAT (postoperative pulmonary complications)</h2>
    <div class="formula">Age 51–80 = 3, &gt; 80 = 16 · SpO₂ 91–95 % = 8, ≤ 90 % = 24 · resp. infection 17 · Hb ≤ 10 = 11 · upper abdominal 15 / intrathoracic 24 · 2–3 h = 16, &gt; 3 h = 23 · emergency 8</div>
    <form method="POST" action="/#ariscat">
      <input type="hidden" name="calc" value="ariscat">
      <div class="field"><label>Age (years)</label><input type="number" step="any" name="ar_age" value="{{ form.ar_age or '' }}" required></div>
      <div class="field"><label>Preoperative SpO₂ on room air (%)</label><input type="number" step="any" name="ar_spo2" value="{{ form.ar_spo2 or '' }}" required></div>
      <div class="field"><label>Respiratory infection in the last month</label><select name="ar_inf">
        <option value="0" {% if form.ar_inf != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ar_inf == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Preoperative anaemia (Hb ≤ 10 g/dL)</label><select name="ar_anaem">
        <option value="0" {% if form.ar_anaem != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ar_anaem == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Surgical incision</label><select name="ar_inc">
        <option value="peripheral" {% if form.ar_inc not in ('upper_abdominal', 'intrathoracic') %}selected{% endif %}>Peripheral</option>
        <option value="upper_abdominal" {% if form.ar_inc == 'upper_abdominal' %}selected{% endif %}>Upper abdominal</option>
        <option value="intrathoracic" {% if form.ar_inc == 'intrathoracic' %}selected{% endif %}>Intrathoracic</option>
      </select></div>
      <div class="field"><label>Duration of surgery (hours)</label><input type="number" step="any" name="ar_dur" value="{{ form.ar_dur or '' }}" required></div>
      <div class="field"><label>Emergency procedure</label><select name="ar_emerg">
        <option value="0" {% if form.ar_emerg != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ar_emerg == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ariscat is defined %}
    <div class="result" id="ariscat">
      <span class="val">{{ results.ariscat }} / 123</span>
      <div class="interp {{ results.ariscat_cls }}">{{ results.ariscat_interp }}</div>
    </div>
    {% elif results.ariscat_error is defined %}
    <div class="error">{{ results.ariscat_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Apfel score (postoperative nausea &amp; vomiting)</h2>
    <div class="formula">1 point each: female · non-smoker · history of PONV/motion sickness · postoperative opioids — risk ≈ 10 / 21 / 39 / 61 / 79 %</div>
    <form method="POST" action="/#apfel">
      <input type="hidden" name="calc" value="apfel">
      <div class="field"><label>Female sex</label><select name="ap_fem">
        <option value="0" {% if form.ap_fem != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ap_fem == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Non-smoker</label><select name="ap_nonsmk">
        <option value="0" {% if form.ap_nonsmk != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ap_nonsmk == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>History of PONV or motion sickness</label><select name="ap_hx">
        <option value="0" {% if form.ap_hx != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ap_hx == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Postoperative opioids anticipated</label><select name="ap_opi">
        <option value="0" {% if form.ap_opi != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.ap_opi == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.apfel is defined %}
    <div class="result" id="apfel">
      <span class="val">{{ results.apfel }} / 4</span>
      <div class="interp {{ results.apfel_cls }}">{{ results.apfel_interp }}</div>
    </div>
    {% elif results.apfel_error is defined %}
    <div class="error">{{ results.apfel_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Surgical Apgar Score</h2>
    <div class="formula">Intraoperative EBL (&gt; 1000 / 601–1000 / 101–600 / ≤ 100 mL = 0–3) + lowest MAP (&lt; 40 / 40–54 / 55–69 / ≥ 70 = 0–3) + lowest HR (&gt; 85 / 76–85 / 66–75 / 56–65 / ≤ 55 = 0–4)</div>
    <form method="POST" action="/#sas">
      <input type="hidden" name="calc" value="sas">
      <div class="field"><label>Estimated blood loss (mL)</label><input type="number" step="any" name="sas_ebl" value="{{ form.sas_ebl or '' }}" required></div>
      <div class="field"><label>Lowest MAP (mmHg)</label><input type="number" step="any" name="sas_map" value="{{ form.sas_map or '' }}" required></div>
      <div class="field"><label>Lowest heart rate (bpm)</label><input type="number" step="any" name="sas_hr" value="{{ form.sas_hr or '' }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sas is defined %}
    <div class="result" id="sas">
      <span class="val">{{ results.sas }} / 10</span>
      <div class="interp {{ results.sas_cls }}">{{ results.sas_interp }}</div>
    </div>
    {% elif results.sas_error is defined %}
    <div class="error">{{ results.sas_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Modified Aldrete Score</h2>
    <div class="formula">Activity + respiration + circulation + consciousness + SpO₂, each 0–2 (total 0–10); ≥ 9 = ready for PACU phase I discharge</div>
    <form method="POST" action="/#ald">
      <input type="hidden" name="calc" value="ald">
      <div class="field"><label>Activity</label><select name="ald_act"><option value="2" {% if form.ald_act == "2" %}selected{% endif %}>2 — moves 4 limbs</option><option value="1" {% if form.ald_act == "1" %}selected{% endif %}>1 — moves 2 limbs</option><option value="0" {% if form.ald_act == "0" %}selected{% endif %}>0 — moves no limbs</option></select></div>
      <div class="field"><label>Respiration</label><select name="ald_resp"><option value="2" {% if form.ald_resp == "2" %}selected{% endif %}>2 — breathes deeply, coughs</option><option value="1" {% if form.ald_resp == "1" %}selected{% endif %}>1 — dyspnoea / limited breathing</option><option value="0" {% if form.ald_resp == "0" %}selected{% endif %}>0 — apnoeic</option></select></div>
      <div class="field"><label>Circulation (BP vs pre-op)</label><select name="ald_circ"><option value="2" {% if form.ald_circ == "2" %}selected{% endif %}>2 — within ± 20 %</option><option value="1" {% if form.ald_circ == "1" %}selected{% endif %}>1 — ± 20–49 %</option><option value="0" {% if form.ald_circ == "0" %}selected{% endif %}>0 — ± ≥ 50 %</option></select></div>
      <div class="field"><label>Consciousness</label><select name="ald_cons"><option value="2" {% if form.ald_cons == "2" %}selected{% endif %}>2 — fully awake</option><option value="1" {% if form.ald_cons == "1" %}selected{% endif %}>1 — arousable on calling</option><option value="0" {% if form.ald_cons == "0" %}selected{% endif %}>0 — unresponsive</option></select></div>
      <div class="field"><label>Oxygenation</label><select name="ald_o2"><option value="2" {% if form.ald_o2 == "2" %}selected{% endif %}>2 — SpO₂ > 92 % on air</option><option value="1" {% if form.ald_o2 == "1" %}selected{% endif %}>1 — needs O₂ for SpO₂ > 90 %</option><option value="0" {% if form.ald_o2 == "0" %}selected{% endif %}>0 — SpO₂ < 90 % despite O₂</option></select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ald is defined %}
    <div class="result" id="ald">
      <span class="val">{{ results.ald }} / 10</span>
      <div class="interp {{ results.ald_cls }}">{{ results.ald_interp }}</div>
    </div>
    {% elif results.ald_error is defined %}
    <div class="error">{{ results.ald_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Simplified PESI (pulmonary embolism)</h2>
    <div class="formula">1 point each: age &gt; 80 · cancer · chronic cardiopulmonary disease · HR ≥ 110 · SBP &lt; 100 · SpO₂ &lt; 90 % — 0 = low risk (30-day mortality ≈ 1 %), ≥ 1 = high risk (≈ 11 %)</div>
    <form method="POST" action="/#spesi">
      <input type="hidden" name="calc" value="spesi">
      <div class="field"><label>Age (years)</label><input type="number" step="any" name="sp_age" value="{{ form.sp_age or '' }}" required></div>
      <div class="field"><label>Cancer (active or history)</label><select name="sp_ca">
        <option value="0" {% if form.sp_ca != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sp_ca == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Chronic heart failure or chronic lung disease</label><select name="sp_cp">
        <option value="0" {% if form.sp_cp != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.sp_cp == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Heart rate (bpm)</label><input type="number" step="any" name="sp_hr" value="{{ form.sp_hr or '' }}" required></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" step="any" name="sp_sbp" value="{{ form.sp_sbp or '' }}" required></div>
      <div class="field"><label>SpO₂ (%)</label><input type="number" step="any" name="sp_spo2" value="{{ form.sp_spo2 or '' }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.spesi is defined %}
    <div class="result" id="spesi">
      <span class="val">{{ results.spesi }} / 6</span>
      <div class="interp {{ results.spesi_cls }}">{{ results.spesi_interp }}</div>
    </div>
    {% elif results.spesi_error is defined %}
    <div class="error">{{ results.spesi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Revised Geneva score (pulmonary embolism)</h2>
    <div class="formula">Age &gt; 65 = 1 · previous DVT/PE = 3 · surgery/fracture ≤ 1 month = 2 · active malignancy = 2 · unilateral leg pain = 3 · haemoptysis = 2 · HR 75–94 = 3, ≥ 95 = 5 · deep-vein palpation pain + unilateral oedema = 4 — 0–3 low, 4–10 intermediate, ≥ 11 high</div>
    <form method="POST" action="/#rgeneva">
      <input type="hidden" name="calc" value="rgeneva">
      <div class="field"><label>Age (years)</label><input type="number" step="any" name="rg_age" value="{{ form.rg_age or '' }}" required></div>
      <div class="field"><label>Previous DVT or PE</label><select name="rg_prev">
        <option value="0" {% if form.rg_prev != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rg_prev == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Surgery or lower-limb fracture within 1 month</label><select name="rg_surg">
        <option value="0" {% if form.rg_surg != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rg_surg == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Active malignancy</label><select name="rg_ca">
        <option value="0" {% if form.rg_ca != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rg_ca == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Unilateral lower-limb pain</label><select name="rg_pain">
        <option value="0" {% if form.rg_pain != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rg_pain == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Haemoptysis</label><select name="rg_haem">
        <option value="0" {% if form.rg_haem != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rg_haem == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Heart rate (bpm)</label><input type="number" step="any" name="rg_hr" value="{{ form.rg_hr or '' }}" required></div>
      <div class="field"><label>Pain on deep venous palpation and unilateral oedema</label><select name="rg_palp">
        <option value="0" {% if form.rg_palp != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.rg_palp == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rgeneva is defined %}
    <div class="result" id="rgeneva">
      <span class="val">{{ results.rgeneva }} / 22</span>
      <div class="interp {{ results.rgeneva_cls }}">{{ results.rgeneva_interp }}</div>
    </div>
    {% elif results.rgeneva_error is defined %}
    <div class="error">{{ results.rgeneva_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>BOVA score (normotensive PE complications)</h2>
    <div class="formula">SBP 90–100 mmHg = 2 · elevated troponin = 2 · RV dysfunction (echo/CT) = 2 · HR ≥ 110 = 1 — stage I 0–2, stage II 3–4, stage III &gt; 4 (30-day PE-related complications)</div>
    <form method="POST" action="/#bova">
      <input type="hidden" name="calc" value="bova">
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" step="any" name="bv_sbp" value="{{ form.bv_sbp or '' }}" required></div>
      <div class="field"><label>Elevated cardiac troponin</label><select name="bv_trop">
        <option value="0" {% if form.bv_trop != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.bv_trop == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>RV dysfunction on echo or CT</label><select name="bv_rv">
        <option value="0" {% if form.bv_rv != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.bv_rv == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>Heart rate (bpm)</label><input type="number" step="any" name="bv_hr" value="{{ form.bv_hr or '' }}" required></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bova is defined %}
    <div class="result" id="bova">
      <span class="val">{{ results.bova }} / 7</span>
      <div class="interp {{ results.bova_cls }}">{{ results.bova_interp }}</div>
    </div>
    {% elif results.bova_error is defined %}
    <div class="error">{{ results.bova_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Hestia criteria (outpatient PE treatment)</h2>
    <div class="formula">11 exclusion criteria — 0 present = eligible for outpatient treatment; any present = admit</div>
    <form method="POST" action="/#hestia">
      <input type="hidden" name="calc" value="hestia">
      {% for item in hestia_items %}
      <div class="field"><label>{{ item }}</label><select name="hs_{{ loop.index0 }}">
        <option value="0" {% if form['hs_' ~ loop.index0] != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form['hs_' ~ loop.index0] == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hestia is defined %}
    <div class="result" id="hestia">
      <span class="val">{{ results.hestia }} / 11</span>
      <div class="interp {{ results.hestia_cls }}">{{ results.hestia_interp }}</div>
    </div>
    {% elif results.hestia_error is defined %}
    <div class="error">{{ results.hestia_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Padua prediction score (inpatient VTE risk)</h2>
    <div class="formula">Cancer, previous VTE, reduced mobility, thrombophilia = 3 · trauma/surgery ≤ 1 month = 2 · age ≥ 70, heart/respiratory failure, AMI/ischaemic stroke, infection/rheumatological disorder, BMI ≥ 30, hormonal therapy = 1 — ≥ 4 high risk</div>
    <form method="POST" action="/#padua">
      <input type="hidden" name="calc" value="padua">
      {% for item, pts in padua_items %}
      <div class="field"><label>{{ item }} (+{{ pts }})</label><select name="pd_{{ loop.index0 }}">
        <option value="0" {% if form['pd_' ~ loop.index0] != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form['pd_' ~ loop.index0] == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.padua is defined %}
    <div class="result" id="padua">
      <span class="val">{{ results.padua }} / 20</span>
      <div class="interp {{ results.padua_cls }}">{{ results.padua_interp }}</div>
    </div>
    {% elif results.padua_error is defined %}
    <div class="error">{{ results.padua_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>IMPROVE VTE risk score (inpatient medical)</h2>
    <div class="formula">Previous VTE = 3 · thrombophilia, lower-limb paralysis, current cancer = 2 · immobilised ≥ 7 days, ICU/CCU stay, age &gt; 60 = 1 — 0–1 low, 2–3 moderate, ≥ 4 high</div>
    <form method="POST" action="/#improve_vte">
      <input type="hidden" name="calc" value="improve_vte">
      {% for item, pts in improve_vte_items %}
      <div class="field"><label>{{ item }} (+{{ pts }})</label><select name="iv_{{ loop.index0 }}">
        <option value="0" {% if form['iv_' ~ loop.index0] != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form['iv_' ~ loop.index0] == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.improve_vte is defined %}
    <div class="result" id="improve_vte">
      <span class="val">{{ results.improve_vte }} / 12</span>
      <div class="interp {{ results.improve_vte_cls }}">{{ results.improve_vte_interp }}</div>
    </div>
    {% elif results.improve_vte_error is defined %}
    <div class="error">{{ results.improve_vte_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>IMPROVE bleeding risk score (inpatient medical)</h2>
    <div class="formula">Ulcer 4.5 · prior bleed, platelets &lt; 50 = 4 · age ≥ 85 = 3.5 · hepatic failure, GFR &lt; 30, ICU/CCU = 2.5 · CVC, rheumatic disease, cancer = 2 · age 40–84 = 1.5 · male, GFR 30–59 = 1 — ≥ 7 high bleeding risk</div>
    <form method="POST" action="/#improve_bleed">
      <input type="hidden" name="calc" value="improve_bleed">
      {% for item, pts in improve_bleed_items %}
      <div class="field"><label>{{ item }} (+{{ pts }})</label><select name="ib_{{ loop.index0 }}">
        <option value="0" {% if form['ib_' ~ loop.index0] != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form['ib_' ~ loop.index0] == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.improve_bleed is defined %}
    <div class="result" id="improve_bleed">
      <span class="val">{{ results.improve_bleed }} / 30.5</span>
      <div class="interp {{ results.improve_bleed_cls }}">{{ results.improve_bleed_interp }}</div>
    </div>
    {% elif results.improve_bleed_error is defined %}
    <div class="error">{{ results.improve_bleed_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Wells score for DVT</h2>
    <div class="formula">Cancer, paralysis/cast, bedridden ≥ 3 d or surgery ≤ 12 wk, deep-vein tenderness, whole-leg swelling, calf &gt; 3 cm, pitting oedema, collateral veins, previous DVT = 1 each · alternative diagnosis as likely −2 — ≥ 2 likely (ultrasound), ≤ 1 unlikely (D-dimer)</div>
    <form method="POST" action="/#wells_dvt">
      <input type="hidden" name="calc" value="wells_dvt">
      {% for item, pts in wells_dvt_items %}
      <div class="field"><label>{{ item }} ({{ '%+d' % pts }})</label><select name="wd_{{ loop.index0 }}">
        <option value="0" {% if form['wd_' ~ loop.index0] != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form['wd_' ~ loop.index0] == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wells_dvt is defined %}
    <div class="result" id="wells_dvt">
      <span class="val">{{ results.wells_dvt }}</span>
      <div class="interp {{ results.wells_dvt_cls }}">{{ results.wells_dvt_interp }}</div>
    </div>
    {% elif results.wells_dvt_error is defined %}
    <div class="error">{{ results.wells_dvt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Caprini VTE risk score</h2>
    <div class="formula">Surgical VTE risk (Caprini 2005): 1-, 2-, 3- and 5-point factors (age bands, surgery type, immobility, malignancy, thrombophilia, stroke, arthroplasty, fracture, spinal cord injury) — 0 very low, 1–2 low, 3–4 moderate, ≥ 5 high</div>
    <form method="POST" action="/#caprini">
      <input type="hidden" name="calc" value="caprini">
      {% for item, pts in caprini_items %}
      <div class="field"><label>{{ item }} (+{{ pts }})</label><select name="cp_{{ loop.index0 }}">
        <option value="0" {% if form['cp_' ~ loop.index0] != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form['cp_' ~ loop.index0] == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.caprini is defined %}
    <div class="result" id="caprini">
      <span class="val">{{ results.caprini }}</span>
      <div class="interp {{ results.caprini_cls }}">{{ results.caprini_interp }}</div>
    </div>
    {% elif results.caprini_error is defined %}
    <div class="error">{{ results.caprini_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CIWA-Ar alcohol withdrawal</h2>
    <div class="formula">Sullivan 1989: nausea/vomiting, tremor, sweats, anxiety, agitation, tactile, auditory, visual disturbances, headache (0–7 each) + orientation (0–4) — &lt; 8 minimal, 8–15 moderate, ≥ 16 severe</div>
    <form method="POST" action="/#ciwa">
      <input type="hidden" name="calc" value="ciwa">
      {% for item, mx in ciwa_items %}
      <div class="field"><label>{{ item }} (0–{{ mx }})</label><input type="number" min="0" max="{{ mx }}" step="1" name="ciwa_{{ loop.index0 }}" value="{{ form['ciwa_' ~ loop.index0] or 0 }}"></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ciwa is defined %}
    <div class="result" id="ciwa">
      <span class="val">{{ results.ciwa }}</span>
      <div class="interp {{ results.ciwa_cls }}">{{ results.ciwa_interp }}</div>
    </div>
    {% elif results.ciwa_error is defined %}
    <div class="error">{{ results.ciwa_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>COWS opioid withdrawal</h2>
    <div class="formula">Wesson &amp; Ling 2003: pulse, sweating, restlessness, pupils, bone/joint aches, rhinorrhoea/tearing, GI upset, tremor, yawning, anxiety, gooseflesh — 5–12 mild, 13–24 moderate, 25–36 moderately severe, &gt; 36 severe</div>
    <form method="POST" action="/#cows">
      <input type="hidden" name="calc" value="cows">
      {% for item, mx in cows_items %}
      <div class="field"><label>{{ item }} (0–{{ mx }})</label><input type="number" min="0" max="{{ mx }}" step="1" name="cows_{{ loop.index0 }}" value="{{ form['cows_' ~ loop.index0] or 0 }}"></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cows is defined %}
    <div class="result" id="cows">
      <span class="val">{{ results.cows }}</span>
      <div class="interp {{ results.cows_cls }}">{{ results.cows_interp }}</div>
    </div>
    {% elif results.cows_error is defined %}
    <div class="error">{{ results.cows_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>RASS sedation</h2>
    <div class="formula">Sessler 2002: Richmond Agitation-Sedation Scale +4 combative → −5 unarousable — typical ICU target 0 to −2 (light sedation); at −4/−5 CAM-ICU cannot be assessed</div>
    <form method="POST" action="/#rass">
      <input type="hidden" name="calc" value="rass">
      <div class="field"><label>Level</label><select name="rass_level">
        {% for v, desc in rass_levels %}
        <option value="{{ v }}" {% if form.rass_level == v|string or (not form.rass_level and v == 0) %}selected{% endif %}>{{ '%+d' % v if v else '0' }} — {{ desc }}</option>
        {% endfor %}
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rass is defined %}
    <div class="result" id="rass">
      <span class="val">RASS {{ results.rass }}</span>
      <div class="interp {{ results.rass_cls }}">{{ results.rass_interp }}</div>
    </div>
    {% elif results.rass_error is defined %}
    <div class="error">{{ results.rass_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CPOT pain (non-verbal ICU)</h2>
    <div class="formula">Gélinas 2006: facial expression, body movements, muscle tension, ventilator compliance or vocalisation (0–2 each, total 0–8) — &gt; 2 indicates significant pain</div>
    <form method="POST" action="/#cpot">
      <input type="hidden" name="calc" value="cpot">
      {% for item, mx in cpot_items %}
      <div class="field"><label>{{ item }} (0–{{ mx }})</label><input type="number" min="0" max="{{ mx }}" step="1" name="cpot_{{ loop.index0 }}" value="{{ form['cpot_' ~ loop.index0] or 0 }}"></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cpot is defined %}
    <div class="result" id="cpot">
      <span class="val">{{ results.cpot }}</span>
      <div class="interp {{ results.cpot_cls }}">{{ results.cpot_interp }}</div>
    </div>
    {% elif results.cpot_error is defined %}
    <div class="error">{{ results.cpot_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Behavioral Pain Scale (BPS)</h2>
    <div class="formula">Payen 2001: facial expression, upper limb movements, compliance with ventilation (1–4 each, total 3–12) — &gt; 5 indicates significant pain</div>
    <form method="POST" action="/#bps">
      <input type="hidden" name="calc" value="bps">
      {% for item, lo, hi in bps_items %}
      <div class="field"><label>{{ item }} ({{ lo }}–{{ hi }})</label><input type="number" min="{{ lo }}" max="{{ hi }}" step="1" name="bps_{{ loop.index0 }}" value="{{ form['bps_' ~ loop.index0] or lo }}"></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bps is defined %}
    <div class="result" id="bps">
      <span class="val">{{ results.bps }}</span>
      <div class="interp {{ results.bps_cls }}">{{ results.bps_interp }}</div>
    </div>
    {% elif results.bps_error is defined %}
    <div class="error">{{ results.bps_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ICDSC (ICU delirium screen)</h2>
    <div class="formula">Bergeron 2001: 8 items over the shift, 1 point each — 0 none, 1–3 subsyndromal, ≥ 4 delirium. Not valid at RASS −4/−5.</div>
    <form method="POST" action="/#icdsc">
      <input type="hidden" name="calc" value="icdsc">
      {% for item in icdsc_items %}
      <div class="field"><label>{{ item }}</label><select name="icd_{{ loop.index0 }}">
        <option value="0" {% if form['icd_' ~ loop.index0] != '1' %}selected{% endif %}>Absent</option>
        <option value="1" {% if form['icd_' ~ loop.index0] == '1' %}selected{% endif %}>Present</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.icdsc is defined %}
    <div class="result" id="icdsc">
      <span class="val">{{ results.icdsc }} / 8</span>
      <div class="interp {{ results.icdsc_cls }}">{{ results.icdsc_interp }}</div>
    </div>
    {% elif results.icdsc_error is defined %}
    <div class="error">{{ results.icdsc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CAM-ICU (delirium)</h2>
    <div class="formula">Ely 2001: delirium = (1) acute change/fluctuation AND (2) inattention (&gt; 2 errors on SAVEAHAART) AND either (3) RASS ≠ 0 or (4) disorganised thinking (&gt; 1 error). Unable to assess at RASS −4/−5.</div>
    <form method="POST" action="/#cam_icu">
      <input type="hidden" name="calc" value="cam_icu">
      <div class="field"><label>1. Acute change or fluctuating course</label><select name="cam_acute">
        <option value="0" {% if form.cam_acute != '1' %}selected{% endif %}>No</option>
        <option value="1" {% if form.cam_acute == '1' %}selected{% endif %}>Yes</option>
      </select></div>
      <div class="field"><label>2. Letter-test errors (0–10)</label><input type="number" name="cam_inatt" min="0" max="10" step="1" value="{{ form.cam_inatt or '' }}"></div>
      <div class="field"><label>3. Current RASS (−5 to +4)</label><input type="number" name="cam_rass" min="-5" max="4" step="1" value="{{ form.cam_rass or '' }}"></div>
      <div class="field"><label>4. Disorganised-thinking errors (0–5)</label><input type="number" name="cam_disorg" min="0" max="5" step="1" value="{{ form.cam_disorg or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cam_icu is defined %}
    <div class="result" id="cam_icu">
      <span class="val">{{ results.cam_icu }}</span>
      <div class="interp {{ results.cam_icu_cls }}">{{ results.cam_icu_interp }}</div>
    </div>
    {% elif results.cam_icu_error is defined %}
    <div class="error">{{ results.cam_icu_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Murray Lung Injury Score</h2>
    <div class="formula">Murray 1988: mean of 4 components (0–4 each) — P/F (≥ 300/225–299/175–224/100–174/&lt; 100), CXR quadrants consolidated (0–4), PEEP (≤ 5/6–8/9–11/12–14/≥ 15 cmH₂O), static compliance (≥ 80/60–79/40–59/20–39/≤ 19 mL/cmH₂O). &gt; 2.5 severe; ≥ 3 ECMO referral criterion.</div>
    <form method="POST" action="/#murray">
      <input type="hidden" name="calc" value="murray">
      <div class="field"><label>P/F ratio (mmHg)</label><input type="number" name="mur_pf" step="any" value="{{ form.mur_pf or '' }}"></div>
      <div class="field"><label>CXR quadrants with consolidation (0–4)</label><input type="number" name="mur_cxr" min="0" max="4" step="1" value="{{ form.mur_cxr or '' }}"></div>
      <div class="field"><label>PEEP (cmH₂O)</label><input type="number" name="mur_peep" step="any" value="{{ form.mur_peep or '' }}"></div>
      <div class="field"><label>Static compliance (mL/cmH₂O)</label><input type="number" name="mur_c" step="any" value="{{ form.mur_c or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.murray is defined %}
    <div class="result" id="murray">
      <span class="val">{{ results.murray }}</span>
      <div class="interp {{ results.murray_cls }}">{{ results.murray_interp }}</div>
    </div>
    {% elif results.murray_error is defined %}
    <div class="error">{{ results.murray_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>HACOR score (NIV failure)</h2>
    <div class="formula">Duan 2017: Heart rate (≤ 120 = 0, ≥ 121 = 1), Acidosis pH (≥ 7.35 = 0, 7.30–7.34 = 2, 7.25–7.29 = 3, &lt; 7.25 = 4), Consciousness GCS (15 = 0, 13–14 = 2, 11–12 = 5, ≤ 10 = 10), Oxygenation P/F (≥ 201 = 0 … ≤ 100 = 6), Respiratory rate (≤ 30 = 0 … ≥ 46 = 4). &gt; 5 after 1 h of NIV = high risk of failure.</div>
    <form method="POST" action="/#hacor">
      <input type="hidden" name="calc" value="hacor">
      <div class="field"><label>Heart rate (bpm)</label><input type="number" name="hac_hr" step="any" value="{{ form.hac_hr or '' }}"></div>
      <div class="field"><label>pH</label><input type="number" name="hac_ph" step="0.01" value="{{ form.hac_ph or '' }}"></div>
      <div class="field"><label>GCS (3–15)</label><input type="number" name="hac_gcs" min="3" max="15" step="1" value="{{ form.hac_gcs or '' }}"></div>
      <div class="field"><label>P/F ratio (mmHg)</label><input type="number" name="hac_pf" step="any" value="{{ form.hac_pf or '' }}"></div>
      <div class="field"><label>Respiratory rate (/min)</label><input type="number" name="hac_rr" step="any" value="{{ form.hac_rr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hacor is defined %}
    <div class="result" id="hacor">
      <span class="val">{{ results.hacor }}</span>
      <div class="interp {{ results.hacor_cls }}">{{ results.hacor_interp }}</div>
    </div>
    {% elif results.hacor_error is defined %}
    <div class="error">{{ results.hacor_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Ventilatory ratio</h2>
    <div class="formula">Sinha 2009/2019: VR = (VE × PaCO₂) / (PBW × 100 mL/kg/min × 37.5 mmHg). Normal ≈ 1; &gt; 2 = high dead space, associated with higher ARDS mortality.</div>
    <form method="POST" action="/#vr">
      <input type="hidden" name="calc" value="vr">
      <div class="field"><label>Minute ventilation (L/min)</label><input type="number" name="vr_ve" step="any" value="{{ form.vr_ve or '' }}"></div>
      <div class="field"><label>PaCO₂ (mmHg)</label><input type="number" name="vr_paco2" step="any" value="{{ form.vr_paco2 or '' }}"></div>
      <div class="field"><label>Predicted body weight (kg)</label><input type="number" name="vr_pbw" step="any" value="{{ form.vr_pbw or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vr is defined %}
    <div class="result" id="vr">
      <span class="val">{{ results.vr }}</span>
      <div class="interp {{ results.vr_cls }}">{{ results.vr_interp }}</div>
    </div>
    {% elif results.vr_error is defined %}
    <div class="error">{{ results.vr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SpO₂/FiO₂ ratio</h2>
    <div class="formula">Rice 2007: S/F = SpO₂ / FiO₂; imputed P/F = (S/F − 64) / 0.84. S/F 235 ≈ P/F 200, 315 ≈ P/F 300 (Kigali ARDS S/F ≤ 315). Valid only with SpO₂ ≤ 97 %.</div>
    <form method="POST" action="/#spf">
      <input type="hidden" name="calc" value="spf">
      <div class="field"><label>SpO₂ (%)</label><input type="number" name="spf_spo2" step="any" value="{{ form.spf_spo2 or '' }}"></div>
      <div class="field"><label>FiO₂ (0–1)</label><input type="number" name="spf_fio2" step="any" value="{{ form.spf_fio2 or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.spf is defined %}
    <div class="result" id="spf">
      <span class="val">{{ results.spf }}</span><span class="unit">(est. P/F {{ results.spf_pf }})</span>
      <div class="interp {{ results.spf_cls }}">{{ results.spf_interp }}</div>
    </div>
    {% elif results.spf_error is defined %}
    <div class="error">{{ results.spf_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Oxygenation Saturation Index</h2>
    <div class="formula">OSI = FiO₂ × mean airway pressure × 100 / SpO₂ (PALICC). Non-invasive OI surrogate; valid only with SpO₂ ≤ 97 %. PARDS: 5–7.5 mild, 7.5–12.3 moderate, ≥ 12.3 severe.</div>
    <form method="POST" action="/#osi">
      <input type="hidden" name="calc" value="osi">
      <div class="field"><label>FiO₂ (0–1)</label><input type="number" name="osi_fio2" step="any" value="{{ form.osi_fio2 or '' }}"></div>
      <div class="field"><label>Mean airway pressure (cmH₂O)</label><input type="number" name="osi_paw" step="any" value="{{ form.osi_paw or '' }}"></div>
      <div class="field"><label>SpO₂ (%)</label><input type="number" name="osi_spo2" step="any" value="{{ form.osi_spo2 or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.osi is defined %}
    <div class="result" id="osi">
      <span class="val">{{ results.osi }}</span>
      <div class="interp {{ results.osi_cls }}">{{ results.osi_interp }}</div>
    </div>
    {% elif results.osi_error is defined %}
    <div class="error">{{ results.osi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>mNUTRIC score (ICU nutrition risk)</h2>
    <div class="formula">Rahman 2016 (NUTRIC without IL-6): Age (&lt; 50 = 0, 50–74 = 1, ≥ 75 = 2), APACHE II (&lt; 15 = 0, 15–19 = 1, 20–27 = 2, ≥ 28 = 3), SOFA (&lt; 6 = 0, 6–9 = 1, ≥ 10 = 2), comorbidities (≥ 2 = 1), days hospital → ICU (≥ 1 = 1). 0–9; ≥ 5 high nutrition risk.</div>
    <form method="POST" action="/#mnutric">
      <input type="hidden" name="calc" value="mnutric">
      <div class="field"><label>Age (years)</label><input type="number" name="mn_age" step="any" value="{{ form.mn_age or '' }}"></div>
      <div class="field"><label>APACHE II</label><input type="number" name="mn_apache" step="any" value="{{ form.mn_apache or '' }}"></div>
      <div class="field"><label>SOFA</label><input type="number" name="mn_sofa" step="any" value="{{ form.mn_sofa or '' }}"></div>
      <div class="field"><label>Number of comorbidities</label><input type="number" name="mn_comorb" step="1" value="{{ form.mn_comorb or '' }}"></div>
      <div class="field"><label>Days from hospital to ICU admission</label><input type="number" name="mn_days" step="any" value="{{ form.mn_days or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mnutric is defined %}
    <div class="result" id="mnutric">
      <span class="val">{{ results.mnutric }}</span>
      <div class="interp {{ results.mnutric_cls }}">{{ results.mnutric_interp }}</div>
    </div>
    {% elif results.mnutric_error is defined %}
    <div class="error">{{ results.mnutric_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Penn State equation (ventilated RMR)</h2>
    <div class="formula">Mifflin-St Jeor = 10·wt + 6.25·ht − 5·age + 5 (♂) / − 161 (♀). 2003b: Mifflin × 0.96 + VE × 31 + Tmax × 167 − 6212. Modified 2010 (age ≥ 60 and BMI ≥ 30): Mifflin × 0.71 + VE × 64 + Tmax × 85 − 3085. kcal/day.</div>
    <form method="POST" action="/#pennstate">
      <input type="hidden" name="calc" value="pennstate">
      <div class="field"><label>Weight (kg, actual)</label><input type="number" name="ps_wt" step="any" value="{{ form.ps_wt or '' }}"></div>
      <div class="field"><label>Height (cm)</label><input type="number" name="ps_ht" step="any" value="{{ form.ps_ht or '' }}"></div>
      <div class="field"><label>Age (years)</label><input type="number" name="ps_age" step="any" value="{{ form.ps_age or '' }}"></div>
      <div class="field"><label>Sex</label><select name="ps_sex"><option value="male" {% if form.ps_sex == 'male' %}selected{% endif %}>Male</option><option value="female" {% if form.ps_sex == 'female' %}selected{% endif %}>Female</option></select></div>
      <div class="field"><label>Minute ventilation (L/min)</label><input type="number" name="ps_ve" step="any" value="{{ form.ps_ve or '' }}"></div>
      <div class="field"><label>Tmax past 24 h (°C)</label><input type="number" name="ps_tmax" step="any" value="{{ form.ps_tmax or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pennstate is defined %}
    <div class="result" id="pennstate">
      <span class="val">{{ results.pennstate }} kcal/day</span>
      <div class="interp normal">{{ results.pennstate_interp }}</div>
    </div>
    {% elif results.pennstate_error is defined %}
    <div class="error">{{ results.pennstate_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Nitrogen balance (24 h)</h2>
    <div class="formula">N balance (g/day) = protein intake (g) / 6.25 − (24-h urine urea nitrogen (g) + insensible losses, default 4 g). Positive = anabolic; 0 to −5 mild, −5 to −10 moderate, &lt; −10 severe catabolism.</div>
    <form method="POST" action="/#nbal">
      <input type="hidden" name="calc" value="nbal">
      <div class="field"><label>Protein intake (g/24 h)</label><input type="number" name="nb_protein" step="any" value="{{ form.nb_protein or '' }}"></div>
      <div class="field"><label>24-h urine urea nitrogen (g)</label><input type="number" name="nb_uun" step="any" value="{{ form.nb_uun or '' }}"></div>
      <div class="field"><label>Insensible N losses (g, default 4)</label><input type="number" name="nb_insens" step="any" value="{{ form.nb_insens or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nbal is defined %}
    <div class="result" id="nbal">
      <span class="val">{{ results.nbal }} g N/day</span>
      <div class="interp {{ results.nbal_cls }}">{{ results.nbal_interp }}</div>
    </div>
    {% elif results.nbal_error is defined %}
    <div class="error">{{ results.nbal_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Refeeding syndrome risk (NICE CG32)</h2>
    <div class="formula">High risk if ONE of: BMI &lt; 16, weight loss &gt; 15 % in 3–6 months, little/no intake &gt; 10 days, low K/PO₄/Mg before feeding — or TWO of: BMI &lt; 18.5, weight loss &gt; 10 %, little/no intake &gt; 5 days, alcohol misuse or drugs (insulin, chemotherapy, antacids, diuretics).</div>
    <form method="POST" action="/#refeed">
      <input type="hidden" name="calc" value="refeed">
      <div class="field"><label>BMI (kg/m²)</label><input type="number" name="rf_bmi" step="any" value="{{ form.rf_bmi or '' }}"></div>
      <div class="field"><label>Unintentional weight loss in 3–6 months (%)</label><input type="number" name="rf_wl" step="any" value="{{ form.rf_wl or '' }}"></div>
      <div class="field"><label>Days of little or no intake</label><input type="number" name="rf_days" step="any" value="{{ form.rf_days or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="rf_lytes" value="1" {% if form.rf_lytes %}checked{% endif %}> Low K, PO₄ or Mg before feeding</label></div>
      <div class="field"><label><input type="checkbox" name="rf_etoh" value="1" {% if form.rf_etoh %}checked{% endif %}> Alcohol misuse or insulin/chemo/antacids/diuretics</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.refeed is defined %}
    <div class="result" id="refeed">
      <span class="val">{{ results.refeed }}</span>
      <div class="interp {{ results.refeed_cls }}">{{ results.refeed_interp }}</div>
    </div>
    {% elif results.refeed_error is defined %}
    <div class="error">{{ results.refeed_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Propofol lipid calories</h2>
    <div class="formula">Rate (mL/h) = dose (mcg/kg/min) × weight (kg) × 60 / 1000 / concentration (mg/mL). Propofol is in a 10 % lipid emulsion: 1.1 kcal/mL. Subtract from the daily energy target to avoid overfeeding.</div>
    <form method="POST" action="/#propcal">
      <input type="hidden" name="calc" value="propcal">
      <div class="field"><label>Propofol dose (mcg/kg/min)</label><input type="number" name="pc_dose" step="any" value="{{ form.pc_dose or '' }}"></div>
      <div class="field"><label>Weight (kg)</label><input type="number" name="pc_wt" step="any" value="{{ form.pc_wt or '' }}"></div>
      <div class="field"><label>Concentration</label><select name="pc_conc"><option value="10" {% if form.pc_conc != '20' %}selected{% endif %}>1 % (10 mg/mL)</option><option value="20" {% if form.pc_conc == '20' %}selected{% endif %}>2 % (20 mg/mL)</option></select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.propcal is defined %}
    <div class="result" id="propcal">
      <span class="val">{{ results.propcal }} kcal/day</span>
      <div class="interp {{ results.propcal_cls }}">{{ results.propcal_interp }}</div>
    </div>
    {% elif results.propcal_error is defined %}
    <div class="error">{{ results.propcal_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ASPEN/SCCM energy &amp; protein targets</h2>
    <div class="formula">ASPEN/SCCM 2016 (no indirect calorimetry): BMI &lt; 30 → 25–30 kcal/kg and 1.2–2.0 g protein/kg actual weight; BMI 30–50 → 11–14 kcal/kg actual weight; BMI &gt; 50 → 22–25 kcal/kg IBW; obese protein 2.0 g/kg IBW (BMI 30–40) or 2.5 g/kg IBW (BMI ≥ 40)</div>
    <form method="POST" action="/#aspen">
      <input type="hidden" name="calc" value="aspen">
      <div class="field"><label>Actual weight (kg)</label><input type="number" name="as_wt" step="any" value="{{ form.as_wt or '' }}"></div>
      <div class="field"><label>Height (cm)</label><input type="number" name="as_ht" step="any" value="{{ form.as_ht or '' }}"></div>
      <div class="field"><label>Sex</label><select name="as_sex"><option value="male" {% if form.as_sex != 'female' %}selected{% endif %}>Male</option><option value="female" {% if form.as_sex == 'female' %}selected{% endif %}>Female</option></select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aspen is defined %}
    <div class="result" id="aspen">
      <span class="val">{{ results.aspen }}</span>
      <div class="interp {{ results.aspen_cls }}">{{ results.aspen_interp }}</div>
    </div>
    {% elif results.aspen_error is defined %}
    <div class="error">{{ results.aspen_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>KDIGO AKI stage</h2>
    <div class="formula">KDIGO 2012: Stage 1 Cr 1.5–1.9× baseline or ↑ ≥ 0.3 mg/dL, UO &lt; 0.5 mL/kg/h 6–12 h; Stage 2 Cr 2.0–2.9×, UO &lt; 0.5 ≥ 12 h; Stage 3 Cr ≥ 3× or ≥ 4.0 mg/dL or RRT, UO &lt; 0.3 ≥ 24 h or anuria ≥ 12 h</div>
    <form method="POST" action="/#kdigo">
      <input type="hidden" name="calc" value="kdigo">
      <div class="field"><label>Baseline creatinine (mg/dL)</label><input type="number" name="kd_base" step="any" value="{{ form.kd_base or '' }}"></div>
      <div class="field"><label>Current creatinine (mg/dL)</label><input type="number" name="kd_cur" step="any" value="{{ form.kd_cur or '' }}"></div>
      <div class="field"><label>Urine output (mL/kg/h, optional)</label><input type="number" name="kd_uo" step="any" value="{{ form.kd_uo or '' }}"></div>
      <div class="field"><label>UO duration (h)</label><input type="number" name="kd_hrs" step="any" value="{{ form.kd_hrs or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="kd_rrt" {% if form.kd_rrt %}checked{% endif %}> RRT initiated</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.kdigo is defined %}
    <div class="result" id="kdigo">
      <span class="val">{{ results.kdigo }}</span>
      <div class="interp {{ results.kdigo_cls }}">{{ results.kdigo_interp }}</div>
    </div>
    {% elif results.kdigo_error is defined %}
    <div class="error">{{ results.kdigo_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Furosemide stress test</h2>
    <div class="formula">Chawla 2013: furosemide 1.0 mg/kg IV (naive) or 1.5 mg/kg (prior loop exposure) in euvolaemic early AKI; replace UO mL-for-mL; UO &lt; 200 mL in 2 h predicts progression to KDIGO stage 3</div>
    <form method="POST" action="/#fst">
      <input type="hidden" name="calc" value="fst">
      <div class="field"><label>Weight (kg)</label><input type="number" name="fst_wt" step="any" value="{{ form.fst_wt or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="fst_exposed" {% if form.fst_exposed %}checked{% endif %}> Prior loop diuretic exposure</label></div>
      <div class="field"><label>Urine output at 2 h (mL, optional)</label><input type="number" name="fst_uo" step="any" value="{{ form.fst_uo or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fst is defined %}
    <div class="result" id="fst">
      <span class="val">{{ results.fst }}</span>
      <div class="interp {{ results.fst_cls }}">{{ results.fst_interp }}</div>
    </div>
    {% elif results.fst_error is defined %}
    <div class="error">{{ results.fst_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>CRRT effluent dose</h2>
    <div class="formula">KDIGO 2012: effluent = dialysate + replacement (pre + post) + net UF; deliver 20–25 mL/kg/h (prescribe ~25–30). Pre-dilution factor = Qp / (Qp + Q<sub>pre</sub>), Qp = Qb × 60 × (1 − Hct)</div>
    <form method="POST" action="/#crrt">
      <input type="hidden" name="calc" value="crrt">
      <div class="field"><label>Weight (kg)</label><input type="number" name="crrt_wt" step="any" value="{{ form.crrt_wt or '' }}"></div>
      <div class="field"><label>Dialysate (mL/h)</label><input type="number" name="crrt_dial" step="any" value="{{ form.crrt_dial or '' }}"></div>
      <div class="field"><label>Post-filter replacement (mL/h)</label><input type="number" name="crrt_post" step="any" value="{{ form.crrt_post or '' }}"></div>
      <div class="field"><label>Pre-filter replacement (mL/h)</label><input type="number" name="crrt_pre" step="any" value="{{ form.crrt_pre or '' }}"></div>
      <div class="field"><label>Net ultrafiltration (mL/h)</label><input type="number" name="crrt_uf" step="any" value="{{ form.crrt_uf or '' }}"></div>
      <div class="field"><label>Blood flow (mL/min, for pre-dilution)</label><input type="number" name="crrt_qb" step="any" value="{{ form.crrt_qb or '' }}"></div>
      <div class="field"><label>Haematocrit (fraction, default 0.30)</label><input type="number" name="crrt_hct" step="any" value="{{ form.crrt_hct or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.crrt is defined %}
    <div class="result" id="crrt">
      <span class="val">{{ results.crrt }}</span>
      <div class="interp {{ results.crrt_cls }}">{{ results.crrt_interp }}</div>
    </div>
    {% elif results.crrt_error is defined %}
    <div class="error">{{ results.crrt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Citrate accumulation (total/ionized Ca ratio)</h2>
    <div class="formula">RCA-CRRT: ratio = total Ca (mmol/L) / ionized Ca (mmol/L); gap = total − ionized. Ratio &gt; 2.5 suggests citrate accumulation; 2.1–2.5 borderline. mg/dL ÷ 4.008 = mmol/L</div>
    <form method="POST" action="/#citca">
      <input type="hidden" name="calc" value="citca">
      <div class="field"><label>Total calcium</label><input type="number" name="citca_tot" step="any" value="{{ form.citca_tot or '' }}"></div>
      <div class="field"><label>Total calcium unit</label><select name="citca_unit">
        <option value="mmol/L" {% if form.citca_unit != 'mg/dL' %}selected{% endif %}>mmol/L</option>
        <option value="mg/dL" {% if form.citca_unit == 'mg/dL' %}selected{% endif %}>mg/dL</option>
      </select></div>
      <div class="field"><label>Systemic ionized calcium (mmol/L)</label><input type="number" name="citca_ion" step="any" value="{{ form.citca_ion or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.citca is defined %}
    <div class="result" id="citca">
      <span class="val">{{ results.citca }}</span>
      <div class="interp {{ results.citca_cls }}">{{ results.citca_interp }}</div>
    </div>
    {% elif results.citca_error is defined %}
    <div class="error">{{ results.citca_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Mehran contrast nephropathy score</h2>
    <div class="formula">Mehran 2004: hypotension 5, IABP 5, CHF 5, age &gt; 75 4, anaemia 3, diabetes 3, contrast 1 per 100 mL, eGFR 40–60 2 / 20–40 4 / &lt; 20 6. ≤ 5 low, 6–10 moderate, 11–15 high, ≥ 16 very high</div>
    <form method="POST" action="/#mehran">
      <input type="hidden" name="calc" value="mehran">
      <div class="field"><label><input type="checkbox" name="meh_hypo" {% if form.meh_hypo %}checked{% endif %}> Hypotension (SBP &lt; 80 for ≥ 1 h needing inotropes/IABP)</label></div>
      <div class="field"><label><input type="checkbox" name="meh_iabp" {% if form.meh_iabp %}checked{% endif %}> Intra-aortic balloon pump</label></div>
      <div class="field"><label><input type="checkbox" name="meh_chf" {% if form.meh_chf %}checked{% endif %}> CHF (NYHA III/IV or pulmonary oedema)</label></div>
      <div class="field"><label><input type="checkbox" name="meh_anaemia" {% if form.meh_anaemia %}checked{% endif %}> Anaemia (Hct &lt; 39 % men, &lt; 36 % women)</label></div>
      <div class="field"><label><input type="checkbox" name="meh_dm" {% if form.meh_dm %}checked{% endif %}> Diabetes</label></div>
      <div class="field"><label>Age (years)</label><input type="number" name="meh_age" step="any" value="{{ form.meh_age or '' }}"></div>
      <div class="field"><label>Contrast volume (mL)</label><input type="number" name="meh_contrast" step="any" value="{{ form.meh_contrast or '' }}"></div>
      <div class="field"><label>eGFR (mL/min/1.73 m²)</label><input type="number" name="meh_egfr" step="any" value="{{ form.meh_egfr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mehran is defined %}
    <div class="result" id="mehran">
      <span class="val">{{ results.mehran }}</span>
      <div class="interp {{ results.mehran_cls }}">{{ results.mehran_interp }}</div>
    </div>
    {% elif results.mehran_error is defined %}
    <div class="error">{{ results.mehran_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Kinetic eGFR (non-steady-state AKI)</h2>
    <div class="formula">Chen 2013: KeGFR = (SSPCr × eGFR / mean Cr) × (1 − 24 × ΔCr / (Δt h × max ΔCr/day)); creatinine mg/dL, default max rise 1.5 mg/dL/day</div>
    <form method="POST" action="/#kegfr">
      <input type="hidden" name="calc" value="kegfr">
      <div class="field"><label>Baseline steady-state creatinine (mg/dL)</label><input type="number" name="keg_bcr" step="any" value="{{ form.keg_bcr or '' }}"></div>
      <div class="field"><label>Baseline eGFR (mL/min/1.73 m²)</label><input type="number" name="keg_begfr" step="any" value="{{ form.keg_begfr or '' }}"></div>
      <div class="field"><label>First creatinine (mg/dL)</label><input type="number" name="keg_cr1" step="any" value="{{ form.keg_cr1 or '' }}"></div>
      <div class="field"><label>Second creatinine (mg/dL)</label><input type="number" name="keg_cr2" step="any" value="{{ form.keg_cr2 or '' }}"></div>
      <div class="field"><label>Hours between samples</label><input type="number" name="keg_hours" step="any" value="{{ form.keg_hours or '' }}"></div>
      <div class="field"><label>Max creatinine rise/day (mg/dL)</label><input type="number" name="keg_max" step="any" value="{{ form.keg_max or '1.5' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.kegfr is defined %}
    <div class="result" id="kegfr">
      <span class="val">{{ results.kegfr }}</span>
      <div class="interp {{ results.kegfr_cls }}">{{ results.kegfr_interp }}</div>
    </div>
    {% elif results.kegfr_error is defined %}
    <div class="error">{{ results.kegfr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Dialysis adequacy (Daugirdas Kt/V · URR)</h2>
    <div class="formula">Daugirdas 1993: spKt/V = −ln(R − 0.008 × t) + (4 − 3.5R) × UF / W; R = post/pre BUN, t h, UF L, W post-weight kg. URR = (1 − R) × 100. KDOQI: spKt/V ≥ 1.2 (target 1.4), URR ≥ 65 %</div>
    <form method="POST" action="/#ktv">
      <input type="hidden" name="calc" value="ktv">
      <div class="field"><label>Pre-dialysis BUN (mg/dL)</label><input type="number" name="ktv_pre" step="any" value="{{ form.ktv_pre or '' }}"></div>
      <div class="field"><label>Post-dialysis BUN (mg/dL)</label><input type="number" name="ktv_post" step="any" value="{{ form.ktv_post or '' }}"></div>
      <div class="field"><label>Session length (h)</label><input type="number" name="ktv_hours" step="any" value="{{ form.ktv_hours or '' }}"></div>
      <div class="field"><label>Ultrafiltration volume (L)</label><input type="number" name="ktv_uf" step="any" value="{{ form.ktv_uf or '0' }}"></div>
      <div class="field"><label>Post-dialysis weight (kg)</label><input type="number" name="ktv_wt" step="any" value="{{ form.ktv_wt or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ktv is defined %}
    <div class="result" id="ktv">
      <span class="val">{{ results.ktv }}</span>
      <div class="interp {{ results.ktv_cls }}">{{ results.ktv_interp }}</div>
    </div>
    {% elif results.ktv_error is defined %}
    <div class="error">{{ results.ktv_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Electrolyte-free water clearance</h2>
    <div class="formula">EFWC = V × (1 − (UNa + UK) / PNa); optional CH₂O = V × (1 − Uosm / Posm). Positive = free-water loss (Na rises), negative = retention (Na falls) (Rose 1986)</div>
    <form method="POST" action="/#efwc">
      <input type="hidden" name="calc" value="efwc">
      <div class="field"><label>Urine output (mL/day)</label><input type="number" name="efwc_v" step="any" value="{{ form.efwc_v or '' }}"></div>
      <div class="field"><label>Urine Na (mmol/L)</label><input type="number" name="efwc_una" step="any" value="{{ form.efwc_una or '' }}"></div>
      <div class="field"><label>Urine K (mmol/L)</label><input type="number" name="efwc_uk" step="any" value="{{ form.efwc_uk or '' }}"></div>
      <div class="field"><label>Plasma Na (mmol/L)</label><input type="number" name="efwc_pna" step="any" value="{{ form.efwc_pna or '' }}"></div>
      <div class="field"><label>Urine osmolality (optional, mOsm/kg)</label><input type="number" name="efwc_uosm" step="any" value="{{ form.efwc_uosm or '' }}"></div>
      <div class="field"><label>Plasma osmolality (optional, mOsm/kg)</label><input type="number" name="efwc_posm" step="any" value="{{ form.efwc_posm or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.efwc is defined %}
    <div class="result" id="efwc">
      <span class="val">{{ results.efwc }}</span>
      <div class="interp {{ results.efwc_cls }}">{{ results.efwc_interp }}</div>
    </div>
    {% elif results.efwc_error is defined %}
    <div class="error">{{ results.efwc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine protein:creatinine ratio</h2>
    <div class="formula">UPCR (mg/g) = urine protein (mg/dL) / urine creatinine (mg/dL) × 1000 ≈ 24-h protein (mg/day); ≥ 3500 nephrotic range (KDIGO 2012)</div>
    <form method="POST" action="/#upcr">
      <input type="hidden" name="calc" value="upcr">
      <div class="field"><label>Urine protein (mg/dL)</label><input type="number" name="upcr_prot" step="any" value="{{ form.upcr_prot or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="upcr_cr" step="any" value="{{ form.upcr_cr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.upcr is defined %}
    <div class="result" id="upcr">
      <span class="val">{{ results.upcr }}</span>
      <div class="interp {{ results.upcr_cls }}">{{ results.upcr_interp }}</div>
    </div>
    {% elif results.upcr_error is defined %}
    <div class="error">{{ results.upcr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Measured creatinine clearance (timed urine)</h2>
    <div class="formula">CrCl (mL/min) = UCr × V / (PCr × t min); normalised × 1.73 / BSA; overestimates GFR ~10–20 % (tubular secretion)</div>
    <form method="POST" action="/#mcrcl">
      <input type="hidden" name="calc" value="mcrcl">
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="mcrcl_ucr" step="any" value="{{ form.mcrcl_ucr or '' }}"></div>
      <div class="field"><label>Urine volume (mL)</label><input type="number" name="mcrcl_vol" step="any" value="{{ form.mcrcl_vol or '' }}"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label><input type="number" name="mcrcl_pcr" step="any" value="{{ form.mcrcl_pcr or '' }}"></div>
      <div class="field"><label>Collection time (min, default 1440)</label><input type="number" name="mcrcl_min" step="any" value="{{ form.mcrcl_min or '' }}"></div>
      <div class="field"><label>BSA (m², optional)</label><input type="number" name="mcrcl_bsa" step="any" value="{{ form.mcrcl_bsa or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mcrcl is defined %}
    <div class="result" id="mcrcl">
      <span class="val">{{ results.mcrcl }}</span>
      <div class="interp {{ results.mcrcl_cls }}">{{ results.mcrcl_interp }}</div>
    </div>
    {% elif results.mcrcl_error is defined %}
    <div class="error">{{ results.mcrcl_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Renal failure index</h2>
    <div class="formula">RFI = UNa / (UCr / PCr); &lt; 1 prerenal, &gt; 2 intrinsic/ATN (Miller 1978); confounded by diuretics</div>
    <form method="POST" action="/#rfi">
      <input type="hidden" name="calc" value="rfi">
      <div class="field"><label>Urine Na (mmol/L)</label><input type="number" name="rfi_una" step="any" value="{{ form.rfi_una or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="rfi_ucr" step="any" value="{{ form.rfi_ucr or '' }}"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label><input type="number" name="rfi_pcr" step="any" value="{{ form.rfi_pcr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rfi is defined %}
    <div class="result" id="rfi">
      <span class="val">{{ results.rfi }}</span>
      <div class="interp {{ results.rfi_cls }}">{{ results.rfi_interp }}</div>
    </div>
    {% elif results.rfi_error is defined %}
    <div class="error">{{ results.rfi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>BUN:creatinine ratio</h2>
    <div class="formula">Ratio = BUN / creatinine (mg/dL); &gt; 20 prerenal / upper GI bleed / catabolism, 10–20 normal, &lt; 10 intrinsic / low protein / liver disease</div>
    <form method="POST" action="/#bcr">
      <input type="hidden" name="calc" value="bcr">
      <div class="field"><label>BUN (mg/dL)</label><input type="number" name="bcr_bun" step="any" value="{{ form.bcr_bun or '' }}"></div>
      <div class="field"><label>Creatinine (mg/dL)</label><input type="number" name="bcr_cr" step="any" value="{{ form.bcr_cr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bcr is defined %}
    <div class="result" id="bcr">
      <span class="val">{{ results.bcr }}</span>
      <div class="interp {{ results.bcr_cls }}">{{ results.bcr_interp }}</div>
    </div>
    {% elif results.bcr_error is defined %}
    <div class="error">{{ results.bcr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Fractional excretion of magnesium</h2>
    <div class="formula">FEMg % = (UMg × PCr) / (0.7 × PMg × UCr) × 100; in hypomagnesaemia &gt; 2 % renal wasting, &lt; 2 % extrarenal (GI) loss</div>
    <form method="POST" action="/#femg">
      <input type="hidden" name="calc" value="femg">
      <div class="field"><label>Urine Mg (mg/dL)</label><input type="number" name="femg_umg" step="any" value="{{ form.femg_umg or '' }}"></div>
      <div class="field"><label>Plasma Mg (mg/dL)</label><input type="number" name="femg_pmg" step="any" value="{{ form.femg_pmg or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="femg_ucr" step="any" value="{{ form.femg_ucr or '' }}"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label><input type="number" name="femg_pcr" step="any" value="{{ form.femg_pcr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.femg is defined %}
    <div class="result" id="femg">
      <span class="val">{{ results.femg }}</span>
      <div class="interp {{ results.femg_cls }}">{{ results.femg_interp }}</div>
    </div>
    {% elif results.femg_error is defined %}
    <div class="error">{{ results.femg_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>TmP/GFR (renal phosphate threshold)</h2>
    <div class="formula">TRP = 1 − (UPO₄ × PCr) / (PPO₄ × UCr); TmP/GFR = TRP × PPO₄ if TRP ≤ 0.86, else 0.3 × TRP / (1 − 0.8 × TRP) × PPO₄</div>
    <form method="POST" action="/#tmpgfr">
      <input type="hidden" name="calc" value="tmpgfr">
      <div class="field"><label>Urine phosphate (mg/dL)</label><input type="number" name="tmpgfr_upo4" step="any" value="{{ form.tmpgfr_upo4 or '' }}"></div>
      <div class="field"><label>Plasma phosphate (mg/dL)</label><input type="number" name="tmpgfr_ppo4" step="any" value="{{ form.tmpgfr_ppo4 or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="tmpgfr_ucr" step="any" value="{{ form.tmpgfr_ucr or '' }}"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label><input type="number" name="tmpgfr_pcr" step="any" value="{{ form.tmpgfr_pcr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.tmpgfr is defined %}
    <div class="result" id="tmpgfr">
      <span class="val">{{ results.tmpgfr }}</span>
      <div class="interp {{ results.tmpgfr_cls }}">{{ results.tmpgfr_interp }}</div>
    </div>
    {% elif results.tmpgfr_error is defined %}
    <div class="error">{{ results.tmpgfr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine potassium:creatinine ratio</h2>
    <div class="formula">K/Cr (mEq/g) = UK (mEq/L) × 100 / UCr (mg/dL); in hypokalaemia &gt; 13 mEq/g (≈ 1.5 mEq/mmol) renal wasting, ≤ 13 GI loss / shift / poor intake</div>
    <form method="POST" action="/#ukcr">
      <input type="hidden" name="calc" value="ukcr">
      <div class="field"><label>Urine K (mEq/L)</label><input type="number" name="ukcr_uk" step="any" value="{{ form.ukcr_uk or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="ukcr_ucr" step="any" value="{{ form.ukcr_ucr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ukcr is defined %}
    <div class="result" id="ukcr">
      <span class="val">{{ results.ukcr }}</span>
      <div class="interp {{ results.ukcr_cls }}">{{ results.ukcr_interp }}</div>
    </div>
    {% elif results.ukcr_error is defined %}
    <div class="error">{{ results.ukcr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Fractional excretion of uric acid</h2>
    <div class="formula">FEUA % = (UUA × PCr) / (PUA × UCr) × 100; in hypotonic hyponatraemia &gt; 12 % supports SIADH, &lt; 8 % argues against, 8–12 % indeterminate</div>
    <form method="POST" action="/#feua">
      <input type="hidden" name="calc" value="feua">
      <div class="field"><label>Urine uric acid (mg/dL)</label><input type="number" name="feua_uua" step="any" value="{{ form.feua_uua or '' }}"></div>
      <div class="field"><label>Plasma uric acid (mg/dL)</label><input type="number" name="feua_pua" step="any" value="{{ form.feua_pua or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="feua_ucr" step="any" value="{{ form.feua_ucr or '' }}"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label><input type="number" name="feua_pcr" step="any" value="{{ form.feua_pcr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.feua is defined %}
    <div class="result" id="feua">
      <span class="val">{{ results.feua }}</span>
      <div class="interp {{ results.feua_cls }}">{{ results.feua_interp }}</div>
    </div>
    {% elif results.feua_error is defined %}
    <div class="error">{{ results.feua_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Furst ratio (fluid restriction response)</h2>
    <div class="formula">Ratio = (UNa + UK) / PNa; in hypotonic hyponatraemia &lt; 0.5 restrict to ~1 L/day, 0.5–1.0 ~0.5 L/day, &gt; 1.0 restriction alone unlikely to work</div>
    <form method="POST" action="/#furst">
      <input type="hidden" name="calc" value="furst">
      <div class="field"><label>Urine Na (mmol/L)</label><input type="number" name="furst_una" step="any" value="{{ form.furst_una or '' }}"></div>
      <div class="field"><label>Urine K (mmol/L)</label><input type="number" name="furst_uk" step="any" value="{{ form.furst_uk or '' }}"></div>
      <div class="field"><label>Plasma Na (mmol/L)</label><input type="number" name="furst_pna" step="any" value="{{ form.furst_pna or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.furst is defined %}
    <div class="result" id="furst">
      <span class="val">{{ results.furst }}</span>
      <div class="interp {{ results.furst_cls }}">{{ results.furst_interp }}</div>
    </div>
    {% elif results.furst_error is defined %}
    <div class="error">{{ results.furst_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Urine osmolal gap (NH₄⁺ estimate)</h2>
    <div class="formula">UOG = Uosm − [2 × (UNa + UK) + urea N / 2.8 + glucose / 18]; NH₄⁺ ≈ UOG / 2; in normal anion gap acidosis &lt; 150 impaired NH₄⁺ excretion (RTA), &gt; 400 appropriate</div>
    <form method="POST" action="/#uog">
      <input type="hidden" name="calc" value="uog">
      <div class="field"><label>Urine osmolality (mOsm/kg)</label><input type="number" name="uog_uosm" step="any" value="{{ form.uog_uosm or '' }}"></div>
      <div class="field"><label>Urine Na (mmol/L)</label><input type="number" name="uog_una" step="any" value="{{ form.uog_una or '' }}"></div>
      <div class="field"><label>Urine K (mmol/L)</label><input type="number" name="uog_uk" step="any" value="{{ form.uog_uk or '' }}"></div>
      <div class="field"><label>Urine urea nitrogen (mg/dL)</label><input type="number" name="uog_uun" step="any" value="{{ form.uog_uun or '' }}"></div>
      <div class="field"><label>Urine glucose (mg/dL, optional)</label><input type="number" name="uog_ugl" step="any" value="{{ form.uog_ugl or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.uog is defined %}
    <div class="result" id="uog">
      <span class="val">{{ results.uog }}</span>
      <div class="interp {{ results.uog_cls }}">{{ results.uog_interp }}</div>
    </div>
    {% elif results.uog_error is defined %}
    <div class="error">{{ results.uog_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Calcium:creatinine clearance ratio</h2>
    <div class="formula">CCCR = (UCa × PCr) / (PCa × UCr); in PTH-dependent hypercalcaemia &lt; 0.01 suggests FHH, &gt; 0.02 primary hyperparathyroidism, 0.01–0.02 indeterminate</div>
    <form method="POST" action="/#cccr">
      <input type="hidden" name="calc" value="cccr">
      <div class="field"><label>Urine calcium (mg/dL)</label><input type="number" name="cccr_uca" step="any" value="{{ form.cccr_uca or '' }}"></div>
      <div class="field"><label>Plasma total calcium (mg/dL)</label><input type="number" name="cccr_pca" step="any" value="{{ form.cccr_pca or '' }}"></div>
      <div class="field"><label>Urine creatinine (mg/dL)</label><input type="number" name="cccr_ucr" step="any" value="{{ form.cccr_ucr or '' }}"></div>
      <div class="field"><label>Plasma creatinine (mg/dL)</label><input type="number" name="cccr_pcr" step="any" value="{{ form.cccr_pcr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cccr is defined %}
    <div class="result" id="cccr">
      <span class="val">{{ results.cccr }}</span>
      <div class="interp {{ results.cccr_cls }}">{{ results.cccr_interp }}</div>
    </div>
    {% elif results.cccr_error is defined %}
    <div class="error">{{ results.cccr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ICH score (intracerebral haemorrhage)</h2>
    <div class="formula">Hemphill 2001: GCS 3–4 = 2, 5–12 = 1, 13–15 = 0 · volume ≥ 30 mL 1 · intraventricular extension 1 · infratentorial origin 1 · age ≥ 80 1 (0–6). Volume ≈ A × B × C / 2 (cm)</div>
    <form method="POST" action="/#ich">
      <input type="hidden" name="calc" value="ich">
      <div class="field"><label>GCS (3–15)</label><input type="number" name="ich_gcs" min="3" max="15" step="1" value="{{ form.ich_gcs or '' }}"></div>
      <div class="field"><label>Haematoma volume (mL)</label><input type="number" name="ich_vol" step="any" value="{{ form.ich_vol or '' }}"></div>
      <div class="field"><label>Age (years)</label><input type="number" name="ich_age" step="any" value="{{ form.ich_age or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="ich_ivh" value="1" {% if form.ich_ivh %}checked{% endif %}> Intraventricular extension</label></div>
      <div class="field"><label><input type="checkbox" name="ich_infra" value="1" {% if form.ich_infra %}checked{% endif %}> Infratentorial origin</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ich is defined %}
    <div class="result" id="ich">
      <span class="val">{{ results.ich }}</span>
      <div class="interp {{ results.ich_cls }}">{{ results.ich_interp }}</div>
    </div>
    {% elif results.ich_error is defined %}
    <div class="error">{{ results.ich_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>WFNS grade (subarachnoid haemorrhage)</h2>
    <div class="formula">WFNS 1988: GCS 15 = I · 13–14 without motor deficit = II · 13–14 with motor deficit = III · 7–12 = IV · 3–6 = V</div>
    <form method="POST" action="/#wfns">
      <input type="hidden" name="calc" value="wfns">
      <div class="field"><label>GCS (3–15)</label><input type="number" name="wfns_gcs" min="3" max="15" step="1" value="{{ form.wfns_gcs or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="wfns_motor" value="1" {% if form.wfns_motor %}checked{% endif %}> Motor deficit</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.wfns is defined %}
    <div class="result" id="wfns">
      <span class="val">{{ results.wfns }}</span>
      <div class="interp {{ results.wfns_cls }}">{{ results.wfns_interp }}</div>
    </div>
    {% elif results.wfns_error is defined %}
    <div class="error">{{ results.wfns_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Modified Fisher scale (vasospasm risk in SAH)</h2>
    <div class="formula">Frontera 2006, CT: no SAH or IVH = 0 · thin SAH = 1, with IVH = 2 · thick SAH = 3, with IVH = 4</div>
    <form method="POST" action="/#mfs">
      <input type="hidden" name="calc" value="mfs">
      <div class="field"><label>Subarachnoid blood on CT</label><select name="mfs_sah">
        <option value="none" {% if form.mfs_sah not in ('thin', 'thick') %}selected{% endif %}>None</option>
        <option value="thin" {% if form.mfs_sah == 'thin' %}selected{% endif %}>Thin (focal or diffuse)</option>
        <option value="thick" {% if form.mfs_sah == 'thick' %}selected{% endif %}>Thick (focal or diffuse)</option>
      </select></div>
      <div class="field"><label><input type="checkbox" name="mfs_ivh" value="1" {% if form.mfs_ivh %}checked{% endif %}> Intraventricular haemorrhage</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mfs is defined %}
    <div class="result" id="mfs">
      <span class="val">{{ results.mfs }}</span>
      <div class="interp {{ results.mfs_cls }}">{{ results.mfs_interp }}</div>
    </div>
    {% elif results.mfs_error is defined %}
    <div class="error">{{ results.mfs_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>FOUR score (coma, usable when intubated)</h2>
    <div class="formula">Wijdicks 2005: eye + motor + brainstem reflexes + respiration, 0–4 each (0–16); lower = deeper coma</div>
    <form method="POST" action="/#fourscore">
      <input type="hidden" name="calc" value="fourscore">
      {% for item, levels in four_score_items %}
      {% set key = 'fours_' ~ loop.index0 %}
      <div class="field"><label>{{ item }}</label><select name="{{ key }}">
        {% for desc in levels|reverse %}
        {% set pts = (4 - loop.index0)|string %}
        <option value="{{ pts }}" {% if form[key] == pts %}selected{% endif %}>{{ pts }} — {{ desc }}</option>
        {% endfor %}
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.fourscore is defined %}
    <div class="result" id="fourscore">
      <span class="val">{{ results.fourscore }}</span>
      <div class="interp {{ results.fourscore_cls }}">{{ results.fourscore_interp }}</div>
    </div>
    {% elif results.fourscore_error is defined %}
    <div class="error">{{ results.fourscore_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Hunt and Hess grade (subarachnoid haemorrhage)</h2>
    <div class="formula">Hunt &amp; Hess 1968: clinical grade 1–5; + 1 grade for serious systemic disease or severe angiographic vasospasm (capped at 5)</div>
    <form method="POST" action="/#hh">
      <input type="hidden" name="calc" value="hh">
      <div class="field"><label>Clinical picture</label><select name="hh_level">
        {% for desc in hunt_hess_levels %}
        <option value="{{ loop.index }}" {% if form.hh_level == loop.index|string %}selected{% endif %}>{{ loop.index }} — {{ desc }}</option>
        {% endfor %}
      </select></div>
      <div class="field"><label><input type="checkbox" name="hh_sys" value="1" {% if form.hh_sys %}checked{% endif %}> Serious systemic disease or severe angiographic vasospasm</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.hh is defined %}
    <div class="result" id="hh">
      <span class="val">{{ results.hh }}</span>
      <div class="interp {{ results.hh_cls }}">{{ results.hh_interp }}</div>
    </div>
    {% elif results.hh_error is defined %}
    <div class="error">{{ results.hh_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ABC/2 haematoma volume (intracerebral haemorrhage)</h2>
    <div class="formula">Kothari 1996, CT: volume (mL) = A × B × C / 2; C = slices × thickness. Modified variant weights slices by area vs index slice: &gt; 75 % = 1 · 25–75 % = 0.5 · &lt; 25 % = 0</div>
    <form method="POST" action="/#abc2">
      <input type="hidden" name="calc" value="abc2">
      <div class="field"><label>A — largest diameter (cm)</label><input type="number" name="abc2_a" step="any" value="{{ form.abc2_a or '' }}"></div>
      <div class="field"><label>B — largest diameter perpendicular to A, same slice (cm)</label><input type="number" name="abc2_b" step="any" value="{{ form.abc2_b or '' }}"></div>
      <div class="field"><label>Slices with haemorrhage (halves allowed for modified variant)</label><input type="number" name="abc2_n" step="0.5" value="{{ form.abc2_n or '' }}"></div>
      <div class="field"><label>Slice thickness (mm)</label><input type="number" name="abc2_mm" step="any" value="{{ form.abc2_mm or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.abc2 is defined %}
    <div class="result" id="abc2">
      <span class="val">{{ results.abc2 }}</span>
      <div class="interp {{ results.abc2_cls }}">{{ results.abc2_interp }}</div>
    </div>
    {% elif results.abc2_error is defined %}
    <div class="error">{{ results.abc2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ABCD² score (stroke risk after TIA)</h2>
    <div class="formula">Johnston 2007: age ≥ 60 1 · BP ≥ 140/90 1 · unilateral weakness 2, speech disturbance without weakness 1 · duration ≥ 60 min 2, 10–59 min 1 · diabetes 1 (0–7)</div>
    <form method="POST" action="/#abcd2">
      <input type="hidden" name="calc" value="abcd2">
      <div class="field"><label>Age (years)</label><input type="number" name="abcd2_age" step="any" value="{{ form.abcd2_age or '' }}"></div>
      <div class="field"><label>Systolic BP at first assessment (mmHg)</label><input type="number" name="abcd2_sbp" step="any" value="{{ form.abcd2_sbp or '' }}"></div>
      <div class="field"><label>Diastolic BP at first assessment (mmHg)</label><input type="number" name="abcd2_dbp" step="any" value="{{ form.abcd2_dbp or '' }}"></div>
      <div class="field"><label>Clinical features</label><select name="abcd2_clin">
        <option value="other" {% if form.abcd2_clin not in ('speech', 'weakness') %}selected{% endif %}>Other symptoms</option>
        <option value="speech" {% if form.abcd2_clin == 'speech' %}selected{% endif %}>Speech disturbance without weakness</option>
        <option value="weakness" {% if form.abcd2_clin == 'weakness' %}selected{% endif %}>Unilateral weakness</option>
      </select></div>
      <div class="field"><label>Symptom duration (min)</label><input type="number" name="abcd2_dur" step="any" value="{{ form.abcd2_dur or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="abcd2_dm" value="1" {% if form.abcd2_dm %}checked{% endif %}> Diabetes</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.abcd2 is defined %}
    <div class="result" id="abcd2">
      <span class="val">{{ results.abcd2 }}</span>
      <div class="interp {{ results.abcd2_cls }}">{{ results.abcd2_interp }}</div>
    </div>
    {% elif results.abcd2_error is defined %}
    <div class="error">{{ results.abcd2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>NIHSS (stroke severity)</h2>
    <div class="formula">NIH Stroke Scale: 15 items, total 0–42; 0 none · 1–4 minor · 5–15 moderate · 16–20 moderate to severe · 21–42 severe. UN = untestable, adds 0</div>
    <form method="POST" action="/#nihss">
      <input type="hidden" name="calc" value="nihss">
      {% for item, levels, untestable_ok in nihss_items %}
      {% set key = 'nihss_' ~ loop.index0 %}
      <div class="field"><label>{{ item }}</label><select name="{{ key }}">
        {% for desc in levels %}
        <option value="{{ loop.index0 }}" {% if form[key] == loop.index0|string %}selected{% endif %}>{{ loop.index0 }} — {{ desc }}</option>
        {% endfor %}
        {% if untestable_ok %}
        <option value="UN" {% if form[key] == 'UN' %}selected{% endif %}>UN — Untestable</option>
        {% endif %}
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nihss is defined %}
    <div class="result" id="nihss">
      <span class="val">{{ results.nihss }}</span>
      <div class="interp {{ results.nihss_cls }}">{{ results.nihss_interp }}</div>
    </div>
    {% elif results.nihss_error is defined %}
    <div class="error">{{ results.nihss_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Revised Trauma Score (RTS)</h2>
    <div class="formula">Champion 1989: RTS = 0.9368 × GCS code + 0.7326 × SBP code + 0.2908 × RR code (0–7.8408). Codes 4/3/2/1/0: GCS 13–15/9–12/6–8/4–5/3 · SBP &gt; 89/76–89/50–75/1–49/0 · RR 10–29/&gt; 29/6–9/1–5/0. Triage RTS = sum of codes (0–12)</div>
    <form method="POST" action="/#rts">
      <input type="hidden" name="calc" value="rts">
      <div class="field"><label>GCS (3–15)</label><input type="number" name="rts_gcs" min="3" max="15" step="1" value="{{ form.rts_gcs or '' }}"></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" name="rts_sbp" min="0" step="any" value="{{ form.rts_sbp or '' }}"></div>
      <div class="field"><label>Respiratory rate (/min)</label><input type="number" name="rts_rr" min="0" step="any" value="{{ form.rts_rr or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rts is defined %}
    <div class="result" id="rts">
      <span class="val">{{ results.rts }}</span>
      <div class="interp {{ results.rts_cls }}">{{ results.rts_interp }}</div>
    </div>
    {% elif results.rts_error is defined %}
    <div class="error">{{ results.rts_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Injury Severity Score (ISS)</h2>
    <div class="formula">Baker 1974: ISS = A² + B² + C², the three highest AIS codes from different body regions (0–75); any AIS 6 = 75. Enter the worst AIS code per region</div>
    <form method="POST" action="/#iss">
      <input type="hidden" name="calc" value="iss">
      {% for region in iss_regions %}
      {% set key = 'iss_' ~ loop.index0 %}
      <div class="field"><label>{{ region }}</label><select name="{{ key }}">
        {% for desc in ('No injury', 'Minor', 'Moderate', 'Serious', 'Severe', 'Critical', 'Maximal (currently untreatable)') %}
        <option value="{{ loop.index0 }}" {% if form[key] == loop.index0|string %}selected{% endif %}>{{ loop.index0 }} — {{ desc }}</option>
        {% endfor %}
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.iss is defined %}
    <div class="result" id="iss">
      <span class="val">{{ results.iss }}</span>
      <div class="interp {{ results.iss_cls }}">{{ results.iss_interp }}</div>
    </div>
    {% elif results.iss_error is defined %}
    <div class="error">{{ results.iss_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>TRISS (probability of survival after trauma)</h2>
    <div class="formula">Boyd 1987, MTOS coefficients: Ps = 1 / (1 + e⁻ᵇ); blunt b = −0.4499 + 0.8085 × RTS − 0.0835 × ISS − 1.7430 × age index; penetrating b = −2.5355 + 0.9934 × RTS − 0.0651 × ISS − 1.1360 × age index. Age index = 1 if ≥ 55 y; blunt set used for all under 15 y</div>
    <form method="POST" action="/#triss">
      <input type="hidden" name="calc" value="triss">
      <div class="field"><label>Weighted RTS (0–7.8408, not the triage RTS)</label><input type="number" name="triss_rts" min="0" max="7.8408" step="any" value="{{ form.triss_rts or '' }}"></div>
      <div class="field"><label>ISS (0–75)</label><input type="number" name="triss_iss" min="0" max="75" step="1" value="{{ form.triss_iss or '' }}"></div>
      <div class="field"><label>Age (years)</label><input type="number" name="triss_age" min="0" step="any" value="{{ form.triss_age or '' }}"></div>
      <div class="field"><label>Mechanism</label><select name="triss_mech">
        <option value="blunt" {% if form.triss_mech != 'penetrating' %}selected{% endif %}>Blunt</option>
        <option value="penetrating" {% if form.triss_mech == 'penetrating' %}selected{% endif %}>Penetrating</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.triss is defined %}
    <div class="result" id="triss">
      <span class="val">{{ results.triss }}</span>
      <div class="interp {{ results.triss_cls }}">{{ results.triss_interp }}</div>
    </div>
    {% elif results.triss_error is defined %}
    <div class="error">{{ results.triss_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ABC score (massive transfusion in trauma)</h2>
    <div class="formula">Nunez 2009: penetrating mechanism 1 · arrival SBP ≤ 90 mmHg 1 · arrival HR ≥ 120 /min 1 · positive FAST 1 (0–4); ≥ 2 predicts massive transfusion</div>
    <form method="POST" action="/#abcmt">
      <input type="hidden" name="calc" value="abcmt">
      <div class="field"><label>Systolic BP on arrival (mmHg)</label><input type="number" name="abcmt_sbp" min="0" step="any" value="{{ form.abcmt_sbp or '' }}"></div>
      <div class="field"><label>Heart rate on arrival (/min)</label><input type="number" name="abcmt_hr" min="0" step="any" value="{{ form.abcmt_hr or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="abcmt_pen" value="1" {% if form.abcmt_pen %}checked{% endif %}> Penetrating mechanism</label></div>
      <div class="field"><label><input type="checkbox" name="abcmt_fast" value="1" {% if form.abcmt_fast %}checked{% endif %}> Positive FAST</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.abcmt is defined %}
    <div class="result" id="abcmt">
      <span class="val">{{ results.abcmt }}</span>
      <div class="interp {{ results.abcmt_cls }}">{{ results.abcmt_interp }}</div>
    </div>
    {% elif results.abcmt_error is defined %}
    <div class="error">{{ results.abcmt_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Vasoactive-Inotropic Score (VIS)</h2>
    <div class="formula">Gaies 2010: dopamine + dobutamine + 100 × epinephrine + 100 × norepinephrine + 10 × milrinone + 10 000 × vasopressin (U/kg/min). Leave drugs not running blank</div>
    <form method="POST" action="/#vis">
      <input type="hidden" name="calc" value="vis">
      <div class="field"><label>Dopamine (mcg/kg/min)</label><input type="number" name="vis_dopa" min="0" step="any" value="{{ form.vis_dopa or '' }}"></div>
      <div class="field"><label>Dobutamine (mcg/kg/min)</label><input type="number" name="vis_dobu" min="0" step="any" value="{{ form.vis_dobu or '' }}"></div>
      <div class="field"><label>Epinephrine (mcg/kg/min)</label><input type="number" name="vis_epi" min="0" step="any" value="{{ form.vis_epi or '' }}"></div>
      <div class="field"><label>Norepinephrine (mcg/kg/min)</label><input type="number" name="vis_norepi" min="0" step="any" value="{{ form.vis_norepi or '' }}"></div>
      <div class="field"><label>Milrinone (mcg/kg/min)</label><input type="number" name="vis_mil" min="0" step="any" value="{{ form.vis_mil or '' }}"></div>
      <div class="field"><label>Vasopressin (U/min — not per kg, not per hour)</label><input type="number" name="vis_vaso" min="0" step="any" value="{{ form.vis_vaso or '' }}"></div>
      <div class="field"><label>Weight (kg) — needed only with vasopressin</label><input type="number" name="vis_wt" min="0" step="any" value="{{ form.vis_wt or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.vis is defined %}
    <div class="result" id="vis">
      <span class="val">{{ results.vis }}</span>
      <div class="interp {{ results.vis_cls }}">{{ results.vis_interp }}</div>
    </div>
    {% elif results.vis_error is defined %}
    <div class="error">{{ results.vis_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>LRINEC score (necrotising fasciitis)</h2>
    <div class="formula">Wong 2004: CRP ≥ 150 mg/L 4 · WBC 15–25 1, &gt; 25 2 · Hb 11–13.5 g/dL 1, &lt; 11 2 · Na &lt; 135 2 · creatinine &gt; 1.6 mg/dL 2 · glucose &gt; 180 mg/dL 1 (0–13)</div>
    <form method="POST" action="/#lrinec">
      <input type="hidden" name="calc" value="lrinec">
      <div class="field"><label>CRP (mg/L — not mg/dL)</label><input type="number" name="lrinec_crp" min="0" step="any" value="{{ form.lrinec_crp or '' }}"></div>
      <div class="field"><label>WBC (×10⁹/L)</label><input type="number" name="lrinec_wbc" min="0" step="any" value="{{ form.lrinec_wbc or '' }}"></div>
      <div class="field"><label>Haemoglobin (g/dL)</label><input type="number" name="lrinec_hb" min="0" step="any" value="{{ form.lrinec_hb or '' }}"></div>
      <div class="field"><label>Sodium (mmol/L)</label><input type="number" name="lrinec_na" min="0" step="any" value="{{ form.lrinec_na or '' }}"></div>
      <div class="field"><label>Creatinine (mg/dL)</label><input type="number" name="lrinec_cr" min="0" step="any" value="{{ form.lrinec_cr or '' }}"></div>
      <div class="field"><label>Glucose (mg/dL)</label><input type="number" name="lrinec_glu" min="0" step="any" value="{{ form.lrinec_glu or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lrinec is defined %}
    <div class="result" id="lrinec">
      <span class="val">{{ results.lrinec }}</span>
      <div class="interp {{ results.lrinec_cls }}">{{ results.lrinec_interp }}</div>
    </div>
    {% elif results.lrinec_error is defined %}
    <div class="error">{{ results.lrinec_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SCORTEN (SJS / TEN mortality)</h2>
    <div class="formula">Bastuji-Garin 2000, 1 point each: age &gt; 40 · malignancy · HR &gt; 120 · detachment &gt; 10 % BSA · urea &gt; 10 mmol/L · glucose &gt; 14 mmol/L · HCO₃⁻ &lt; 20 mmol/L (0–7)</div>
    <form method="POST" action="/#scorten">
      <input type="hidden" name="calc" value="scorten">
      <div class="field"><label>Age (years)</label><input type="number" name="scorten_age" min="0" step="any" value="{{ form.scorten_age or '' }}"></div>
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="scorten_hr" min="0" step="any" value="{{ form.scorten_hr or '' }}"></div>
      <div class="field"><label>Epidermal detachment (% BSA)</label><input type="number" name="scorten_bsa" min="0" step="any" value="{{ form.scorten_bsa or '' }}"></div>
      <div class="field"><label>Serum urea (mmol/L; BUN mg/dL × 0.357)</label><input type="number" name="scorten_urea" min="0" step="any" value="{{ form.scorten_urea or '' }}"></div>
      <div class="field"><label>Glucose (mmol/L; mg/dL ÷ 18)</label><input type="number" name="scorten_glu" min="0" step="any" value="{{ form.scorten_glu or '' }}"></div>
      <div class="field"><label>Bicarbonate (mmol/L)</label><input type="number" name="scorten_hco3" min="0" step="any" value="{{ form.scorten_hco3 or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="scorten_ca" value="1" {% if form.scorten_ca %}checked{% endif %}> Associated malignancy</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.scorten is defined %}
    <div class="result" id="scorten">
      <span class="val">{{ results.scorten }}</span>
      <div class="interp {{ results.scorten_cls }}">{{ results.scorten_interp }}</div>
    </div>
    {% elif results.scorten_error is defined %}
    <div class="error">{{ results.scorten_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Revised Baux Score (burn mortality)</h2>
    <div class="formula">Osler 2010: age + % TBSA burned + 17 if inhalation injury (partial- and full-thickness burns only)</div>
    <form method="POST" action="/#rbaux">
      <input type="hidden" name="calc" value="rbaux">
      <div class="field"><label>Age (years)</label><input type="number" name="rbaux_age" min="0" step="any" value="{{ form.rbaux_age or '' }}"></div>
      <div class="field"><label>TBSA burned (%)</label><input type="number" name="rbaux_tbsa" min="0" max="100" step="any" value="{{ form.rbaux_tbsa or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="rbaux_inh" value="1" {% if form.rbaux_inh %}checked{% endif %}> Inhalation injury</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rbaux is defined %}
    <div class="result" id="rbaux">
      <span class="val">{{ results.rbaux }}</span>
      <div class="interp {{ results.rbaux_cls }}">{{ results.rbaux_interp }}</div>
    </div>
    {% elif results.rbaux_error is defined %}
    <div class="error">{{ results.rbaux_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Abbreviated Burn Severity Index (ABSI)</h2>
    <div class="formula">Tobiasen 1982: female 1 · age 0–20 1, 21–40 2, 41–60 3, 61–80 4, &gt; 80 5 · inhalation injury 1 · full-thickness burn 1 · TBSA 1 per started 10 % (2–18)</div>
    <form method="POST" action="/#absi">
      <input type="hidden" name="calc" value="absi">
      <div class="field"><label>Age (years)</label><input type="number" name="absi_age" min="0" step="any" value="{{ form.absi_age or '' }}"></div>
      <div class="field"><label>Sex</label><select name="absi_sex">
        <option value="male" {% if form.absi_sex != 'female' %}selected{% endif %}>Male</option>
        <option value="female" {% if form.absi_sex == 'female' %}selected{% endif %}>Female</option>
      </select></div>
      <div class="field"><label>TBSA burned (%)</label><input type="number" name="absi_tbsa" min="0" max="100" step="any" value="{{ form.absi_tbsa or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="absi_inh" value="1" {% if form.absi_inh %}checked{% endif %}> Inhalation injury</label></div>
      <div class="field"><label><input type="checkbox" name="absi_ft" value="1" {% if form.absi_ft %}checked{% endif %}> Any full-thickness burn</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.absi is defined %}
    <div class="result" id="absi">
      <span class="val">{{ results.absi }}</span>
      <div class="interp {{ results.absi_cls }}">{{ results.absi_interp }}</div>
    </div>
    {% elif results.absi_error is defined %}
    <div class="error">{{ results.absi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>MGAP Score (trauma triage)</h2>
    <div class="formula">Sartorius 2010: blunt mechanism 4 · GCS 3–15 · age &lt; 60 5 · SBP &gt; 120 5, 60–120 3, &lt; 60 0 (3–29, higher = better)</div>
    <form method="POST" action="/#mgap">
      <input type="hidden" name="calc" value="mgap">
      <div class="field"><label>Mechanism</label><select name="mgap_mech">
        <option value="blunt" {% if form.mgap_mech != 'penetrating' %}selected{% endif %}>Blunt</option>
        <option value="penetrating" {% if form.mgap_mech == 'penetrating' %}selected{% endif %}>Penetrating</option>
      </select></div>
      <div class="field"><label>GCS (3–15)</label><input type="number" name="mgap_gcs" min="3" max="15" step="1" value="{{ form.mgap_gcs or '' }}"></div>
      <div class="field"><label>Age (years)</label><input type="number" name="mgap_age" min="0" step="any" value="{{ form.mgap_age or '' }}"></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" name="mgap_sbp" min="0" step="any" value="{{ form.mgap_sbp or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.mgap is defined %}
    <div class="result" id="mgap">
      <span class="val">{{ results.mgap }}</span>
      <div class="interp {{ results.mgap_cls }}">{{ results.mgap_interp }}</div>
    </div>
    {% elif results.mgap_error is defined %}
    <div class="error">{{ results.mgap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>GAP Score (trauma mortality)</h2>
    <div class="formula">Kondo 2011: GCS 3–15 · age &lt; 60 3 · SBP &gt; 120 6, 60–120 4, &lt; 60 0 (3–24, higher = better)</div>
    <form method="POST" action="/#gap">
      <input type="hidden" name="calc" value="gap">
      <div class="field"><label>GCS (3–15)</label><input type="number" name="gap_gcs" min="3" max="15" step="1" value="{{ form.gap_gcs or '' }}"></div>
      <div class="field"><label>Age (years)</label><input type="number" name="gap_age" min="0" step="any" value="{{ form.gap_age or '' }}"></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" name="gap_sbp" min="0" step="any" value="{{ form.gap_sbp or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.gap is defined %}
    <div class="result" id="gap">
      <span class="val">{{ results.gap }}</span>
      <div class="interp {{ results.gap_cls }}">{{ results.gap_interp }}</div>
    </div>
    {% elif results.gap_error is defined %}
    <div class="error">{{ results.gap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>rSIG (reverse shock index × GCS, trauma)</h2>
    <div class="formula">Kimura 2018: rSIG = (SBP / HR) × GCS; lower = higher in-hospital mortality</div>
    <form method="POST" action="/#rsig">
      <input type="hidden" name="calc" value="rsig">
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" name="rsig_sbp" min="0" step="any" value="{{ form.rsig_sbp or '' }}"></div>
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="rsig_hr" min="0" step="any" value="{{ form.rsig_hr or '' }}"></div>
      <div class="field"><label>GCS (3–15)</label><input type="number" name="rsig_gcs" min="3" max="15" step="1" value="{{ form.rsig_gcs or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.rsig is defined %}
    <div class="result" id="rsig">
      <span class="val">{{ results.rsig }}</span>
      <div class="interp {{ results.rsig_cls }}">{{ results.rsig_interp }}</div>
    </div>
    {% elif results.rsig_error is defined %}
    <div class="error">{{ results.rsig_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>BIG Score (paediatric trauma mortality)</h2>
    <div class="formula">Borgman 2011: BIG = base deficit + 2.5 × INR + (15 − GCS); mortality = 1 / (1 + e⁻ˣ), x = 0.2 × BIG − 5.208</div>
    <form method="POST" action="/#big">
      <input type="hidden" name="calc" value="big">
      <div class="field"><label>Base deficit (mmol/L; base excess −8 = deficit 8)</label><input type="number" name="big_bd" step="any" value="{{ form.big_bd or '' }}"></div>
      <div class="field"><label>INR</label><input type="number" name="big_inr" min="0" step="any" value="{{ form.big_inr or '' }}"></div>
      <div class="field"><label>GCS (3–15)</label><input type="number" name="big_gcs" min="3" max="15" step="1" value="{{ form.big_gcs or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.big is defined %}
    <div class="result" id="big">
      <span class="val">{{ results.big }}</span>
      <div class="interp {{ results.big_cls }}">{{ results.big_interp }}</div>
    </div>
    {% elif results.big_error is defined %}
    <div class="error">{{ results.big_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>NEXUS Criteria (cervical spine imaging)</h2>
    <div class="formula">Hoffman 2000, blunt trauma: imaging not required only if all 5 findings are absent</div>
    <form method="POST" action="/#nexus">
      <input type="hidden" name="calc" value="nexus">
      {% for item in nexus_items %}
      {% set key = 'nexus_' ~ loop.index0 %}
      <div class="field"><label>{{ item }}</label><select name="{{ key }}">
        <option value="1" {% if form[key] != '0' %}selected{% endif %}>Present or not assessed</option>
        <option value="0" {% if form[key] == '0' %}selected{% endif %}>Absent</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.nexus is defined %}
    <div class="result" id="nexus">
      <span class="val">{{ results.nexus }}</span>
      <div class="interp {{ results.nexus_cls }}">{{ results.nexus_interp }}</div>
    </div>
    {% elif results.nexus_error is defined %}
    <div class="error">{{ results.nexus_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Canadian C-Spine Rule (cervical spine imaging)</h2>
    <div class="formula">Stiell 2001, alert (GCS 15) stable adults: image if any high-risk factor, or no low-risk factor, or unable to rotate neck 45° left and right</div>
    <form method="POST" action="/#ccr">
      <input type="hidden" name="calc" value="ccr">
      <div class="field"><label>Age (years; ≥ 65 = high risk)</label><input type="number" name="ccr_age" min="0" step="any" value="{{ form.ccr_age or '' }}"></div>
      <div class="field"><label>GCS (rule applies only at 15)</label><input type="number" name="ccr_gcs" min="3" max="15" step="1" value="{{ form.ccr_gcs or '' }}"></div>
      {% for key, label in [('ccr_mech', 'High risk: dangerous mechanism (fall ≥ 1 m / 5 stairs, axial load to head, high-speed / rollover / ejection, motorised recreational vehicle, bicycle collision)'), ('ccr_par', 'High risk: paraesthesias in extremities')] %}
      <div class="field"><label>{{ label }}</label><select name="{{ key }}">
        <option value="1" {% if form[key] != '0' %}selected{% endif %}>Present or not assessed</option>
        <option value="0" {% if form[key] == '0' %}selected{% endif %}>Absent</option>
      </select></div>
      {% endfor %}
      {% for item in ccr_items %}
      {% set key = 'ccr_low_' ~ loop.index0 %}
      <div class="field"><label><input type="checkbox" name="{{ key }}" value="1" {% if form[key] %}checked{% endif %}> Low risk: {{ item }}</label></div>
      {% endfor %}
      <div class="field"><label><input type="checkbox" name="ccr_rot" value="1" {% if form.ccr_rot %}checked{% endif %}> Actively rotates neck 45° left and right (test only if no high-risk and ≥ 1 low-risk factor)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ccr is defined %}
    <div class="result" id="ccr">
      <span class="val">{{ results.ccr }}</span>
      <div class="interp {{ results.ccr_cls }}">{{ results.ccr_interp }}</div>
    </div>
    {% elif results.ccr_error is defined %}
    <div class="error">{{ results.ccr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Canadian CT Head Rule (minor head injury)</h2>
    <div class="formula">Stiell 2001, GCS 13–15 with loss of consciousness, amnesia or disorientation: CT if any high-risk (incl. age ≥ 65) or medium-risk factor</div>
    <form method="POST" action="/#cchr">
      <input type="hidden" name="calc" value="cchr">
      <div class="field"><label>Age (years; ≥ 65 = high risk)</label><input type="number" name="cchr_age" min="0" step="any" value="{{ form.cchr_age or '' }}"></div>
      <div class="field"><label>Initial GCS (rule applies at 13–15)</label><input type="number" name="cchr_gcs" min="3" max="15" step="1" value="{{ form.cchr_gcs or '' }}"></div>
      {% for level, prefix, items in [('High', 'cchr_high_', cchr_high_items), ('Medium', 'cchr_med_', cchr_medium_items)] %}
      {% for item in items %}
      {% set key = prefix ~ loop.index0 %}
      <div class="field"><label>{{ level }} risk: {{ item }}</label><select name="{{ key }}">
        <option value="1" {% if form[key] != '0' %}selected{% endif %}>Present or not assessed</option>
        <option value="0" {% if form[key] == '0' %}selected{% endif %}>Absent</option>
      </select></div>
      {% endfor %}
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.cchr is defined %}
    <div class="result" id="cchr">
      <span class="val">{{ results.cchr }}</span>
      <div class="interp {{ results.cchr_cls }}">{{ results.cchr_interp }}</div>
    </div>
    {% elif results.cchr_error is defined %}
    <div class="error">{{ results.cchr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>New Orleans Criteria (minor head injury)</h2>
    <div class="formula">Haydel 2000, GCS 15 after loss of consciousness: CT if any of 7 criteria is present (6 findings below or age &gt; 60)</div>
    <form method="POST" action="/#noc">
      <input type="hidden" name="calc" value="noc">
      <div class="field"><label>Age (years; &gt; 60 = criterion present)</label><input type="number" name="noc_age" min="0" step="any" value="{{ form.noc_age or '' }}"></div>
      <div class="field"><label>GCS (rule applies only at 15)</label><input type="number" name="noc_gcs" min="3" max="15" step="1" value="{{ form.noc_gcs or '' }}"></div>
      {% for item in noc_items %}
      {% set key = 'noc_' ~ loop.index0 %}
      <div class="field"><label>{{ item }}</label><select name="{{ key }}">
        <option value="1" {% if form[key] != '0' %}selected{% endif %}>Present or not assessed</option>
        <option value="0" {% if form[key] == '0' %}selected{% endif %}>Absent</option>
      </select></div>
      {% endfor %}
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.noc is defined %}
    <div class="result" id="noc">
      <span class="val">{{ results.noc }}</span>
      <div class="interp {{ results.noc_cls }}">{{ results.noc_interp }}</div>
    </div>
    {% elif results.noc_error is defined %}
    <div class="error">{{ results.noc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>APACHE II (ICU severity of illness)</h2>
    <div class="formula">Knaus 1985, worst values in first 24 h: 12 acute physiology variables (0–60; GCS as 15 − GCS) + age 0–6 + chronic health 0, 2 or 5 (0–71)</div>
    <form method="POST" action="/#apache2">
      <input type="hidden" name="calc" value="apache2">
      <div class="field"><label>Temperature (°C, core)</label><input type="number" name="ap2_temp" min="0" step="any" value="{{ form.ap2_temp or '' }}"></div>
      <div class="field"><label>MAP (mmHg)</label><input type="number" name="ap2_map" min="0" step="any" value="{{ form.ap2_map or '' }}"></div>
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="ap2_hr" min="0" step="any" value="{{ form.ap2_hr or '' }}"></div>
      <div class="field"><label>Respiratory rate (/min)</label><input type="number" name="ap2_rr" min="0" step="any" value="{{ form.ap2_rr or '' }}"></div>
      <div class="field"><label>FiO₂ (fraction 0.21–1.0)</label><input type="number" name="ap2_fio2" min="0" step="any" value="{{ form.ap2_fio2 or '' }}"></div>
      <div class="field"><label>PaO₂ (mmHg)</label><input type="number" name="ap2_pao2" min="0" step="any" value="{{ form.ap2_pao2 or '' }}"></div>
      <div class="field"><label>PaCO₂ (mmHg)</label><input type="number" name="ap2_paco2" min="0" step="any" value="{{ form.ap2_paco2 or '' }}"></div>
      <div class="field"><label>Arterial pH</label><input type="number" name="ap2_ph" min="0" step="any" value="{{ form.ap2_ph or '' }}"></div>
      <div class="field"><label>Sodium (mmol/L)</label><input type="number" name="ap2_na" min="0" step="any" value="{{ form.ap2_na or '' }}"></div>
      <div class="field"><label>Potassium (mmol/L)</label><input type="number" name="ap2_k" min="0" step="any" value="{{ form.ap2_k or '' }}"></div>
      <div class="field"><label>Creatinine (mg/dL)</label><input type="number" name="ap2_cr" min="0" step="any" value="{{ form.ap2_cr or '' }}"></div>
      <div class="field"><label>Haematocrit (%)</label><input type="number" name="ap2_hct" min="0" step="any" value="{{ form.ap2_hct or '' }}"></div>
      <div class="field"><label>WBC (×10⁹/L)</label><input type="number" name="ap2_wbc" min="0" step="any" value="{{ form.ap2_wbc or '' }}"></div>
      <div class="field"><label>GCS (3–15)</label><input type="number" name="ap2_gcs" min="0" step="1" value="{{ form.ap2_gcs or '' }}"></div>
      <div class="field"><label>Age (years)</label><input type="number" name="ap2_age" min="0" step="any" value="{{ form.ap2_age or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="ap2_arf" value="1" {% if form.ap2_arf %}checked{% endif %}> Acute renal failure (doubles creatinine points)</label></div>
      <div class="field"><label>Severe chronic organ insufficiency or immunocompromise</label><select name="ap2_chronic">
        <option value="none">No</option>
        <option value="elective" {% if form.ap2_chronic == 'elective' %}selected{% endif %}>Yes — elective postoperative (+2)</option>
        <option value="nonoperative_or_emergency" {% if form.ap2_chronic == 'nonoperative_or_emergency' %}selected{% endif %}>Yes — nonoperative or emergency postoperative (+5)</option>
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.apache2 is defined %}
    <div class="result" id="apache2">
      <span class="val">{{ results.apache2 }}</span>
      <div class="interp {{ results.apache2_cls }}">{{ results.apache2_interp }}</div>
    </div>
    {% elif results.apache2_error is defined %}
    <div class="error">{{ results.apache2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SAPS II (ICU severity and hospital mortality)</h2>
    <div class="formula">Le Gall 1993, worst values in first 24 h: 12 physiology variables + age + admission type + chronic disease (0–163); mortality = 1 / (1 + e⁻ˣ), x = −7.7631 + 0.0737 × score + 0.9971 × ln(score + 1)</div>
    <form method="POST" action="/#saps2">
      <input type="hidden" name="calc" value="saps2">
      <div class="field"><label>Age (years)</label><input type="number" name="saps2_age" min="0" step="any" value="{{ form.saps2_age or '' }}"></div>
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="saps2_hr" min="0" step="any" value="{{ form.saps2_hr or '' }}"></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" name="saps2_sbp" min="0" step="any" value="{{ form.saps2_sbp or '' }}"></div>
      <div class="field"><label>Temperature (°C)</label><input type="number" name="saps2_temp" min="0" step="any" value="{{ form.saps2_temp or '' }}"></div>
      <div class="field"><label>Urine output (L/24 h — not mL)</label><input type="number" name="saps2_uo" min="0" step="any" value="{{ form.saps2_uo or '' }}"></div>
      <div class="field"><label>Serum urea (mmol/L; BUN mg/dL × 0.357)</label><input type="number" name="saps2_urea" min="0" step="any" value="{{ form.saps2_urea or '' }}"></div>
      <div class="field"><label>WBC (×10⁹/L)</label><input type="number" name="saps2_wbc" min="0" step="any" value="{{ form.saps2_wbc or '' }}"></div>
      <div class="field"><label>Potassium (mmol/L)</label><input type="number" name="saps2_k" min="0" step="any" value="{{ form.saps2_k or '' }}"></div>
      <div class="field"><label>Sodium (mmol/L)</label><input type="number" name="saps2_na" min="0" step="any" value="{{ form.saps2_na or '' }}"></div>
      <div class="field"><label>Bicarbonate (mmol/L)</label><input type="number" name="saps2_hco3" min="0" step="any" value="{{ form.saps2_hco3 or '' }}"></div>
      <div class="field"><label>Bilirubin (mg/dL; µmol/L ÷ 17.1)</label><input type="number" name="saps2_bili" min="0" step="any" value="{{ form.saps2_bili or '' }}"></div>
      <div class="field"><label>GCS (3–15, before sedation)</label><input type="number" name="saps2_gcs" min="0" step="1" value="{{ form.saps2_gcs or '' }}"></div>
      <div class="field"><label>PaO₂/FiO₂ (mmHg) — only if ventilated or on CPAP, otherwise blank</label><input type="number" name="saps2_pf" min="0" step="any" value="{{ form.saps2_pf or '' }}"></div>
      <div class="field"><label>Type of admission</label><select name="saps2_adm">
        {% for value, label in [('medical', 'Medical (+6)'), ('scheduled_surgical', 'Scheduled surgical (0)'), ('unscheduled_surgical', 'Unscheduled surgical (+8)')] %}
        <option value="{{ value }}" {% if form.saps2_adm == value %}selected{% endif %}>{{ label }}</option>
        {% endfor %}
      </select></div>
      <div class="field"><label>Chronic disease (highest that applies)</label><select name="saps2_chronic">
        {% for value, label in [('none', 'None'), ('metastatic_cancer', 'Metastatic cancer (+9)'), ('haematological_malignancy', 'Haematological malignancy (+10)'), ('aids', 'AIDS (+17)')] %}
        <option value="{{ value }}" {% if form.saps2_chronic == value %}selected{% endif %}>{{ label }}</option>
        {% endfor %}
      </select></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.saps2 is defined %}
    <div class="result" id="saps2">
      <span class="val">{{ results.saps2 }}</span>
      <div class="interp {{ results.saps2_cls }}">{{ results.saps2_interp }}</div>
    </div>
    {% elif results.saps2_error is defined %}
    <div class="error">{{ results.saps2_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>MELD 3.0 (end-stage liver disease)</h2>
    <div class="formula">Kim 2021, adults: 1.33 if female + 4.56 ln Bili + 0.82 (137 − Na) − 0.24 (137 − Na) ln Bili + 9.09 ln INR + 11.14 ln Cr + 1.85 (3.5 − Alb) − 1.83 (3.5 − Alb) ln Cr + 6 (6–40). Cr 1–3, Na 125–137, Alb 1.5–3.5</div>
    <form method="POST" action="/#meld3">
      <input type="hidden" name="calc" value="meld3">
      <div class="field"><label>Creatinine (mg/dL)</label><input type="number" name="meld3_cr" min="0" step="any" value="{{ form.meld3_cr or '' }}"></div>
      <div class="field"><label>Total bilirubin (mg/dL)</label><input type="number" name="meld3_bili" min="0" step="any" value="{{ form.meld3_bili or '' }}"></div>
      <div class="field"><label>INR</label><input type="number" name="meld3_inr" min="0" step="any" value="{{ form.meld3_inr or '' }}"></div>
      <div class="field"><label>Sodium (mmol/L)</label><input type="number" name="meld3_na" min="0" step="any" value="{{ form.meld3_na or '' }}"></div>
      <div class="field"><label>Albumin (g/dL — not g/L)</label><input type="number" name="meld3_alb" min="0" step="any" value="{{ form.meld3_alb or '' }}"></div>
      <div class="field"><label>Sex</label><select name="meld3_sex">
        <option value="male" {% if form.meld3_sex != 'female' %}selected{% endif %}>Male</option>
        <option value="female" {% if form.meld3_sex == 'female' %}selected{% endif %}>Female</option>
      </select></div>
      <div class="field"><label><input type="checkbox" name="meld3_dial" value="1" {% if form.meld3_dial %}checked{% endif %}> Dialysis ≥ 2×/week or 24 h CVVHD in past week (sets creatinine to 3.0)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.meld3 is defined %}
    <div class="result" id="meld3">
      <span class="val">{{ results.meld3 }}</span>
      <div class="interp {{ results.meld3_cls }}">{{ results.meld3_interp }}</div>
    </div>
    {% elif results.meld3_error is defined %}
    <div class="error">{{ results.meld3_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>ALBI Grade (liver function in hepatocellular carcinoma)</h2>
    <div class="formula">Johnson 2015: 0.66 × log₁₀ bilirubin (µmol/L) − 0.085 × albumin (g/L); grade 1 ≤ −2.60, grade 2 &gt; −2.60 to −1.39, grade 3 &gt; −1.39. Units below are converted</div>
    <form method="POST" action="/#albi">
      <input type="hidden" name="calc" value="albi">
      <div class="field"><label>Total bilirubin (mg/dL; µmol/L ÷ 17.1)</label><input type="number" name="albi_bili" min="0" step="any" value="{{ form.albi_bili or '' }}"></div>
      <div class="field"><label>Albumin (g/dL — not g/L)</label><input type="number" name="albi_alb" min="0" step="any" value="{{ form.albi_alb or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.albi is defined %}
    <div class="result" id="albi">
      <span class="val">{{ results.albi }}</span>
      <div class="interp {{ results.albi_cls }}">{{ results.albi_interp }}</div>
    </div>
    {% elif results.albi_error is defined %}
    <div class="error">{{ results.albi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>King's College Criteria (acute liver failure)</h2>
    <div class="formula">O'Grady 1989. Paracetamol: pH &lt; 7.3 after fluids, or INR &gt; 6.5 + creatinine &gt; 300 µmol/L + encephalopathy grade 3–4. Other causes: INR &gt; 6.5, or ≥ 3 of: age &lt; 10 or &gt; 40, unfavourable aetiology, jaundice to encephalopathy &gt; 7 days, INR &gt; 3.5, bilirubin &gt; 300 µmol/L</div>
    <form method="POST" action="/#kcc">
      <input type="hidden" name="calc" value="kcc">
      <div class="field"><label>Cause</label><select name="kcc_cause">
        <option value="para" {% if form.kcc_cause != 'other' %}selected{% endif %}>Paracetamol (acetaminophen)</option>
        <option value="other" {% if form.kcc_cause == 'other' %}selected{% endif %}>Other cause</option>
      </select></div>
      <div class="field"><label>INR</label><input type="number" name="kcc_inr" min="0" step="any" value="{{ form.kcc_inr or '' }}"></div>
      <div class="field"><label>Paracetamol: arterial pH after fluid resuscitation</label><input type="number" name="kcc_ph" min="0" step="any" value="{{ form.kcc_ph or '' }}"></div>
      <div class="field"><label>Paracetamol: creatinine (mg/dL; µmol/L ÷ 88.4)</label><input type="number" name="kcc_cr" min="0" step="any" value="{{ form.kcc_cr or '' }}"></div>
      <div class="field"><label>Paracetamol: encephalopathy grade</label><select name="kcc_he">
        <option value="">— select —</option>
        {% for g in range(5) %}<option value="{{ g }}" {% if form.kcc_he == g|string %}selected{% endif %}>{{ g if g else '0 (none)' }}</option>{% endfor %}
      </select></div>
      <div class="field"><label>Other cause: age (years)</label><input type="number" name="kcc_age" min="0" step="any" value="{{ form.kcc_age or '' }}"></div>
      <div class="field"><label>Other cause: total bilirubin (mg/dL; µmol/L ÷ 17.1)</label><input type="number" name="kcc_bili" min="0" step="any" value="{{ form.kcc_bili or '' }}"></div>
      <div class="field"><label><input type="checkbox" name="kcc_aet" value="1" {% if form.kcc_aet %}checked{% endif %}> Other cause: non-A, non-B hepatitis or drug-induced</label></div>
      <div class="field"><label><input type="checkbox" name="kcc_jaun" value="1" {% if form.kcc_jaun %}checked{% endif %}> Other cause: jaundice to encephalopathy &gt; 7 days</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.kcc is defined %}
    <div class="result" id="kcc">
      <span class="val">{{ results.kcc }}</span>
      <div class="interp {{ results.kcc_cls }}">{{ results.kcc_interp }}</div>
    </div>
    {% elif results.kcc_error is defined %}
    <div class="error">{{ results.kcc_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Burch-Wartofsky Point Scale (thyroid storm)</h2>
    <div class="formula">Burch 1993, thyrotoxic patients: temperature 0–30 + heart rate 0–25 + CNS 0–30 + GI-hepatic 0–20 + heart failure 0–15 + AF 10 + precipitant 10 (0–140). ≥ 45 highly suggestive, 25–44 impending, &lt; 25 unlikely</div>
    <form method="POST" action="/#bwps">
      <input type="hidden" name="calc" value="bwps">
      <div class="field"><label>Temperature (°C)</label><input type="number" name="bwps_temp" min="0" step="any" value="{{ form.bwps_temp or '' }}"></div>
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="bwps_hr" min="0" step="any" value="{{ form.bwps_hr or '' }}"></div>
      <div class="field"><label>Central nervous system</label><select name="bwps_cns">
        <option value="absent" {% if form.bwps_cns == 'absent' %}selected{% endif %}>No effect</option>
        <option value="mild" {% if form.bwps_cns == 'mild' %}selected{% endif %}>Mild: agitation</option>
        <option value="moderate" {% if form.bwps_cns == 'moderate' %}selected{% endif %}>Moderate: delirium, psychosis or extreme lethargy</option>
        <option value="severe" {% if form.bwps_cns == 'severe' %}selected{% endif %}>Severe: seizure or coma</option>
      </select></div>
      <div class="field"><label>Gastrointestinal-hepatic</label><select name="bwps_gi">
        <option value="absent" {% if form.bwps_gi == 'absent' %}selected{% endif %}>No dysfunction</option>
        <option value="moderate" {% if form.bwps_gi == 'moderate' %}selected{% endif %}>Moderate: diarrhoea, nausea/vomiting or abdominal pain</option>
        <option value="severe" {% if form.bwps_gi == 'severe' %}selected{% endif %}>Severe: unexplained jaundice</option>
      </select></div>
      <div class="field"><label>Heart failure</label><select name="bwps_hf">
        <option value="absent" {% if form.bwps_hf == 'absent' %}selected{% endif %}>Absent</option>
        <option value="mild" {% if form.bwps_hf == 'mild' %}selected{% endif %}>Mild: pedal oedema</option>
        <option value="moderate" {% if form.bwps_hf == 'moderate' %}selected{% endif %}>Moderate: bibasal crackles</option>
        <option value="severe" {% if form.bwps_hf == 'severe' %}selected{% endif %}>Severe: pulmonary oedema</option>
      </select></div>
      <div class="field"><label><input type="checkbox" name="bwps_af" value="1" {% if form.bwps_af %}checked{% endif %}> Atrial fibrillation</label></div>
      <div class="field"><label><input type="checkbox" name="bwps_pre" value="1" {% if form.bwps_pre %}checked{% endif %}> Precipitating event (e.g. infection, surgery)</label></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.bwps is defined %}
    <div class="result" id="bwps">
      <span class="val">{{ results.bwps }}</span>
      <div class="interp {{ results.bwps_cls }}">{{ results.bwps_interp }}</div>
    </div>
    {% elif results.bwps_error is defined %}
    <div class="error">{{ results.bwps_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>SIC Score (sepsis-induced coagulopathy)</h2>
    <div class="formula">Iba 2017, patients with sepsis: platelets &lt; 100 2, 100–149 1 + INR &gt; 1.4 2, &gt; 1.2 1 + SOFA (respiratory + cardiovascular + hepatic + renal, max 2 points) (0–6). SIC = total ≥ 4 with platelet + INR points &gt; 2</div>
    <form method="POST" action="/#sic">
      <input type="hidden" name="calc" value="sic">
      <div class="field"><label>Platelets (×10⁹/L)</label><input type="number" name="sic_plt" min="0" step="any" value="{{ form.sic_plt or '' }}"></div>
      <div class="field"><label>INR</label><input type="number" name="sic_inr" min="0" step="any" value="{{ form.sic_inr or '' }}"></div>
      <div class="field"><label>SOFA respiratory item (0–4)</label><input type="number" name="sic_resp" min="0" max="4" step="1" value="{{ form.sic_resp or '' }}"></div>
      <div class="field"><label>SOFA cardiovascular item (0–4)</label><input type="number" name="sic_cv" min="0" max="4" step="1" value="{{ form.sic_cv or '' }}"></div>
      <div class="field"><label>SOFA hepatic item (0–4)</label><input type="number" name="sic_liver" min="0" max="4" step="1" value="{{ form.sic_liver or '' }}"></div>
      <div class="field"><label>SOFA renal item (0–4)</label><input type="number" name="sic_renal" min="0" max="4" step="1" value="{{ form.sic_renal or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.sic is defined %}
    <div class="result" id="sic">
      <span class="val">{{ results.sic }}</span>
      <div class="interp {{ results.sic_cls }}">{{ results.sic_interp }}</div>
    </div>
    {% elif results.sic_error is defined %}
    <div class="error">{{ results.sic_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Lactate Clearance</h2>
    <div class="formula">(initial − repeat lactate) / initial × 100. Trial goals: ≥ 10 % at ≥ 2 h (Jones 2010), 20 % (Jansen 2010)</div>
    <form method="POST" action="/#lactclr">
      <input type="hidden" name="calc" value="lactclr">
      <div class="field"><label>Initial lactate (mmol/L)</label><input type="number" name="lactclr_initial" min="0" step="any" value="{{ form.lactclr_initial or '' }}"></div>
      <div class="field"><label>Repeat lactate (mmol/L)</label><input type="number" name="lactclr_repeat" min="0" step="any" value="{{ form.lactclr_repeat or '' }}"></div>
      <div class="field"><label>Time between samples (h)</label><input type="number" name="lactclr_hours" min="0" step="any" value="{{ form.lactclr_hours or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.lactclr is defined %}
    <div class="result" id="lactclr">
      <span class="val">{{ results.lactclr }}</span>
      <div class="interp {{ results.lactclr_cls }}">{{ results.lactclr_interp }}</div>
    </div>
    {% elif results.lactclr_error is defined %}
    <div class="error">{{ results.lactclr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Venous–Arterial CO₂ Gap</h2>
    <div class="formula">Gap = PvCO₂ − PaCO₂ (high ≥ 6 mmHg). Ratio = gap / (CaO₂ − CvO₂), high &gt; 1.4 (Mekontso-Dessap 2002). O₂ content = 1.34 × Hb × sat + 0.003 × PO₂</div>
    <form method="POST" action="/#co2gap">
      <input type="hidden" name="calc" value="co2gap">
      <div class="field"><label>Venous PCO₂ (mmHg)</label><input type="number" name="co2gap_pvco2" min="0" step="any" value="{{ form.co2gap_pvco2 or '' }}"></div>
      <div class="field"><label>Arterial PCO₂ (mmHg)</label><input type="number" name="co2gap_paco2" min="0" step="any" value="{{ form.co2gap_paco2 or '' }}"></div>
      <div class="field"><label>Haemoglobin (g/dL)</label><input type="number" name="co2gap_hb" min="0" step="any" value="{{ form.co2gap_hb or '' }}"></div>
      <div class="field"><label>SaO₂ (%)</label><input type="number" name="co2gap_sao2" min="0" max="100" step="any" value="{{ form.co2gap_sao2 or '' }}"></div>
      <div class="field"><label>Venous O₂ saturation, ScvO₂ or SvO₂ (%)</label><input type="number" name="co2gap_svo2" min="0" max="100" step="any" value="{{ form.co2gap_svo2 or '' }}"></div>
      <div class="field"><label>PaO₂ (mmHg)</label><input type="number" name="co2gap_pao2" min="0" step="any" value="{{ form.co2gap_pao2 or '' }}"></div>
      <div class="field"><label>Venous PO₂ (mmHg)</label><input type="number" name="co2gap_pvo2" min="0" step="any" value="{{ form.co2gap_pvo2 or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.co2gap is defined %}
    <div class="result" id="co2gap">
      <span class="val">{{ results.co2gap }}</span><span class="unit">mmHg</span>
      <div class="interp {{ results.co2gap_cls }}">{{ results.co2gap_interp }}</div>
    </div>
    {% elif results.co2gap_error is defined %}
    <div class="error">{{ results.co2gap_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Pulmonary Artery Pulsatility Index (PAPi)</h2>
    <div class="formula">(systolic PAP − diastolic PAP) / right atrial pressure</div>
    <form method="POST" action="/#papi">
      <input type="hidden" name="calc" value="papi">
      <div class="field"><label>Systolic PAP (mmHg)</label><input type="number" name="papi_spap" min="0" step="any" value="{{ form.papi_spap or '' }}"></div>
      <div class="field"><label>Diastolic PAP (mmHg)</label><input type="number" name="papi_dpap" min="0" step="any" value="{{ form.papi_dpap or '' }}"></div>
      <div class="field"><label>Right atrial pressure / CVP (mmHg)</label><input type="number" name="papi_rap" min="0" step="any" value="{{ form.papi_rap or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.papi is defined %}
    <div class="result" id="papi">
      <span class="val">{{ results.papi }}</span>
      <div class="interp {{ results.papi_cls }}">{{ results.papi_interp }}</div>
    </div>
    {% elif results.papi_error is defined %}
    <div class="error">{{ results.papi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Diastolic Shock Index (septic shock)</h2>
    <div class="formula">Ospina-Tascón 2020: DSI = heart rate / diastolic BP; &gt; 2.2 associated with higher mortality</div>
    <form method="POST" action="/#dsi">
      <input type="hidden" name="calc" value="dsi">
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="dsi_hr" min="0" step="any" value="{{ form.dsi_hr or '' }}"></div>
      <div class="field"><label>Diastolic BP (mmHg)</label><input type="number" name="dsi_dbp" min="0" step="any" value="{{ form.dsi_dbp or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.dsi is defined %}
    <div class="result" id="dsi">
      <span class="val">{{ results.dsi }}</span>
      <div class="interp {{ results.dsi_cls }}">{{ results.dsi_interp }}</div>
    </div>
    {% elif results.dsi_error is defined %}
    <div class="error">{{ results.dsi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Modified Shock Index (emergency patients)</h2>
    <div class="formula">Liu 2012: MSI = heart rate / MAP; &ge; 1.3 associated with higher mortality</div>
    <form method="POST" action="/#msi">
      <input type="hidden" name="calc" value="msi">
      <div class="field"><label>Heart rate (/min)</label><input type="number" name="msi_hr" min="0" step="any" value="{{ form.msi_hr or '' }}"></div>
      <div class="field"><label>Systolic BP (mmHg)</label><input type="number" name="msi_sbp" min="0" step="any" value="{{ form.msi_sbp or '' }}"></div>
      <div class="field"><label>Diastolic BP (mmHg)</label><input type="number" name="msi_dbp" min="0" step="any" value="{{ form.msi_dbp or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.msi is defined %}
    <div class="result" id="msi">
      <span class="val">{{ results.msi }}</span>
      <div class="interp {{ results.msi_cls }}">{{ results.msi_interp }}</div>
    </div>
    {% elif results.msi_error is defined %}
    <div class="error">{{ results.msi_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>TAPSE/PASP Ratio (RV–PA coupling)</h2>
    <div class="formula">TAPSE (mm) / systolic PAP (mmHg); &lt; 0.31 suggests uncoupling</div>
    <form method="POST" action="/#tpr">
      <input type="hidden" name="calc" value="tpr">
      <div class="field"><label>TAPSE (mm)</label><input type="number" name="tpr_tapse" min="0" step="any" value="{{ form.tpr_tapse or '' }}"></div>
      <div class="field"><label>Systolic PAP (mmHg)</label><input type="number" name="tpr_pasp" min="0" step="any" value="{{ form.tpr_pasp or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.tpr is defined %}
    <div class="result" id="tpr">
      <span class="val">{{ results.tpr }}</span><span class="unit">mm/mmHg</span>
      <div class="interp {{ results.tpr_cls }}">{{ results.tpr_interp }}</div>
    </div>
    {% elif results.tpr_error is defined %}
    <div class="error">{{ results.tpr_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Age-Adjusted D-dimer (suspected PE)</h2>
    <div class="formula">Righini 2014: cut-off = age × 10 µg/L FEU from 50 years, 500 below; negative if D-dimer &lt; cut-off</div>
    <form method="POST" action="/#aadd">
      <input type="hidden" name="calc" value="aadd">
      <div class="field"><label>Age (years)</label><input type="number" name="aadd_age" min="18" step="any" value="{{ form.aadd_age or '' }}"></div>
      <div class="field"><label>D-dimer (µg/L = ng/mL, FEU — not DDU)</label><input type="number" name="aadd_dd" min="0" step="any" value="{{ form.aadd_dd or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.aadd is defined %}
    <div class="result" id="aadd">
      <span class="val">{{ results.aadd }}</span>
      <div class="interp {{ results.aadd_cls }}">{{ results.aadd_interp }}</div>
    </div>
    {% elif results.aadd_error is defined %}
    <div class="error">{{ results.aadd_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>YEARS Algorithm (suspected PE)</h2>
    <div class="formula">van der Hulle 2017: PE excluded if D-dimer &lt; 1000 µg/L FEU with no item, or &lt; 500 with ≥ 1 item</div>
    <form method="POST" action="/#years">
      <input type="hidden" name="calc" value="years">
      {% for key, label in years_items %}
      <div class="field"><label><input type="checkbox" name="{{ key }}" value="1" {% if form.get(key) %}checked{% endif %}> {{ label }}</label></div>
      {% endfor %}
      <div class="field"><label>D-dimer (µg/L = ng/mL, FEU — not DDU)</label><input type="number" name="years_dd" min="0" step="any" value="{{ form.years_dd or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.years is defined %}
    <div class="result" id="years">
      <span class="val">{{ results.years }}</span>
      <div class="interp {{ results.years_cls }}">{{ results.years_interp }}</div>
    </div>
    {% elif results.years_error is defined %}
    <div class="error">{{ results.years_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Occlusion Pressure ΔPocc (inspiratory effort)</h2>
    <div class="formula">Bertoni 2019: predicted Pmus = ¾ × ΔPocc; predicted ΔP<sub>L,dyn</sub> = (Ppeak − PEEP) + ⅔ × ΔPocc. Studied limits: Pmus &gt; 10, ΔP<sub>L,dyn</sub> &gt; 15 cmH₂O</div>
    <form method="POST" action="/#pocc">
      <input type="hidden" name="calc" value="pocc">
      <div class="field"><label>ΔPocc: airway pressure drop below PEEP during expiratory hold (cmH₂O, positive number)</label><input type="number" name="pocc_drop" min="0" step="any" value="{{ form.pocc_drop or '' }}"></div>
      <div class="field"><label>Peak airway pressure, normal breath (cmH₂O)</label><input type="number" name="pocc_peak" min="0" step="any" value="{{ form.pocc_peak or '' }}"></div>
      <div class="field"><label>PEEP (cmH₂O)</label><input type="number" name="pocc_peep" min="0" step="any" value="{{ form.pocc_peep or '' }}"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.pocc is defined %}
    <div class="result" id="pocc">
      <span class="val">{{ results.pocc }}</span><span class="unit">cmH₂O</span>
      <div class="interp {{ results.pocc_cls }}">{{ results.pocc_interp }}</div>
    </div>
    {% elif results.pocc_error is defined %}
    <div class="error">{{ results.pocc_error }}</div>
    {% endif %}
  </div>

</div>

<footer>
  <span>gen-breadth-0170 · 2027-01-02 · MAP · P/F · Anion Gap · CrCl · GCS · CURB-65 · Corrected Na · Corrected Ca · Osmolality · qSOFA · Shock Index · A–a Gradient · Winter's Formula · Delta Ratio · Free Water Deficit · IBW · RSBI · OI · Driving Pressure · ROX · QTc · Osmolal Gap · Corrected AG · Parkland · BSA · eGFR · Wells PE · CHA₂DS₂-VASc · HAS-BLED · MELD-Na · Child-Pugh · FENa · FEUrea · Urine AG · Light's · SAAG · TTKG · Adrogue–Madias · QTcF · Vd/Vt · PERC · HCO₃⁻ Deficit · Cstat · Mechanical Power · CPP · Na Deficit · CaO₂ · DO₂ · O₂ER · VO₂ · PPV · SVR · PVR · CPO · CI · SVI · FIB-4 · APRI · Maddrey DF · Lille · Glasgow-Blatchford · AIMS65 · Rockall · BISAP · SIRS · Glasgow-Imrie · Ranson · NEWS2 · SOFA · 4Ts · ISTH DIC · PLASMIC · RPI · Mentzer · ANC · CCI · Khorana · HEART · TIMI UA/NSTEMI · TIMI STEMI · Sgarbossa · Smith-Sgarbossa · RCRI · STOP-Bang · ARISCAT · Apfel · Surgical Apgar · Aldrete · sPESI · Revised Geneva · BOVA · Hestia · Padua · IMPROVE VTE · IMPROVE Bleeding · Wells DVT · Caprini · CIWA-Ar · COWS · RASS · CPOT · BPS · ICDSC · CAM-ICU · Murray LIS · HACOR · VR · S/F · OSI · mNUTRIC · Penn State · N Balance · Refeeding Risk · Propofol kcal · ASPEN Targets · KDIGO AKI · FST · CRRT Dose · Ca Ratio · Mehran CIN · Kinetic eGFR · Kt/V · EFWC · UPCR · Measured CrCl · RFI · BUN:Cr · FEMg · TmP/GFR · Urine K/Cr · FEUA · Furst Ratio · Urine Osm Gap · CCCR · ICH Score · WFNS · Modified Fisher · FOUR Score · Hunt–Hess · ABC/2 Volume · ABCD² · NIHSS · RTS · ISS · TRISS · ABC Transfusion · VIS · LRINEC · SCORTEN · rBaux · ABSI · MGAP · GAP · rSIG · BIG · NEXUS · Canadian C-Spine · Canadian CT Head · New Orleans · APACHE II · SAPS II · MELD 3.0 · ALBI · King's College · Burch-Wartofsky · SIC · Lactate Clearance · CO₂ Gap · PAPi · Diastolic Shock Index · Modified Shock Index · TAPSE/PASP · Age-Adjusted D-dimer · YEARS · ΔPocc Effort</span>
  <span>{{ disclaimer }}</span>
</footer>
</body>
</html>"""


def _map_interp(v):
    if v < 65:   return "Below target — vasopressor threshold", "crit"
    if v < 70:   return "Low — monitor closely", "warn"
    if v <= 100: return "Normal (65–100 mmHg)", "normal"
    return "Elevated", "warn"

def _pf_interp(v):
    if v < 100:  return "Severe ARDS (< 100)", "crit"
    if v < 200:  return "Moderate ARDS (100–200)", "warn"
    if v < 300:  return "Mild ARDS (200–300)", "warn"
    return "Normal (≥ 300)", "normal"

def _ag_interp(v):
    if v < 8:    return "Low (< 8) — hypoalbuminaemia?", "warn"
    if v <= 12:  return "Normal (8–12 mEq/L)", "normal"
    if v <= 20:  return "Elevated — high AG acidosis", "warn"
    return "Markedly elevated", "crit"

def _crcl_interp(v):
    if v < 15:   return "Stage 5 CKD — dialysis range", "crit"
    if v < 30:   return "Stage 4 CKD — severe", "crit"
    if v < 60:   return "Stage 3 CKD — moderate", "warn"
    if v < 90:   return "Stage 2 CKD — mild", "warn"
    return "Normal (≥ 90 mL/min)", "normal"

def _gcs_interp(v):
    if v <= 8:   return f"Score {v} — Severe (coma threshold ≤ 8)", "crit"
    if v <= 12:  return f"Score {v} — Moderate impairment", "warn"
    return f"Score {v} — Mild / normal (13–15)", "normal"

def _curb65_interp(v):
    if v <= 1:   return f"Score {v} — Low risk (consider outpatient)", "normal"
    if v == 2:   return f"Score {v} — Moderate risk (hospital admission)", "warn"
    return f"Score {v} — High risk (consider ICU)", "crit"

def _corrna_interp(v):
    if v < 135:  return f"{v} mEq/L — Hyponatraemia (corrected)", "warn"
    if v <= 145: return f"{v} mEq/L — Normal range", "normal"
    if v <= 155: return f"{v} mEq/L — Mild hypernatraemia", "warn"
    return f"{v} mEq/L — Severe hypernatraemia", "crit"

def _corrca_interp(v):
    if v < 7.5:   return f"{v} mg/dL — Severe hypocalcaemia", "crit"
    if v < 8.5:   return f"{v} mg/dL — Hypocalcaemia (corrected)", "warn"
    if v <= 10.5: return f"{v} mg/dL — Normal range (8.5–10.5)", "normal"
    if v < 14:    return f"{v} mg/dL — Hypercalcaemia", "warn"
    return f"{v} mg/dL — Severe hypercalcaemia (≥ 14)", "crit"

def _osm_interp(v):
    if v < 275:  return f"{v} mOsm/kg — Hypo-osmolar (< 275)", "warn"
    if v <= 295: return f"{v} mOsm/kg — Normal range (275–295)", "normal"
    if v < 320:  return f"{v} mOsm/kg — Hyperosmolar", "warn"
    return f"{v} mOsm/kg — Severe hyperosmolality (≥ 320, HHS range)", "crit"

def _qsofa_interp(v):
    if v >= 2:   return f"Score {v} — High risk of poor outcome in suspected sepsis", "crit"
    if v == 1:   return f"Score {v} — Monitor; reassess", "warn"
    return f"Score {v} — Low risk", "normal"

def _si_interp(v):
    if v < 0.5:  return f"{v} — Below typical range (< 0.5)", "warn"
    if v <= 0.7: return f"{v} — Normal (0.5–0.7)", "normal"
    if v < 1.0:  return f"{v} — Elevated — possible occult hypoperfusion", "warn"
    return f"{v} — ≥ 1.0 — Suggests shock / significant haemodynamic compromise", "crit"

def _aa_interp(v, age):
    expected = round(age / 4 + 4, 1)
    if v <= expected: return f"{v} mmHg — Normal for age (expected ≤ {expected})", "normal"
    if v <= expected + 20: return f"{v} mmHg — Elevated (expected ≤ {expected}) — V/Q mismatch, shunt or diffusion defect", "warn"
    return f"{v} mmHg — Markedly elevated (expected ≤ {expected})", "crit"


def _wf_interp(v, paco2):
    lo, hi = round(v - 2, 1), round(v + 2, 1)
    if paco2 is None: return f"Expected PaCO₂ {lo}–{hi} mmHg if respiratory compensation is appropriate", "normal"
    if paco2 < lo: return f"Measured {paco2} < {lo} — Concomitant respiratory alkalosis", "warn"
    if paco2 > hi: return f"Measured {paco2} > {hi} — Concomitant respiratory acidosis", "crit"
    return f"Measured {paco2} within {lo}–{hi} — Appropriate respiratory compensation", "normal"


def _dr_interp(v):
    if v < 0.4: return f"{v} — < 0.4 — Hyperchloraemic normal anion gap acidosis", "warn"
    if v < 0.8: return f"{v} — 0.4–0.8 — Mixed high and normal anion gap acidosis", "warn"
    if v <= 2: return f"{v} — 0.8–2 — Pure high anion gap metabolic acidosis", "normal"
    return f"{v} — > 2 — Concurrent metabolic alkalosis or chronic respiratory acidosis", "crit"


def _fwd_interp(v):
    if v <= 0: return f"{v} L — No free water deficit (Na⁺ ≤ 140)", "normal"
    if v < 3: return f"{v} L — Mild deficit; correct Na⁺ ≤ 10 mEq/L per 24 h", "warn"
    return f"{v} L — Significant deficit; correct Na⁺ ≤ 10 mEq/L per 24 h", "crit"


def _ibw_interp(v):
    if v <= 0: return f"{v} kg — Height too low for Devine formula", "crit"
    lo, hi = round(v * 4), round(v * 8)
    return f"Lung-protective VT 6 mL/kg = {round(v * 6)} mL (range 4–8 mL/kg: {lo}–{hi} mL)", "normal"


def _rsbi_interp(v):
    if v < 105: return f"{v} — < 105 — Weaning likely to succeed (proceed to SBT)", "normal"
    return f"{v} — ≥ 105 — High risk of weaning failure", "crit"


def _oi_interp(v):
    if v < 15: return f"{v} — < 15 — Mild impairment", "normal"
    if v < 25: return f"{v} — 15–25 — Moderate impairment", "warn"
    if v < 40: return f"{v} — 25–40 — Severe hypoxaemic failure", "crit"
    return f"{v} — ≥ 40 — Very severe; consider ECMO referral", "crit"


def _dp_interp(v):
    if v <= 15: return f"{v} — ≤ 15 cmH2O — Within lung-protective target", "normal"
    return f"{v} — > 15 cmH2O — Associated with higher ARDS mortality; reduce VT", "crit"


def _rox_interp(v):
    if v >= 4.88: return f"{v} — ≥ 4.88 — HFNC likely to succeed", "normal"
    if v >= 3.85: return f"{v} — 3.85–4.88 — Indeterminate; reassess in 1–2 h", "warn"
    return f"{v} — < 3.85 — High risk of HFNC failure; consider intubation", "crit"


def _qtc_interp(v, sex):
    limit = 470 if sex.lower() in ("f", "female") else 450
    if v > 500: return f"{v} ms — > 500 ms — High risk of torsades; review QT-prolonging drugs, K⁺, Mg²⁺", "crit"
    if v > limit: return f"{v} ms — Prolonged (> {limit} ms)", "warn"
    return f"{v} ms — Normal (≤ {limit} ms); Bazett over-corrects at high HR", "normal"


def _og_interp(v):
    if v < -10: return f"{v} mOsm/kg — Negative gap; check measurement / lab error", "warn"
    if v <= 10: return f"{v} mOsm/kg — Normal (≤ 10)", "normal"
    if v <= 20: return f"{v} mOsm/kg — Elevated; consider ethanol, mannitol or toxic alcohol", "warn"
    return f"{v} mOsm/kg — Markedly elevated (> 20); suspect methanol / ethylene glycol", "crit"

def _cag_interp(v):
    if v < 8:    return f"{v} mEq/L — Low corrected AG; check lab error / paraproteinaemia", "warn"
    if v <= 12:  return f"{v} mEq/L — Normal (8–12)", "normal"
    if v <= 20:  return f"{v} mEq/L — Elevated; high AG acidosis likely (unmasked by albumin correction)", "warn"
    return f"{v} mEq/L — Markedly elevated (> 20)", "crit"


def _pk_interp(v, tbsa):
    first8 = round(v / 2 / 8, 0); next16 = round(v / 2 / 16, 0)
    msg = f"{first8:.0f} mL/h × 8 h, then {next16:.0f} mL/h × 16 h; titrate to urine output 0.5 mL/kg/h"
    if tbsa < 20: return f"TBSA < 20 % — formal resuscitation usually not required (adults). {msg}", "normal"
    if tbsa < 50: return f"Major burn — {msg}", "warn"
    return f"Massive burn (≥ 50 % TBSA) — beware fluid creep. {msg}", "crit"


def _bsa_interp(v):
    if v < 1.5: return f"{v} m² — Below typical adult range (1.7–2.0); use BSA for cardiac index (CI = CO / BSA)", "warn"
    if v <= 2.2: return f"{v} m² — Typical adult range; cardiac index = CO / BSA", "normal"
    return f"{v} m² — Large BSA; consider dose caps for BSA-based drugs", "warn"


def _egfr_interp(v):
    if v >= 90: return "G1 — Normal or high (CKD only if other kidney damage markers)", "normal"
    if v >= 60: return "G2 — Mildly decreased", "normal"
    if v >= 45: return "G3a — Mildly to moderately decreased", "warn"
    if v >= 30: return "G3b — Moderately to severely decreased; review renally cleared drug doses", "warn"
    if v >= 15: return "G4 — Severely decreased", "crit"
    return "G5 — Kidney failure; not valid in AKI (non-steady-state creatinine)", "crit"


def _wells_interp(v):
    if v <= 4: return f"Score {v} — PE unlikely (≤ 4): D-dimer; if negative, PE excluded", "normal"
    if v <= 6: return f"Score {v} — PE likely (> 4), moderate three-tier risk: CTPA", "warn"
    return f"Score {v} — PE likely, high three-tier risk (> 6): CTPA; consider empirical anticoagulation", "crit"


def _chads_interp(v, sex):
    female = sex.lower() in ("f", "female")
    nonsex = v - (1 if female else 0)
    if nonsex <= 0: return f"Score {v} — Low risk; anticoagulation not recommended", "normal"
    if nonsex == 1: return f"Score {v} — Intermediate; consider oral anticoagulation (weigh bleeding risk)", "warn"
    return f"Score {v} — High stroke risk; oral anticoagulation recommended unless contraindicated", "crit"


def _hasbled_interp(v):
    if v <= 1: return f"Score {v} — Low bleeding risk", "normal"
    if v == 2: return f"Score {v} — Moderate bleeding risk; address modifiable factors", "warn"
    return f"Score {v} — High bleeding risk (≥ 3): correct modifiable factors and review closely; not alone a reason to withhold anticoagulation", "crit"


def _meld_interp(v):
    if v < 10: return f"Score {v} — ~2% 3-month mortality", "normal"
    if v < 20: return f"Score {v} — ~6% 3-month mortality", "warn"
    if v < 30: return f"Score {v} — ~20% 3-month mortality; transplant evaluation", "crit"
    return f"Score {v} — ≥ 50% 3-month mortality; urgent transplant evaluation", "crit"


def _cp_interp(v):
    if v <= 6: return f"Class A ({v}) — well-compensated; ~100% 1-year survival", "normal"
    if v <= 9: return f"Class B ({v}) — significant functional compromise; ~80% 1-year survival", "warn"
    return f"Class C ({v}) — decompensated; ~45% 1-year survival; consider transplant referral", "crit"


def _fena_interp(v):
    if v < 1: return f"{v} % — < 1 % — Suggests prerenal AKI (also contrast, early obstruction, hepatorenal)", "warn"
    if v <= 2: return f"{v} % — 1–2 % — Indeterminate", "warn"
    return f"{v} % — > 2 % — Suggests intrinsic renal injury (ATN); unreliable on diuretics — use FEUrea", "crit"


def _feu_interp(v):
    if v <= 35: return f"{v} % — ≤ 35 % — Suggests prerenal AKI (valid on diuretics)", "warn"
    if v <= 50: return f"{v} % — 35–50 % — Indeterminate", "warn"
    return f"{v} % — > 50 % — Suggests intrinsic renal injury (ATN)", "crit"


def _uag_interp(v):
    if v < 0: return f"{v} mEq/L — negative — appropriate NH₄⁺ excretion; suggests GI bicarbonate loss (diarrhoea) in NAGMA", "normal"
    return f"{v} mEq/L — positive — impaired renal acid excretion; suggests distal or type 4 RTA in NAGMA (unreliable if ketones/drug anions or U_Na < 20)", "warn"


def _lc_interp(v):
    if v: return "Meets ≥ 1 criterion — infection, malignancy, PE, inflammatory; if suspected cardiac transudate after diuresis, check serum–pleural albumin gradient (> 1.2 g/dL → transudate)", "warn"
    return "Meets no criteria — transudate: heart failure, cirrhosis, nephrotic syndrome, hypoalbuminaemia", "normal"


def _saag_interp(v):
    if v >= 1.1: return "High gradient (≥ 1.1 g/dL) — portal hypertension: cirrhosis, heart failure, Budd–Chiari; check ascitic protein (≥ 2.5 g/dL suggests cardiac)", "warn"
    return "Low gradient (< 1.1 g/dL) — non-portal: peritoneal carcinomatosis, TB peritonitis, pancreatitis, nephrotic syndrome", "warn"


def _ttkg_interp(v, state):
    if state == "high":
        if v < 7: return "Low for hyperkalaemia (< 7) — impaired distal K⁺ secretion: hypoaldosteronism, aldosterone resistance, K⁺-sparing drugs; consider fludrocortisone trial", "crit"
        return "Appropriate renal response (≥ 7) — suspect excess intake, transcellular shift or reduced distal delivery", "normal"
    if v < 3: return "Low for hypokalaemia (< 3) — kidneys conserving K⁺: GI loss, poor intake or transcellular shift", "normal"
    if v > 7: return "High for hypokalaemia (> 7) — renal K⁺ wasting: hyperaldosteronism, diuretics, Bartter/Gitelman, Mg deficiency", "crit"
    return "Indeterminate (3–7) — interpret with urine Na and acid–base status; note TTKG assumes urine Na > 25 mEq/L", "warn"


def _am_interp(v):
    if v == 0: return "No expected change in serum Na⁺ per litre", "normal"
    direction = "rise" if v > 0 else "fall"
    litres = 8 / abs(v)
    cls = "crit" if abs(v) > 8 else ("warn" if abs(v) > 4 else "normal")
    return (f"Expected {direction} of {abs(v)} mEq/L per litre — ≈ {litres:.1f} L reaches an 8 mEq/L change; "
            "keep chronic hyponatraemia correction ≤ 8–10 mEq/L per 24 h and recheck Na⁺ every 2–4 h", cls)


def _qtcf_interp(v, sex):
    limit = 470 if sex.lower() in ("f", "female") else 450
    if v > 500: return f"> 500 ms — high risk of torsades; stop QT-prolonging drugs, replete K⁺ and Mg²⁺", "crit"
    if v > limit: return f"Prolonged (> {limit} ms) — review QT-prolonging drugs and electrolytes", "warn"
    return f"Normal (≤ {limit} ms) — Fridericia is more accurate than Bazett at HR > 90 or < 60", "normal"


def _vdvt_interp(v):
    if v >= 0.57: return "Markedly elevated (≥ 0.57) — in ARDS independently associated with higher mortality; consider PE, low cardiac output, overdistension", "crit"
    if v > 0.35: return "Elevated (> 0.35) — increased wasted ventilation: ARDS, PE, COPD, hypovolaemia or high PEEP", "warn"
    return "Normal (≈ 0.2–0.35)", "normal"


def _perc_interp(v):
    if v == 0: return "PERC negative — if pre-test probability is low, PE ruled out (< 2 %) without D-dimer", "normal"
    return "PERC positive — cannot rule out PE clinically; proceed to D-dimer or imaging per Wells", "warn"


def _bd_interp(v):
    if v <= 0: return "No deficit — measured HCO₃⁻ at or above target; alkali not indicated", "normal"
    amps = round(v / 50, 1)
    return f"≈ {amps} × 50 mEq ampoules — give ~half ({round(v / 2)} mEq) over 3–4 h, recheck ABG; benefit mainly if pH < 7.1–7.2 or AKI (BICAR-ICU)", "warn"


def _cs_interp(v):
    if v < 40: return "Low compliance — stiff respiratory system (ARDS, fibrosis, oedema, chest wall/abdominal restriction); favour low Vt and limit ΔP", "crit"
    if v < 50: return "Mildly reduced compliance — reassess PEEP, Vt and causes of restriction", "warn"
    return "Normal compliance (≈ 50–100 mL/cmH₂O in ventilated adults)", "normal"


def _mp_interp(v):
    if v > 17: return "High (> 17 J/min) — associated with increased mortality; reduce RR, Vt or ΔP where feasible", "crit"
    if v > 12: return "Moderately elevated (12–17 J/min) — consider lung-protective adjustments", "warn"
    return "Within commonly targeted range (≤ 12 J/min)", "normal"


def _cpp_interp(v):
    if v < 50: return "Critically low (< 50 mmHg) — cerebral ischaemia risk; raise MAP and/or lower ICP urgently", "crit"
    if v < 60: return "Below TBI target (60–70 mmHg) — optimise MAP, treat raised ICP", "warn"
    if v <= 70: return "Within Brain Trauma Foundation target (60–70 mmHg)", "normal"
    return "Above target (> 70 mmHg) — avoid aggressive fluid/vasopressor use (ARDS risk) unless autoregulation-guided", "warn"


def _nad_interp(v):
    if v <= 0: return "No deficit — serum Na at or above target", "normal"
    return (f"≈ {round(v / 513 * 1000)} mL of 3 % saline (513 mEq/L) replaces the full deficit — "
            "give gradually; limit correction to ≤ 8–10 mEq/L per 24 h and recheck Na every 2–4 h"), "warn"


def _cao2_interp(v):
    if v < 12: return "Severely reduced (< 12 mL/dL) — oxygen delivery at risk; check Hb and SaO2, consider transfusion/O2", "crit"
    if v < 16: return "Reduced (< 16 mL/dL) — usually anaemia or desaturation", "warn"
    return "Normal (≈ 16–22 mL/dL)", "normal"


def _do2_interp(v):
    if v < 500: return "Critically low (< 500 mL/min) — supply-dependent O2 consumption likely; raise CO, Hb or SaO2", "crit"
    if v < 900: return "Reduced (< 900 mL/min) — check cardiac output, Hb and oxygenation; correlate with lactate and ScvO2", "warn"
    return "Normal (≈ 900–1100 mL/min at rest; index to BSA for DO2I ≈ 500–600 mL/min/m²)", "normal"


def _o2er_interp(v):
    if v > 40: return "Markedly raised (> 40 %) — DO2 inadequate for demand; raise CO, Hb or SaO2 and check lactate", "crit"
    if v > 30: return "Raised (> 30 %) — extraction compensating for low DO2 or high VO2", "warn"
    if v < 20: return "Low (< 20 %) — impaired tissue extraction (sepsis, shunt, mitochondrial dysfunction) or high-output state", "warn"
    return "Normal (≈ 20–30 %)", "normal"


def _vo2_interp(v):
    if v < 150: return "Low (< 150 mL/min) — hypometabolism, sedation/hypothermia, or supply-limited consumption if DO2 is low", "warn"
    if v <= 300: return "Normal (≈ 200–300 mL/min at rest; index to BSA for VO2I ≈ 110–160 mL/min/m²)", "normal"
    return "Raised (> 300 mL/min) — hypermetabolism (fever, sepsis, shivering, work of breathing); ensure DO2 matches demand", "warn"


def _ppv_interp(v):
    if v > 13: return "Fluid responsive likely (> 13 %) — valid only with controlled ventilation, Vt ≥ 8 mL/kg, sinus rhythm", "warn"
    if v >= 9: return "Grey zone (9–13 %) — inconclusive; consider passive leg raise or end-expiratory occlusion test", "warn"
    return "Fluid responsiveness unlikely (< 9 %)", "normal"


def _svr_interp(v):
    if v < 800: return "Low (< 800) — vasodilatory/distributive state (sepsis, anaphylaxis, liver failure); consider vasopressor", "warn"
    if v <= 1200: return "Normal (≈ 800–1200 dyn·s·cm⁻⁵)", "normal"
    return "High (> 1200) — vasoconstriction: cardiogenic or hypovolaemic shock, hypothermia, vasopressor excess", "warn"


def _pvr_interp(v):
    if v < 160: return "Normal (≤ 2 WU, < 160 dyn·s·cm⁻⁵)", "normal"
    if v <= 400: return "Raised (2–5 WU) — pre-capillary PH if mPAP > 20 and PAWP ≤ 15 mmHg; check hypoxia, PE, ARDS", "warn"
    return "Severely raised (> 5 WU) — significant pulmonary vascular disease; RV failure risk", "warn"


def _cpo_interp(v):
    if v < 0.6: return "Low (< 0.6 W) — strongest predictor of mortality in cardiogenic shock; consider inotrope/MCS", "warn"
    if v < 0.8: return "Reduced (0.6–0.8 W) — borderline pump function; reassess", "warn"
    return "Adequate (≥ 0.8 W; normal ≈ 1 W at rest)", "normal"


def _ci_interp(v):
    if v < 1.8: return "Severely low (< 1.8) — cardiogenic shock range; consider inotrope/MCS", "warn"
    if v < 2.2: return "Low (1.8–2.2) — cardiogenic shock if hypoperfused", "warn"
    if v <= 4.0: return "Normal (2.5–4.0 L/min/m²; 2.2–2.5 borderline)", "normal"
    return "High (> 4.0) — hyperdynamic state: sepsis, anaemia, thyrotoxicosis, shunt", "warn"


def _svi_interp(v):
    if v < 30: return "Low (< 30) — low stroke volume: hypovolaemia, LV/RV failure, tamponade or tachycardia-limited filling", "warn"
    if v < 33: return "Borderline low (30–33) — reassess preload and contractility", "warn"
    if v <= 47: return "Normal (33–47 mL/beat/m²)", "normal"
    return "High (> 47) — large stroke volume: bradycardia, regurgitant lesion, athletic heart or hyperdynamic state", "warn"


def _fib4_interp(v, age):
    low_cut = 2.0 if age >= 65 else 1.30
    if v < low_cut: return f"Low risk (< {low_cut:.2f}) — advanced fibrosis unlikely (NPV ≈ 90 %)", "normal"
    if v <= 2.67: return f"Indeterminate ({low_cut:.2f}–2.67) — consider elastography or ELF test", "warn"
    return "High risk (> 2.67) — advanced fibrosis likely; refer to hepatology", "warn"


def _apri_interp(v):
    if v <= 0.5: return "Low (≤ 0.5) — significant fibrosis unlikely", "normal"
    if v <= 1.5: return "Indeterminate (0.5–1.5) — consider FIB-4, elastography or ELF test", "warn"
    if v <= 2.0: return "High (> 1.5) — significant fibrosis (≥ F2) likely", "warn"
    return "Very high (> 2.0) — cirrhosis likely (WHO threshold); refer to hepatology", "crit"


def _maddrey_interp(v):
    if v >= 32: return "Severe (≥ 32) — high 30-day mortality; consider prednisolone if no contraindication, reassess with Lille at day 7", "crit"
    return "Not severe (< 32) — supportive care; corticosteroids not indicated by DF", "normal"


def _lille_interp(v):
    if v >= 0.45: return "Non-responder (≥ 0.45) — ~75 % 6-month mortality; consider stopping corticosteroids", "crit"
    if v > 0.16: return "Partial responder (0.16–0.45) — continue corticosteroids to 28 days", "warn"
    return "Complete responder (≤ 0.16) — continue corticosteroids to 28 days", "normal"


def _gbs_interp(v):
    if v <= 1: return "Very low risk (≤ 1) — consider outpatient management without urgent endoscopy", "normal"
    if v <= 7: return "Intermediate risk (2–7) — admit; endoscopy within 24 h", "warn"
    return "High risk (≥ 8) — likely to need intervention or transfusion; urgent endoscopy", "crit"


def _aims65_interp(v):
    mort = {0: "0.3", 1: "1.2", 2: "5.3", 3: "10.3", 4: "16.5", 5: "24.5"}[v]
    if v <= 1: return f"Low risk — predicted in-hospital mortality ≈ {mort} %", "normal"
    if v == 2: return f"Intermediate risk — predicted in-hospital mortality ≈ {mort} %", "warn"
    return f"High risk (≥ 3) — predicted in-hospital mortality ≈ {mort} %; consider ICU-level care", "crit"


def _rockall_interp(v):
    if v == 0: return "Very low risk (0) — consider early discharge with outpatient endoscopy", "normal"
    if v <= 2: return "Low–intermediate risk — inpatient endoscopy; complete full Rockall after endoscopy", "warn"
    return "High risk (≥ 3) — elevated rebleeding and mortality risk; urgent endoscopy and close monitoring", "crit"


def _bisap_interp(v):
    mort = {0: "< 1", 1: "≈ 2", 2: "≈ 2", 3: "≈ 5–8", 4: "≈ 13", 5: "≈ 22"}[v]
    if v <= 2: return f"Low risk — predicted in-hospital mortality {mort} %", "normal"
    return f"High risk (≥ 3) — predicted in-hospital mortality {mort} %; higher risk of organ failure and necrosis", "crit"


def _sirs_interp(v):
    if v < 2: return f"{v} criteria — SIRS not met", "normal"
    return f"SIRS present ({v}/4 criteria) — non-specific; assess for infection (Sepsis-3 uses SOFA) and score as SIRS in BISAP", "warn" if v == 2 else "crit"



def _glasgow_imrie_interp(v):
    if v < 3: return f"Mild ({v}/8) — predicted mild acute pancreatitis; ward care, reassess at 48 h", "normal"
    return f"Severe (≥ 3; {v}/8) — predicted severe acute pancreatitis; consider HDU/ICU", "crit"


def _ranson_interp(v):
    if v < 3: return f"Mild ({v}/11) — predicted mortality ≈ 0–3 %", "normal"
    if v < 5: return f"Severe ({v}/11) — predicted mortality ≈ 15 %; consider HDU/ICU", "warn"
    if v < 7: return f"Severe ({v}/11) — predicted mortality ≈ 40 %; ICU care", "crit"
    return f"Very severe ({v}/11) — predicted mortality approaches 100 %", "crit"


def _news2_interp(v):
    if v <= 4: return f"Low ({v}) — ward-based monitoring ≥ 4–6 hourly; any single parameter scoring 3 needs urgent ward review", "normal"
    if v <= 6: return f"Medium ({v}) — urgent review by clinician competent in acute illness; monitor ≥ hourly", "warn"
    return f"High (≥ 7; {v}) — emergency assessment by critical care team; consider ICU transfer", "crit"


def _sofa_interp(v):
    if v < 2: return f"Minimal organ dysfunction ({v}/24)", "normal"
    if v <= 6: return f"Organ dysfunction ({v}/24) — acute rise ≥ 2 from baseline meets Sepsis-3 if infection suspected; ICU mortality ≈ < 10 %", "warn"
    if v <= 11: return f"Significant multi-organ dysfunction ({v}/24) — mortality ≈ 15–40 %", "crit"
    return f"Severe multi-organ failure ({v}/24) — mortality ≈ > 50 %", "crit"


def _four_ts_interp(v):
    if v <= 3: return f"Low probability ({v}/8) — HIT unlikely (NPV ≈ 99 %); usually no need for PF4 testing or stopping heparin", "normal"
    if v <= 5: return f"Intermediate probability ({v}/8) — stop heparin, start non-heparin anticoagulant, send PF4/heparin immunoassay", "warn"
    return f"High probability ({v}/8) — stop all heparin, start non-heparin anticoagulant, send PF4 assay ± functional test", "crit"


def _dic_interp(v):
    if v >= 5: return f"Compatible with overt DIC ({v}/8) — treat underlying cause, repeat score daily", "crit"
    return f"Not suggestive of overt DIC ({v}/8) — may indicate non-overt DIC; repeat in 1–2 days", "normal" if v < 3 else "warn"



def _plasmic_interp(v):
    if v <= 4: return f"Low risk ({v}/7) — ≈ 0–4 % probability of severe ADAMTS13 deficiency; consider alternative TMA causes", "normal"
    if v == 5: return f"Intermediate risk ({v}/7) — ≈ 5–24 % probability; send ADAMTS13, consider plasma exchange pending result", "warn"
    return f"High risk ({v}/7) — ≈ 62–82 % probability of TTP; urgent haematology, start plasma exchange, send ADAMTS13", "crit"

def _rpi_interp(v):
    if v < 2: return f"RPI {v} — hypoproliferative / inadequate marrow response (iron, B12/folate, marrow failure, CKD)", "warn"
    if v <= 3: return f"RPI {v} — adequate marrow response; consider haemolysis or blood loss", "normal"
    return f"RPI {v} — brisk regeneration; suggests haemolysis or recovery from acute blood loss", "normal"


def _mentzer_interp(v):
    if v < 13: return f"Mentzer {v} — suggests thalassaemia trait (confirm with Hb electrophoresis)", "warn"
    if v > 13: return f"Mentzer {v} — suggests iron deficiency anaemia (check ferritin)", "warn"
    return f"Mentzer {v} — indeterminate", "normal"


def _anc_interp(v):
    if v < 0.5: return f"ANC {v} — severe neutropenia; if febrile treat as neutropenic sepsis (empirical antibiotics within 1 h)", "crit"
    if v < 1.0: return f"ANC {v} — moderate neutropenia; increased infection risk", "warn"
    if v < 1.5: return f"ANC {v} — mild neutropenia", "warn"
    return f"ANC {v} — normal", "normal"


def _cci_interp(v, hours):
    cut = 4500 if hours == 24 else 7500
    when = "18–24 h" if hours == 24 else "1 h"
    if v < cut:
        cause = ("non-immune consumption likely (sepsis, DIC, splenomegaly, fever, bleeding)" if hours == 24
                 else "consider immune (HLA/HPA) refractoriness — send HLA antibody screen, use HLA-matched platelets")
        return f"Poor {when} increment (< {cut}) — {cause}; refractoriness if repeated on two ABO-compatible transfusions", "crit"
    return f"Adequate {when} increment (≥ {cut})", "normal"

def _khorana_interp(v):
    if v >= 3: return f"Khorana {v} — high VTE risk (≈ 7 % at 6 months); consider primary thromboprophylaxis (apixaban/rivaroxaban/LMWH) if bleeding risk acceptable", "crit"
    if v >= 1: return f"Khorana {v} — intermediate VTE risk (≈ 2 % at 6 months)", "warn"
    return f"Khorana {v} — low VTE risk (≈ 0.3–0.8 % at 6 months)", "normal"

def _heart_interp(v):
    if v >= 7: return f"HEART {v} — high risk (≈ 50–65 % 6-week MACE); early invasive strategy / cardiology review", "crit"
    if v >= 4: return f"HEART {v} — moderate risk (≈ 12–17 % 6-week MACE); admit for observation and serial troponins", "warn"
    return f"HEART {v} — low risk (≈ 1.7 % 6-week MACE); consider early discharge with follow-up", "normal"

def _timi_interp(v):
    risk = {0: 4.7, 1: 4.7, 2: 8.3, 3: 13.2, 4: 19.9, 5: 26.2}.get(v, 40.9)
    if v >= 5: return f"TIMI {v} — high risk (≈ {risk} % 14-day death/MI/urgent revascularisation); early invasive strategy", "crit"
    if v >= 3: return f"TIMI {v} — intermediate risk (≈ {risk} % 14-day events); early invasive strategy favoured", "warn"
    return f"TIMI {v} — low risk (≈ {risk} % 14-day events); consider ischaemia-guided approach", "normal"

def _timis_interp(v):
    risk = {0: 0.8, 1: 1.6, 2: 2.2, 3: 4.4, 4: 7.3, 5: 12.4, 6: 16.1, 7: 23.4, 8: 26.8}.get(v, 35.9)
    if v >= 5: return f"TIMI-STEMI {v} — high risk (≈ {risk} % 30-day mortality); urgent reperfusion and CCU-level care", "crit"
    if v >= 3: return f"TIMI-STEMI {v} — intermediate risk (≈ {risk} % 30-day mortality)", "warn"
    return f"TIMI-STEMI {v} — low risk (≈ {risk} % 30-day mortality)", "normal"


def _sgarb_interp(v):
    if v >= 3: return f"Sgarbossa {v} — positive (≈ 98 % specific for acute MI); activate STEMI pathway", "crit"
    if v > 0: return f"Sgarbossa {v} — below threshold; low sensitivity, consider Smith-modified criteria and serial ECG/troponin", "warn"
    return "Sgarbossa 0 — negative; does not exclude MI (low sensitivity)", "normal"


def _smsg_interp(positive, ratio):
    if positive: return f"Smith-modified Sgarbossa positive (ST/S {ratio}) — ≈ 80 % sensitive, ≈ 99 % specific for occlusion MI; activate cath lab", "crit"
    if ratio >= 0.2: return f"Negative but ST/S {ratio} is near the 0.25 cut-off — serial ECG and troponin", "warn"
    return f"Smith-modified Sgarbossa negative (ST/S {ratio}); does not exclude ACS", "normal"


def _rcri_interp(v):
    cls_name = ("I", "II", "III", "IV")[min(v, 3)]
    risk = {0: 3.9, 1: 6.0, 2: 10.1}.get(v, 15.0)
    if v >= 3: return f"RCRI class {cls_name} — high risk (≈ {risk} % 30-day MI/cardiac arrest/death); consider BNP/troponin surveillance and cardiology input", "crit"
    if v >= 1: return f"RCRI class {cls_name} — elevated risk (≈ {risk} % 30-day major cardiac events)", "warn"
    return f"RCRI class I — low risk (≈ {risk} % 30-day major cardiac events)", "normal"


def _stopbang_interp(v):
    if v >= 5: return "High risk of moderate–severe OSA — consider postoperative continuous SpO₂ monitoring, opioid-sparing analgesia and CPAP availability", "crit"
    if v >= 3: return "Intermediate risk of OSA — heightened vigilance with sedatives/opioids; consider sleep study", "warn"
    return "Low risk of moderate–severe OSA", "normal"


def _ariscat_interp(v):
    if v >= 45: return "High risk of postoperative pulmonary complications (≈ 42 %) — consider lung-protective ventilation, early mobilisation and close respiratory monitoring", "crit"
    if v >= 26: return "Intermediate risk of postoperative pulmonary complications (≈ 13 %)", "warn"
    return "Low risk of postoperative pulmonary complications (≈ 1.6 %)", "normal"


def _apfel_interp(v):
    risk = (10, 21, 39, 61, 79)[v]
    if v >= 3: return f"High PONV risk (≈ {risk} %) — multimodal prophylaxis (≥ 2 antiemetics), consider TIVA and opioid-sparing analgesia", "crit"
    if v == 2: return f"Moderate PONV risk (≈ {risk} %) — consider 1–2 prophylactic antiemetics", "warn"
    return f"Low PONV risk (≈ {risk} %)", "normal"


def _sas_interp(v):
    if v <= 4: return "High risk of major postoperative complications or death — consider ICU/HDU admission and close monitoring", "crit"
    if v <= 6: return "Intermediate risk of major postoperative complications", "warn"
    return "Low risk of major postoperative complications", "normal"


def _ald_interp(v):
    if v >= 9: return "Meets PACU phase I discharge criteria (≥ 9)", "normal"
    if v >= 7: return "Not yet ready for discharge — continue PACU monitoring and reassess", "warn"
    return "Inadequate recovery — close monitoring, assess airway, breathing and haemodynamics", "crit"


def _spesi_interp(v):
    if v == 0: return "Low risk (30-day mortality ≈ 1 %) — consider outpatient management if no other concerns", "normal"
    return "High risk (30-day mortality ≈ 11 %) — admit; assess RV function and troponin for risk stratification", "crit"


def _rgeneva_interp(v):
    if v <= 3: return "Low clinical probability (≈ 8 % PE) — apply PERC or D-dimer to rule out", "normal"
    if v <= 10: return "Intermediate clinical probability (≈ 28 % PE) — D-dimer; CTPA if positive", "warn"
    return "High clinical probability (≈ 74 % PE) — proceed directly to CTPA; consider empirical anticoagulation", "crit"


def _bova_interp(v):
    if v <= 2: return "Stage I — low risk (≈ 4 % 30-day PE-related complications)", "normal"
    if v <= 4: return "Stage II — intermediate risk (≈ 11 %) — admit to monitored bed", "warn"
    return "Stage III — high risk (≈ 29 %) — close monitoring (ICU/step-down); plan for rescue reperfusion", "crit"


def _hestia_interp(v):
    if v == 0: return "No Hestia criteria — eligible for outpatient PE treatment (3-month recurrent VTE ≈ 2 %)", "normal"
    return f"{v} criterion/criteria present — not eligible for outpatient treatment; admit", "crit"


def _padua_interp(v):
    if v >= 4: return "High VTE risk (≈ 11 % without prophylaxis) — pharmacological prophylaxis unless bleeding risk is high", "crit"
    return "Low VTE risk (≈ 0.3 %) — routine pharmacological prophylaxis not indicated; encourage mobilisation", "normal"


def _improve_vte_interp(v):
    if v >= 4: return "High VTE risk (≈ 6 % at 3 months) — pharmacological prophylaxis unless bleeding risk is high", "crit"
    if v >= 2: return "Moderate VTE risk (≈ 1–2 % at 3 months) — consider pharmacological prophylaxis", "warn"
    return "Low VTE risk (< 1 % at 3 months) — routine pharmacological prophylaxis not indicated", "normal"


def _improve_bleed_interp(v):
    if v >= 7: return "High bleeding risk (≈ 7.9 % major/clinically relevant bleed at 14 days) — favour mechanical VTE prophylaxis", "crit"
    return "Lower bleeding risk (≈ 1.5 % at 14 days) — pharmacological prophylaxis acceptable if VTE risk warrants", "normal"


def _wells_dvt_interp(v):
    if v >= 2: return "DVT likely (≈ 28 % prevalence) — proceed to compression ultrasound", "crit"
    return "DVT unlikely (≈ 6 % prevalence) — check D-dimer; negative D-dimer excludes DVT", "normal"


def _caprini_interp(v):
    if v >= 5: return "High VTE risk (≈ 6 %) — pharmacological prophylaxis plus mechanical prophylaxis", "crit"
    if v >= 3: return "Moderate VTE risk (≈ 3 %) — pharmacological or mechanical prophylaxis", "warn"
    if v >= 1: return "Low VTE risk (≈ 1.5 %) — mechanical prophylaxis (IPC)", "normal"
    return "Very low VTE risk (< 0.5 %) — early ambulation", "normal"


def _ciwa_interp(v):
    if v >= 16: return "Severe withdrawal — high risk of seizures/delirium tremens; symptom-triggered benzodiazepines, consider ICU", "crit"
    if v >= 8: return "Moderate withdrawal — symptom-triggered benzodiazepines, reassess hourly", "warn"
    return "Minimal withdrawal — supportive care, reassess every 4–8 h", "normal"


def _cows_interp(v):
    if v > 36: return "Severe withdrawal — start/titrate opioid agonist therapy, close monitoring", "crit"
    if v >= 25: return "Moderately severe withdrawal — opioid agonist therapy indicated", "crit"
    if v >= 13: return "Moderate withdrawal — buprenorphine induction appropriate", "warn"
    if v >= 5: return "Mild withdrawal — supportive care, consider buprenorphine induction when ≥ 8–12", "warn"
    return "No active withdrawal", "normal"


def _rass_interp(v, desc):
    if v >= 2: return f"{desc} — exclude pain/withdrawal/delirium, treat cause, consider sedation", "crit"
    if v <= -4: return f"{desc} — deeper than usual target; consider daily sedation interruption", "crit"
    if v == 1 or v == -3: return f"{desc} — outside usual 0 to −2 target", "warn"
    return f"{desc} — within usual light-sedation target", "normal"


def _cpot_interp(v):
    if v > 2: return "Significant pain likely — treat (analgesia-first sedation), reassess after intervention", "crit"
    return "Pain unlikely — continue routine reassessment", "normal"


def _bps_interp(v):
    if v > 5: return "Significant pain likely — treat (analgesia-first sedation), reassess after intervention", "crit"
    if v > 3: return "Mild discomfort — reassess, consider analgesia", "warn"
    return "No pain behaviours — continue routine reassessment", "normal"


def _icdsc_interp(v):
    if v >= 4: return "Delirium — search for causes (drugs, sepsis, hypoxia, metabolic), minimise benzodiazepines, non-drug bundle", "crit"
    if v >= 1: return "Subsyndromal delirium — reassess each shift, address modifiable risk factors", "warn"
    return "No delirium — continue screening each shift", "normal"


def _cam_icu_interp(v):
    if v is None: return "Unable to assess — RASS −4/−5 (coma/deep sedation); reassess when lighter", "warn"
    if v: return "Delirium present — search for causes (drugs, sepsis, hypoxia, metabolic), minimise benzodiazepines, non-drug bundle", "crit"
    return "No delirium — continue screening each shift", "normal"


def _murray_interp(v):
    if v >= 3: return "Severe lung injury — meets Murray ≥ 3 ECMO referral criterion; optimise lung-protective ventilation, prone positioning", "crit"
    if v > 2.5: return "Severe lung injury (ARDS) — lung-protective ventilation, consider prone positioning", "crit"
    if v > 0: return "Mild–moderate lung injury", "warn"
    return "No lung injury", "normal"


def _hacor_interp(v):
    if v > 5: return "High risk of NIV failure (> 5) — consider early intubation rather than prolonged NIV trial", "crit"
    return "Low risk of NIV failure (≤ 5) — continue NIV, reassess at 1 h, 12 h and 24 h", "normal"


def _spf_interp(v, spo2):
    if spo2 > 97: return "SpO₂ > 97 % — S/F unreliable (flat dissociation curve); wean FiO₂ to SpO₂ ≤ 97 % and recheck", "warn"
    if v <= 235: return "S/F ≤ 235 (≈ P/F ≤ 200) — moderate–severe hypoxaemia", "crit"
    if v <= 315: return "S/F ≤ 315 (≈ P/F ≤ 300) — meets Kigali-modified ARDS oxygenation criterion", "warn"
    return "S/F > 315 — no ARDS-range hypoxaemia", "normal"


def _mnutric_interp(v):
    if v >= 5: return f"{v}/9 — High nutrition risk (≥ 5): associated with worse outcomes; likely to benefit from early, adequate protein/energy delivery", "crit"
    return f"{v}/9 — Low nutrition risk (0–4)", "normal"


def _osi_interp(v, spo2):
    if spo2 > 97: return "SpO₂ > 97 % — OSI unreliable (flat dissociation curve); wean FiO₂ to SpO₂ ≤ 97 % and recheck", "warn"
    if v >= 12.3: return "Severe PARDS range (OSI ≥ 12.3)", "crit"
    if v >= 7.5: return "Moderate PARDS range (OSI 7.5–12.3; severe by PALICC-2 ≥ 7.5)", "warn"
    if v >= 5: return "Mild PARDS range (OSI 5–7.5)", "warn"
    return "OSI < 5 — below PARDS oxygenation threshold", "normal"


def _vr_interp(v):
    if v > 2: return "High ventilatory ratio (> 2) — increased dead space/impaired CO₂ clearance; associated with higher ARDS mortality", "crit"
    if v > 1.5: return "Elevated ventilatory ratio — increased dead space", "warn"
    return "Ventilatory ratio near normal (≈ 1)", "normal"


def _nbal_interp(v):
    if v >= 0: return "Positive/neutral balance — anabolic or maintained protein status", "normal"
    if v >= -5: return "Mild negative balance (0 to −5 g/day)", "warn"
    if v >= -10: return "Moderate catabolism (−5 to −10 g/day) — consider increasing protein delivery", "warn"
    return "Severe catabolism (< −10 g/day) — UUN-based balance underestimates losses in AKI/CRRT", "crit"


@app.route("/", methods=["GET", "POST"])
def index():
    results = {}
    form = request.form if request.method == "POST" else {}
    calc = form.get("calc")

    if calc == "map":
        try:
            v = mean_arterial_pressure(float(form["sbp"]), float(form["dbp"]))
            interp, cls = _map_interp(v)
            results.update(map=v, map_interp=interp, map_cls=cls)
        except Exception as e:
            results["map_error"] = str(e)

    elif calc == "pf":
        try:
            v = pf_ratio(float(form["pao2"]), float(form["fio2"]))
            interp, cls = _pf_interp(v)
            results.update(pf=v, pf_interp=interp, pf_cls=cls)
        except Exception as e:
            results["pf_error"] = str(e)

    elif calc == "ag":
        try:
            v = anion_gap(float(form["na"]), float(form["cl"]), float(form["hco3"]))
            interp, cls = _ag_interp(v)
            results.update(ag=v, ag_interp=interp, ag_cls=cls)
        except Exception as e:
            results["ag_error"] = str(e)

    elif calc == "crcl":
        try:
            v = creatinine_clearance(
                float(form["age"]), float(form["weight"]),
                float(form["creatinine"]), form.get("sex", "male"),
            )
            interp, cls = _crcl_interp(v)
            results.update(crcl=v, crcl_interp=interp, crcl_cls=cls)
        except Exception as e:
            results["crcl_error"] = str(e)

    elif calc == "gcs":
        try:
            v = glasgow_coma_scale(
                int(form.get("gcs_eye", 4)),
                int(form.get("gcs_verbal", 5)),
                int(form.get("gcs_motor", 6)),
            )
            interp, cls = _gcs_interp(v)
            results.update(gcs=v, gcs_interp=interp, gcs_cls=cls)
        except Exception as e:
            results["gcs_error"] = str(e)

    elif calc == "curb65":
        try:
            v = curb65(
                int(form.get("confusion", 0)),
                int(form.get("urea_high", 0)),
                float(form["resp_rate"]),
                float(form["curb_sbp"]),
                float(form["curb_dbp"]),
                float(form["curb_age"]),
            )
            interp, cls = _curb65_interp(v)
            results.update(curb65=v, curb65_interp=interp, curb65_cls=cls)
        except Exception as e:
            results["curb65_error"] = str(e)

    elif calc == "corrna":
        try:
            v = corrected_sodium(float(form["measured_na"]), float(form["glucose"]))
            interp, cls = _corrna_interp(v)
            results.update(corrna=v, corrna_interp=interp, corrna_cls=cls)
        except Exception as e:
            results["corrna_error"] = str(e)

    elif calc == "corrca":
        try:
            v = corrected_calcium(float(form["total_ca"]), float(form["albumin"]))
            interp, cls = _corrca_interp(v)
            results.update(corrca=v, corrca_interp=interp, corrca_cls=cls)
        except Exception as e:
            results["corrca_error"] = str(e)

    elif calc == "osm":
        try:
            v = serum_osmolality(float(form["osm_na"]), float(form["osm_glucose"]), float(form["osm_bun"]))
            interp, cls = _osm_interp(v)
            results.update(osm=v, osm_interp=interp, osm_cls=cls)
        except Exception as e:
            results["osm_error"] = str(e)

    elif calc == "qsofa":
        try:
            v = qsofa(float(form["qsofa_rr"]), float(form["qsofa_sbp"]), int(form.get("qsofa_ams", 0)))
            interp, cls = _qsofa_interp(v)
            results.update(qsofa=v, qsofa_interp=interp, qsofa_cls=cls)
        except Exception as e:
            results["qsofa_error"] = str(e)

    elif calc == "si":
        try:
            v = shock_index(float(form["si_hr"]), float(form["si_sbp"]))
            interp, cls = _si_interp(v)
            results.update(si=v, si_interp=interp, si_cls=cls)
        except Exception as e:
            results["si_error"] = str(e)

    elif calc == "aa":
        try:
            v = aa_gradient(
                float(form["aa_pao2"]), float(form["aa_paco2"]), float(form["aa_fio2"]),
                float(form.get("aa_patm") or 760),
            )
            interp, cls = _aa_interp(v, float(form.get("aa_age") or 40))
            results.update(aa=v, aa_interp=interp, aa_cls=cls)
        except Exception as e:
            results["aa_error"] = str(e)

    elif calc == "wf":
        try:
            v = winters_formula(float(form["wf_hco3"]))
            paco2 = float(form["wf_paco2"]) if form.get("wf_paco2") else None
            interp, cls = _wf_interp(v, paco2)
            results.update(wf=v, wf_interp=interp, wf_cls=cls)
        except Exception as e:
            results["wf_error"] = str(e)

    elif calc == "dr":
        try:
            v = delta_ratio(float(form["dr_na"]), float(form["dr_cl"]), float(form["dr_hco3"]))
            interp, cls = _dr_interp(v)
            results.update(dr=v, dr_interp=interp, dr_cls=cls)
        except Exception as e:
            results["dr_error"] = str(e)

    elif calc == "fwd":
        try:
            v = free_water_deficit(
                float(form["fwd_na"]), float(form["fwd_weight"]),
                form.get("fwd_sex", "male"), float(form.get("fwd_age") or 40),
            )
            interp, cls = _fwd_interp(v)
            results.update(fwd=v, fwd_interp=interp, fwd_cls=cls)
        except Exception as e:
            results["fwd_error"] = str(e)

    elif calc == "ibw":
        try:
            v = ideal_body_weight(float(form["ibw_height"]), form.get("ibw_sex", "male"))
            interp, cls = _ibw_interp(v)
            results.update(ibw=v, ibw_interp=interp, ibw_cls=cls)
        except Exception as e:
            results["ibw_error"] = str(e)

    elif calc == "rsbi":
        try:
            v = rsbi(float(form["rsbi_rr"]), float(form["rsbi_vt"]))
            interp, cls = _rsbi_interp(v)
            results.update(rsbi=v, rsbi_interp=interp, rsbi_cls=cls)
        except Exception as e:
            results["rsbi_error"] = str(e)

    elif calc == "oi":
        try:
            v = oxygenation_index(float(form["oi_fio2"]), float(form["oi_paw"]), float(form["oi_pao2"]))
            interp, cls = _oi_interp(v)
            results.update(oi=v, oi_interp=interp, oi_cls=cls)
        except Exception as e:
            results["oi_error"] = str(e)

    elif calc == "dp":
        try:
            v = driving_pressure(float(form["dp_pplat"]), float(form["dp_peep"]))
            interp, cls = _dp_interp(v)
            results.update(dp=v, dp_interp=interp, dp_cls=cls)
            if form.get("dp_vt") and v > 0:
                results["dp_crs"] = round(float(form["dp_vt"]) / v, 1)
        except Exception as e:
            results["dp_error"] = str(e)

    elif calc == "rox":
        try:
            v = rox_index(float(form["rox_spo2"]), float(form["rox_fio2"]), float(form["rox_rr"]))
            interp, cls = _rox_interp(v)
            results.update(rox=v, rox_interp=interp, rox_cls=cls)
        except Exception as e:
            results["rox_error"] = str(e)

    elif calc == "qtc":
        try:
            v = qtc_bazett(float(form["qtc_qt"]), float(form["qtc_hr"]))
            interp, cls = _qtc_interp(v, form.get("qtc_sex") or "m")
            results.update(qtc=v, qtc_interp=interp, qtc_cls=cls)
        except Exception as e:
            results["qtc_error"] = str(e)

    elif calc == "og":
        try:
            v = osmolal_gap(float(form["og_meas"]), float(form["og_na"]), float(form["og_glucose"]), float(form["og_bun"]))
            interp, cls = _og_interp(v)
            results.update(og=v, og_interp=interp, og_cls=cls)
        except Exception as e:
            results["og_error"] = str(e)

    elif calc == "cag":
        try:
            v = albumin_corrected_anion_gap(float(form["cag_na"]), float(form["cag_cl"]), float(form["cag_hco3"]), float(form["cag_alb"]))
            interp, cls = _cag_interp(v)
            results.update(cag=v, cag_interp=interp, cag_cls=cls)
        except Exception as e:
            results["cag_error"] = str(e)

    elif calc == "pk":
        try:
            tbsa = float(form["pk_tbsa"])
            v = parkland_formula(float(form["pk_wt"]), tbsa)
            interp, cls = _pk_interp(v, tbsa)
            results.update(pk=v, pk_interp=interp, pk_cls=cls)
        except Exception as e:
            results["pk_error"] = str(e)

    elif calc == "bsa":
        try:
            v = body_surface_area(float(form["bsa_ht"]), float(form["bsa_wt"]))
            interp, cls = _bsa_interp(v)
            results.update(bsa=v, bsa_interp=interp, bsa_cls=cls)
        except Exception as e:
            results["bsa_error"] = str(e)

    elif calc == "egfr":
        try:
            v = egfr_ckd_epi_2021(float(form["egfr_cr"]), float(form["egfr_age"]), form.get("egfr_sex", "M"))
            interp, cls = _egfr_interp(v)
            results.update(egfr=v, egfr_interp=interp, egfr_cls=cls)
        except Exception as e:
            results["egfr_error"] = str(e)

    elif calc == "wells":
        try:
            v = wells_pe(int(form.get("wells_dvt", 0)), int(form.get("wells_likely", 0)), float(form["wells_hr"]),
                         int(form.get("wells_immob", 0)), int(form.get("wells_prior", 0)),
                         int(form.get("wells_haem", 0)), int(form.get("wells_malig", 0)))
            interp, cls = _wells_interp(v)
            results.update(wells=v, wells_interp=interp, wells_cls=cls)
        except Exception as e:
            results["wells_error"] = str(e)

    elif calc == "chads":
        try:
            sex = form.get("chads_sex", "M")
            v = cha2ds2_vasc(int(form.get("chads_chf", 0)), int(form.get("chads_htn", 0)), float(form["chads_age"]),
                             int(form.get("chads_dm", 0)), int(form.get("chads_stroke", 0)),
                             int(form.get("chads_vasc", 0)), sex)
            interp, cls = _chads_interp(v, sex)
            results.update(chads=v, chads_interp=interp, chads_cls=cls)
        except Exception as e:
            results["chads_error"] = str(e)

    elif calc == "hasbled":
        try:
            g = lambda k: int(form.get(k, 0))
            v = has_bled(g("hb_htn"), g("hb_renal"), g("hb_liver"), g("hb_stroke"), g("hb_bleed"),
                         g("hb_inr"), float(form["hb_age"]), g("hb_drugs"), g("hb_alcohol"))
            interp, cls = _hasbled_interp(v)
            results.update(hasbled=v, hasbled_interp=interp, hasbled_cls=cls)
        except Exception as e:
            results["hasbled_error"] = str(e)

    elif calc == "meld":
        try:
            v = meld_na(float(form["meld_cr"]), float(form["meld_bili"]), float(form["meld_inr"]),
                        float(form["meld_na"]), int(form.get("meld_dial", 0)))
            interp, cls = _meld_interp(v)
            results.update(meld=v, meld_interp=interp, meld_cls=cls)
        except Exception as e:
            results["meld_error"] = str(e)

    elif calc == "cp":
        try:
            v = child_pugh(float(form["cp_bili"]), float(form["cp_alb"]), float(form["cp_inr"]),
                           int(form.get("cp_asc", 1)), int(form.get("cp_enc", 1)))
            interp, cls = _cp_interp(v)
            results.update(cp=v, cp_interp=interp, cp_cls=cls)
        except Exception as e:
            results["cp_error"] = str(e)

    elif calc == "fena":
        try:
            v = fena(float(form["fena_una"]), float(form["fena_pna"]), float(form["fena_ucr"]), float(form["fena_pcr"]))
            interp, cls = _fena_interp(v)
            results.update(fena=v, fena_interp=interp, fena_cls=cls)
        except Exception as e:
            results["fena_error"] = str(e)

    elif calc == "feurea":
        try:
            v = feurea(float(form["feu_uu"]), float(form["feu_pu"]), float(form["feu_ucr"]), float(form["feu_pcr"]))
            interp, cls = _feu_interp(v)
            results.update(feu=v, feu_interp=interp, feu_cls=cls)
        except Exception as e:
            results["feu_error"] = str(e)

    elif calc == "uag":
        try:
            v = urine_anion_gap(float(form["uag_na"]), float(form["uag_k"]), float(form["uag_cl"]))
            interp, cls = _uag_interp(v)
            results.update(uag=v, uag_interp=interp, uag_cls=cls)
        except Exception as e:
            results["uag_error"] = str(e)

    elif calc == "lights":
        try:
            v = lights_criteria(float(form["lc_pp"]), float(form["lc_sp"]), float(form["lc_pl"]),
                                float(form["lc_sl"]), float(form.get("lc_uln") or 222))
            interp, cls = _lc_interp(v)
            results.update(lc="Exudate" if v else "Transudate", lc_interp=interp, lc_cls=cls)
        except Exception as e:
            results["lc_error"] = str(e)

    elif calc == "saag":
        try:
            v = saag(float(form["saag_s"]), float(form["saag_a"]))
            interp, cls = _saag_interp(v)
            results.update(saag=v, saag_interp=interp, saag_cls=cls)
        except Exception as e:
            results["saag_error"] = str(e)

    elif calc == "ttkg":
        try:
            v = ttkg(float(form["tt_uk"]), float(form["tt_pk"]), float(form["tt_uo"]), float(form["tt_po"]))
            interp, cls = _ttkg_interp(v, form.get("tt_state", "low"))
            results.update(ttkg=v, ttkg_interp=interp, ttkg_cls=cls)
        except Exception as e:
            results["ttkg_error"] = str(e)

    elif calc == "am":
        try:
            inf = form.get("am_inf", "154")
            v = adrogue_madias(float(inf), float(form["am_na"]), float(form["am_wt"]), form.get("am_sex", "M"),
                               float(form.get("am_age") or 40), 4.0 if inf == "130" else 0.0)
            interp, cls = _am_interp(v)
            results.update(am=v, am_interp=interp, am_cls=cls)
        except Exception as e:
            results["am_error"] = str(e)

    elif calc == "qtcf":
        try:
            v = qtc_fridericia(float(form["qtcf_qt"]), float(form["qtcf_hr"]))
            interp, cls = _qtcf_interp(v, form.get("qtcf_sex", "M"))
            results.update(qtcf=v, qtcf_interp=interp, qtcf_cls=cls)
        except Exception as e:
            results["qtcf_error"] = str(e)

    elif calc == "vdvt":
        try:
            v = dead_space_fraction(float(form["vd_pa"]), float(form["vd_pe"]))
            interp, cls = _vdvt_interp(v)
            results.update(vdvt=v, vdvt_interp=interp, vdvt_cls=cls)
        except Exception as e:
            results["vdvt_error"] = str(e)

    elif calc == "perc":
        try:
            v = perc_rule(float(form["perc_age"]), float(form["perc_hr"]), float(form["perc_spo2"]),
                          *(int(bool(form.get(k))) for k in ("perc_leg", "perc_haem", "perc_surg", "perc_vte", "perc_horm")))
            interp, cls = _perc_interp(v)
            results.update(perc=v, perc_interp=interp, perc_cls=cls)
        except Exception as e:
            results["perc_error"] = str(e)

    elif calc == "bd":
        try:
            v = bicarbonate_deficit(float(form["bd_hco3"]), float(form["bd_wt"]), float(form.get("bd_target") or 24))
            interp, cls = _bd_interp(v)
            results.update(bd=v, bd_interp=interp, bd_cls=cls)
        except Exception as e:
            results["bd_error"] = str(e)

    elif calc == "cs":
        try:
            v = static_compliance(float(form["cs_vt"]), float(form["cs_pplat"]), float(form["cs_peep"]))
            interp, cls = _cs_interp(v)
            results.update(cs=v, cs_interp=interp, cs_cls=cls)
        except Exception as e:
            results["cs_error"] = str(e)

    elif calc == "mp":
        try:
            v = mechanical_power(float(form["mp_rr"]), float(form["mp_vt"]), float(form["mp_ppeak"]),
                                 float(form["mp_pplat"]), float(form["mp_peep"]))
            interp, cls = _mp_interp(v)
            results.update(mp=v, mp_interp=interp, mp_cls=cls)
        except Exception as e:
            results["mp_error"] = str(e)

    elif calc == "cpp":
        try:
            v = cerebral_perfusion_pressure(float(form["cpp_map"]), float(form["cpp_icp"]))
            interp, cls = _cpp_interp(v)
            results.update(cpp=v, cpp_interp=interp, cpp_cls=cls)
        except Exception as e:
            results["cpp_error"] = str(e)

    elif calc == "nad":
        try:
            v = sodium_deficit(float(form["nad_na"]), float(form["nad_wt"]), form.get("nad_sex", "M"),
                               float(form.get("nad_age") or 40), float(form.get("nad_target") or 130))
            interp, cls = _nad_interp(v)
            results.update(nad=v, nad_interp=interp, nad_cls=cls)
        except Exception as e:
            results["nad_error"] = str(e)

    elif calc == "cao2":
        try:
            v = arterial_oxygen_content(float(form["cao2_hb"]), float(form["cao2_sao2"]), float(form["cao2_pao2"]))
            interp, cls = _cao2_interp(v)
            results.update(cao2=v, cao2_interp=interp, cao2_cls=cls)
        except Exception as e:
            results["cao2_error"] = str(e)

    elif calc == "do2":
        try:
            v = oxygen_delivery(float(form["do2_hb"]), float(form["do2_sao2"]), float(form["do2_pao2"]),
                                float(form["do2_co"]))
            interp, cls = _do2_interp(v)
            results.update(do2=v, do2_interp=interp, do2_cls=cls)
        except Exception as e:
            results["do2_error"] = str(e)

    elif calc == "o2er":
        try:
            v = oxygen_extraction_ratio(float(form["o2er_sao2"]), float(form["o2er_svo2"]))
            interp, cls = _o2er_interp(v)
            results.update(o2er=v, o2er_interp=interp, o2er_cls=cls)
        except Exception as e:
            results["o2er_error"] = str(e)

    elif calc == "vo2":
        try:
            v = oxygen_consumption(float(form["vo2_hb"]), float(form["vo2_sao2"]), float(form["vo2_svo2"]),
                                   float(form["vo2_co"]))
            interp, cls = _vo2_interp(v)
            results.update(vo2=v, vo2_interp=interp, vo2_cls=cls)
        except Exception as e:
            results["vo2_error"] = str(e)

    elif calc == "ppv":
        try:
            v = pulse_pressure_variation(float(form["ppv_max"]), float(form["ppv_min"]))
            interp, cls = _ppv_interp(v)
            results.update(ppv=v, ppv_interp=interp, ppv_cls=cls)
        except Exception as e:
            results["ppv_error"] = str(e)

    elif calc == "svr":
        try:
            v = systemic_vascular_resistance(float(form["svr_map"]), float(form["svr_cvp"]), float(form["svr_co"]))
            interp, cls = _svr_interp(v)
            results.update(svr=v, svr_interp=interp, svr_cls=cls)
        except Exception as e:
            results["svr_error"] = str(e)

    elif calc == "pvr":
        try:
            v = pulmonary_vascular_resistance(float(form["pvr_mpap"]), float(form["pvr_pawp"]), float(form["pvr_co"]))
            interp, cls = _pvr_interp(v)
            results.update(pvr=v, pvr_wu=round(v / 80, 1), pvr_interp=interp, pvr_cls=cls)
        except Exception as e:
            results["pvr_error"] = str(e)

    elif calc == "cpo":
        try:
            v = cardiac_power_output(float(form["cpo_map"]), float(form["cpo_co"]))
            interp, cls = _cpo_interp(v)
            results.update(cpo=v, cpo_interp=interp, cpo_cls=cls)
        except Exception as e:
            results["cpo_error"] = str(e)

    elif calc == "ci":
        try:
            v = cardiac_index(float(form["ci_co"]), float(form["ci_bsa"]))
            interp, cls = _ci_interp(v)
            results.update(ci=v, ci_interp=interp, ci_cls=cls)
        except Exception as e:
            results["ci_error"] = str(e)

    elif calc == "svi":
        try:
            v = stroke_volume_index(float(form["svi_co"]), float(form["svi_hr"]), float(form["svi_bsa"]))
            interp, cls = _svi_interp(v)
            results.update(svi=v, svi_interp=interp, svi_cls=cls)
        except Exception as e:
            results["svi_error"] = str(e)

    elif calc == "fib4":
        try:
            age = float(form["fib4_age"])
            v = fib4_index(age, float(form["fib4_ast"]), float(form["fib4_alt"]), float(form["fib4_plt"]))
            interp, cls = _fib4_interp(v, age)
            results.update(fib4=v, fib4_interp=interp, fib4_cls=cls)
        except Exception as e:
            results["fib4_error"] = str(e)

    elif calc == "apri":
        try:
            uln = float(form.get("apri_uln") or 40)
            v = apri_score(float(form["apri_ast"]), float(form["apri_plt"]), uln)
            interp, cls = _apri_interp(v)
            results.update(apri=v, apri_interp=interp, apri_cls=cls)
        except Exception as e:
            results["apri_error"] = str(e)

    elif calc == "maddrey":
        try:
            v = maddrey_discriminant_function(float(form["mdf_pt"]), float(form["mdf_ctrl"]), float(form["mdf_bili"]))
            interp, cls = _maddrey_interp(v)
            results.update(maddrey=v, maddrey_interp=interp, maddrey_cls=cls)
        except Exception as e:
            results["maddrey_error"] = str(e)

    elif calc == "lille":
        try:
            v = lille_model(float(form["lil_age"]), float(form["lil_alb"]), float(form["lil_b0"]),
                            float(form["lil_b7"]), float(form["lil_pt"]), int(form.get("lil_renal") or 0))
            interp, cls = _lille_interp(v)
            results.update(lille=v, lille_interp=interp, lille_cls=cls)
        except Exception as e:
            results["lille_error"] = str(e)

    elif calc == "gbs":
        try:
            v = glasgow_blatchford(float(form["gbs_urea"]), float(form["gbs_hb"]), float(form["gbs_sbp"]),
                                   float(form["gbs_hr"]), form.get("gbs_sex", "male"),
                                   *(1 if form.get(k) else 0 for k in ("gbs_mel", "gbs_syn", "gbs_liv", "gbs_hf")))
            interp, cls = _gbs_interp(v)
            results.update(gbs=v, gbs_interp=interp, gbs_cls=cls)
        except Exception as e:
            results["gbs_error"] = str(e)

    elif calc == "aims65":
        try:
            v = aims65(float(form["aims_alb"]), float(form["aims_inr"]), 1 if form.get("aims_ms") else 0,
                       float(form["aims_sbp"]), float(form["aims_age"]))
            interp, cls = _aims65_interp(v)
            results.update(aims65=v, aims65_interp=interp, aims65_cls=cls)
        except Exception as e:
            results["aims65_error"] = str(e)

    elif calc == "rockall":
        try:
            v = rockall_pre_endoscopy(float(form["rk_age"]), float(form["rk_hr"]), float(form["rk_sbp"]),
                                      int(form.get("rk_com", "0")))
            interp, cls = _rockall_interp(v)
            results.update(rockall=v, rockall_interp=interp, rockall_cls=cls)
        except Exception as e:
            results["rockall_error"] = str(e)

    elif calc == "bisap":
        try:
            v = bisap(float(form["bs_bun"]), 1 if form.get("bs_ms") else 0, 1 if form.get("bs_sirs") else 0,
                      float(form["bs_age"]), 1 if form.get("bs_pe") else 0)
            interp, cls = _bisap_interp(v)
            results.update(bisap=v, bisap_interp=interp, bisap_cls=cls)
        except Exception as e:
            results["bisap_error"] = str(e)

    elif calc == "sirs":
        try:
            v = sirs_criteria(float(form["sr_temp"]), float(form["sr_hr"]), float(form["sr_rr"]),
                              float(form["sr_wbc"]), float(form.get("sr_paco2") or 40),
                              float(form.get("sr_bands") or 0))
            interp, cls = _sirs_interp(v)
            results.update(sirs=v, sirs_interp=interp, sirs_cls=cls)
        except Exception as e:
            results["sirs_error"] = str(e)

    elif calc == "glasgow_imrie":
        try:
            v = glasgow_imrie(*(float(form[k]) for k in ("gi_pao2", "gi_age", "gi_wbc", "gi_ca", "gi_urea",
                                                          "gi_ldh", "gi_alb", "gi_glu")))
            interp, cls = _glasgow_imrie_interp(v)
            results.update(glasgow_imrie=v, glasgow_imrie_interp=interp, glasgow_imrie_cls=cls)
        except Exception as e:
            results["glasgow_imrie_error"] = str(e)

    elif calc == "ranson":
        try:
            v = ranson_criteria(*(float(form[k]) for k in ("rn_age", "rn_wbc", "rn_glu", "rn_ldh", "rn_ast", "rn_hct", "rn_bun", "rn_ca", "rn_pao2", "rn_bd", "rn_fluid")))
            interp, cls = _ranson_interp(v)
            results.update(ranson=v, ranson_interp=interp, ranson_cls=cls)
        except Exception as e:
            results["ranson_error"] = str(e)

    elif calc == "news2":
        try:
            v = news2(float(form["nw_rr"]), float(form["nw_spo2"]), 1 if form.get("nw_o2") else 0,
                      float(form["nw_sbp"]), float(form["nw_hr"]), 1 if form.get("nw_cvpu") else 0,
                      float(form["nw_temp"]))
            interp, cls = _news2_interp(v)
            results.update(news2=v, news2_interp=interp, news2_cls=cls)
        except Exception as e:
            results["news2_error"] = str(e)

    elif calc == "sofa":
        try:
            uo = form.get("sf_uo")
            v = sofa_score(float(form["sf_pf"]), 1 if form.get("sf_vent") else 0, float(form["sf_plt"]),
                           float(form["sf_bili"]), float(form["sf_map"]), int(form["sf_gcs"]),
                           float(form["sf_cr"]), float(uo) if uo else None,
                           *(float(form.get(k) or 0) for k in ("sf_dopa", "sf_dobu", "sf_epi", "sf_ne")))
            interp, cls = _sofa_interp(v)
            results.update(sofa=v, sofa_interp=interp, sofa_cls=cls)
        except Exception as e:
            results["sofa_error"] = str(e)

    elif calc == "fourts":
        try:
            v = four_ts_hit(*(int(form[k]) for k in ("ft_plt", "ft_time", "ft_thr", "ft_oth")))
            interp, cls = _four_ts_interp(v)
            results.update(fourts=v, fourts_interp=interp, fourts_cls=cls)
        except Exception as e:
            results["fourts_error"] = str(e)

    elif calc == "dic":
        try:
            v = isth_dic_score(float(form["dic_plt"]), int(form["dic_dd"]), float(form["dic_pt"]), float(form["dic_fib"]))
            interp, cls = _dic_interp(v)
            results.update(dic=v, dic_interp=interp, dic_cls=cls)
        except Exception as e:
            results["dic_error"] = str(e)

    elif calc == "plasmic":
        try:
            v = plasmic_score(float(form["pm_plt"]), 1 if form.get("pm_haem") else 0, 1 if form.get("pm_ca") else 0,
                              1 if form.get("pm_tx") else 0, float(form["pm_mcv"]), float(form["pm_inr"]),
                              float(form["pm_cr"]))
            interp, cls = _plasmic_interp(v)
            results.update(plasmic=v, plasmic_interp=interp, plasmic_cls=cls)
        except Exception as e:
            results["plasmic_error"] = str(e)

    elif calc == "rpi":
        try:
            v = reticulocyte_production_index(float(form["rpi_ret"]), float(form["rpi_hct"]))
            interp, cls = _rpi_interp(v)
            results.update(rpi=v, rpi_interp=interp, rpi_cls=cls)
        except Exception as e:
            results["rpi_error"] = str(e)

    elif calc == "mentzer":
        try:
            v = mentzer_index(float(form["mz_mcv"]), float(form["mz_rbc"]))
            interp, cls = _mentzer_interp(v)
            results.update(mentzer=v, mentzer_interp=interp, mentzer_cls=cls)
        except Exception as e:
            results["mentzer_error"] = str(e)

    elif calc == "anc":
        try:
            v = absolute_neutrophil_count(float(form["anc_wbc"]), float(form["anc_segs"]),
                                          float(form.get("anc_bands") or 0))
            interp, cls = _anc_interp(v)
            results.update(anc=v, anc_interp=interp, anc_cls=cls)
        except Exception as e:
            results["anc_error"] = str(e)

    elif calc == "cci":
        try:
            v = corrected_count_increment(float(form["cci_pre"]), float(form["cci_post"]),
                                          float(form["cci_bsa"]), float(form["cci_dose"]))
            interp, cls = _cci_interp(v, 24 if form.get("cci_time") == "24" else 1)
            results.update(cci=v, cci_interp=interp, cci_cls=cls)
        except Exception as e:
            results["cci_error"] = str(e)

    elif calc == "khorana":
        try:
            v = khorana_score(int(form.get("kh_site") or 0), float(form["kh_plt"]), float(form["kh_hb"]),
                              int(form.get("kh_esa") or 0), float(form["kh_wbc"]), float(form["kh_bmi"]))
            interp, cls = _khorana_interp(v)
            results.update(khorana=v, khorana_interp=interp, khorana_cls=cls)
        except Exception as e:
            results["khorana_error"] = str(e)

    elif calc == "heart":
        try:
            v = heart_score(int(form.get("ht_hist") or 0), int(form.get("ht_ecg") or 0), float(form["ht_age"]),
                            int(form.get("ht_rf") or 0), int(form.get("ht_athero") or 0), int(form.get("ht_trop") or 0))
            interp, cls = _heart_interp(v)
            results.update(heart=v, heart_interp=interp, heart_cls=cls)
        except Exception as e:
            results["heart_error"] = str(e)

    elif calc == "timi":
        try:
            v = timi_ua_nstemi(float(form["ti_age"]), int(form.get("ti_rf") or 0), int(form.get("ti_cad") or 0),
                               int(form.get("ti_asa") or 0), int(form.get("ti_angina") or 0),
                               int(form.get("ti_st") or 0), int(form.get("ti_marker") or 0))
            interp, cls = _timi_interp(v)
            results.update(timi=v, timi_interp=interp, timi_cls=cls)
        except Exception as e:
            results["timi_error"] = str(e)

    elif calc == "timis":
        try:
            v = timi_stemi(float(form["ts_age"]), int(form.get("ts_hx") or 0), float(form["ts_sbp"]),
                           float(form["ts_hr"]), int(form.get("ts_killip") or 0), float(form["ts_wt"]),
                           int(form.get("ts_ant") or 0), int(form.get("ts_late") or 0))
            interp, cls = _timis_interp(v)
            results.update(timis=v, timis_interp=interp, timis_cls=cls)
        except Exception as e:
            results["timis_error"] = str(e)

    elif calc == "sgarb":
        try:
            v = sgarbossa(int(form.get("sg_cste") or 0), int(form.get("sg_cstd") or 0), int(form.get("sg_dste") or 0))
            interp, cls = _sgarb_interp(v)
            results.update(sgarb=v, sgarb_interp=interp, sgarb_cls=cls)
        except Exception as e:
            results["sgarb_error"] = str(e)

    elif calc == "smsg":
        try:
            args = (int(form.get("sm_cste") or 0), int(form.get("sm_cstd") or 0),
                    float(form.get("sm_ste") or 0), float(form.get("sm_s") or 0))
            ratio = smith_modified_sgarbossa(*args)
            interp, cls = _smsg_interp(smith_sgarbossa_positive(*args), ratio)
            results.update(smsg=ratio, smsg_interp=interp, smsg_cls=cls)
        except Exception as e:
            results["smsg_error"] = str(e)

    elif calc == "rcri":
        try:
            v = revised_cardiac_risk_index(*(int(form.get(k) or 0) for k in
                                             ("rc_surg", "rc_ihd", "rc_chf", "rc_cvd", "rc_dm", "rc_cr")))
            interp, cls = _rcri_interp(v)
            results.update(rcri=v, rcri_interp=interp, rcri_cls=cls)
        except Exception as e:
            results["rcri_error"] = str(e)

    elif calc == "stopbang":
        try:
            v = stop_bang(*(int(form.get(k) or 0) for k in
                            ("sb_snore", "sb_tired", "sb_obs", "sb_bp", "sb_bmi", "sb_age", "sb_neck", "sb_male")))
            interp, cls = _stopbang_interp(v)
            results.update(stopbang=v, stopbang_interp=interp, stopbang_cls=cls)
        except Exception as e:
            results["stopbang_error"] = str(e)

    elif calc == "ariscat":
        try:
            v = ariscat_score(float(form["ar_age"]), float(form["ar_spo2"]), int(form.get("ar_inf") or 0),
                              int(form.get("ar_anaem") or 0), form.get("ar_inc") or "peripheral",
                              float(form["ar_dur"]), int(form.get("ar_emerg") or 0))
            interp, cls = _ariscat_interp(v)
            results.update(ariscat=v, ariscat_interp=interp, ariscat_cls=cls)
        except Exception as e:
            results["ariscat_error"] = str(e)

    elif calc == "apfel":
        try:
            v = apfel_score(*(int(form.get(k) or 0) for k in ("ap_fem", "ap_nonsmk", "ap_hx", "ap_opi")))
            interp, cls = _apfel_interp(v)
            results.update(apfel=v, apfel_interp=interp, apfel_cls=cls)
        except Exception as e:
            results["apfel_error"] = str(e)

    elif calc == "sas":
        try:
            v = surgical_apgar_score(float(form["sas_ebl"]), float(form["sas_map"]), float(form["sas_hr"]))
            interp, cls = _sas_interp(v)
            results.update(sas=v, sas_interp=interp, sas_cls=cls)
        except Exception as e:
            results["sas_error"] = str(e)

    elif calc == "ald":
        try:
            v = aldrete_score(*(int(form.get(k) or 0) for k in ("ald_act", "ald_resp", "ald_circ", "ald_cons", "ald_o2")))
            interp, cls = _ald_interp(v)
            results.update(ald=v, ald_interp=interp, ald_cls=cls)
        except Exception as e:
            results["ald_error"] = str(e)

    elif calc == "spesi":
        try:
            v = simplified_pesi(float(form["sp_age"]), form.get("sp_ca") == "1", form.get("sp_cp") == "1",
                                float(form["sp_hr"]), float(form["sp_sbp"]), float(form["sp_spo2"]))
            interp, cls = _spesi_interp(v)
            results.update(spesi=v, spesi_interp=interp, spesi_cls=cls)
        except Exception as e:
            results["spesi_error"] = str(e)

    elif calc == "rgeneva":
        try:
            yes = lambda k: form.get(k) == "1"
            v = revised_geneva(float(form["rg_age"]), yes("rg_prev"), yes("rg_surg"), yes("rg_ca"), yes("rg_pain"),
                               yes("rg_haem"), float(form["rg_hr"]), yes("rg_palp"))
            interp, cls = _rgeneva_interp(v)
            results.update(rgeneva=v, rgeneva_interp=interp, rgeneva_cls=cls)
        except Exception as e:
            results["rgeneva_error"] = str(e)

    elif calc == "bova":
        try:
            v = bova_score(float(form["bv_sbp"]), form.get("bv_trop") == "1", form.get("bv_rv") == "1",
                           float(form["bv_hr"]))
            interp, cls = _bova_interp(v)
            results.update(bova=v, bova_interp=interp, bova_cls=cls)
        except Exception as e:
            results["bova_error"] = str(e)

    elif calc == "hestia":
        try:
            v = hestia_criteria(form.get(f"hs_{i}") == "1" for i in range(len(HESTIA_ITEMS)))
            interp, cls = _hestia_interp(v)
            results.update(hestia=v, hestia_interp=interp, hestia_cls=cls)
        except Exception as e:
            results["hestia_error"] = str(e)

    elif calc == "padua":
        try:
            v = padua_score(form.get(f"pd_{i}") == "1" for i in range(len(PADUA_ITEMS)))
            interp, cls = _padua_interp(v)
            results.update(padua=v, padua_interp=interp, padua_cls=cls)
        except Exception as e:
            results["padua_error"] = str(e)

    elif calc == "improve_vte":
        try:
            v = improve_vte_score(form.get(f"iv_{i}") == "1" for i in range(len(IMPROVE_VTE_ITEMS)))
            interp, cls = _improve_vte_interp(v)
            results.update(improve_vte=v, improve_vte_interp=interp, improve_vte_cls=cls)
        except Exception as e:
            results["improve_vte_error"] = str(e)

    elif calc == "improve_bleed":
        try:
            v = improve_bleeding_score(form.get(f"ib_{i}") == "1" for i in range(len(IMPROVE_BLEED_ITEMS)))
            interp, cls = _improve_bleed_interp(v)
            results.update(improve_bleed=v, improve_bleed_interp=interp, improve_bleed_cls=cls)
        except Exception as e:
            results["improve_bleed_error"] = str(e)

    elif calc == "wells_dvt":
        try:
            v = wells_dvt(form.get(f"wd_{i}") == "1" for i in range(len(WELLS_DVT_ITEMS)))
            interp, cls = _wells_dvt_interp(v)
            results.update(wells_dvt=v, wells_dvt_interp=interp, wells_dvt_cls=cls)
        except Exception as e:
            results["wells_dvt_error"] = str(e)

    elif calc == "caprini":
        try:
            v = caprini_score(form.get(f"cp_{i}") == "1" for i in range(len(CAPRINI_ITEMS)))
            interp, cls = _caprini_interp(v)
            results.update(caprini=v, caprini_interp=interp, caprini_cls=cls)
        except Exception as e:
            results["caprini_error"] = str(e)

    elif calc == "ciwa":
        try:
            v = ciwa_ar(float(form.get(f"ciwa_{i}") or 0) for i in range(len(CIWA_AR_ITEMS)))
            interp, cls = _ciwa_interp(v)
            results.update(ciwa=v, ciwa_interp=interp, ciwa_cls=cls)
        except Exception as e:
            results["ciwa_error"] = str(e)

    elif calc == "cows":
        try:
            v = cows_score(float(form.get(f"cows_{i}") or 0) for i in range(len(COWS_ITEMS)))
            interp, cls = _cows_interp(v)
            results.update(cows=v, cows_interp=interp, cows_cls=cls)
        except Exception as e:
            results["cows_error"] = str(e)

    elif calc == "rass":
        try:
            lv = float(form.get("rass_level") or 0)
            desc = rass(lv)
            interp, cls = _rass_interp(int(lv), desc)
            results.update(rass=f"{int(lv):+d}" if lv else "0", rass_interp=interp, rass_cls=cls)
        except Exception as e:
            results["rass_error"] = str(e)

    elif calc == "cpot":
        try:
            v = cpot(float(form.get(f"cpot_{i}") or 0) for i in range(len(CPOT_ITEMS)))
            interp, cls = _cpot_interp(v)
            results.update(cpot=v, cpot_interp=interp, cpot_cls=cls)
        except Exception as e:
            results["cpot_error"] = str(e)

    elif calc == "bps":
        try:
            v = behavioral_pain_scale(float(form.get(f"bps_{i}") or 1) for i in range(len(BPS_ITEMS)))
            interp, cls = _bps_interp(v)
            results.update(bps=v, bps_interp=interp, bps_cls=cls)
        except Exception as e:
            results["bps_error"] = str(e)

    elif calc == "icdsc":
        try:
            v = icdsc(form.get(f"icd_{i}") == "1" for i in range(len(ICDSC_ITEMS)))
            interp, cls = _icdsc_interp(v)
            results.update(icdsc=v, icdsc_interp=interp, icdsc_cls=cls)
        except Exception as e:
            results["icdsc_error"] = str(e)

    elif calc == "cam_icu":
        try:
            v = cam_icu(form.get("cam_acute") == "1", float(form.get("cam_inatt") or 0),
                        float(form.get("cam_rass") or 0), float(form.get("cam_disorg") or 0))
            interp, cls = _cam_icu_interp(v)
            label = "Unable to assess" if v is None else ("CAM-ICU positive" if v else "CAM-ICU negative")
            results.update(cam_icu=label, cam_icu_interp=interp, cam_icu_cls=cls)
        except Exception as e:
            results["cam_icu_error"] = str(e)

    elif calc == "murray":
        try:
            v = murray_lung_injury_score(float(form["mur_pf"]), float(form["mur_cxr"]),
                                         float(form["mur_peep"]), float(form["mur_c"]))
            interp, cls = _murray_interp(v)
            results.update(murray=v, murray_interp=interp, murray_cls=cls)
        except Exception as e:
            results["murray_error"] = str(e)

    elif calc == "hacor":
        try:
            v = hacor_score(float(form["hac_hr"]), float(form["hac_ph"]), float(form["hac_gcs"]),
                            float(form["hac_pf"]), float(form["hac_rr"]))
            interp, cls = _hacor_interp(v)
            results.update(hacor=v, hacor_interp=interp, hacor_cls=cls)
        except Exception as e:
            results["hacor_error"] = str(e)

    elif calc == "vr":
        try:
            v = ventilatory_ratio(float(form["vr_ve"]), float(form["vr_paco2"]), float(form["vr_pbw"]))
            interp, cls = _vr_interp(v)
            results.update(vr=v, vr_interp=interp, vr_cls=cls)
        except Exception as e:
            results["vr_error"] = str(e)

    elif calc == "spf":
        try:
            spo2 = float(form["spf_spo2"])
            v, est = spo2_fio2_ratio(spo2, float(form["spf_fio2"]))
            interp, cls = _spf_interp(v, spo2)
            results.update(spf=v, spf_pf=est, spf_interp=interp, spf_cls=cls)
        except Exception as e:
            results["spf_error"] = str(e)

    elif calc == "osi":
        try:
            spo2 = float(form["osi_spo2"])
            v = oxygenation_saturation_index(float(form["osi_fio2"]), float(form["osi_paw"]), spo2)
            interp, cls = _osi_interp(v, spo2)
            results.update(osi=v, osi_interp=interp, osi_cls=cls)
        except Exception as e:
            results["osi_error"] = str(e)

    elif calc == "mnutric":
        try:
            v = mnutric_score(float(form["mn_age"]), float(form["mn_apache"]), float(form["mn_sofa"]),
                              float(form.get("mn_comorb") or 0), float(form.get("mn_days") or 0))
            interp, cls = _mnutric_interp(v)
            results.update(mnutric=v, mnutric_interp=interp, mnutric_cls=cls)
        except Exception as e:
            results["mnutric_error"] = str(e)

    elif calc == "pennstate":
        try:
            v, eq = penn_state_rmr(float(form["ps_wt"]), float(form["ps_ht"]), float(form["ps_age"]),
                                   form.get("ps_sex", "male"), float(form["ps_ve"]), float(form["ps_tmax"]))
            results.update(pennstate=v, pennstate_interp=f"{eq} — validated in ventilated adults; indirect calorimetry preferred when available")
        except Exception as e:
            results["pennstate_error"] = str(e)

    elif calc == "nbal":
        try:
            v = nitrogen_balance(float(form["nb_protein"]), float(form["nb_uun"]), float(form.get("nb_insens") or 4))
            interp, cls = _nbal_interp(v)
            results.update(nbal=v, nbal_interp=interp, nbal_cls=cls)
        except Exception as e:
            results["nbal_error"] = str(e)

    elif calc == "refeed":
        try:
            high, met = refeeding_risk_nice(float(form["rf_bmi"]), float(form.get("rf_wl") or 0),
                                            float(form.get("rf_days") or 0), bool(form.get("rf_lytes")),
                                            bool(form.get("rf_etoh")))
            met_txt = "; ".join(met) if met else "no criteria met"
            if high:
                results.update(refeed="High risk", refeed_cls="crit",
                               refeed_interp=f"{met_txt} — start ≤ 10 kcal/kg/day, give thiamine, monitor and replace K/PO₄/Mg")
            else:
                results.update(refeed="Not high risk", refeed_cls="normal",
                               refeed_interp=f"{met_txt} — still monitor electrolytes when starting feeds")
        except Exception as e:
            results["refeed_error"] = str(e)

    elif calc == "propcal":
        try:
            ml, kcal = propofol_calories(float(form["pc_dose"]), float(form["pc_wt"]), float(form.get("pc_conc") or 10))
            cls = "warn" if kcal >= 500 else "normal"
            results.update(propcal=kcal, propcal_cls=cls,
                           propcal_interp=f"{ml} mL/day of lipid emulsion (≈ {round(ml * 0.1)} g fat) — reduce enteral/parenteral lipid accordingly; check triglycerides if > 48 h")
        except Exception as e:
            results["propcal_error"] = str(e)

    elif calc == "aspen":
        try:
            kl, kh, pl, ph, bmi, basis = aspen_nutrition_targets(float(form["as_wt"]), float(form["as_ht"]),
                                                                 form.get("as_sex", "male"))
            prot = f"{pl} g" if pl == ph else f"{pl}–{ph} g"
            results.update(aspen=f"{kl}–{kh} kcal/day · {prot} protein/day", aspen_cls="warn" if bmi >= 30 else "normal",
                           aspen_interp=f"BMI {bmi} — {basis}; subtract propofol/dextrose calories; start ≤ 10 kcal/kg/day if refeeding risk")
        except Exception as e:
            results["aspen_error"] = str(e)

    elif calc == "kdigo":
        try:
            uo = form.get("kd_uo")
            stage, met = kdigo_aki_stage(float(form["kd_base"]), float(form["kd_cur"]),
                                         float(uo) if uo else None, float(form.get("kd_hrs") or 0),
                                         bool(form.get("kd_rrt")))
            met_txt = "; ".join(met) if met else "no criteria met"
            cls = "normal" if stage == 0 else ("warn" if stage == 1 else "crit")
            advice = ("no AKI by KDIGO criteria" if stage == 0 else
                      "stop nephrotoxins, optimise volume and MAP, avoid contrast, dose-adjust drugs" if stage < 3 else
                      "consider nephrology review and RRT indications (AEIOU)")
            results.update(kdigo=f"Stage {stage}" if stage else "No AKI", kdigo_cls=cls,
                           kdigo_interp=f"{met_txt} — {advice}")
        except Exception as e:
            results["kdigo_error"] = str(e)

    elif calc == "fst":
        try:
            uo = form.get("fst_uo")
            dose, prog = furosemide_stress_test(float(form["fst_wt"]), not form.get("fst_exposed"),
                                                float(uo) if uo else None)
            if prog is None:
                cls, txt = "normal", "give IV bolus, then measure UO at 2 h; replace UO mL-for-mL with crystalloid"
            elif prog:
                cls, txt = "crit", "UO < 200 mL/2 h — furosemide non-responsive; high risk of progression to stage 3 / RRT"
            else:
                cls, txt = "normal", "UO ≥ 200 mL/2 h — responsive tubules; progression to stage 3 less likely"
            results.update(fst=f"{dose} mg IV furosemide", fst_cls=cls, fst_interp=txt)
        except Exception as e:
            results["fst_error"] = str(e)

    elif calc == "crrt":
        try:
            f = lambda k: float(form.get(k) or 0)
            eff, dose, corr = crrt_effluent_dose(f("crrt_wt"), f("crrt_dial"), f("crrt_post"), f("crrt_pre"),
                                                 f("crrt_uf"), f("crrt_qb"), float(form.get("crrt_hct") or 0.30))
            if corr < 20:
                cls, txt = "warn", "below KDIGO delivered target 20–25 mL/kg/h — increase effluent or reduce downtime"
            elif corr <= 30:
                cls, txt = "normal", "within KDIGO range (deliver 20–25, prescribe ~25–30 mL/kg/h)"
            else:
                cls, txt = "warn", "> 30 mL/kg/h — no survival benefit (RENAL/ATN); watch drug and electrolyte clearance"
            results.update(crrt=f"{corr} mL/kg/h", crrt_cls=cls,
                           crrt_interp=f"effluent {eff} mL/h, uncorrected {dose} mL/kg/h — {txt}")
        except Exception as e:
            results["crrt_error"] = str(e)

    elif calc == "citca":
        try:
            ratio, gap = citrate_calcium_ratio(float(form["citca_tot"]), float(form["citca_ion"]),
                                               form.get("citca_unit") or "mmol/L")
            if ratio > 2.5:
                cls, txt = "crit", "suggests citrate accumulation — reduce citrate/blood flow, raise effluent or switch anticoagulation"
            elif ratio > 2.1:
                cls, txt = "warn", "borderline — repeat total and ionized Ca, check lactate and liver function"
            else:
                cls, txt = "normal", "no evidence of citrate accumulation"
            results.update(citca=f"ratio {ratio}", citca_cls=cls, citca_interp=f"calcium gap {gap} mmol/L — {txt}")
        except Exception as e:
            results["citca_error"] = str(e)

    elif calc == "mehran":
        try:
            score = mehran_cin_score(bool(form.get("meh_hypo")), bool(form.get("meh_iabp")), bool(form.get("meh_chf")),
                                     float(form["meh_age"]), bool(form.get("meh_anaemia")), bool(form.get("meh_dm")),
                                     float(form["meh_contrast"]), float(form["meh_egfr"]))
            if score <= 5:
                cls, txt = "normal", "low risk — CIN 7.5 %, dialysis 0.04 %"
            elif score <= 10:
                cls, txt = "warn", "moderate risk — CIN 14.0 %, dialysis 0.12 %"
            elif score <= 15:
                cls, txt = "crit", "high risk — CIN 26.1 %, dialysis 1.09 %"
            else:
                cls, txt = "crit", "very high risk — CIN 57.3 %, dialysis 12.6 %"
            results.update(mehran=f"score {score}", mehran_cls=cls, mehran_interp=txt)
        except Exception as e:
            results["mehran_error"] = str(e)

    elif calc == "kegfr":
        try:
            val = kinetic_egfr(float(form["keg_bcr"]), float(form["keg_begfr"]), float(form["keg_cr1"]),
                               float(form["keg_cr2"]), float(form["keg_hours"]), float(form.get("keg_max") or 1.5))
            if val < 15:
                cls, txt = "crit", "< 15 — near-anuric clearance; renally dose drugs, assess RRT need"
            elif val < 30:
                cls, txt = "crit", "15–29 — severely reduced clearance"
            elif val < 60:
                cls, txt = "warn", "30–59 — moderately reduced clearance"
            else:
                cls, txt = "normal", "≥ 60 — clearance preserved"
            results.update(kegfr=f"{val} mL/min/1.73 m²", kegfr_cls=cls,
                           kegfr_interp=f"{txt}; estimate assumes constant production and volume")
        except Exception as e:
            results["kegfr_error"] = str(e)

    elif calc == "ktv":
        try:
            ktv, urr = dialysis_kt_v(float(form["ktv_pre"]), float(form["ktv_post"]), float(form["ktv_hours"]),
                                     float(form.get("ktv_uf") or 0), float(form["ktv_wt"]))
            if ktv >= 1.4 and urr >= 65:
                cls, txt = "normal", "adequate — meets KDOQI target (spKt/V ≥ 1.4, URR ≥ 65 %)"
            elif ktv >= 1.2:
                cls, txt = "warn", "minimum adequacy met (spKt/V ≥ 1.2) — below target 1.4 or URR < 65 %"
            else:
                cls, txt = "crit", "inadequate — spKt/V < 1.2; check access recirculation, time, blood flow"
            results.update(ktv=f"spKt/V {ktv} · URR {urr} %", ktv_cls=cls,
                           ktv_interp=f"{txt}; thrice-weekly HD, post-BUN drawn per slow-flow protocol")
        except Exception as e:
            results["ktv_error"] = str(e)

    elif calc == "efwc":
        try:
            uosm, posm = form.get("efwc_uosm"), form.get("efwc_posm")
            efwc, ch2o = electrolyte_free_water_clearance(
                float(form["efwc_v"]), float(form["efwc_una"]), float(form["efwc_uk"]), float(form["efwc_pna"]),
                float(uosm) if uosm else None, float(posm) if posm else None)
            if efwc > 0:
                cls, txt = "warn", "net electrolyte-free water loss — plasma Na will rise unless replaced"
            elif efwc < 0:
                cls, txt = "warn", "free-water retention — plasma Na will fall with free-water intake (e.g. SIADH)"
            else:
                cls, txt = "normal", "urine isotonic to plasma for electrolytes — no net free-water effect"
            extra = f" · CH₂O {ch2o} mL/day" if ch2o is not None else ""
            results.update(efwc=f"EFWC {efwc} mL/day{extra}", efwc_cls=cls,
                           efwc_interp=f"{txt}; insensible losses and intake not included")
        except Exception as e:
            results["efwc_error"] = str(e)

    elif calc == "upcr":
        try:
            upcr, gday = urine_protein_creatinine_ratio(float(form["upcr_prot"]), float(form["upcr_cr"]))
            if upcr < 150:
                cls, txt = "normal", "normal protein excretion"
            elif upcr < 500:
                cls, txt = "warn", "mild proteinuria"
            elif upcr < 3500:
                cls, txt = "warn", "moderate/heavy sub-nephrotic proteinuria"
            else:
                cls, txt = "crit", "nephrotic-range proteinuria"
            results.update(upcr=f"UPCR {upcr} mg/g · ≈ {gday} g/day", upcr_cls=cls,
                           upcr_interp=f"{txt}; less reliable with abnormal muscle mass or unstable GFR")
        except Exception as e:
            results["upcr_error"] = str(e)

    elif calc == "mcrcl":
        try:
            minutes = float(form["mcrcl_min"]) if form.get("mcrcl_min") else 1440
            bsa = float(form["mcrcl_bsa"]) if form.get("mcrcl_bsa") else None
            crcl, norm, mg = measured_creatinine_clearance(float(form["mcrcl_ucr"]), float(form["mcrcl_vol"]),
                                                           float(form["mcrcl_pcr"]), minutes, bsa)
            ref = norm if norm is not None else crcl
            if ref >= 90:
                cls, txt = "normal", "normal clearance"
            elif ref >= 30:
                cls, txt = "warn", "reduced clearance"
            else:
                cls, txt = "crit", "severely reduced clearance"
            val = f"CrCl {crcl} mL/min" + (f" · {norm} mL/min/1.73 m²" if norm is not None else "")
            results.update(mcrcl=val, mcrcl_cls=cls,
                           mcrcl_interp=f"{txt}; {mg} mg creatinine collected — check completeness vs expected mg/kg/day")
        except Exception as e:
            results["mcrcl_error"] = str(e)

    elif calc == "rfi":
        try:
            rfi, cat = renal_failure_index(float(form["rfi_una"]), float(form["rfi_ucr"]), float(form["rfi_pcr"]))
            cls = {"prerenal": "warn", "indeterminate": "warn", "intrinsic": "crit"}[cat]
            txt = {"prerenal": "suggests prerenal azotaemia", "indeterminate": "indeterminate zone",
                   "intrinsic": "suggests intrinsic renal injury / ATN"}[cat]
            results.update(rfi=f"RFI {rfi}", rfi_cls=cls,
                           rfi_interp=f"{txt}; interpret with FENa/FEUrea and diuretic exposure")
        except Exception as e:
            results["rfi_error"] = str(e)

    elif calc == "bcr":
        try:
            ratio, cat = bun_creatinine_ratio(float(form["bcr_bun"]), float(form["bcr_cr"]))
            cls = {"low": "warn", "normal": "ok", "high": "warn"}[cat]
            txt = {"low": "low — consider intrinsic renal injury, low protein intake, liver disease or rhabdomyolysis",
                   "normal": "normal range (10–20)",
                   "high": "high — consider prerenal azotaemia, upper GI bleeding, catabolism or corticosteroids"}[cat]
            results.update(bcr=f"BUN:Cr {ratio}", bcr_cls=cls, bcr_interp=txt)
        except Exception as e:
            results["bcr_error"] = str(e)

    elif calc == "femg":
        try:
            femg, cat = fractional_excretion_magnesium(float(form["femg_umg"]), float(form["femg_pmg"]),
                                                       float(form["femg_ucr"]), float(form["femg_pcr"]))
            cls = {"renal": "crit", "extrarenal": "warn"}[cat]
            txt = {"renal": "renal Mg wasting (diuretics, aminoglycosides, cisplatin, amphotericin, calcineurin inhibitors)",
                   "extrarenal": "appropriate renal conservation — suggests extrarenal (GI) loss"}[cat]
            results.update(femg=f"FEMg {femg} %", femg_cls=cls,
                           femg_interp=f"{txt}; valid only when plasma Mg is low")
        except Exception as e:
            results["femg_error"] = str(e)

    elif calc == "tmpgfr":
        try:
            fe, tmp, cat = tmp_gfr_phosphate(float(form["tmpgfr_upo4"]), float(form["tmpgfr_ppo4"]),
                                             float(form["tmpgfr_ucr"]), float(form["tmpgfr_pcr"]))
            cls = {"renal": "crit", "extrarenal": "warn"}[cat]
            txt = {"renal": "FEPO₄ > 5 % — renal phosphate wasting (hyperparathyroidism, FGF23 excess, Fanconi)",
                   "extrarenal": "FEPO₄ ≤ 5 % — renal conservation; suggests redistribution (refeeding, alkalosis) or GI loss"}[cat]
            results.update(tmpgfr=f"TmP/GFR {tmp} mg/dL · FEPO₄ {fe} %", tmpgfr_cls=cls,
                           tmpgfr_interp=f"{txt}; valid only when plasma PO₄ is low; adult TmP/GFR ≈ 2.5–4.2 mg/dL")
        except Exception as e:
            results["tmpgfr_error"] = str(e)

    elif calc == "ukcr":
        try:
            per_g, per_mmol, cat = urine_potassium_creatinine_ratio(float(form["ukcr_uk"]), float(form["ukcr_ucr"]))
            cls = {"renal": "crit", "extrarenal": "warn"}[cat]
            txt = {"renal": "renal K wasting (diuretics, hyperaldosteronism, RTA, Bartter/Gitelman, hypomagnesaemia)",
                   "extrarenal": "appropriate renal conservation — suggests GI loss, transcellular shift, poor intake or remote diuretic use"}[cat]
            results.update(ukcr=f"K/Cr {per_g} mEq/g · {per_mmol} mEq/mmol", ukcr_cls=cls,
                           ukcr_interp=f"{txt}; valid only when plasma K is low")
        except Exception as e:
            results["ukcr_error"] = str(e)

    elif calc == "feua":
        try:
            feua, cat = fractional_excretion_uric_acid(float(form["feua_uua"]), float(form["feua_pua"]),
                                                       float(form["feua_ucr"]), float(form["feua_pcr"]))
            cls = {"siadh_likely": "crit", "indeterminate": "warn", "siadh_unlikely": "normal"}[cat]
            txt = {"siadh_likely": "supports SIADH; also raised in salt wasting, proximal tubulopathy and with uricosuric drugs",
                   "indeterminate": "indeterminate (8–12 %) — reassess volume status, urine Na and response to saline",
                   "siadh_unlikely": "argues against SIADH — consider hypovolaemic or hypervolaemic hyponatraemia"}[cat]
            results.update(feua=f"FEUA {feua} %", feua_cls=cls,
                           feua_interp=f"{txt}; valid only in hypotonic hyponatraemia")
        except Exception as e:
            results["feua_error"] = str(e)

    elif calc == "furst":
        try:
            ratio, cat = furst_ratio(float(form["furst_una"]), float(form["furst_uk"]), float(form["furst_pna"]))
            cls = {"likely": "normal", "partial": "warn", "unlikely": "crit"}[cat]
            txt = {"likely": "fluid restriction likely to work — about 1 L/day",
                   "partial": "stricter fluid restriction needed — about 0.5 L/day",
                   "unlikely": "no electrolyte-free water excretion — fluid restriction alone unlikely to raise Na; consider other therapy"}[cat]
            results.update(furst=f"Ratio {ratio}", furst_cls=cls,
                           furst_interp=f"{txt}; valid only in hypotonic hyponatraemia, not for hypovolaemia")
        except Exception as e:
            results["furst_error"] = str(e)

    elif calc == "uog":
        try:
            gap, nh4, cat = urine_osmolal_gap(float(form["uog_uosm"]), float(form["uog_una"]), float(form["uog_uk"]),
                                              float(form["uog_uun"]), float(form.get("uog_ugl") or 0))
            cls = {"impaired": "crit", "indeterminate": "warn", "appropriate": "normal"}[cat]
            txt = {"impaired": "impaired renal NH₄⁺ excretion — suggests renal tubular acidosis or advanced CKD",
                   "indeterminate": "indeterminate (150–400) — interpret with urine pH, plasma K and urine anion gap",
                   "appropriate": "appropriate renal NH₄⁺ excretion — suggests GI bicarbonate loss or acid load"}[cat]
            results.update(uog=f"UOG {gap} mOsm/kg · NH₄⁺ ≈ {nh4} mmol/L", uog_cls=cls,
                           uog_interp=f"{txt}; valid only in normal anion gap acidosis; unreliable with urease-positive UTI, mannitol or toxic alcohols")
        except Exception as e:
            results["uog_error"] = str(e)

    elif calc == "cccr":
        try:
            ratio, cat = calcium_creatinine_clearance_ratio(float(form["cccr_uca"]), float(form["cccr_pca"]),
                                                            float(form["cccr_ucr"]), float(form["cccr_pcr"]))
            cls = {"fhh_likely": "warn", "indeterminate": "warn", "phpt_likely": "crit"}[cat]
            txt = {"fhh_likely": "suggests familial hypocalciuric hypercalcaemia — confirm before considering parathyroid surgery",
                   "indeterminate": "overlap zone (0.01–0.02) — consider CASR genetic testing and family calcium screening",
                   "phpt_likely": "suggests primary hyperparathyroidism"}[cat]
            results.update(cccr=f"CCCR {ratio}", cccr_cls=cls,
                           cccr_interp=f"{txt}; valid only in PTH-dependent hypercalcaemia; lowered by thiazides, lithium, vitamin D deficiency and CKD")
        except Exception as e:
            results["cccr_error"] = str(e)

    elif calc == "ich":
        try:
            score, mortality = ich_score(float(form["ich_gcs"]), float(form["ich_vol"]), bool(form.get("ich_ivh")),
                                         bool(form.get("ich_infra")), float(form["ich_age"]))
            cls = "normal" if score == 0 else "warn" if score <= 2 else "crit"
            results.update(ich=f"{score} / 6", ich_cls=cls,
                           ich_interp=f"30-day mortality ≈ {mortality} % in the original cohort; grades severity only — do not use alone to limit early care")
        except Exception as e:
            results["ich_error"] = str(e)

    elif calc == "wfns":
        try:
            motor = bool(form.get("wfns_motor"))
            grade = wfns_grade(float(form["wfns_gcs"]), motor)
            txt = "Good grade (I–III)" if grade <= 3 else "Poor grade (IV–V)"
            if grade == 1 and motor:
                txt += "; GCS 15 with a motor deficit is not defined by the original scale"
            results.update(wfns=f"Grade {('I', 'II', 'III', 'IV', 'V')[grade - 1]}",
                           wfns_cls="normal" if grade == 1 else "warn" if grade <= 3 else "crit",
                           wfns_interp=f"{txt}; assess after resuscitation, higher grade = worse outcome")
        except Exception as e:
            results["wfns_error"] = str(e)

    elif calc == "mfs":
        try:
            grade, odds = modified_fisher_scale(form.get("mfs_sah", "none"), bool(form.get("mfs_ivh")))
            txt = ("reference group for symptomatic vasospasm (grades 0–1)" if grade <= 1 else
                   f"crude odds of symptomatic vasospasm ≈ {odds}× those of grades 0–1")
            results.update(mfs=f"Grade {grade}", mfs_cls="normal" if grade <= 1 else "warn" if grade <= 3 else "crit",
                           mfs_interp=f"{txt}; a low grade does not exclude vasospasm")
        except Exception as e:
            results["mfs_error"] = str(e)

    elif calc == "fourscore":
        try:
            v = four_score(int(form[f"fours_{i}"]) for i in range(len(FOUR_SCORE_ITEMS)))
            if v == 0:
                txt = "No eye, motor, brainstem or respiratory response — exclude confounders and consider formal brain death evaluation; not diagnostic on its own"
            elif v == 16:
                txt = "Maximum score — no deficit on any component"
            else:
                txt = "Lower total = deeper coma; report the four components and follow the trend"
            results.update(fourscore=f"{v} / 16", fourscore_interp=txt,
                           fourscore_cls="crit" if v == 0 else "normal" if v == 16 else "warn")
        except Exception as e:
            results["fourscore_error"] = str(e)

    elif calc == "hh":
        try:
            level = int(form["hh_level"])
            grade = hunt_hess_grade(level, bool(form.get("hh_sys")))
            txt = "Good grade (1–3)" if grade <= 3 else "Poor grade (4–5)"
            if grade != level:
                txt += f"; raised from {level} for systemic disease or vasospasm"
            results.update(hh=f"Grade {grade}", hh_cls="normal" if grade == 1 else "warn" if grade <= 3 else "crit",
                           hh_interp=f"{txt}; higher grade = worse outcome, bedside grading varies between observers")
        except Exception as e:
            results["hh_error"] = str(e)

    elif calc == "abc2":
        try:
            v = abc2_haematoma_volume(float(form["abc2_a"]), float(form["abc2_b"]),
                                      float(form["abc2_n"]), float(form["abc2_mm"]))
            txt = "≥ 30 mL — scores 1 volume point in the ICH score" if v >= 30 else "< 30 mL — no volume point in the ICH score"
            results.update(abc2=f"{v} mL", abc2_cls="crit" if v >= 30 else "warn",
                           abc2_interp=f"{txt}; ellipsoid estimate, less accurate for irregular haematomas")
        except Exception as e:
            results["abc2_error"] = str(e)

    elif calc == "abcd2":
        try:
            v, risk = abcd2_score(float(form["abcd2_age"]), float(form["abcd2_sbp"]), float(form["abcd2_dbp"]),
                                  form.get("abcd2_clin", "other"), float(form["abcd2_dur"]), bool(form.get("abcd2_dm")))
            band = "Low" if v <= 3 else "Moderate" if v <= 5 else "High"
            results.update(abcd2=f"{v} / 7", abcd2_cls="normal" if v <= 3 else "warn" if v <= 5 else "crit",
                           abcd2_interp=f"{band} band — 2-day stroke risk ≈ {risk} %; a low score does not exclude carotid stenosis or AF, do not use alone for triage")
        except Exception as e:
            results["abcd2_error"] = str(e)

    elif calc == "nihss":
        try:
            raw = [form[f"nihss_{i}"] for i in range(len(NIHSS_ITEMS))]
            v, severity, untestable = nihss(None if r == "UN" else int(r) for r in raw)
            txt = "No measurable deficit" if v == 0 else f"{severity.capitalize()} stroke"
            if untestable:
                txt += f"; {untestable} item(s) untestable and scored 0, so the total may understate severity"
            results.update(nihss=f"{v} / 42", nihss_cls="normal" if v == 0 else "warn" if v <= 15 else "crit",
                           nihss_interp=f"{txt}; a low score does not exclude disabling or posterior circulation stroke")
        except Exception as e:
            results["nihss_error"] = str(e)

    elif calc == "rts":
        try:
            rts, triage = revised_trauma_score(float(form["rts_gcs"]), float(form["rts_sbp"]), float(form["rts_rr"]))
            txt = ("Triage RTS 12 — all three variables in the top band" if triage == 12 else
                   f"Triage RTS {triage} (≤ 11) — suggests trauma centre care")
            results.update(rts=f"RTS {rts} · triage {triage} / 12", rts_cls="normal" if triage == 12 else "warn" if triage == 11 else "crit",
                           rts_interp=f"{txt}; a normal score does not exclude serious injury, and sedation or intubation confounds GCS and RR")
        except Exception as e:
            results["rts_error"] = str(e)

    elif calc == "iss":
        try:
            v = injury_severity_score(int(form[f"iss_{i}"]) for i in range(len(ISS_REGIONS)))
            txt = "No coded injury" if v == 0 else "> 15 — major trauma" if v > 15 else "≤ 15 — below the major trauma threshold"
            results.update(iss=f"{v} / 75", iss_cls="normal" if v == 0 else "warn" if v <= 15 else "crit",
                           iss_interp=f"{txt}; counts one injury per region, so multiple injuries in one region are underestimated")
        except Exception as e:
            results["iss_error"] = str(e)

    elif calc == "triss":
        try:
            age, mech = float(form["triss_age"]), form.get("triss_mech", "blunt")
            v = triss_survival(float(form["triss_rts"]), float(form["triss_iss"]), age, mech)
            txt = "Predicted survival below 50 %" if v < 50 else "Predicted survival 50 % or higher"
            if age < 15 and mech == "penetrating":
                txt += "; blunt coefficients used because age is under 15"
            results.update(triss=f"Ps {v} %", triss_cls="crit" if v < 50 else "warn" if v < 90 else "normal",
                           triss_interp=f"{txt}; for audit and benchmarking, not for decisions in an individual patient")
        except Exception as e:
            results["triss_error"] = str(e)

    elif calc == "abcmt":
        try:
            v = abc_transfusion_score(bool(form.get("abcmt_pen")), float(form["abcmt_sbp"]), float(form["abcmt_hr"]),
                                      bool(form.get("abcmt_fast")))
            txt = ("≥ 2 — massive transfusion predicted; consider activating the massive transfusion protocol" if v >= 2 else
                   "< 2 — massive transfusion less likely but not excluded; reassess if the patient deteriorates")
            results.update(abcmt=f"{v} / 4", abcmt_cls="crit" if v >= 2 else "warn" if v == 1 else "normal", abcmt_interp=txt)
        except Exception as e:
            results["abcmt_error"] = str(e)

    elif calc == "vis":
        try:
            doses = [float(form.get(f"vis_{d}") or 0) for d in ("dopa", "dobu", "epi", "norepi", "mil", "vaso")]
            v = vasoactive_inotropic_score(*doses, float(form["vis_wt"]) if form.get("vis_wt") else None)
            band = "0–5" if v <= 5 else "> 5–15" if v <= 15 else "> 15–30" if v <= 30 else "> 30–45" if v <= 45 else "> 45"
            results.update(vis=v, vis_cls="normal" if v <= 5 else "warn" if v <= 30 else "crit",
                           vis_interp=f"Band {band} (Koponen 2019, adult cardiac surgery, highest value in the first 24 h); higher bands carry worse outcomes. Describes drug support, not a treatment target")
        except Exception as e:
            results["vis_error"] = str(e)

    elif calc == "lrinec":
        try:
            v = lrinec_score(*(float(form[f"lrinec_{k}"]) for k in ("crp", "wbc", "hb", "na", "cr", "glu")))
            band = "Low band (< 6)" if v < 6 else "Intermediate band (6–7) — suspicious" if v < 8 else "High band (≥ 8) — strongly suggestive"
            results.update(lrinec=f"{v} / 13", lrinec_cls="warn" if v < 8 else "crit",
                           lrinec_interp=f"{band}; a low score does not exclude necrotising fasciitis — do not delay surgical exploration if clinically suspected")
        except Exception as e:
            results["lrinec_error"] = str(e)

    elif calc == "scorten":
        try:
            v, risk = scorten(float(form["scorten_age"]), bool(form.get("scorten_ca")),
                              *(float(form[f"scorten_{k}"]) for k in ("hr", "bsa", "urea", "glu", "hco3")))
            results.update(scorten=f"{v} / 7", scorten_cls="normal" if v <= 1 else "warn" if v == 2 else "crit",
                           scorten_interp=f"Predicted mortality ≈ {risk} % in the original cohort; score within 24 h of admission. A low score does not exclude deterioration")
        except Exception as e:
            results["scorten_error"] = str(e)

    elif calc == "rbaux":
        try:
            v = revised_baux_score(float(form["rbaux_age"]), float(form["rbaux_tbsa"]), bool(form.get("rbaux_inh")))
            results.update(rbaux=v, rbaux_cls="normal" if v < 70 else "warn" if v < 110 else "crit",
                           rbaux_interp="Higher score = higher predicted mortality; survival at a given score varies by burn centre. Not a stand-alone basis for limiting treatment")
        except Exception as e:
            results["rbaux_error"] = str(e)

    elif calc == "absi":
        try:
            v, survival = abbreviated_burn_severity_index(float(form["absi_age"]), form.get("absi_sex", "male"),
                                                          float(form["absi_tbsa"]), bool(form.get("absi_inh")),
                                                          bool(form.get("absi_ft")))
            results.update(absi=f"{v} / 18", absi_cls="normal" if v <= 5 else "warn" if v <= 7 else "crit",
                           absi_interp=f"Predicted survival {survival} (1982 bands; may underestimate survival with modern burn care). Not a stand-alone basis for limiting treatment")
        except Exception as e:
            results["absi_error"] = str(e)

    elif calc == "mgap":
        try:
            v, risk, mortality = mgap_score(form.get("mgap_mech") == "penetrating", int(form["mgap_gcs"]),
                                            float(form["mgap_age"]), float(form["mgap_sbp"]))
            results.update(mgap=f"{v} / 29", mgap_cls={"low": "normal", "intermediate": "warn", "high": "crit"}[risk],
                           mgap_interp=f"{risk.capitalize()} risk: {mortality:g} % in-hospital mortality in the derivation cohort. Supports triage; does not replace clinical judgement")
        except Exception as e:
            results["mgap_error"] = str(e)

    elif calc == "gap":
        try:
            v, risk = gap_score(int(form["gap_gcs"]), float(form["gap_age"]), float(form["gap_sbp"]))
            text = {"low": "Low risk: expected in-hospital mortality < 5 %", "moderate": "Moderate risk: expected in-hospital mortality 5–50 %",
                    "high": "High risk: expected in-hospital mortality > 50 %"}[risk]
            results.update(gap=f"{v} / 24", gap_cls={"low": "normal", "moderate": "warn", "high": "crit"}[risk],
                           gap_interp=f"{text}. Supports triage; does not replace clinical judgement")
        except Exception as e:
            results["gap_error"] = str(e)

    elif calc == "rsig":
        try:
            v = reverse_shock_index_gcs(float(form["rsig_sbp"]), float(form["rsig_hr"]), int(form["rsig_gcs"]))
            text = ("≤ 14 — higher mortality risk" if v <= 14 else "> 14 to 16.5 — between published cut-offs" if v <= 16.5
                    else "> 16.5 — above the cut-off from the largest cohort")
            results.update(rsig=v, rsig_cls="crit" if v <= 14 else "warn" if v <= 16.5 else "normal",
                           rsig_interp=f"{text}. Cut-offs vary between studies (10.2–18); a high value does not exclude risk in traumatic brain injury")
        except Exception as e:
            results["rsig_error"] = str(e)

    elif calc == "big":
        try:
            v, mortality = big_score(float(form["big_bd"]), float(form["big_inr"]), int(form["big_gcs"]))
            results.update(big=v, big_cls="normal" if mortality < 5 else "warn" if mortality < 50 else "crit",
                           big_interp=f"Predicted mortality ≈ {mortality} % (model derived in children with trauma; use admission values). Does not replace clinical judgement")
        except Exception as e:
            results["big_error"] = str(e)

    elif calc == "nexus":
        try:
            v = nexus_cspine(form.get(f"nexus_{i}") != "0" for i in range(len(NEXUS_ITEMS)))
            text = ("Low-risk by NEXUS — cervical spine imaging not required by the rule" if v == 0 else
                    "Not low-risk — the cervical spine cannot be cleared clinically by NEXUS; imaging indicated")
            results.update(nexus=f"{v} / 5", nexus_cls="normal" if v == 0 else "crit",
                           nexus_interp=f"{text}. Blunt trauma only; later studies found lower sensitivity than the original 99 %. Does not replace clinical judgement")
        except Exception as e:
            results["nexus_error"] = str(e)

    elif calc == "ccr":
        try:
            image, step = canadian_cspine_rule(float(form["ccr_age"]), int(form["ccr_gcs"]),
                                               form.get("ccr_mech") != "0", form.get("ccr_par") != "0",
                                               (bool(form.get(f"ccr_low_{i}")) for i in range(len(CCR_LOW_RISK_ITEMS))),
                                               bool(form.get("ccr_rot")))
            text = {"high_risk": "High-risk factor present or not excluded",
                    "no_low_risk": "No low-risk factor — range of motion should not be tested",
                    "rotation": "Neck rotation of 45° left and right not demonstrated",
                    "cleared": "No high-risk factor, a low-risk factor present and rotation preserved"}[step]
            results.update(ccr="Imaging indicated" if image else "Imaging not required", ccr_cls="crit" if image else "normal",
                           ccr_interp=f"{text}. Only for alert, stable adults after blunt trauma; do not apply in pregnancy, known vertebral disease or previous cervical spine surgery. Does not replace clinical judgement")
        except Exception as e:
            results["ccr_error"] = str(e)

    elif calc == "cchr":
        try:
            ct, level, n = canadian_ct_head_rule(
                float(form["cchr_age"]), int(form["cchr_gcs"]),
                (form.get(f"cchr_high_{i}") != "0" for i in range(len(CCHR_HIGH_RISK_ITEMS))),
                (form.get(f"cchr_med_{i}") != "0" for i in range(len(CCHR_MEDIUM_RISK_ITEMS))))
            text = {"high": "High risk — may need neurological intervention",
                    "medium": "Medium risk — clinically important brain injury possible on CT",
                    "low": "No high- or medium-risk factor"}[level]
            results.update(cchr="CT indicated" if ct else "CT not required",
                           cchr_cls={"high": "crit", "medium": "warn", "low": "normal"}[level],
                           cchr_interp=f"{text} ({n} of 7 factors present or not excluded). Do not apply below 16 years, on anticoagulants, after a seizure, or with a focal deficit or unstable vital signs. Does not replace clinical judgement")
        except Exception as e:
            results["cchr_error"] = str(e)

    elif calc == "noc":
        try:
            ct, n = new_orleans_criteria(float(form["noc_age"]), int(form["noc_gcs"]),
                                         (form.get(f"noc_{i}") != "0" for i in range(len(NOC_ITEMS))))
            results.update(noc="CT indicated" if ct else "CT not required", noc_cls="crit" if ct else "normal",
                           noc_interp=f"{n} of 7 criteria present or not excluded. Low specificity: most patients with a positive result have a normal CT. Do not apply with a focal neurological deficit or on anticoagulants. Does not replace clinical judgement")
        except Exception as e:
            results["noc_error"] = str(e)

    elif calc == "apache2":
        try:
            f = lambda k: float(form[f"ap2_{k}"])
            v, aps, age_pts, chronic_pts = apache_ii(
                *(f(k) for k in ("temp", "map", "hr", "rr", "fio2", "pao2", "paco2", "ph", "na", "k", "cr")),
                bool(form.get("ap2_arf")), f("hct"), f("wbc"), f("gcs"), f("age"), form.get("ap2_chronic", "none"))
            results.update(apache2=f"{v} / 71", apache2_cls="normal" if v < 10 else "warn" if v < 20 else "crit",
                           apache2_interp=f"Acute physiology {aps} + age {age_pts} + chronic health {chronic_pts}. Higher = higher hospital mortality; the predicted risk also depends on the admission diagnosis, so none is shown. For groups and first-24 h severity, not for decisions in an individual patient")
        except Exception as e:
            results["apache2_error"] = str(e)

    elif calc == "saps2":
        try:
            pf = form.get("saps2_pf")
            v, mortality = saps_ii(
                *(float(form[f"saps2_{k}"]) for k in ("age", "hr", "sbp", "temp", "uo", "urea", "wbc", "k", "na", "hco3", "bili", "gcs")),
                form["saps2_adm"], form.get("saps2_chronic", "none"), float(pf) if pf else None)
            results.update(saps2=f"{v} / 163", saps2_cls="normal" if mortality < 10 else "warn" if mortality < 50 else "crit",
                           saps2_interp=f"Predicted hospital mortality ≈ {mortality} % by the 1993 equation, whose calibration is outdated for current ICU populations. For groups and first-24 h severity, not for decisions in an individual patient")
        except Exception as e:
            results["saps2_error"] = str(e)

    elif calc == "meld3":
        try:
            v = meld_3(*(float(form[f"meld3_{k}"]) for k in ("cr", "bili", "inr", "na", "alb")),
                       form.get("meld3_sex", "male"), bool(form.get("meld3_dial")))
            results.update(meld3=f"{v} / 40", meld3_cls="normal" if v < 10 else "warn" if v < 20 else "crit",
                           meld3_interp="Higher = higher 90-day mortality without transplant. Adults only; not interchangeable with MELD-Na (2016). Does not replace clinical judgement")
        except Exception as e:
            results["meld3_error"] = str(e)

    elif calc == "albi":
        try:
            v, grade = albi_grade(float(form["albi_bili"]), float(form["albi_alb"]))
            text = {1: "Best preserved liver function", 2: "Intermediate liver function", 3: "Poorest liver function"}[grade]
            results.update(albi=f"Grade {grade} ({v})", albi_cls={1: "normal", 2: "warn", 3: "crit"}[grade],
                           albi_interp=f"{text} of the three grades; higher grade = shorter survival. Developed in hepatocellular carcinoma. Does not replace clinical judgement")
        except Exception as e:
            results["albi_error"] = str(e)

    elif calc == "kcc":
        try:
            num = lambda k: float(form[f"kcc_{k}"]) if form.get(f"kcc_{k}") else None
            he = form.get("kcc_he")
            met, present = kings_college_criteria(
                form.get("kcc_cause") != "other", num("inr"), num("ph"), num("cr"), int(he) if he else None,
                num("age"), num("bili"), bool(form.get("kcc_aet")), bool(form.get("kcc_jaun")))
            results.update(kcc="Criteria met" if met else "Criteria not met", kcc_cls="crit" if met else "warn",
                           kcc_interp=f"Present: {', '.join(present) or 'none'}. " + ("Poor prognosis without transplant — discuss urgently with a transplant centre" if met else "Does not exclude a poor outcome: sensitivity is limited (about 68 % in non-paracetamol disease), so reassess repeatedly and discuss early with a transplant centre") + ". Does not replace clinical judgement")
        except Exception as e:
            results["kcc_error"] = str(e)

    elif calc == "bwps":
        try:
            v, cat = burch_wartofsky(float(form["bwps_temp"]), float(form["bwps_hr"]), form.get("bwps_cns", "absent"),
                                     form.get("bwps_gi", "absent"), form.get("bwps_hf", "absent"),
                                     bool(form.get("bwps_af")), bool(form.get("bwps_pre")))
            text, cls = {"highly_suggestive": ("Highly suggestive of thyroid storm", "crit"),
                         "impending": ("Suggests impending thyroid storm", "warn"),
                         "unlikely": ("Thyroid storm unlikely", "normal")}[cat]
            results.update(bwps=f"{v} / 140", bwps_cls=cls,
                           bwps_interp=f"{text}. Only for patients with thyrotoxicosis: sepsis and other acute illness also score. Not prospectively validated; does not replace clinical judgement")
        except Exception as e:
            results["bwps_error"] = str(e)

    elif calc == "sic":
        try:
            v, present = sic_score(float(form["sic_plt"]), float(form["sic_inr"]), int(form["sic_resp"]),
                                   int(form["sic_cv"]), int(form["sic_liver"]), int(form["sic_renal"]))
            text = "SIC criteria met — assess for overt DIC (ISTH score)" if present else "SIC criteria not met — repeat if the patient deteriorates"
            results.update(sic=f"{v} / 6", sic_cls="crit" if present else "normal",
                           sic_interp=f"{text}. Only for patients with sepsis; liver disease, anticoagulants, HIT and thrombotic microangiopathy can also score. Does not replace clinical judgement")
        except Exception as e:
            results["sic_error"] = str(e)

    elif calc == "lactclr":
        try:
            initial, repeat = float(form["lactclr_initial"]), float(form["lactclr_repeat"])
            hours = float(form["lactclr_hours"])
            v, rate = lactate_clearance(initial, repeat, hours)
            if initial <= 2 and repeat <= 2:
                text, cls = "Both lactates ≤ 2 mmol/L — clearance is not informative", "normal"
            elif v < 0:
                text, cls = "Lactate is rising — reassess perfusion, source control and other causes", "crit"
            elif v < 10:
                text, cls = "Below the 10 % goal — reassess perfusion and other causes", "crit"
            elif v < 20:
                text, cls = "Meets the 10 % goal but not 20 %", "warn"
            else:
                text, cls = "Meets the 10 % and 20 % goals", "normal"
            if repeat > 2 and v >= 10:
                text += "; repeat lactate is still > 2 mmol/L"
            if hours < 2:
                text += "; interval < 2 h is shorter than in the trials"
            results.update(lactclr=f"{v} %", lactclr_cls=cls,
                           lactclr_interp=f"{text}. Mean {rate} % per hour. Adrenaline, liver dysfunction and other non-hypoxic causes also affect lactate. Does not replace clinical judgement")
        except Exception as e:
            results["lactclr_error"] = str(e)

    elif calc == "co2gap":
        try:
            v, ratio = co2_gap(*(float(form[f"co2gap_{k}"])
                                 for k in ("pvco2", "paco2", "hb", "sao2", "svo2", "pao2", "pvo2")))
            if v < 0:
                text, cls = "Venous PCO₂ is below arterial — check that the samples were not swapped", "warn"
            else:
                text = ("High gap — flow may be too low for CO₂ production, even if ScvO₂ is normal" if v >= 6
                        else "Gap not raised — does not exclude hypoperfusion when cardiac output is high")
                text += f". Ratio {ratio} mmHg/(mL/dL): " + (
                    "high, associated with hyperlactataemia and possible anaerobic metabolism" if ratio > 1.4
                    else "not raised")
                cls = "crit" if v >= 6 and ratio > 1.4 else "warn" if v >= 6 or ratio > 1.4 else "normal"
            results.update(co2gap=v, co2gap_cls=cls,
                           co2gap_interp=f"{text}. Small sampling errors matter; the ratio cut-off came from mixed venous blood. Does not replace clinical judgement")
        except Exception as e:
            results["co2gap_error"] = str(e)

    elif calc == "papi":
        try:
            v = pulmonary_artery_pulsatility_index(*(float(form[f"papi_{k}"]) for k in ("spap", "dpap", "rap")))
            if v <= 0.9:
                text, cls = "Low (≤ 0.9) — linked to death or need for right ventricular support in acute inferior MI", "crit"
            elif v < 1.85:
                text, cls = "Reduced (< 1.85) — linked to right ventricular failure after LVAD implantation", "warn"
            else:
                text, cls = "Above the published cut-offs — does not exclude right ventricular dysfunction", "normal"
            results.update(papi=v, papi_cls=cls,
                           papi_interp=f"{text}. Cut-offs depend on the population; the value is unreliable at a very low RAP and rises with pulmonary hypertension. Does not replace clinical judgement")
        except Exception as e:
            results["papi_error"] = str(e)

    elif calc == "dsi":
        try:
            v = diastolic_shock_index(float(form["dsi_hr"]), float(form["dsi_dbp"]))
            if v > 2.2:
                text, cls = "High (> 2.2) — associated with higher mortality in septic shock; suggests severe vasodilation", "crit"
            elif v >= 2:
                text, cls = "Borderline (2.0–2.2) — above one of the cut-offs in use", "warn"
            else:
                text, cls = "Below the published cut-offs — does not exclude shock", "normal"
            results.update(dsi=v, dsi_cls=cls,
                           dsi_interp=f"{text}. Studied before or at the start of vasopressors; arrhythmia and rate-controlling drugs affect the value. Does not replace clinical judgement")
        except Exception as e:
            results["dsi_error"] = str(e)

    elif calc == "msi":
        try:
            v = modified_shock_index(*(float(form[f"msi_{k}"]) for k in ("hr", "sbp", "dbp")))
            if v > 1.7:
                text, cls = "High (> 1.7) — above both published cut-offs for in-hospital mortality", "crit"
            elif v >= 1.3:
                text, cls = "Raised (1.3–1.7) — above the lower published cut-off for in-hospital mortality", "warn"
            else:
                text, cls = "Below the published cut-offs — does not exclude shock", "normal"
            results.update(msi=v, msi_cls=cls,
                           msi_interp=f"{text}. Cut-offs vary by study; arrhythmia, rate-controlling drugs and vasopressors affect the value. Does not replace clinical judgement")
        except Exception as e:
            results["msi_error"] = str(e)

    elif calc == "tpr":
        try:
            v = tapse_pasp_ratio(float(form["tpr_tapse"]), float(form["tpr_pasp"]))
            if v < 0.31:
                text, cls = "Low (< 0.31) — suggests right ventricular–pulmonary arterial uncoupling", "crit"
            elif v < 0.55:
                text, cls = "Reduced (0.31–0.54) — supports pulmonary hypertension if other echo signs agree", "warn"
            else:
                text, cls = "Not reduced (≥ 0.55) — does not exclude pulmonary hypertension", "normal"
            results.update(tpr=v, tpr_cls=cls,
                           tpr_interp=f"{text}. Cut-offs vary by study; the value depends on the quality of the tricuspid regurgitation signal. Does not replace clinical judgement")
        except Exception as e:
            results["tpr_error"] = str(e)

    elif calc == "aadd":
        try:
            cutoff, negative = age_adjusted_d_dimer(float(form["aadd_age"]), float(form["aadd_dd"]))
            text = ("PE can be excluded without imaging if clinical probability is not high" if negative
                    else "PE is not excluded; imaging is needed")
            results.update(aadd="Negative" if negative else "Positive", aadd_cls="normal" if negative else "warn",
                           aadd_interp=f"Cut-off {cutoff:g} µg/L FEU. {text}. Do not use with a high clinical probability. Check the assay unit: DDU results need a different cut-off. Does not replace clinical judgement")
        except Exception as e:
            results["aadd_error"] = str(e)

    elif calc == "years":
        try:
            count, cutoff, excluded = years_algorithm({key: bool(form.get(key)) for key, _ in YEARS_ITEMS},
                                                      float(form["years_dd"]))
            text = "PE can be excluded without CT" if excluded else "PE is not excluded; CT pulmonary angiography is needed"
            results.update(years="PE excluded" if excluded else "Imaging needed", years_cls="normal" if excluded else "warn",
                           years_interp=f"{count} of 3 items, cut-off {cutoff} µg/L FEU. {text}. An unticked item counts as absent, so assess all three. Not for anticoagulated patients; pregnancy needs the adapted version. DDU results need a different cut-off. Does not replace clinical judgement")
        except Exception as e:
            results["years_error"] = str(e)

    elif calc == "pocc":
        try:
            pmus, stress = occlusion_pressure_effort(*(float(form[f"pocc_{k}"]) for k in ("drop", "peak", "peep")))
            high = [name for name, hit in (("inspiratory effort (Pmus > 10)", pmus > 10),
                                           ("dynamic lung stress (ΔPL,dyn > 15)", stress > 15)) if hit]
            text = f"Above the studied limit: {' and '.join(high)}" if high else "Neither value is above its studied limit"
            results.update(pocc=f"Pmus {pmus} · ΔPL,dyn {stress}", pocc_cls=("normal", "warn", "crit")[len(high)],
                           pocc_interp=f"{text}. Average several occlusions. Estimates are imprecise and do not replace oesophageal manometry; very low effort can also be harmful. Does not replace clinical judgement")
        except Exception as e:
            results["pocc_error"] = str(e)

    return render_template_string(TEMPLATE, disclaimer=DISCLAIMER, results=results, form=form,
                                  hestia_items=HESTIA_ITEMS, padua_items=PADUA_ITEMS,
                                  improve_vte_items=IMPROVE_VTE_ITEMS,
                                  improve_bleed_items=IMPROVE_BLEED_ITEMS,
                                  wells_dvt_items=WELLS_DVT_ITEMS,
                                  caprini_items=CAPRINI_ITEMS,
                                  ciwa_items=CIWA_AR_ITEMS,
                                  cows_items=COWS_ITEMS,
                                  rass_levels=RASS_LEVELS,
                                  cpot_items=CPOT_ITEMS,
                                  bps_items=BPS_ITEMS,
                                  icdsc_items=ICDSC_ITEMS,
                                  four_score_items=FOUR_SCORE_ITEMS,
                                  hunt_hess_levels=HUNT_HESS_LEVELS,
                                  nihss_items=NIHSS_ITEMS,
                                  iss_regions=ISS_REGIONS,
                                  nexus_items=NEXUS_ITEMS,
                                  ccr_items=CCR_LOW_RISK_ITEMS,
                                  cchr_high_items=CCHR_HIGH_RISK_ITEMS,
                                  cchr_medium_items=CCHR_MEDIUM_RISK_ITEMS,
                                  noc_items=NOC_ITEMS,
                                  years_items=YEARS_ITEMS)


if __name__ == "__main__":
    app.run(debug=True, port=3001)
