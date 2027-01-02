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
    creatinine_clearance, corrected_anion_gap, crcl_dosing_weight, expected_paco2, DISCLAIMER,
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
      {# no HTML min/max on DBP or Cl: the browser blocked DBP 9.3 (kPa) and Cl 14 (swapped with HCO3) before
         the server's "kPa entered?" / "Cl and HCO3 swapped?" hints could be shown; the server still rejects them #}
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
    <div class="error">{{ results.map_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>P/F Ratio</h2>
    <div class="formula">P/F = PaO₂ / FiO₂</div>
    <form method="POST" action="/#pf">
      <input type="hidden" name="calc" value="pf">
      {# no HTML min/max on PaO2 or albumin: the browser blocked kPa (12) and g/L (40) before the
         server's "multiply by 7.5" / "divide by 10" unit hints could ever be shown #}
      <div class="field"><label>PaO₂ (mmHg)</label>
        <input type="number" step="any" name="pao2" value="{{ form.pao2 or '' }}" placeholder="100"></div>
      <div class="field"><label>FiO₂ (0.21 – 1.0)</label>
        <input type="number" step="any" name="fio2" value="{{ form.fio2 or '' }}" placeholder="0.21"></div>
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
        <input type="number" step="any" name="na" value="{{ form.na or '' }}" placeholder="140"></div>
      <div class="field"><label>Chloride Cl⁻ (mEq/L)</label>
        <input type="number" step="any" name="cl" value="{{ form.cl or '' }}" placeholder="104"></div>
      <div class="field"><label>Bicarbonate HCO₃⁻ (mEq/L)</label>
        <input type="number" step="any" name="hco3" value="{{ form.hco3 or '' }}" placeholder="24"></div>
      <div class="field"><label>Albumin (g/dL, optional — corrects AG)</label>
        <input type="number" step="any" name="albumin" value="{{ form.albumin or '' }}" placeholder="4.0"></div>
      <button class="btn" type="submit">Calculate</button>
    </form>
    {% if results.ag is defined %}
    <div class="result" id="ag">
      <span class="val">{{ results.ag }}</span><span class="unit">mEq/L</span>
      <div class="interp {{ results.ag_cls }}">{{ results.ag_interp }}</div>
      {% if results.ag_corr is defined %}
      <div class="interp {{ results.ag_corr_cls }}">Albumin-corrected AG {{ results.ag_corr }} mEq/L — {{ results.ag_corr_interp }}</div>
      {# AG 12 with no albumin read green "Normal" with no caveat, yet albumin 2.0 makes it 17 (raised). Neutral
         line, band kept; low AG and HCO3 < 22 already ask for albumin. A rejected albumin counts as missing #}
      {% elif results.ag_uncorrected_normal %}
      <div class="interp">Not corrected for albumin: each 1 g/dL below 4.0 lowers the AG by 2.5 mEq/L, so low albumin can hide a raised AG</div>
      {% endif %}
      {# the labels ask for a PaCO2 but never said what to expect: HCO3 14 -> 29 ± 2, so a "normal" 40 is a second disorder #}
      {# mirror: HCO3 > 28 asks "metabolic alkalosis (or compensated respiratory acidosis)?" but gave no PaCO2 to tell them
         apart: HCO3 40 -> 51 ± 5, so 75 is an added respiratory acidosis and a "normal" 40 an added respiratory alkalosis #}
      {% if results.ag_paco2 is defined %}
      <div class="interp">If this is a metabolic {{ results.ag_paco2 }}: higher suggests an added respiratory acidosis, lower an added respiratory alkalosis</div>
      {% endif %}
    </div>
    {% endif %}
    {# a bad optional input (albumin/height) must not vanish silently behind the raw result #}
    {% if results.ag_error is defined %}
    <div class="error">{{ results.ag_error }}</div>
    {% endif %}
  </div>

  <div class="card">
    <h2>Creatinine Clearance</h2>
    <div class="formula">Cockcroft-Gault</div>
    <form method="POST" action="/#crcl">
      <input type="hidden" name="calc" value="crcl">
      <div class="field"><label>Age (years)</label>
        <input type="number" step="any" name="age" value="{{ form.age or '' }}" placeholder="50" min="18"></div>
      <div class="field"><label>Weight (kg)</label>
        <input type="number" step="any" name="weight" value="{{ form.weight or '' }}" placeholder="70" min="20" max="650"></div>
      <div class="field"><label>Serum Creatinine (mg/dL)</label>
        <input type="number" step="any" name="creatinine" value="{{ form.creatinine or '' }}" placeholder="1.0"></div>
      <div class="field"><label>Height (cm, optional — weight-adjusted CrCl)</label>
        <input type="number" step="any" name="height" value="{{ form.height or '' }}" placeholder="170"></div>
      <div class="field"><label>Sex</label>
        {# no silent Male default: female CG is x0.85, so an unchosen sex overstated CrCl ~18% #}
        <select name="sex" required>
          <option value="" disabled {% if not form.sex %}selected{% endif %}>Select…</option>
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
      {% if results.crcl_adj is defined %}
      <div class="interp {{ results.crcl_adj_cls }}">Using {{ results.crcl_basis }} body weight {{ results.crcl_wt }} kg: CrCl {{ results.crcl_adj }} mL/min — {{ results.crcl_adj_interp }}</div>
      {% elif results.crcl_no_height %}
      <div class="interp">Calculated from actual weight: may overestimate if this is above ideal weight for height; add height to check</div>
      {% elif results.crcl_thin_cm %}
      <div class="interp">Possibly underweight: BMI is below 18.5 if taller than {{ results.crcl_thin_cm }} cm, where low muscle mass makes CG imprecise; add height to check</div>
      {% endif %}
      {# CG assumes creatinine production = excretion; in early AKI creatinine lags the GFR fall, so a
         near-anuric patient with Cr still 1.0 read green "Normal" with no hint. One line covers both CrCls #}
      <div class="interp">Assumes stable creatinine: overestimates while creatinine is rising (AKI), underestimates while it is falling (recovery); not valid on dialysis</div>
    </div>
    {% endif %}
    {# a bad optional input (albumin/height) must not vanish silently behind the raw result #}
    {% if results.crcl_error is defined %}
    <div class="error">{{ results.crcl_error }}</div>
    {% endif %}
  </div>

</div>

<footer>
  <span>gen-0000 · 2026-11-15 · Seed: MAP · P/F · Anion Gap · CrCl</span>
  <span>{{ disclaimer }}</span>
</footer>
</body>
</html>"""


def _map_interp(v, sbp=None, dbp=None):
    # A pulse pressure < 10 mmHg (SBP 80 / DBP 80 -> MAP 80 shown green "Normal") is not a
    # perfusing pulsatile pressure: damped/overdamped arterial line, entry error or LVAD, where
    # DBP + PP/3 does not estimate the true MAP; keep the band but flag the reading
    # SBP > 180 or DBP > 120 is the hypertensive-crisis threshold whatever the MAP: a wide pulse
    # pressure (SBP 185 / DBP 50 -> MAP 95) was shown green "Normal", hiding a systolic crisis.
    # Both flags are checked together: the pulse-pressure branch used to return first, so
    # SBP 130 / DBP 125 (DBP > 120) lost the crisis flag and was shown only warn
    if sbp is not None and dbp is not None:
        text, cls = _map_interp(v)
        # Binary floats put decimal readings on the wrong side of the PP cut-offs (137.7 − 127.7 =
        # 9.99999… flagged "< 10"; 156.3 − 56.3 = 100.00…01 flagged "> 100"; 105.2 / 78.9 PP 26.3 vs
        # 0.25 × 105.2 = 26.3 flagged "< 25%"); compare values rounded to 6 dp so exact ties are not flagged
        pp, quarter = round(sbp - dbp, 6), round(0.25 * sbp, 6)
        if pp < 10:
            text += " — pulse pressure < 10 mmHg: damped line, entry error or LVAD? (formula unreliable)"
            cls = "crit" if cls == "crit" else "warn"
        # DBP < 40 with a wide pulse pressure (SBP 160 / DBP 35 -> MAP 76.7) was shown green "Normal",
        # yet a very low diastolic pressure signals vasodilatory shock or aortic regurgitation and
        # threatens coronary perfusion (diastolic-filling dependent); keep the band but flag it
        if dbp < 40:
            text += " — DBP < 40 mmHg: low diastolic pressure (vasodilation / aortic regurgitation?); coronary perfusion at risk"
            cls = "crit" if cls == "crit" else "warn"
        # A proportional pulse pressure (PP / SBP) < 25% signals a low stroke volume (cardiogenic
        # shock, tamponade, hypovolaemia; Stevenson: predicts cardiac index < 2.2), yet SBP 100 /
        # DBP 85 -> MAP 90 was shown green "Normal"; PP < 10 already has its own flag above
        if 10 <= pp < quarter:
            text += " — pulse pressure < 25% of SBP: narrow (low stroke volume: cardiogenic shock, tamponade, hypovolaemia?)"
            cls = "crit" if cls == "crit" else "warn"
        # SBP < 90 is systolic hypotension (shock criterion alongside MAP < 65) whatever the MAP:
        # SBP 88 / DBP 70 -> MAP 76 was shown green "Normal", hiding hypotension; keep the band, flag it
        if sbp < 90:
            text += " — SBP < 90 mmHg: systolic hypotension; assess perfusion"
            cls = "crit" if cls == "crit" else "warn"
            # SBP < 70 is severe (peri-arrest) hypotension, yet with a narrow pulse pressure the MAP
            # stays >= 65 (SBP 68 / DBP 64 -> MAP 65.3) and the reading was shown only warn "Low"
            if sbp < 70:
                text += " — SBP < 70 mmHg: severe hypotension (peri-arrest?)"
                cls = "crit"
                # BP in kPa lands below SBP 40 (16/10.7 kPa = 120/80 mmHg -> MAP 12.5 read only as
                # peri-arrest hypotension); keep band and class (it may be genuine) but ask for the unit
                if sbp < 40:
                    text += f" — kPa entered? (× 7.5 = {sbp * 7.5:.0f}/{dbp * 7.5:.0f} mmHg)"
        # PP > 100 mmHg (SBP 170 / DBP 60 -> MAP 96.7 shown green "Normal") signals aortic
        # regurgitation, a hyperdynamic circulation or stiff arteries, and the fixed 1/3 form factor
        # of DBP + PP/3 is least reliable there; keep the band but flag it (measured MAP preferred)
        if pp > 100:
            text += " — pulse pressure > 100 mmHg: wide (aortic regurgitation / hyperdynamic / stiff arteries?); estimate less reliable, use measured MAP"
            cls = "crit" if cls == "crit" else "warn"
        # SBP 140–180 with a MAP of 70–100 (so DBP ≤ 80) is isolated systolic hypertension, yet SBP 150 / DBP 70 ->
        # MAP 96.7 was shown green "Normal"; it matters where SBP is the target (ICH, dissection). Band kept
        if 140 <= sbp <= 180 and 70 <= v <= 100:
            text += " — SBP ≥ 140 mmHg: isolated systolic hypertension; MAP alone hides it, check any SBP target"
            cls = "crit" if cls == "crit" else "warn"
        if sbp > 180 or dbp > 120:
            text += " — SBP > 180 or DBP > 120 mmHg: hypertensive crisis range; assess for end-organ damage"
            cls = "crit"
        return text, cls
    if v < 65:  return "Below target — vasopressor threshold", "crit"
    # 65–69.9 is flagged Low, so the Normal band must start at 70 (it claimed 65–100,
    # contradicting the Low label for MAP 65–69.9)
    # Values are shown to 1 dp, so integer band edges contradicted the value (MAP 69.7 read "Low
    # (65–69 mmHg)", CrCl 59.6 "30–59 mL/min"); band labels now end at x9.9, the last 1-dp value
    if v < 70:   return "Low (65–69.9 mmHg) — monitor closely", "warn"
    if v <= 100: return "Normal (70–100 mmHg)", "normal"
    # MAP > 130 exceeds the upper limit of cerebral autoregulation (hypertensive encephalopathy /
    # emergency range), yet SBP 175 / DBP 115 -> MAP 135 (below the SBP 180 / DBP 120 crisis cut-offs)
    # read only warn "Elevated"; keep the band, flag it crit (lower MAP by ≤ 25% in the first hour)
    if v > 130:
        return ("Elevated (> 100 mmHg) — MAP > 130 mmHg: above cerebral autoregulation range; "
                "assess for hypertensive emergency (lower MAP by ≤ 25% in 1st hour)"), "crit"
    return "Elevated (> 100 mmHg)", "warn"

def _pf_interp(v, pao2=None, fio2=None):
    # PaO2 cannot exceed the alveolar PO2, which at sea level is at most FiO2 x (760 - 47) = FiO2 x 713
    # even with PaCO2 0; validation allows up to FiO2 x 800, so PaO2 150 "on room air" (air bubble in
    # the syringe equilibrates toward ~150) gave P/F 714 shown green "Normal"; flag the reading
    # Binary floats put exact ties above the ceilings (713 × 0.29 = 206.76999…, so PaO2 206.77 on FiO2 0.29
    # was flagged crit "above the alveolar maximum"; 713 × 0.21 − 25 = 124.72999… flagged 124.73 warn);
    # compare against the ceilings rounded to 6 dp so a PaO2 exactly at a ceiling is not flagged
    amax = None if fio2 is None else round(713 * fio2, 6)
    # Shown to 0 dp the ceilings rounded UP past the PaO2 they flagged (room air: 713 × 0.21 − 25 = 124.73
    # printed "PaO₂ 125 > … (125 mmHg)"; FiO2 0.6: 427.8 printed "428 > (428 mmHg)"); show them floored to
    # 1 dp, so the printed ceiling is never above the true one and never above a flagged PaO2
    fl = lambda x: f"{math.floor(round(x * 10, 6)) / 10:.1f}"
    # An air bubble pulls the sample toward room-air PO2 (~150–160 mmHg), so it can never RAISE a PaO2 above
    # that: PaO2 428 on FiO2 0.6 read "air bubble in sample", an impossible cause; offer it only up to 160
    bubble = pao2 is not None and pao2 <= 160
    no_bubble = " (not an air bubble in sample: room-air PO₂ is ≤ 160 mmHg)"
    # The ceiling branches re-call without FiO2, so PaO2 240 on FiO2 0.35 lost the "> 200 mmHg: wean" prompt that
    # PaO2 220 gets, though an underestimated FiO2 makes it more relevant; keep it (> 300 has its own label)
    above = (" — PaO₂ > 200 mmHg: above usual target; wean FiO₂ to SpO₂ target"
             if pao2 is not None and 200 < pao2 <= 300 else "")
    if pao2 is not None and fio2 is not None and pao2 > amax:
        text, cls = _pf_interp(v, pao2)
        return (text + f" — PaO₂ > FiO₂ × 713 ({fl(amax)} mmHg), above the sea-level alveolar "
                "maximum: " + ("air bubble in sample, FiO₂ underestimated, or hyperbaric?" if bubble else
                               "FiO₂ underestimated or hyperbaric?" + no_bubble) + above), "crit"
    # Between FiO2 x 713 - 25 and FiO2 x 713 the PaO2 needs PaCO2 < 20 mmHg AND a zero A-a gradient
    # (alveolar gas equation PAO2 = FiO2 x 713 - PaCO2/0.8), so PaO2 130 on room air (P/F 619) was shown
    # green "Normal" although it is almost always an air bubble or an underestimated FiO2; flag it warn
    if pao2 is not None and fio2 is not None and pao2 > round(amax - 25, 6) and pao2 >= 30:
        text, cls = _pf_interp(v, pao2)
        return (text + f" — PaO₂ > FiO₂ × 713 − 25 ({fl(amax - 25)} mmHg): needs PaCO₂ < 20 mmHg "
                "with no A–a gradient; " + ("air bubble or FiO₂ underestimated?" if bubble else
                                            "FiO₂ underestimated?" + no_bubble) + above), ("crit" if cls == "crit" else "warn")
    # PaO2 15-29.9 passes validation (genuine near-arrest/Everest values exist), but it is where
    # PaO2 in kPa on high FiO2 lands (18 kPa = 135 mmHg on FiO2 0.5 -> P/F 36, a false severe
    # ARDS instead of 270) or a venous sample; keep the band but flag the reading
    # Pass FiO2 on: the recursive call dropped it, so PaO2 25 on room air (P/F 119) read "Berlin ARDS range
    # if PEEP ≥ 5" although the room-air logic says Berlin is not applicable without PEEP/CPAP
    # The recursion also drops PaO2, so PaO2 25 lost the "PaO₂ < 60: hypoxaemic respiratory failure" flag that
    # PaO2 30–59 gets: a genuine value read only as a probable entry error; keep it (if genuine)
    # The kPa reading must itself be possible: PaO2 25 on room air read "kPa entered (× 7.5)?", yet 187.5 mmHg
    # exceeds the room-air alveolar maximum (149.7), so a venous sample/entry error is then the only reading
    if pao2 is not None and pao2 < 30:
        k = round(pao2 * 7.5, 6)
        note = ("kPa entered (× 7.5) or venous sample?" if fio2 is None or k <= round(713 * fio2, 6) else
                f"venous sample or entry error? (not kPa: × 7.5 = {round(k, 1):g} mmHg exceeds FiO₂ {fio2:g} × 713)")
        return _pf_interp(v, fio2=fio2)[0] + (" — PaO₂ < 60 mmHg: hypoxaemic respiratory failure (SpO₂ < ~90%) "
                                              "if genuine — PaO₂ < 30 mmHg: " + note), "crit"
    # Berlin bands, upper bounds inclusive (≤100 severe, ≤200 moderate, ≤300 mild). Not an
    # ARDS diagnosis: Berlin also needs PEEP ≥ 5, bilateral opacities and onset ≤ 1 week
    c = " — Berlin ARDS range if PEEP ≥ 5 cmH₂O + bilateral opacities"
    # On room air (FiO2 0.21) there is no PEEP/CPAP, so "Berlin ARDS range if PEEP ≥ 5" was
    # self-contradictory (PaO2 55 on air -> P/F 261.9 suggested ARDS); the band is kept, the
    # Berlin criteria are reported as not applicable until reassessed on PEEP/CPAP ≥ 5
    if fio2 is not None and fio2 <= 0.21:
        c = " — on room air: Berlin ARDS needs PEEP/CPAP ≥ 5 cmH₂O, so not applicable; reassess on support"
    # P/F ≤ 300 with PaO2 ≥ 80 is not hypoxaemia (PaO2 150 on FiO2 0.6 -> P/F 250 read "Mild
    # hypoxaemia"): the PaO2 is normal only because of supplemental O2, i.e. impaired oxygenation
    h = "oxygenation impairment" if pao2 is not None and pao2 >= 80 else "hypoxaemia"
    # PaO2 < 60 mmHg is hypoxaemic respiratory failure whatever the P/F band: PaO2 55 on room air
    # (P/F 261.9) read only warn "Mild hypoxaemia", underselling a PaO2 on the steep part of the
    # oxyhaemoglobin curve (SpO2 < ~90%); keep the band but flag it crit
    rf = (" — PaO₂ < 60 mmHg: hypoxaemic respiratory failure (SpO₂ < ~90%)"
          if pao2 is not None and pao2 < 60 else "")
    # PaO2 in kPa on supplemental O2 lands in 30–59.9 (45 kPa = 337.5 mmHg on FiO2 1.0 -> P/F 45 "Severe"),
    # past the < 30 kPa note; ask to verify only when the kPa reading is physically possible (× 7.5 ≤ FiO2 × 713)
    if rf and fio2 is not None and pao2 >= 30 and round(pao2 * 7.5, 6) <= round(713 * fio2, 6):
        rf += f" — kPa entered? (× 7.5 = {round(pao2 * 7.5, 1):g} mmHg is possible at FiO₂ {fio2:g})"
    # O2 flow of 2-15 L/min typed as FiO2 is rejected with a hint, but 1 L/min is a valid FiO2 of 1.0: PaO2 85 on 1 L/min
    # (FiO2 ~0.24, P/F ~354) read crit "Severe" P/F 85 with no hint. Ask only while the PaO2 is ordinary for FiO2 0.24
    # (≤ 0.24 × 713 − 25 = 146, the "near ceiling" limit above); < 30 has its own entry-error note. Band and class kept
    if pao2 is not None and fio2 == 1 and 30 <= pao2 <= 146:
        rf += " — FiO₂ 1.0 means 100% O₂; 1 L/min entered? (roughly FiO₂ 0.24: enter the FiO₂, not the flow)"
    if v <= 100: return f"Severe {h} (≤ 100)" + c + rf, "crit"
    if v <= 200: return f"Moderate {h} (100–200)" + c + rf, "crit" if pao2 is not None and pao2 < 60 else "warn"
    # PaO2 > 200 with P/F ≤ 300 (PaO2 250 on FiO2 1.0 -> P/F 250) read only "Mild oxygenation impairment", so the
    # > 200 mmHg target prompt of the > 300 band was missing exactly where FiO2 (> 0.66) is most toxic; add it
    ox = (" — PaO₂ > 200 mmHg: above usual target; titrate FiO₂ down to SpO₂ target (oxygen toxicity risk)"
          if pao2 is not None and fio2 is not None and pao2 > 200 else "")
    if v <= 300: return f"Mild {h} (200–300)" + c + rf + ox, "crit" if rf else "warn"
    # P/F > 300 is not "Normal" when PaO2 itself is low: PaO2 70 on room air -> P/F 333 was shown
    # green although PaO2 < 80 mmHg is hypoxaemia (normal P/F ~400-500); flag it instead
    if pao2 is not None and pao2 < 80:
        return "Above ARDS range (> 300) but PaO₂ < 80 mmHg — hypoxaemia", "warn"
    # PaO2 > 300 mmHg is hyperoxaemia (PaO2 400 on FiO2 1.0 -> P/F 400 was shown green "Normal"),
    # associated with harm after cardiac arrest/in ventilated patients; flag it so FiO2 is titrated
    if pao2 is not None and pao2 > 300:
        return "Normal (> 300) — PaO₂ > 300 mmHg: hyperoxaemia; consider reducing FiO₂", "warn"
    # FiO2 ≥ 0.6 with P/F > 300 (PaO2 200 on FiO2 0.6 -> P/F 333) was shown green "Normal", although
    # the PaO2 is above target (≥ 180 mmHg) on an FiO2 where prolonged exposure risks oxygen toxicity
    # and absorption atelectasis; keep the band but prompt FiO2 weaning (SpO2 target 92–96%)
    if pao2 is not None and fio2 is not None and fio2 >= 0.6:
        return "Normal (> 300) — FiO₂ ≥ 0.6 with P/F > 300: wean FiO₂ (oxygen toxicity risk)", "warn"
    # Below FiO2 0.6 a PaO2 of 200–300 was still silent (PaO2 250 on FiO2 0.5 -> P/F 500 green "Normal"),
    # although it is ~2x the usual ICU target and FiO2 can be reduced; keep the band but prompt weaning
    if pao2 is not None and fio2 is not None and pao2 > 200:
        return "Normal (> 300) — PaO₂ > 200 mmHg: above usual target; wean FiO₂ to SpO₂ target", "warn"
    # A P/F of 300–400 on supplemental O2 (PaO2 90 on FiO2 0.28 -> P/F 321) was shown green "Normal": the PaO2 is
    # normal only because of the O2 (healthy P/F > 400; original SOFA respiratory score 1); keep the band, flag it.
    # Room air is left alone: PaO2 80–84 there is P/F 381–400 without any support
    if pao2 is not None and fio2 is not None and fio2 > 0.21 and v < 400:
        return ("Normal (> 300) — above ARDS range, but P/F < 400 on supplemental O₂: mildly impaired oxygenation "
                "(SOFA respiratory score 1)"), "warn"
    return "Normal (> 300)", "normal"

# A raised AG whose HCO3 is higher than the AG rise predicts read only "metabolic alkalosis?", but renal
# compensation for chronic respiratory acidosis raises the baseline HCO3 too (COPD + lactic acidosis: Na 140,
# Cl 90, HCO3 30 -> AG 20), as the AG ≤ 12 bands already say; the two need opposite management, so ask for PaCO2
CRA = " (or chronic respiratory acidosis with raised baseline HCO₃ — check pH/PaCO₂)"

def _ag_interp(v, corrected=False, hco3=None, albumin_known=False, corr=None):
    # A low albumin-CORRECTED AG cannot be hypoalbuminaemia (already corrected for);
    # point to the remaining causes instead (IgG paraprotein, lithium/bromide, lab error)
    # Even albumin 0 lowers the AG by only ~10 mEq/L (2.5 per g/dL), so a NEGATIVE AG cannot be
    # hypoalbuminaemia: it is a lab/entry error or bromide/iodide (spurious hyperchloraemia)
    # The negative branch returned before any HCO3 check, so Na 135, Cl 122, HCO3 14 -> AG -1 never mentioned the
    # acidosis that AG 0–7.9 reports; the HCO3 stands on its own even when the AG is unreliable, so name it
    if v < 0:
        dis = ("" if hco3 is None or 22 <= hco3 <= 28 else
               " — HCO₃ < 22: acidosis (or compensated respiratory alkalosis)?" if hco3 < 22 else
               " — HCO₃ > 28: metabolic alkalosis (or compensated respiratory acidosis)?")
        return ("Negative AG — not explained by hypoalbuminaemia; recheck values (bromide/iodide, lab error?)"
                + dis + (" AG unreliable, check pH/PaCO₂" if dis else "")), "crit"
    # A low AG with HCO3 < 22 still means an acidosis (Na 130, Cl 104, HCO3 20 -> AG 6 read only
    # "hypoalbuminaemia?"); uncorrected, hypoalbuminaemia can mask a high-AG acidosis
    # Once albumin is entered, the RAW low AG must not still ask "hypoalbuminaemia?"/"enter albumin"
    # (Na 140, Cl 108, HCO3 26, albumin 4.5 -> raw AG 6 blamed a normal albumin); defer to the corrected AG
    # Same for a RAW normal AG: Na 140, Cl 112, HCO3 18, albumin 2.0 -> raw AG 10 read "normal-AG
    # (hyperchloraemic) acidosis?" while the corrected AG 15 is a high-AG acidosis (opposite workup)
    # Albumin > 4 (haemoconcentration) RAISES the raw AG: Na 140, Cl 102, HCO3 24, albumin 5.5 -> raw
    # AG 14 read "high AG acidosis" while the corrected AG 10.3 is normal; defer the raw line then too
    # Likewise a RAW AG > 20 with corrected AG 12–20 (Na 140, Cl 97, HCO3 22, albumin 6.0 -> raw AG 21
    # read crit "concurrent metabolic alkalosis?" while the corrected AG 16 reads "no alkalosis evident";
    # with HCO3 < 22 crit "Markedly elevated" vs corrected warn "high AG acidosis"); defer then too
    # A RAW AG ≤ 12 whose corrected AG is > 12 is a high AG masked by low albumin, yet with HCO3 ≥ 22 the
    # raw line was shown green (Na 140, Cl 104, HCO3 24, albumin 0.5 -> raw AG 12 "normal" beside corrected
    # 20.8 crit "high-AG acidosis + concurrent metabolic alkalosis?"); say so and show it warn, not green
    marked = corr is not None and corr <= 20 < v
    masked = corr is not None and v <= 12 < corr
    # Mirror: albumin > 4 can lift a low AG into the normal band. Na 140, Cl 106, HCO3 24, albumin 5.0 -> raw AG 10
    # was shown green "Uncorrected 8–12" beside corrected 7.5 warn "paraprotein, lithium/bromide or lab error?"
    hidden = corr is not None and corr < 8 <= v
    # HCO3 > 28 is the mirror of HCO3 < 22: without albumin Na 140, Cl 98, HCO3 32 -> AG 10 reads warn "metabolic
    # alkalosis?", but entering albumin 3.5 turned the raw line green "Uncorrected 8–12" (likewise albumin 5.5,
    # Cl 95, HCO3 30 -> raw 15 green) beside a warn corrected line; keep the HCO3 flag and warn class
    if albumin_known and not corrected and (v <= 12 or marked or (corr is not None and corr <= 12)):
        low = hco3 is not None and hco3 < 22
        high = hco3 is not None and hco3 > 28
        return ("Low (< 8) — " if v < 8 and not masked else "Uncorrected ≤ 12 (low albumin masks a raised AG) — "
                if masked else "Uncorrected ≥ 8 (albumin > 4 hides a low AG) — " if hidden else
                "Uncorrected 8–12 — " if v <= 12 else
                "Uncorrected > 12 (albumin > 4 raises AG) — " if corr <= 12 else
                "Uncorrected > 20 (albumin > 4 raises AG; corrected 12–20) — ") + ("HCO₃ < 22, acidosis present; "
                if low else "HCO₃ > 28, metabolic alkalosis (or compensated respiratory acidosis)?; " if high else
                "") + "see albumin-corrected AG", "warn" if v < 8 or low or high or marked or masked or hidden else "normal"
    if v < 8 and hco3 is not None and hco3 < 22:
        return ("Low (< 8) but HCO₃ < 22 — acidosis present; " + ("paraprotein, lithium/bromide or lab error?"
                if corrected else "hypoalbuminaemia may mask a high AG — enter albumin")), "warn"
    # A low AG with HCO3 > 28 (Na 140, Cl 95, HCO3 40 -> AG 5) read only "hypoalbuminaemia?", hiding the
    # metabolic alkalosis the 8–12 band already flags (gen 70); hypoalbuminaemia itself causes a mild one
    if v < 8:
        alk = (" — HCO₃ > 28: metabolic alkalosis (or compensated respiratory acidosis)?"
               if hco3 is not None and hco3 > 28 else "")
        return ("Low (< 8) — paraprotein, lithium/bromide or lab error?" if corrected
                else "Low (< 8) — hypoalbuminaemia?") + alk, "warn"
    # A normal AG with HCO3 < 22 is not "normal": it is a normal-AG (hyperchloraemic) acidosis
    # (diarrhoea, saline, RTA), e.g. Na 140, Cl 115, HCO3 15 -> AG 10 was shown green "Normal"
    # Uncorrected, it may not be normal-AG at all: Na 140, Cl 112, HCO3 18 -> AG 10 read only
    # "normal-AG acidosis?" (opposite workup), yet with albumin 2.0 the corrected AG is 15, a high-AG
    # acidosis; ask for albumin as the low-AG branch does (the corrected line itself needs no hint)
    # A low HCO3 with a normal AG is not always an acidosis: renal compensation for chronic respiratory
    # alkalosis (over-ventilation, sepsis, liver failure, pregnancy) also gives HCO3 < 22 with a raised Cl
    # and normal AG (Na 140, Cl 108, HCO3 20 -> AG 12), yet it read only "acidosis?", inviting alkali
    # or a RTA workup; mirror of the HCO3 > 28 "(or compensated respiratory acidosis)" differential
    if v <= 12 and hco3 is not None and hco3 < 22:
        return ("Normal AG but HCO₃ < 22 — normal-AG (hyperchloraemic) acidosis (or compensated respiratory "
                "alkalosis — check pH/PaCO₂)?") + ("" if corrected else
                " Hypoalbuminaemia may mask a high AG — check albumin"), "warn"
    # A normal AG with HCO3 > 28 is not "normal" either: Na 140, Cl 90, HCO3 40 -> AG 10 was shown
    # green, hiding a metabolic alkalosis (vomiting, NG suction, diuretics) or renal compensation
    # for chronic respiratory acidosis; mirror of the HCO3 < 22 flag above
    if v <= 12 and hco3 is not None and hco3 > 28:
        return "Normal AG but HCO₃ > 28 — metabolic alkalosis (or compensated respiratory acidosis)?", "warn"
    if v <= 12:  return "Normal (8–12 mEq/L)", "normal"
    # A mildly raised AG with HCO3 >= 22 is not a simple high-AG acidosis (e.g. AG 16, HCO3 30):
    # it means a mixed high-AG acidosis + metabolic alkalosis, or AG rise from alkalaemia/lab error
    # Bicarbonate gap: HCO3 + (AG − 12) is the pre-acidosis HCO3; ≤ 26 means the HCO3 fall matches the
    # AG rise within error, so AG 13, HCO3 24 (corrected 25) is no evidence of an alkalosis, yet it read
    # "mixed metabolic alkalosis?"; only a corrected HCO3 > 26 (AG 16, HCO3 30 -> 34) suggests one
    # With albumin entered the RAW AG's bicarbonate gap is misleading (Na 140, Cl 104, HCO3 22, albumin
    # 2.0: raw AG 14 -> 24 "no alkalosis evident" while corrected AG 19 -> 29 "mixed alkalosis?"), the
    # mirror of the delta-ratio deferral below; only the albumin-corrected AG carries the bicarbonate gap
    if v <= 20 and hco3 is not None and hco3 >= 22 and albumin_known and not corrected:
        return ("Elevated AG but HCO₃ ≥ 22 — not a simple acidosis; bicarbonate gap: "
                "see albumin-corrected AG"), "warn"
    # Without albumin that gap is a minimum: Na 141, Cl 104, HCO3 24 -> AG 13 read "no alkalosis evident", yet at
    # albumin 2.0 the corrected AG 18 (gap 30) suggests one; ask for albumin as the other uncorrected labels do
    if v <= 20 and hco3 is not None and hco3 >= 22 and hco3 + (v - 12) <= 26:
        return ("Mildly elevated AG, HCO₃ + ΔAG ≤ 26 (no alkalosis evident) — early AG-raising process "
                "(lactate, ketones?) or lab variation; recheck" + ("" if corrected else
                "; uncorrected for albumin (low albumin hides a larger AG rise and an alkalosis) — check albumin")), "warn"
    if v <= 20 and hco3 is not None and hco3 >= 22:
        return "Elevated AG but HCO₃ ≥ 22 — not a simple acidosis; mixed metabolic alkalosis?" + CRA, "warn"
    # With albumin entered, the RAW AG's delta ratio is misleading (Na 140, Cl 114, HCO3 10, albumin
    # 2.0: raw AG 16 -> 0.29 "co-existing NAGMA?" while corrected AG 21 -> 0.64, a simple high-AG
    # acidosis); only the albumin-corrected AG carries the delta ratio then
    dr = "" if albumin_known and not corrected else _delta_ratio_note(v, hco3, uncorrected=not corrected)
    if v <= 20:  return "Elevated — high AG acidosis" + dr, "warn"
    # A markedly raised AG with HCO3 >= 22 (Na 140, Cl 85, HCO3 30 -> AG 25) was a bare "Markedly
    # elevated": the AG rise (~13 above 12) should have consumed ~13 of HCO3, so a normal/high HCO3
    # means a high-AG acidosis with a concurrent metabolic alkalosis (vomiting, NG suction, diuretics)
    if hco3 is not None and hco3 >= 22:
        return "Markedly elevated AG but HCO₃ ≥ 22 — high-AG acidosis + concurrent metabolic alkalosis?" + CRA, "crit"
    return "Markedly elevated" + dr, "crit"

def _delta_ratio_note(v, hco3, uncorrected=False):
    # A high AG with HCO3 < 22 was always read as a simple high-AG acidosis, but the delta ratio
    # (AG − 12) / (24 − HCO3) reveals mixed disorders: AG 16, HCO3 8 (0.25) hides a co-existing
    # normal-AG acidosis; AG 25, HCO3 18 (2.2) hides a co-existing metabolic alkalosis
    if hco3 is None or hco3 >= 22:
        return ""
    # Binary floats put exact-tie ratios across the cut-offs (AG 13.2, HCO3 21: 1.2 / 3 = 0.39999… read
    # "< 0.4: co-existing normal-AG acidosis?"; AG 16.4, HCO3 18.5: 0.79999… read "0.4–0.8 combined");
    # compare the ratio rounded to 6 dp so exact ties fall on the stated side (mirror of gens 107–111)
    r = round((v - 12) / (24 - hco3), 6)
    # Without albumin a low ratio may only reflect hypoalbuminaemia lowering the AG (Na 140, Cl 110,
    # HCO3 14 -> AG 16, ratio 0.40 "combined acidosis?", yet with albumin 2.0 the corrected AG 21 gives
    # 0.90, a simple high-AG acidosis); ask for albumin before a second (normal-AG) acidosis is worked up
    alb = "; uncorrected for albumin (low albumin lowers the ratio) — check albumin" if uncorrected else ""
    # Shown to 2 dp, a ratio within 0.005 of a cut-off rounded onto it (AG 14, HCO3 18.99 -> 0.3992
    # printed "0.40 < 0.4"; 0.7975 "0.80 (0.4–0.8)"; 2.004 "2.00 > 2"); clamp the shown value into its band
    if r < 0.4:  return f" — delta ratio {min(r, 0.39):.2f} < 0.4: co-existing normal-AG acidosis?" + alb
    # 0.4–0.8 was silent (Na 140, Cl 108, HCO3 16 -> AG 16, ratio 0.50 read as a simple high-AG
    # acidosis), yet the standard reading of this band is a combined high-AG + normal-AG acidosis
    # (or the acidosis of renal failure); a pure high-AG acidosis gives ~0.8–2
    if r < 0.8:  return f" — delta ratio {min(r, 0.79):.2f} (0.4–0.8): possible combined high-AG + normal-AG acidosis (or renal failure)" + alb
    if r > 2:    return f" — delta ratio {max(r, 2.01):.2f} > 2: co-existing metabolic alkalosis?" + CRA
    return ""

def _crcl_interp(v, creatinine=None, age=None):
    # Creatinine < 0.6 mg/dL usually reflects low muscle mass (elderly, cachexia, long ICU stay),
    # not supranormal filtration, so CG overstates clearance (age 80, 50 kg, Cr 0.4 -> CrCl 104
    # shown green "Normal") and renally cleared drugs get overdosed; keep the band but flag it
    if creatinine is not None and creatinine < 0.6:
        # Pass age on: the recursive call dropped it, so age 70, 100 kg male, Cr 0.55 -> 176.8 read
        # "Augmented … risk of underdosing" without the gen 97 age ≥ 65 overestimate caveat that Cr 0.65 gets
        text, cls = _crcl_interp(v, age=age)
        text += (" — creatinine < 0.6 mg/dL: CG may overestimate (low muscle mass?); "
                 "consider measured urine CrCl")
        # Creatinine < 0.3 mg/dL is below almost any adult value even in cachexia, and is where a
        # mmol/L value lands (0.25 mmol/L = 2.8 mg/dL: age 85, 45 kg female -> CrCl 116.9 shown
        # "Normal" instead of ~10.4, a tenfold renal overdose) without reaching the > 250 flag
        if creatinine < 0.3:
            return text + " — creatinine < 0.3 mg/dL: mmol/L entered? (× 11.31 for mg/dL)", "crit"
        return text, ("crit" if cls == "crit" else "warn")
    # Creatinine 20–40 mg/dL passes validation (> 40 is rejected as µmol/L) but exceeds almost any
    # adult value, even untreated ESRD; it is where a low µmol/L value lands (35 µmol/L = 0.4 mg/dL:
    # age 80, 50 kg -> CrCl 1.2 "Kidney failure" instead of ~104, a false renal-failure underdosing)
    if creatinine is not None and creatinine > 20:
        return _crcl_interp(v)[0] + " — creatinine > 20 mg/dL: µmol/L entered? (÷ 88.4 for mg/dL)", "crit"
    # A missed decimal point lands at 10–20 (12 for 1.2: age 50, 70 kg male -> CrCl 7.3 "Kidney failure" instead of 72.9, a
    # tenfold underdose) with no hint; genuine in advanced renal failure, so ask to verify, band and class kept
    if creatinine is not None and creatinine >= 10:
        text, cls = _crcl_interp(v, age=age)
        return text + (f" — creatinine ≥ 10 mg/dL: decimal point missed? ({creatinine / 10:.3g} mg/dL would give a tenfold "
                       "higher CrCl); verify, genuine only in advanced renal failure"), cls
    # Renal-dosing bands (FDA). Not CKD stages: staging needs eGFR persisting > 3 months,
    # and a single ICU creatinine (e.g. in AKI) is not at steady state
    # The elderly creatinine < 0.8 caveat below covered only the Normal band: age 80, 60 kg male, Cr 0.6 -> 83.3 had no hint
    # while Cr 0.59 (84.7) does; an overestimate near 60 or 30 mL/min skips a dose reduction. Band and class kept
    low = (" — creatinine < 0.8 mg/dL at age ≥ 65: CG can overestimate (low muscle mass?), so true clearance may be lower; "
           "consider measured urine CrCl") if None not in (age, creatinine) and age >= 65 and creatinine < 0.8 else ""
    if v < 15:   return "Kidney failure range (< 15 mL/min)" + low, "crit"
    if v < 30:   return "Severely reduced (15–29.9 mL/min)" + low, "crit"
    if v < 60:   return "Moderately reduced (30–59.9 mL/min)" + low, "warn"
    if v < 90:   return "Mildly reduced (60–89.9 mL/min)" + low, "warn"
    # ≥ 130 is augmented renal clearance (common in young septic/trauma ICU patients):
    # standard beta-lactam/vancomycin doses then give subtherapeutic levels, so not "Normal"
    # > 250 exceeds even reported augmented clearance; CG overestimates at very low creatinine
    # and creatinine in mmol/L read as mg/dL (0.15 -> 1.7 mg/dL) gives CrCl ~650, i.e. overdosing
    # At creatinine ≥ 0.6 a very low creatinine is not the cause: age 30, 200 kg male, Cr 0.9 -> 339.5 blamed
    # "very low creatinine" when the weight drives it (obesity, or lb entered as kg); name the weight then
    if v > 250 and creatinine is not None:
        return ("Implausibly high (> 250 mL/min) — creatinine is not very low, so check weight (lb entered? ÷ 2.205) "
                "and creatinine units (mmol/L?); CG overestimates in obesity"), "crit"
    if v > 250:  return "Implausibly high (> 250 mL/min) — check creatinine units (mmol/L?); CG overestimates at very low creatinine", "crit"
    # ARC is a young-patient phenomenon (ARC risk scores weight age ≤ 50); at age ≥ 65 a CG ≥ 130 more
    # likely reflects low muscle mass than true hyperfiltration (age 70, 100 kg male, Cr 0.65 -> 149.6
    # read "risk of underdosing", the opposite of the overdosing risk); keep the band, flag the estimate
    if v >= 130:
        return "Augmented renal clearance (≥ 130 mL/min) — risk of underdosing" + (
            " — age ≥ 65: ARC uncommon in older adults; CG likely overestimates (low muscle mass?), "
            "consider measured urine CrCl before dose escalation" if age is not None and age >= 65 else ""), "warn"
    # The < 0.6 caveat stopped dead at its cut-off: age 80, 70 kg male, Cr 0.6 -> 97.2 read green "Normal" while
    # Cr 0.59 is warned; at ≥ 65 a creatinine < 0.8 can also reflect low muscle mass (renal overdosing risk)
    if age is not None and age >= 65 and creatinine is not None and creatinine < 0.8:
        return ("Normal (90–129.9 mL/min) — age ≥ 65 with creatinine < 0.8 mg/dL: CG can overestimate "
                "(low muscle mass?); consider measured urine CrCl"), "warn"
    return "Normal (90–129.9 mL/min)", "normal"


FIELDS = {"sbp": "Systolic BP", "dbp": "Diastolic BP", "pao2": "PaO₂", "fio2": "FiO₂", "na": "Sodium", "cl": "Chloride",
          "hco3": "Bicarbonate", "albumin": "Albumin", "age": "Age", "weight": "Weight", "creatinine": "Creatinine",
          "height": "Height"}

def _num(form, key):
    # float() ignores underscores, so creatinine "1_2" (slip for 1.2) was silently computed as 12 mg/dL (age 50, 70 kg
    # male: CrCl 7.3 "Kidney failure" instead of 72.9); a blank field or "1,2" gave a raw Python error naming no field.
    # A comma is never converted: "1,200" is 1200 or 1.2 depending on locale
    raw = form.get(key, "").strip()
    if not raw:
        raise ValueError(f"{FIELDS[key]} is required")
    try:
        if "_" in raw:
            raise ValueError
        return float(raw)
    except ValueError:
        raise ValueError(f"{FIELDS[key]} must be a number" + (
            " (use a decimal point, not a comma)" if "," in raw else "")) from None


@app.route("/", methods=["GET", "POST"])
def index():
    results = {}
    form = request.form if request.method == "POST" else {}
    calc = form.get("calc")

    if calc == "map":
        try:
            v = mean_arterial_pressure(_num(form, "sbp"), _num(form, "dbp"))
            interp, cls = _map_interp(v, _num(form, "sbp"), _num(form, "dbp"))
            results.update(map=v, map_interp=interp, map_cls=cls)
        except Exception as e:
            results["map_error"] = str(e)

    elif calc == "pf":
        try:
            v = pf_ratio(_num(form, "pao2"), _num(form, "fio2"))
            interp, cls = _pf_interp(v, _num(form, "pao2"), _num(form, "fio2"))
            results.update(pf=v, pf_interp=interp, pf_cls=cls)
        except Exception as e:
            results["pf_error"] = str(e)

    elif calc == "ag":
        try:
            v = anion_gap(_num(form, "na"), _num(form, "cl"), _num(form, "hco3"))
            interp, cls = _ag_interp(v, hco3=_num(form, "hco3"))
            # HCO3 < 5 is below most analysers' reportable range ("< 5"), and a decimal slip
            # (2.4 for 24: Na 140, Cl 104 -> AG 33.6 "Markedly elevated") invents a high-AG
            # acidosis; it still computes (oracle/extreme DKA), but the raw line now asks to verify
            # Both verify-notes read only as an entry error, so a genuine HCO3 4 never got the "severe metabolic
            # acidaemia; check pH" that HCO3 5–9.9 gets (likewise > 50 vs 40.1–50); name the disorder if genuine
            hco3_note = (" — HCO₃ < 5 mEq/L: below most labs' reportable range; verify "
                         "(decimal slip, e.g. 2.4 for 24?); if genuine, severe metabolic acidaemia: check pH") if _num(form, "hco3") < 5 else ""
            # HCO3 > 50 passes validation (≤ 100) but is above most analysers' reportable range and
            # rarely survivable; it is where a transposed/extra digit lands (Na 140, Cl 78, HCO3 52 for
            # 25 -> AG 10 read only warn "metabolic alkalosis?"), so the mirror of < 5 asks to verify
            # HCO3 5–9.9 is a critical value (severe metabolic acidaemia, pH usually < 7.20) that was
            # hidden behind a normal AG (Na 140, Cl 120, HCO3 8 -> AG 12 read only warn "normal-AG
            # acidosis?"); flag it crit so the pH and bicarbonate therapy are checked
            if 5 <= _num(form, "hco3") < 10:
                hco3_note = " — HCO₃ < 10 mEq/L: critical bicarbonate (severe metabolic acidaemia); check pH"
            # HCO3 > 40 is the other critical value (severe metabolic alkalosis, pH often > 7.55: arrhythmia,
            # hypokalaemia, hypoventilation), yet Na 140, Cl 90, HCO3 45 -> AG 5 read only warn "metabolic
            # alkalosis?"; mirror of the < 10 flag, crit (> 50 keeps its transposed-digit note below)
            if 40 < _num(form, "hco3") <= 50:
                hco3_note = " — HCO₃ > 40 mEq/L: critical bicarbonate (severe metabolic alkalosis); check pH and K⁺"
            if _num(form, "hco3") > 50:
                hco3_note = (" — HCO₃ > 50 mEq/L: above most labs' reportable range; verify "
                             "(transposed digits, e.g. 52 for 25?); if genuine, severe metabolic alkalosis: check pH and K⁺")
            # Na < 120 or > 160 is a critical value (seizure/osmotic-demyelination risk) that the AG
            # panel hid behind its AG label (Na 180, Cl 140, HCO3 28 -> AG 12 shown green "Normal");
            # it is also where a mislabelled sample or entry slip lands, so flag it crit
            na = _num(form, "na")
            if na < 120 or na > 160:
                hco3_note += (f" — Na {'< 120' if na < 120 else '> 160'} mEq/L: critical sodium; "
                              "verify sample and correct slowly")
            # Cl < 80 or > 120 is a critical value (Na 140, Cl 125, HCO3 5 is caught, but Na 150,
            # Cl 128, HCO3 12 -> AG 10 read only warn "normal-AG acidosis?"), and it is also where
            # bromide/iodide interference or a contaminated (saline-drip) sample lands; flag it crit
            cl = _num(form, "cl")
            if cl < 80 or cl > 120:
                hco3_note += (f" — Cl {'< 80' if cl < 80 else '> 120'} mEq/L: critical chloride; "
                              "verify sample (IV-line contamination, bromide?)")
            # Swapped fields keep the AG right but reverse the disorder: Na 140, Cl 24, HCO3 98 (true Cl 98, HCO3 24)
            # -> AG 18 read "metabolic alkalosis?" and "transposed digits"; name the swap, value unchanged
            if cl <= 50 and _num(form, "hco3") >= 80:
                hco3_note += " — Cl and HCO₃ swapped? AG is unaffected, but the HCO₃-based reading is wrong if so; re-enter"
            # Na and Cl swapped (Na 104, Cl 140, HCO3 24 for Na 140, Cl 104) -> AG -60 read only "bromide/iodide, lab error?"
            # and "critical sodium; correct slowly" for a true AG of 12; Cl > Na is almost never genuine and here
            # the reverse is an ordinary pair, so name the swap with the AG it would give, value unchanged
            if na < cl and na <= 120 <= cl <= 160:
                hco3_note += (f" — Na and Cl swapped? (AG would be {anion_gap(cl, na, _num(form, 'hco3'))}); "
                              "re-enter before acting on the sodium or chloride")
            # Na 120–124.9 is profound hyponatraemia (European guideline: < 125; seizure/demyelination risk) but sits above
            # the critical cut-off: Na 122, Cl 86, HCO3 24 -> AG 12 was shown green "Normal" with no sodium hint. Warn only
            na_note = (" — Na < 125 mEq/L: profound hyponatraemia; verify, check symptoms and osmolality, "
                       "avoid rapid correction") if 120 <= na < 125 else ""
            # Mirror: Na 150.1–160 sits below the other critical cut-off, so Na 155, Cl 119, HCO3 24 -> AG 12 was shown
            # green "Normal" with no sodium hint although it usually means a significant free-water deficit. Warn only
            if 150 < na <= 160:
                na_note = (" — Na > 150 mEq/L: significant hypernatraemia (free-water deficit or sodium load?); "
                           "verify, check volume status, avoid rapid correction")

            def noted(text, c):
                return text + hco3_note + na_note, "crit" if hco3_note or c == "crit" else "warn" if na_note else c

            interp, cls = noted(interp, cls)
            results.update(ag=v, ag_interp=interp, ag_cls=cls,
                           ag_uncorrected_normal=8 <= v <= 12 and _num(form, "hco3") >= 22)
            if 5 <= _num(form, "hco3") < 22 or 28 < _num(form, "hco3") <= 50:
                p = expected_paco2(_num(form, "hco3"))
                results["ag_paco2"] = (f"acidosis, expected PaCO₂ is {p} ± 2 mmHg (Winter's formula)" if _num(form, "hco3") < 22
                                       else f"alkalosis, expected PaCO₂ is {p} ± 5 mmHg (0.7 × (HCO₃ − 24) + 40)")
            if form.get("albumin", "").strip():
                c = corrected_anion_gap(_num(form, "na"), _num(form, "cl"),
                                        _num(form, "hco3"), _num(form, "albumin"))
                ci, cc = _ag_interp(c, corrected=True, hco3=_num(form, "hco3"))
                # Total protein (often 5.5–6 g/dL in ICU) passes the ≤ 6.0 check: Na 140, Cl 100, HCO3 24, "albumin" 5.8
                # -> AG 16 corrected to a green "Normal" 11.5 (true albumin 2.0: 21.0); keep the value, ask to verify
                if _num(form, "albumin") > 5.5:
                    ci += (" — albumin > 5.5 g/dL: above the reference range (total protein entered?); "
                           "verify, a falsely high albumin hides a raised AG")
                    cc = "crit" if cc == "crit" else "warn"
                # Mirror: albumin in mmol/L (normal ~0.53–0.75; 1 mmol/L = 6.65 g/dL at 66.5 kDa) passes the ≥ 0.5 check:
                # Na 140, Cl 104, HCO3 24, "albumin" 0.6 (= 4.0 g/dL) -> AG 12 corrected to crit 20.5; ask to verify
                if _num(form, "albumin") < 1.0:
                    ci += (f" — albumin < 1.0 g/dL: rarely genuine (mmol/L entered? × 6.65 = {_num(form, 'albumin') * 6.65:.1f} "
                           "g/dL); verify, a falsely low albumin invents a raised AG")
                    cc = "crit" if cc == "crit" else "warn"
                interp, cls = noted(*_ag_interp(v, hco3=_num(form, "hco3"), albumin_known=True, corr=c))
                results.update(ag_corr=c, ag_corr_interp=ci, ag_corr_cls=cc, ag_interp=interp, ag_cls=cls)
        except Exception as e:
            results["ag_error"] = str(e)

    elif calc == "crcl":
        try:
            v = creatinine_clearance(
                _num(form, "age"), _num(form, "weight"),
                _num(form, "creatinine"), form.get("sex", ""),
            )
            interp, cls = _crcl_interp(v, _num(form, "creatinine"), _num(form, "age"))
            # Resolve the height first: a rejected one (150 kg, "1.75" m) skipped the "enter height" weight
            # caveats below, so the raw 187.5 mL/min lost the obesity overestimate warning that blank gets
            try:
                dosing = crcl_dosing_weight(_num(form, "weight"), _num(form, "height"), form.get("sex", ""),
                                            ndigits=None) if form.get("height", "").strip() else None
            except ValueError as e:
                dosing, results["crcl_error"] = None, str(e)
            # > 120 kg exceeds 120% of Devine IBW for any adult up to ~207 cm, so actual-weight
            # CG overestimates (age 50, 150 kg, Cr 1.0 -> 187.5 shown "Augmented", adjusted
            # weight gives ~120); without height the adjusted CrCl was never offered
            # Female IBW is 4.5 kg lower, so the same ~4.4 SD height margin (~191 cm, IBW 80.5,
            # 120% = 96.6 kg) puts the female cut at 97 kg: a 105 kg woman, age 50, Cr 1.0 got
            # 111.6 green "Normal" with no hint although at 160 cm the dosing CrCl is ~78
            obese_kg = 97 if str(form.get("sex", "")).strip().lower() in ("f", "female") else 120
            # A weight in pounds lands here too (154 lb = 69.8 kg: age 50 male, Cr 1.0 -> 192.5 "Augmented" instead of
            # ~87, a 2.2-fold overdose) but only CrCl > 250 asked about lb; ask at every obesity caveat, once per line
            lb = f" — lb entered? (÷ 2.205 = {_num(form, 'weight') / 2.205:.1f} kg)"
            if _num(form, "weight") > obese_kg and dosing is None:
                interp += f" — weight > {obese_kg} kg: actual-weight CG overestimates in obesity; enter height" + (
                    "" if "lb entered?" in interp else lb)
                cls = "crit" if cls == "crit" else "warn"
            # Mirror at the low extreme: < 40 kg is BMI < 18.5 at any adult height ≥ 147 cm, where CG is
            # imprecise (low muscle mass), yet without height age 70, 35 kg female, Cr 0.7 got a confident
            # "Moderately reduced" 41.3 mL/min; the gen 88 underweight caveat needs height, so ask for it
            elif _num(form, "weight") < 40 and dosing is None:
                interp += " — weight < 40 kg: likely underweight, CG imprecise (low muscle mass); enter height"
                cls = "crit" if cls == "crit" else "warn"
            # Cockcroft-Gault was derived in patients aged 18–92; above 92 the (140 − age) term is
            # extrapolated and creatinine-based estimates are least reliable (sarcopenia), yet age 95,
            # 60 kg female, Cr 1.0 got a confident "Moderately reduced" 31.9 mL/min; keep value, flag it
            old_age = (" — age > 92: beyond the CG derivation cohort (18–92 y); estimate less reliable"
                       if _num(form, "age") > 92 else "")
            if old_age:
                interp, cls = interp + old_age, ("crit" if cls == "crit" else "warn")
            # At or below those cut-offs nothing said so: age 40, 90 kg female, Cr 0.9 -> 118.1 green "Normal", yet
            # 88.4 at 160 cm. Neutral line, band kept; at or below the Devine floor actual weight is always used
            floor_kg = 45.5 if obese_kg == 97 else 50
            results.update(crcl=v, crcl_interp=interp, crcl_cls=cls,
                           crcl_no_height=dosing is None and floor_kg < _num(form, "weight") <= obese_kg)
            # From 40 kg to that floor neither line spoke: age 25, 45 kg male, Cr 0.7 -> 102.7 green "Normal", yet BMI 14.7
            # at 175 cm is warned. Neutral line, band kept; height rounded up so the statement is never false
            if dosing is None and 40 <= _num(form, "weight") <= floor_kg:
                results["crcl_thin_cm"] = math.ceil(100 * math.sqrt(_num(form, "weight") / 18.5))
            if dosing is not None:
                exact, basis = dosing
                wt = round(exact, 1)  # display only; CrCl uses the unrounded weight
                a = creatinine_clearance(_num(form, "age"), exact,
                                         _num(form, "creatinine"), form.get("sex", ""))
                ai, ac = _crcl_interp(a, _num(form, "creatinine"), _num(form, "age"))
                if old_age:
                    ai, ac = ai + old_age, ("crit" if ac == "crit" else "warn")
                # Devine IBW is defined only from 5 ft (152.4 cm); below it the code floors IBW at
                # 50/45.5 kg, so a 140 cm, 50 kg woman got a confident "ideal" 45.5 kg CrCl although
                # the floor overstates IBW for short stature; keep the value but flag it
                if _num(form, "height") < 152.4 and basis != "actual":
                    ai += " — height < 152.4 cm (5 ft): Devine IBW undefined, floor used; estimate less reliable"
                    ac = "crit" if ac == "crit" else "warn"
                # At BMI ≥ 40 even adjusted-weight CG is imprecise (wide error vs measured CrCl in
                # morbid obesity), yet age 60, 160 kg (BMI 55), 170 cm male, Cr 1.2 got a confident green
                # "Normal" 95.9 mL/min dosing CrCl; keep the value but flag the estimate
                # Binary floats put exact-tie BMIs across the cut-offs (102.4 kg, 160 cm = BMI 40.0 computed
                # 39.999… and lost the BMI ≥ 40 caveat; 156.8 kg, 140 cm = 80.0 computed 80.000…1 and was
                # flagged "> 80"); compare the BMI rounded to 6 dp so exact ties fall on the stated side
                bmi = round(_num(form, "weight") / (_num(form, "height") / 100) ** 2, 6)
                if bmi >= 40:
                    # Shown to 0 dp, BMI 80.0–80.49 (135.3 kg, 130 cm -> 80.06) printed "BMI 80 ≥ 40" beside
                    # "BMI > 80", a self-contradiction; above 80 show 1 dp clamped to ≥ 80.1 (mirror of gen 91)
                    shown = f"{bmi:.0f}" if bmi <= 80 else f"{max(bmi, 80.1):.1f}"
                    ai += f" — BMI {shown} ≥ 40: CG imprecise in morbid obesity; consider measured urine CrCl" + (
                        "" if "lb entered?" in ai else lb)
                    ac = "crit" if ac == "crit" else "warn"
                    # BMI > 80 is beyond almost any recorded patient (super-super obesity is ≥ 60) and is
                    # where a height slip lands (130 cm for 180: age 50, 150 kg male, Cr 1.0 -> BMI 89 read
                    # only warn "imprecise" with an IBW-floor dosing CrCl); mirror of BMI < 12, flag it crit
                    if bmi > 80:
                        ai += " — BMI > 80: beyond the recorded range; verify weight and height entries"
                        ac = "crit"
                # BMI < 18.5 is the other extreme where CG was not validated: low muscle mass makes
                # creatinine fall faster than GFR (age 70, 42 kg, 170 cm female, BMI 14.5, Cr 0.7 got a
                # confident "Moderately reduced" 49.6 mL/min); mirror the BMI ≥ 40 flag, value kept
                # Shown truncated, not rounded: BMI 18.45–18.49 (53.4 kg, 170 cm -> 18.48) printed the
                # self-contradictory "BMI 18.5 < 18.5"; truncation never crosses the cut-off
                elif bmi < 18.5:
                    ai += f" — BMI {int(bmi * 10) / 10:.1f} < 18.5: underweight, CG imprecise (low muscle mass); consider measured urine CrCl"
                    ac = "crit" if ac == "crit" else "warn"
                    # BMI < 12 is at/below the survivable extreme (even severe anorexia rarely < 12), and is
                    # where a weight/height slip lands (25 kg for 52, or 180 cm for 108: age 60, 25 kg, 180 cm
                    # male, Cr 1.0 -> 27.8 mL/min "Severely reduced" shown only warn); flag the inputs crit
                    if bmi < 12:
                        ai += " — BMI < 12: below the survivable range; verify weight and height entries"
                        ac = "crit"
                # Below 5 ft the 50/45.5 kg IBW floor can exceed an obese patient's weight: age 60, 45 kg, 120 cm female
                # (BMI 31), Cr 0.6 read "actual" 70.8 mL/min with no obesity or floor caveat; keep value, flag it
                elif basis == "actual" and bmi >= 30:
                    ai += (f" — BMI {int(bmi * 10) / 10:.1f} ≥ 30 but weight is below the Devine IBW floor (height < 152.4 cm): "
                           "no obesity adjustment applied; CG may overestimate")
                    ac = "crit" if ac == "crit" else "warn"
                # Above IBW the raw actual-weight line overstates the dosing CrCl, and its band could
                # contradict the weight-adjusted line (age 60, 140 kg, 165 cm female, Cr 1.2: raw 110.2
                # green "Normal" vs dosing CrCl 70.9 "Mildly reduced"); flag the raw line then
                # Above 120% of IBW ("adjusted" basis) flag it even in the same band: age 40, 110 kg, 175 cm male,
                # Cr 1.2 read raw 127.3 green "Normal" with no caveat although the dosing CrCl is 99.9 (27% lower)
                if basis == "adjusted" or (basis == "ideal" and _crcl_interp(v)[0] != _crcl_interp(a)[0]):
                    results["crcl_interp"] = interp + (" — actual-weight CG overestimates above ideal "
                                                       "weight; dose by the weight-adjusted CrCl below")
                    results["crcl_cls"] = "crit" if cls == "crit" else "warn"
                # On the "actual" basis both lines are the same CrCl, yet the BMI caveat reached only the second:
                # age 25, 45 kg, 175 cm male (BMI 14.7), Cr 0.7 -> 102.7 read green "Normal" above the identical
                # 102.7 shown warn "underweight, CG imprecise"; give the raw line the same caution and class
                elif basis == "actual" and (bmi < 18.5 or bmi >= 30):
                    results["crcl_interp"] = interp + " — CG imprecise at this BMI; see the BMI caveat below"
                    results["crcl_cls"] = ac
                results.update(crcl_adj=a, crcl_adj_interp=ai, crcl_adj_cls=ac,
                               crcl_basis=basis, crcl_wt=wt)
        except Exception as e:
            results["crcl_error"] = str(e)

    return render_template_string(TEMPLATE, disclaimer=DISCLAIMER, results=results, form=form)


if __name__ == "__main__":
    app.run(debug=True, port=3001)
