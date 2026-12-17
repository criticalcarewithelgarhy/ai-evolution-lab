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
    creatinine_clearance, DISCLAIMER,
)

app = Flask(__name__)
# Form posts are tiny; reject oversized bodies instead of parsing them.
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

TEMPLATE = """<!DOCTYPE html>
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
  .card{background:var(--surface);border:1px solid var(--border);
    border-radius:8px;padding:20px}
  .card h2{font-size:.95rem;font-weight:600;margin-bottom:3px}
  .formula{font-size:.72rem;color:var(--muted);font-family:monospace;margin-bottom:14px}
  .field{margin-bottom:10px}
  .field label{display:block;font-size:.75rem;color:var(--muted);margin-bottom:3px}
  .field input,.field select{width:100%;background:var(--bg);border:1px solid var(--border);border-radius:6px;padding:8px 10px;color:var(--text);font-size:.875rem}
  .btn{width:100%;margin-top:14px;background:var(--blue);color:#000;border:none;border-radius:6px;padding:9px;font-size:.875rem;font-weight:600;cursor:pointer}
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
{% if results.calc_error is defined %}<div class="error">{{ results.calc_error }}</div>{% endif %}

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
          <option value="male">Male</option>
          <option value="female" {% if (form.sex or '')|trim|lower in ('f', 'female') %}selected{% endif %}>Female</option>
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

</div>

<footer>
  <span>gen-0000 · 2026-11-15 · Seed: MAP · P/F · Anion Gap · CrCl</span>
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
    if v < 0:    return "Negative gap — suspect lab error (e.g. bromide, lithium, paraproteins)", "crit"
    if v < 8:    return "Low (< 8) — hypoalbuminaemia?", "warn"
    if v <= 12:  return "Normal (8–12 mEq/L)", "normal"
    if v <= 20:  return "Elevated — high AG acidosis", "warn"
    return "Markedly elevated", "crit"

def _crcl_interp(v):
    if v < 15:   return "Stage 5 CKD — dialysis range", "crit"
    if v < 30:   return "Stage 4 CKD — severe", "crit"
    if v < 60:   return "Stage 3 CKD — moderate", "warn"
    if v < 90:   return "Stage 2 CKD — mild", "warn"
    if v > 200:  return "Very high (> 200 mL/min) — check weight and creatinine; CG overestimates in obesity or low muscle mass", "warn"
    return "Normal (≥ 90 mL/min)", "normal"


def _num(form, key):
    """Parse a form field, giving a clear message for blank or non-numeric input."""
    raw = (form.get(key) or "").strip()
    if not raw:
        raise ValueError(f"Missing value for {key}")
    if len(raw) > 12:  # "0000000000120" parses as 120; huge strings get echoed back
        raise ValueError(f"Value for {key} is too long — enter at most 12 characters")
    if not raw.isascii():  # float() silently accepts "١٢٠" or fullwidth "１２０" as 120; !r shows an invisible NBSP as '\xa0'
        raise ValueError(f"Value for {key} contains non-ASCII characters (first: {next(c for c in raw if not c.isascii())!r}) — enter plain digits 0-9")
    if "_" in raw:  # float() silently accepts "1_20" as 120
        raise ValueError(f"Value for {key} contains an underscore — enter digits only")
    try:
        v = float(raw)
    except ValueError:
        if "," in raw:
            raise ValueError(f"Value for {key} contains a comma — use a dot for decimals (e.g. 0.5)") from None
        if "/" in raw:  # "120/80" (whole BP in one box) only got the generic message
            raise ValueError(f"Value for {key} contains a '/' — enter one number per box (e.g. SBP 120 and DBP 80, not 120/80)") from None
        sign = next((c for c in "-+" if c in raw[1:]), None)
        if sign:  # "120-80", a range "5-10" or a sum "120+5" only got the generic message
            raise ValueError(f"Value for {key} contains a '{sign}' — enter a single number, not a range, sum or BP like 120-80") from None
        if raw.count(".") > 1:  # "1.2.0" or "120..5" only got the generic message
            raise ValueError(f"Value for {key} has more than one decimal point — enter a single number (e.g. 1.2)") from None
        if "%" in raw:  # "50%" for FiO2 only got the generic "must be a number"
            raise ValueError(f"Value for {key} contains a % sign — enter a plain number (FiO2 as a fraction, e.g. 0.5)") from None
        if any(c.isalpha() for c in raw):  # "120 mmHg" / "70kg" only got the generic message
            raise ValueError(f"Value for {key} must be a number — remove units or letters (e.g. 120, not 120 mmHg)") from None
        if any(c.isspace() for c in raw):  # "12 0" (stray space) only got the generic message
            raise ValueError(f"Value for {key} must be a number but contains a space — remove it (e.g. 120, not 12 0)") from None
        bad = next((c for c in raw if not (c.isdigit() or c in ".+-")), None)  # "(120)", "120!", "#80"
        if bad:  # !r makes invisible control characters visible, e.g. NUL shown as '\x00' not ''
            raise ValueError(f"Value for {key} contains a {bad!r} — enter digits only (e.g. 120)") from None
        raise ValueError(f"Value for {key} must be a number but contains no digits (e.g. 120, not '.' or '-')") from None  # only digit-less input like "." or "-" reaches here
    if "e" in raw.lower():  # "1e2" parses as 100; checked after parsing so "pending" isn't called exponent notation
        raise ValueError(f"Value for {key} uses exponent notation — enter a plain decimal number")
    if not math.isfinite(v):  # float() accepts "nan", "inf", "infinity"
        raise ValueError(f"Value for {key} must be a finite number, not '{raw}'")
    if raw.startswith("-"):  # "-120" got misleading "swapped?" hints; "-0" slipped past v < 0
        raise ValueError(f"Value for {key} cannot be negative — enter a positive measurement")
    return v


CALCS = {  # calc id -> (formula, numeric form fields, interpretation)
    "map": (mean_arterial_pressure, ("sbp", "dbp"), _map_interp),
    "pf": (pf_ratio, ("pao2", "fio2"), _pf_interp),
    "ag": (anion_gap, ("na", "cl", "hco3"), _ag_interp),
    "crcl": (creatinine_clearance, ("age", "weight", "creatinine"), _crcl_interp),
}


@app.errorhandler(413)
def too_large(_e):
    return "Request too large — form submissions are limited to 16 KB", 413


@app.errorhandler(405)  # PUT/DELETE/PATCH got Flask's bare "Method Not Allowed"; keep the Allow header
def method_not_allowed(e):
    return f"Method {request.method} is not supported — open the page (GET) and submit the form (POST) to calculate", 405, {"Allow": ", ".join(e.valid_methods or ())}


@app.errorhandler(404)  # /map or /calc got Flask's bare "Not Found"; text/plain so the echoed path cannot inject HTML
def not_found(_e):
    return f"Page {request.path[:40]} not found — the calculator is at /", 404, {"Content-Type": "text/plain; charset=utf-8"}


@app.route("/", methods=["GET", "POST"])
def index():
    results = {}
    form = request.form  # empty on GET
    calc = form.get("calc", "").strip().lower() if len(form.getlist("calc")) == 1 else None  # " MAP" ok; "calc=map&calc=pf" ambiguous

    if calc in CALCS:
        fn, keys, interp_fn = CALCS[calc]
        try:
            fields = (*keys, *(("sex",) if calc == "crcl" else ()))  # sex is checked only for crcl, so a stray sex field never blocks MAP/PF/AG
            dup = next((k for k in fields if len(form.getlist(k)) > 1), None)  # "sbp=120&sbp=80" used the first
            if dup:
                raise ValueError(f"Value for {dup} was submitted more than once — send a single value")
            upload = next((k for k in fields if k in request.files), None)  # a file-upload field got "Missing value for sbp"; an uploaded sex got "none was given"
            if upload:
                raise ValueError(f"Value for {upload} was sent as a file upload — type the number into the form field")
            missing = [k for k in keys if not (form.get(k) or "").strip()]
            if len(missing) > 1:  # an empty form reported only the first blank field, e.g. "Missing value for sbp"
                raise ValueError(f"Missing values for {', '.join(missing)} — fill in every field")
            args = [_num(form, k) for k in keys] + ([form.get("sex")] if calc == "crcl" else [])
            v = fn(*args)
            interp, cls = interp_fn(v)
            results.update({calc: v, f"{calc}_interp": interp, f"{calc}_cls": cls})
        except Exception as e:
            results[f"{calc}_error"] = str(e)

    elif request.method == "POST":
        results["calc_error"] = ("Calculator selection was submitted more than once"
                                 if len(form.getlist("calc")) > 1
                                 else "Calculator selection was sent as a file upload — submit the HTML form instead"
                                 if "calc" in request.files  # an uploaded calc got "Unknown or missing calculator selection"
                                 else f"Request body was sent as {request.mimetype[:40]} — submit the HTML form fields instead"
                                 if request.mimetype not in ("", "application/x-www-form-urlencoded", "multipart/form-data")  # JSON / text/plain posts got "missing calculator selection"
                                 else "Multipart form body has no boundary parameter — submit the HTML form instead"
                                 if request.mimetype == "multipart/form-data" and not request.mimetype_params.get("boundary")  # got the vague "could not be read"
                                 else "Form data could not be read (malformed body or invalid characters) — reload the page and resubmit"
                                 if not form and not request.files and request.content_length  # invalid UTF-8 / broken multipart silently dropped every field
                                 else f"Unknown calculator {form.get('calc', '').strip()[:20]!r} — choose one of: {', '.join(CALCS)}"
                                 if form.get("calc", "").strip()  # "bogus" got the same message as a missing calc
                                 else "Unknown or missing calculator selection")
    elif request.args:  # GET /?calc=map&sbp=120 was silently ignored, showing a blank form
        results["calc_error"] = "Query-string parameters are ignored — enter values in the form and press Calculate"

    return render_template_string(TEMPLATE, disclaimer=DISCLAIMER, results=results, form=form)


if __name__ == "__main__":
    app.run(debug=True, port=3001)
