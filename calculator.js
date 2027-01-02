/**
 * ICU Calculator — JavaScript lineage.
 * Single module; all formula functions exported from here.
 */

const DISCLAIMER = "NOT FOR CLINICAL USE — research experiment only";

function meanArterialPressure(sbp, dbp) {
    return Math.round((dbp + (sbp - dbp) / 3) * 10) / 10;
}

function pfRatio(pao2, fio2) {
    if (fio2 <= 0 || fio2 > 1) throw new Error("FiO2 must be in (0, 1]");
    return Math.round((pao2 / fio2) * 10) / 10;
}

function anionGap(na, cl, hco3) {
    return Math.round((na - cl - hco3) * 10) / 10;
}

function correctedAnionGap(na, cl, hco3, albumin) {
    // Figge correction: AG + 2.5 × (4.0 − albumin[g/dL])
    if (![na, cl, hco3, albumin].every(Number.isFinite)) throw new Error("Na, Cl, HCO3 and albumin must be finite numbers");
    if (albumin <= 0) throw new Error("Albumin must be > 0");
    return Math.round((na - cl - hco3 + 2.5 * (4.0 - albumin)) * 10) / 10;
}

function deltaRatio(na, cl, hco3) {
    // Delta-delta: (AG − 12) / (24 − HCO3)
    if (![na, cl, hco3].every(Number.isFinite)) throw new Error("Na, Cl and HCO3 must be finite numbers");
    if (hco3 >= 24) throw new Error("HCO3 must be < 24 for delta ratio");
    return Math.round(((na - cl - hco3 - 12) / (24 - hco3)) * 100) / 100;
}

function wintersExpectedPco2(hco3) {
    // Winter's formula: expected PaCO2 = 1.5 × HCO3 + 8 (± 2) for metabolic acidosis
    if (!Number.isFinite(hco3)) throw new Error("HCO3 must be a finite number");
    const mid = 1.5 * hco3 + 8;
    return { expected: Math.round(mid * 10) / 10, low: Math.round((mid - 2) * 10) / 10, high: Math.round((mid + 2) * 10) / 10 };
}

function serumOsmolality(na, glucose, bun) {
    // Calculated osmolality (mOsm/kg): 2 × Na + glucose[mg/dL]/18 + BUN[mg/dL]/2.8
    if (![na, glucose, bun].every(Number.isFinite)) throw new Error("Na, glucose and BUN must be finite numbers");
    return Math.round((2 * na + glucose / 18 + bun / 2.8) * 10) / 10;
}

function osmolalGap(measuredOsm, na, glucose, bun) {
    // Osmolal gap: measured − calculated osmolality (normal < 10 mOsm/kg)
    if (![measuredOsm, na, glucose, bun].every(Number.isFinite)) throw new Error("Measured osmolality, Na, glucose and BUN must be finite numbers");
    return Math.round((measuredOsm - (2 * na + glucose / 18 + bun / 2.8)) * 10) / 10;
}

function correctedSodium(na, glucose) {
    // Katz correction for hyperglycemia: Na + 1.6 × (glucose[mg/dL] − 100) / 100
    if (![na, glucose].every(Number.isFinite)) throw new Error("Na and glucose must be finite numbers");
    return Math.round((na + 1.6 * (glucose - 100) / 100) * 10) / 10;
}

function sfRatio(spo2, fio2) {
    // SpO2/FiO2 ratio — non-invasive P/F surrogate (S/F 315 ≈ P/F 300; valid only when SpO2 ≤ 97%)
    if (!(fio2 > 0 && fio2 <= 1)) throw new Error("FiO2 must be in (0, 1]");
    if (!(spo2 > 0 && spo2 <= 100)) throw new Error("SpO2 must be in (0, 100]");
    return Math.round((spo2 / fio2) * 10) / 10;
}

function aaGradient(pao2, paco2, fio2, patm = 760) {
    // A–a gradient: PAO2 − PaO2, where PAO2 = FiO2 × (Patm − 47) − PaCO2 / 0.8
    if (![pao2, paco2, fio2, patm].every(Number.isFinite)) throw new Error("PaO2, PaCO2, FiO2 and Patm must be finite numbers");
    if (fio2 <= 0 || fio2 > 1) throw new Error("FiO2 must be in (0, 1]");
    return Math.round((fio2 * (patm - 47) - paco2 / 0.8 - pao2) * 10) / 10;
}

function shockIndex(hr, sbp) {
    // Shock index: HR / SBP (normal 0.5–0.7; > 1.0 suggests shock)
    if (!Number.isFinite(sbp) || sbp <= 0) throw new Error("SBP must be > 0");
    if (!Number.isFinite(hr) || hr < 0) throw new Error("HR must be >= 0");
    return Math.round((hr / sbp) * 100) / 100;
}

function modifiedShockIndex(hr, map) {
    // Modified shock index: HR / MAP (normal 0.7–1.3; > 1.3 associated with increased mortality)
    if (!Number.isFinite(map) || map <= 0) throw new Error("MAP must be > 0");
    if (!Number.isFinite(hr) || hr < 0) throw new Error("HR must be >= 0");
    return Math.round((hr / map) * 100) / 100;
}

function correctedCalcium(calcium, albumin) {
    // Payne correction: Ca[mg/dL] + 0.8 × (4.0 − albumin[g/dL])
    if (![calcium, albumin].every(Number.isFinite)) throw new Error("Calcium and albumin must be finite numbers");
    if (albumin <= 0) throw new Error("Albumin must be > 0");
    return Math.round((calcium + 0.8 * (4.0 - albumin)) * 10) / 10;
}

function isFemale(sex) {
    // Internal: strict sex check, so "F", "Female" or a missing value throws instead of silently using male constants
    if (sex !== "male" && sex !== "female") throw new Error('Sex must be "male" or "female"');
    return sex === "female";
}

function freeWaterDeficit(na, weight, sex) {
    // Free water deficit (L): TBW × (Na / 140 − 1), TBW = weight × 0.6 (male) or 0.5 (female)
    if (![na, weight].every(Number.isFinite)) throw new Error("Na and weight must be finite numbers");
    if (na <= 0) throw new Error("Na must be > 0");
    const tbw = weight * (isFemale(sex) ? 0.5 : 0.6);
    return Math.round(tbw * (na / 140 - 1) * 10) / 10;
}

function roxIndex(spo2, fio2, rr) {
    // ROX index: (SpO2 / FiO2) / RR — HFNC success predictor (≥ 4.88 favourable)
    if (!(fio2 > 0 && fio2 <= 1)) throw new Error("FiO2 must be in (0, 1]");
    if (!(rr > 0)) throw new Error("RR must be > 0");
    if (!(spo2 > 0 && spo2 <= 100)) throw new Error("SpO2 must be in (0, 100]");
    return Math.round((spo2 / fio2 / rr) * 100) / 100;
}

function oxygenationIndex(fio2, mpaw, pao2) {
    // Oxygenation index: (FiO2 × 100 × mean airway pressure[cmH2O]) / PaO2 — > 16 severe ARDS
    if (![fio2, mpaw, pao2].every(Number.isFinite)) throw new Error("FiO2, mean airway pressure and PaO2 must be finite numbers");
    if (fio2 <= 0 || fio2 > 1) throw new Error("FiO2 must be in (0, 1]");
    if (pao2 <= 0) throw new Error("PaO2 must be > 0");
    return Math.round((fio2 * 100 * mpaw / pao2) * 10) / 10;
}

function idealBodyWeight(heightCm, sex) {
    // Devine IBW (kg): 50 (male) or 45.5 (female) + 2.3 × (height[in] − 60) — used for lung-protective tidal volume
    if (!(heightCm > 0)) throw new Error("Height must be > 0");
    const base = isFemale(sex) ? 45.5 : 50;
    const ibw = Math.round((base + 2.3 * (heightCm / 2.54 - 60)) * 10) / 10;
    if (ibw <= 0) throw new Error("Height too short for the Devine formula (IBW must be > 0)");
    return ibw;
}

function protectiveTidalVolume(heightCm, sex, mlPerKg = 6) {
    // Lung-protective tidal volume (mL): mlPerKg (default 6, ARDSNet range 4–8) × Devine IBW
    if (!(mlPerKg >= 4 && mlPerKg <= 8)) throw new Error("mL/kg must be in [4, 8]");
    return Math.round(mlPerKg * idealBodyWeight(heightCm, sex));
}

function tidalVolumePerKg(vt, heightCm, sex) {
    // Tidal volume per kg predicted body weight (mL/kg): Vt[mL] / Devine IBW — ARDSNet target ≤ 6–8; > 8 risks volutrauma
    if (!(vt > 0)) throw new Error("Vt must be > 0");
    return Math.round((vt / idealBodyWeight(heightCm, sex)) * 10) / 10;
}

function adjustedBodyWeight(heightCm, sex, weightKg) {
    // Adjusted body weight (kg): IBW + 0.4 × (actual − IBW) — dosing weight for obese patients (e.g. aminoglycosides)
    if (!(weightKg > 0)) throw new Error("Weight must be > 0");
    const ibw = idealBodyWeight(heightCm, sex);
    return Math.round((ibw + 0.4 * (weightKg - ibw)) * 10) / 10;
}

function drivingPressure(pplat, peep) {
    // Driving pressure (cmH2O): Pplat − PEEP — target < 15 in ARDS
    if (![pplat, peep].every(Number.isFinite)) throw new Error("Pplat and PEEP must be finite numbers");
    if (pplat < peep) throw new Error("Pplat must be >= PEEP");
    return Math.round((pplat - peep) * 10) / 10;
}

function staticCompliance(vt, pplat, peep) {
    // Static respiratory compliance (mL/cmH2O): Vt[mL] / (Pplat − PEEP) — normal ~50–100
    if (![vt, pplat, peep].every(Number.isFinite)) throw new Error("Vt, Pplat and PEEP must be finite numbers");
    if (pplat <= peep) throw new Error("Pplat must be > PEEP");
    return Math.round((vt / (pplat - peep)) * 10) / 10;
}

function dynamicCompliance(vt, ppeak, peep) {
    // Dynamic compliance (mL/cmH2O): Vt[mL] / (Ppeak − PEEP) — includes airway resistance; falling Cdyn with stable Cstat suggests rising airway resistance
    if (![vt, ppeak, peep].every(Number.isFinite)) throw new Error("Vt, Ppeak and PEEP must be finite numbers");
    if (ppeak <= peep) throw new Error("Ppeak must be > PEEP");
    return Math.round((vt / (ppeak - peep)) * 10) / 10;
}

function airwayResistance(ppeak, pplat, flow) {
    // Inspiratory airway resistance (cmH2O/L/s): (Ppeak − Pplat) / flow[L/s] — normal intubated ~5–10
    if (![ppeak, pplat, flow].every(Number.isFinite)) throw new Error("Ppeak, Pplat and flow must be finite numbers");
    if (flow <= 0) throw new Error("Flow must be > 0");
    if (ppeak < pplat) throw new Error("Ppeak must be >= Pplat");
    return Math.round(((ppeak - pplat) / flow) * 10) / 10;
}

function respiratoryTimeConstant(vt, ppeak, pplat, peep, flow) {
    // Respiratory time constant τ (s): Cstat[L/cmH2O] × Raw[cmH2O/L/s] — expiration needs ~3–5 τ; long τ risks auto-PEEP
    if (![vt, ppeak, pplat, peep, flow].every(Number.isFinite)) throw new Error("Vt, Ppeak, Pplat, PEEP and flow must be finite numbers");
    if (pplat <= peep) throw new Error("Pplat must be > PEEP");
    if (flow <= 0) throw new Error("Flow must be > 0");
    if (ppeak < pplat) throw new Error("Ppeak must be >= Pplat");
    return Math.round((vt / 1000) / (pplat - peep) * ((ppeak - pplat) / flow) * 100) / 100;
}

function mechanicalPower(rr, vt, ppeak, pplat, peep) {
    // Mechanical power (J/min), Gattinoni simplified: 0.098 × RR × Vt[L] × (Ppeak − ½ × (Pplat − PEEP)) — > 17 harmful
    if (![rr, vt, ppeak, pplat, peep].every(Number.isFinite)) throw new Error("RR, Vt, Ppeak, Pplat and PEEP must be finite numbers");
    if (pplat < peep) throw new Error("Pplat must be >= PEEP");
    if (ppeak < pplat) throw new Error("Ppeak must be >= Pplat");
    return Math.round(0.098 * rr * (vt / 1000) * (ppeak - 0.5 * (pplat - peep)) * 10) / 10;
}

function ventilatoryRatio(ve, paco2, pbw) {
    // Ventilatory ratio (Sinha): (VE[mL/min] × PaCO2) / (PBW[kg] × 100 × 37.5) — dead-space surrogate, normal ≈ 1
    if (![ve, paco2, pbw].every(Number.isFinite)) throw new Error("VE, PaCO2 and PBW must be finite numbers");
    if (pbw <= 0) throw new Error("PBW must be > 0");
    return Math.round((ve * paco2) / (pbw * 100 * 37.5) * 100) / 100;
}

function deadSpaceFraction(paco2, peco2) {
    // Enghoff-modified Bohr dead space: Vd/Vt = (PaCO2 − mixed-expired PECO2) / PaCO2 — normal 0.2–0.35, > 0.6 poor ARDS prognosis
    if (![paco2, peco2].every(Number.isFinite)) throw new Error("PaCO2 and PECO2 must be finite numbers");
    if (paco2 <= 0) throw new Error("PaCO2 must be > 0");
    if (peco2 < 0 || peco2 > paco2) throw new Error("PECO2 must be in [0, PaCO2]");
    return Math.round(((paco2 - peco2) / paco2) * 100) / 100;
}

function arterialOxygenContent(hb, sao2, pao2) {
    // Arterial O2 content (mL O2/dL): 1.34 × Hb[g/dL] × SaO2[%]/100 + 0.003 × PaO2[mmHg] — normal ~16–22
    if (![hb, sao2, pao2].every(Number.isFinite)) throw new Error("Hb, SaO2 and PaO2 must be finite numbers");
    if (sao2 < 0 || sao2 > 100) throw new Error("SaO2 must be in [0, 100]");
    return Math.round((1.34 * hb * sao2 / 100 + 0.003 * pao2) * 10) / 10;
}

function oxygenDelivery(hb, sao2, pao2, co) {
    // Systemic O2 delivery DO2 (mL O2/min): CaO2[mL/dL] × CO[L/min] × 10 — normal ~900–1100
    if (![hb, sao2, pao2, co].every(Number.isFinite)) throw new Error("Hb, SaO2, PaO2 and CO must be finite numbers");
    if (co <= 0) throw new Error("CO must be > 0");
    if (sao2 < 0 || sao2 > 100) throw new Error("SaO2 must be in [0, 100]");
    return Math.round((1.34 * hb * sao2 / 100 + 0.003 * pao2) * co * 10);
}

function oxygenExtractionRatio(sao2, svo2) {
    // O2 extraction ratio (simplified, ignoring dissolved O2): (SaO2 − SvO2) / SaO2 — normal ~0.25–0.30, > 0.5 inadequate DO2
    if (![sao2, svo2].every(Number.isFinite)) throw new Error("SaO2 and SvO2 must be finite numbers");
    if (sao2 <= 0 || sao2 > 100) throw new Error("SaO2 must be in (0, 100]");
    if (svo2 < 0 || svo2 > sao2) throw new Error("SvO2 must be in [0, SaO2]");
    return Math.round(((sao2 - svo2) / sao2) * 100) / 100;
}

function oxygenConsumption(hb, sao2, svo2, co) {
    // Fick VO2 (mL O2/min), dissolved O2 ignored: CO[L/min] × 1.34 × Hb[g/dL] × (SaO2 − SvO2)[%]/100 × 10 — normal ~200–250
    if (![hb, sao2, svo2, co].every(Number.isFinite)) throw new Error("Hb, SaO2, SvO2 and CO must be finite numbers");
    if (co <= 0) throw new Error("CO must be > 0");
    if (sao2 < 0 || sao2 > 100) throw new Error("SaO2 must be in [0, 100]");
    if (svo2 < 0 || svo2 > sao2) throw new Error("SvO2 must be in [0, SaO2]");
    return Math.round(co * 1.34 * hb * (sao2 - svo2) / 100 * 10);
}

function fickCardiacOutput(vo2, hb, sao2, svo2) {
    // Fick cardiac output (L/min), dissolved O2 ignored: VO2[mL/min] / (1.34 × Hb[g/dL] × (SaO2 − SvO2)[%]/100 × 10) — inverse of oxygenConsumption
    if (![vo2, hb, sao2, svo2].every(Number.isFinite)) throw new Error("VO2, Hb, SaO2 and SvO2 must be finite numbers");
    if (vo2 <= 0) throw new Error("VO2 must be > 0");
    if (hb <= 0) throw new Error("Hb must be > 0");
    if (sao2 < 0 || sao2 > 100) throw new Error("SaO2 must be in [0, 100]");
    if (svo2 < 0 || svo2 >= sao2) throw new Error("SvO2 must be in [0, SaO2)");
    return Math.round((vo2 / (1.34 * hb * (sao2 - svo2) / 100 * 10)) * 100) / 100;
}

function bodySurfaceArea(heightCm, weightKg) {
    // Mosteller BSA (m²): √(height[cm] × weight[kg] / 3600) — used for cardiac index and drug dosing
    if (!(heightCm > 0) || !(weightKg > 0)) throw new Error("Height and weight must be > 0");
    return Math.round(Math.sqrt(heightCm * weightKg / 3600) * 100) / 100;
}

function bodyMassIndex(heightCm, weightKg) {
    // Body mass index (kg/m²): weight[kg] / height[m]² — ≥ 30 obese; flags need for IBW/ABW-based dosing
    if (!(heightCm > 0) || !(weightKg > 0)) throw new Error("Height and weight must be > 0");
    return Math.round((weightKg / (heightCm / 100) ** 2) * 10) / 10;
}

function cardiacIndex(co, heightCm, weightKg) {
    // Cardiac index (L/min/m²): CO[L/min] / Mosteller BSA — normal 2.5–4.0, < 2.2 suggests cardiogenic shock
    if (!(co > 0)) throw new Error("CO must be > 0");
    return Math.round((co / bodySurfaceArea(heightCm, weightKg)) * 100) / 100;
}

function systemicVascularResistance(map, cvp, co) {
    // SVR (dyn·s/cm⁵): 80 × (MAP − CVP) / CO[L/min] — normal 800–1200; low in distributive shock
    if (![map, cvp, co].every(Number.isFinite)) throw new Error("MAP, CVP and CO must be finite numbers");
    if (co <= 0) throw new Error("CO must be > 0");
    if (cvp > map) throw new Error("CVP must be <= MAP");
    return Math.round(80 * (map - cvp) / co);
}

function pulmonaryVascularResistance(mpap, pawp, co) {
    // PVR (dyn·s/cm⁵): 80 × (mPAP − PAWP) / CO[L/min] — normal 100–250; > 240 (≈ 3 Wood units) suggests pre-capillary PH
    if (![mpap, pawp, co].every(Number.isFinite)) throw new Error("mPAP, PAWP and CO must be finite numbers");
    if (co <= 0) throw new Error("CO must be > 0");
    if (pawp > mpap) throw new Error("PAWP must be <= mPAP");
    return Math.round(80 * (mpap - pawp) / co);
}

function cardiacPowerOutput(map, co) {
    // Cardiac power output (W): MAP[mmHg] × CO[L/min] / 451 — normal ~1.0; < 0.6 predicts mortality in cardiogenic shock
    if (![map, co].every(Number.isFinite)) throw new Error("MAP and CO must be finite numbers");
    if (co <= 0) throw new Error("CO must be > 0");
    if (map < 0) throw new Error("MAP must be >= 0");
    return Math.round((map * co / 451) * 100) / 100;
}

function pulmonaryArteryPulsatilityIndex(spap, dpap, cvp) {
    // PAPi: (sPAP − dPAP) / CVP (all mmHg) — < 0.9 suggests RV failure in inferior MI, < 1.85 predicts RV failure after LVAD; 2 dp
    if (![spap, dpap, cvp].every(Number.isFinite)) throw new Error("sPAP, dPAP and CVP must be finite numbers");
    if (dpap < 0 || spap < dpap) throw new Error("PA pressures must satisfy 0 <= dPAP <= sPAP");
    if (cvp <= 0) throw new Error("CVP must be > 0");
    return Math.round(((spap - dpap) / cvp) * 100) / 100;
}

function rapidShallowBreathingIndex(rr, vt) {
    // RSBI (Yang–Tobin, breaths/min/L): RR / Vt[L] during spontaneous breathing trial — < 105 predicts weaning success
    if (![rr, vt].every(Number.isFinite)) throw new Error("RR and Vt must be finite numbers");
    if (vt <= 0) throw new Error("Vt must be > 0");
    if (rr < 0) throw new Error("RR must be >= 0");
    return Math.round(rr / (vt / 1000));
}

function bicarbonateDeficit(weight, hco3, target = 24) {
    // HCO3 deficit (mEq): 0.5 × weight[kg] × (target − HCO3) — distribution space ~50% body weight; replace cautiously
    if (![weight, hco3, target].every(Number.isFinite)) throw new Error("Weight, HCO3 and target must be finite numbers");
    if (weight <= 0) throw new Error("Weight must be > 0");
    if (hco3 > target) throw new Error("HCO3 must be <= target");
    return Math.round(0.5 * weight * (target - hco3));
}

function sodiumDeficit(na, weight, sex, target = 130) {
    // Na deficit (mEq) for hyponatraemia: TBW × (target − Na), TBW = weight × 0.6 (male) or 0.5 (female) — correct ≤ 8–10 mEq/L per 24 h
    if (![na, weight, target].every(Number.isFinite)) throw new Error("Na, weight and target must be finite numbers");
    if (weight <= 0) throw new Error("Weight must be > 0");
    if (na > target) throw new Error("Na must be <= target");
    const tbw = weight * (isFemale(sex) ? 0.5 : 0.6);
    return Math.round(tbw * (target - na));
}

function parklandFluid(weight, tbsa) {
    // Parkland burn resuscitation (mL crystalloid, first 24 h): 4 × weight[kg] × %TBSA — half in first 8 h from injury
    if (!(weight > 0)) throw new Error("Weight must be > 0");
    if (!(tbsa > 0 && tbsa <= 100)) throw new Error("TBSA must be in (0, 100]");
    const total = Math.round(4 * weight * tbsa);
    return { total, first8h: Math.round(total / 2) };
}

function qtcBazett(qt, hr) {
    // Bazett-corrected QT (ms): QT[ms] / √(RR[s]), RR = 60 / HR — > 500 ms high torsades risk
    if (!(hr > 0)) throw new Error("HR must be > 0");
    if (!(qt > 0)) throw new Error("QT must be > 0");
    return Math.round(qt / Math.sqrt(60 / hr));
}

function qtcFridericia(qt, hr) {
    // Fridericia-corrected QT (ms): QT[ms] / ∛(RR[s]), RR = 60 / HR — less over-correction than Bazett at high HR
    if (!(hr > 0)) throw new Error("HR must be > 0");
    if (!(qt > 0)) throw new Error("QT must be > 0");
    return Math.round(qt / Math.cbrt(60 / hr));
}

function fractionalExcretionSodium(una, pcr, pna, ucr) {
    // FENa (%): (UNa × PCr) / (PNa × UCr) × 100 — < 1% suggests prerenal AKI, > 2% intrinsic (unreliable on diuretics)
    if (![una, pcr, pna, ucr].every(Number.isFinite)) throw new Error("UNa, PCr, PNa and UCr must be finite numbers");
    if (pna <= 0 || ucr <= 0) throw new Error("PNa and UCr must be > 0");
    if (una < 0 || pcr < 0) throw new Error("UNa and PCr must be >= 0");
    return Math.round((una * pcr) / (pna * ucr) * 100 * 100) / 100;
}

function fractionalExcretionUrea(uurea, pcr, purea, ucr) {
    // FEUrea (%): (UUrea × PCr) / (PUrea × UCr) × 100 — < 35% suggests prerenal AKI; preferred over FENa on diuretics
    if (![uurea, pcr, purea, ucr].every(Number.isFinite)) throw new Error("UUrea, PCr, PUrea and UCr must be finite numbers");
    if (purea <= 0 || ucr <= 0) throw new Error("PUrea and UCr must be > 0");
    if (uurea < 0 || pcr < 0) throw new Error("UUrea and PCr must be >= 0");
    return Math.round((uurea * pcr) / (purea * ucr) * 100 * 100) / 100;
}

function fractionalExcretionPotassium(uk, pcr, pk, ucr) {
    // FEK (%): (UK × PCr) / (PK × UCr) × 100 — in hypokalaemia < 4% suggests extrarenal loss; > 10% suggests renal K wasting
    if (![uk, pcr, pk, ucr].every(Number.isFinite)) throw new Error("UK, PCr, PK and UCr must be finite numbers");
    if (pk <= 0 || ucr <= 0) throw new Error("PK and UCr must be > 0");
    if (uk < 0 || pcr < 0) throw new Error("UK and PCr must be >= 0");
    return Math.round((uk * pcr) / (pk * ucr) * 100 * 100) / 100;
}

function strongIonDifference(na, k, cl, lactate = 0) {
    // Apparent strong ion difference (Stewart, simplified, mEq/L): (Na + K) − (Cl + lactate) — normal ~40; low SID → metabolic acidosis
    if (![na, k, cl, lactate].every(Number.isFinite)) throw new Error("Ion concentrations must be finite numbers");
    if (na < 0 || k < 0 || cl < 0 || lactate < 0) throw new Error("Ion concentrations must be >= 0");
    return Math.round((na + k - cl - lactate) * 10) / 10;
}

function cerebralPerfusionPressure(map, icp) {
    // Cerebral perfusion pressure (mmHg): MAP − ICP — Brain Trauma Foundation target 60–70 in severe TBI
    if (![map, icp].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("MAP and ICP must be >= 0");
    if (icp > map) throw new Error("ICP must be <= MAP");
    return Math.round((map - icp) * 10) / 10;
}

function meanPerfusionPressure(map, cvp) {
    // Mean perfusion pressure (mmHg): MAP − CVP — < 60 associated with progression of AKI in septic shock
    if (![map, cvp].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("MAP and CVP must be >= 0");
    return Math.round((map - cvp) * 10) / 10;
}

function lactateClearance(initial, repeat) {
    // Lactate clearance (%): (initial − repeat) / initial × 100 — ≥ 10% at 2–6 h associated with improved sepsis survival
    if (!Number.isFinite(initial) || initial <= 0) throw new Error("Initial lactate must be > 0");
    if (!Number.isFinite(repeat) || repeat < 0) throw new Error("Repeat lactate must be >= 0");
    return Math.round(((initial - repeat) / initial) * 100 * 10) / 10;
}

function urineOutputRate(volume, weight, hours) {
    // Urine output (mL/kg/h): volume[mL] / (weight[kg] × hours) — < 0.5 for ≥ 6 h meets KDIGO AKI stage 1 criterion
    if (![volume, weight, hours].every(Number.isFinite)) throw new Error("Volume, weight and hours must be finite numbers");
    if (weight <= 0 || hours <= 0) throw new Error("Weight and hours must be > 0");
    if (volume < 0) throw new Error("Volume must be >= 0");
    return Math.round((volume / (weight * hours)) * 100) / 100;
}

function pulsePressureVariation(ppMax, ppMin) {
    // Pulse pressure variation (%): (PPmax − PPmin) / ((PPmax + PPmin) / 2) × 100 — > 13% predicts fluid responsiveness (controlled ventilation, sinus rhythm, Vt ≥ 8 mL/kg)
    if (!(ppMin > 0)) throw new Error("PPmin must be > 0");
    if (!(ppMax >= ppMin)) throw new Error("PPmax must be >= PPmin");
    return Math.round(((ppMax - ppMin) / ((ppMax + ppMin) / 2)) * 100 * 10) / 10;
}

function strokeVolume(co, hr) {
    // Stroke volume (mL/beat): CO[L/min] × 1000 / HR — normal 60–100; low SV with tachycardia suggests hypovolaemia or pump failure
    if (!(hr > 0)) throw new Error("HR must be > 0");
    if (!(co > 0)) throw new Error("CO must be > 0");
    return Math.round((co * 1000 / hr) * 10) / 10;
}

function transpulmonaryPressure(paw, pes) {
    // Transpulmonary pressure PL (cmH2O): airway pressure − esophageal pressure — end-inspiratory PL < 20–25 limits lung stress
    if (!Number.isFinite(paw) || !Number.isFinite(pes)) throw new Error("Pressures must be finite numbers");
    return Math.round((paw - pes) * 10) / 10;
}

function oxygenSaturationIndex(fio2, mpaw, spo2) {
    // Oxygen saturation index OSI: (FiO2 × 100 × mean airway pressure[cmH2O]) / SpO2 — non-invasive OI surrogate (PALICC: ≥ 12.3 severe)
    if (![fio2, mpaw, spo2].every(Number.isFinite)) throw new Error("FiO2, mean airway pressure and SpO2 must be finite numbers");
    if (fio2 <= 0 || fio2 > 1) throw new Error("FiO2 must be in (0, 1]");
    if (spo2 <= 0 || spo2 > 100) throw new Error("SpO2 must be in (0, 100]");
    return Math.round((fio2 * 100 * mpaw / spo2) * 10) / 10;
}

function pco2Gap(pvco2, paco2) {
    // Venous-arterial PCO2 gap (mmHg): central venous PCO2 − arterial PCO2 — > 6 suggests inadequate cardiac output despite normal ScvO2
    if (![pvco2, paco2].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("PCO2 values must be >= 0");
    return Math.round((pvco2 - paco2) * 10) / 10;
}

function hendersonHasselbalchPh(hco3, paco2) {
    // Calculated pH: 6.1 + log10(HCO3 / (0.03 × PaCO2)) — checks internal consistency of a blood gas
    if (!(hco3 > 0) || !(paco2 > 0)) throw new Error("HCO3 and PaCO2 must be > 0");
    return Math.round((6.1 + Math.log10(hco3 / (0.03 * paco2))) * 100) / 100;
}

function alveolarOxygen(fio2, paco2, patm = 760, rq = 0.8) {
    // Alveolar gas equation PAO2 (mmHg): FiO2 × (Patm − 47) − PaCO2 / RQ — ~100 on room air at sea level
    if (![fio2, paco2, patm, rq].every(Number.isFinite)) throw new Error("FiO2, PaCO2, Patm and RQ must be finite numbers");
    if (fio2 <= 0 || fio2 > 1) throw new Error("FiO2 must be in (0, 1]");
    if (paco2 < 0) throw new Error("PaCO2 must be >= 0");
    if (rq <= 0) throw new Error("RQ must be > 0");
    return Math.round((fio2 * (patm - 47) - paco2 / rq) * 10) / 10;
}

function arterialAlveolarRatio(pao2, fio2, paco2, patm = 760, rq = 0.8) {
    // a/A ratio: PaO2 / PAO2 (alveolar gas equation) — normal > 0.75; less FiO2-dependent than the A–a gradient
    if (!Number.isFinite(pao2) || pao2 < 0) throw new Error("PaO2 must be >= 0");
    const pAO2 = alveolarOxygen(fio2, paco2, patm, rq);
    if (pAO2 <= 0) throw new Error("PAO2 must be > 0");
    return Math.round((pao2 / pAO2) * 100) / 100;
}

function correctedMinuteVentilation(ve, paco2) {
    // Corrected minute ventilation (L/min): VE × PaCO2 / 40 — normalises VE to eucapnia; > 10 suggests high dead space / CO2 production
    if (![ve, paco2].every(Number.isFinite)) throw new Error("Minute ventilation and PaCO2 must be finite numbers");
    if (ve < 0) throw new Error("Minute ventilation must be >= 0");
    if (paco2 < 0) throw new Error("PaCO2 must be >= 0");
    return Math.round((ve * paco2 / 40) * 10) / 10;
}

function pulsePressure(sbp, dbp) {
    // Pulse pressure (mmHg): SBP − DBP — normal ~40; < 25% of SBP suggests low stroke volume, wide PP in sepsis/aortic regurgitation
    if (![sbp, dbp].every(Number.isFinite)) throw new Error("SBP and DBP must be finite numbers");
    if (sbp < 0 || dbp < 0) throw new Error("SBP and DBP must be >= 0");
    if (dbp > sbp) throw new Error("DBP must be <= SBP");
    return Math.round((sbp - dbp) * 10) / 10;
}

function electrolyteFreeWaterClearance(volume, una, uk, pna) {
    // Electrolyte-free water clearance (L): V × (1 − (UNa + UK) / PNa) — positive = net free water loss (worsens hypernatraemia)
    if (![volume, una, uk, pna].every(Number.isFinite)) throw new Error("Urine volume, urine Na and K, and plasma Na must be finite numbers");
    if (volume < 0) throw new Error("Urine volume must be >= 0");
    if (una < 0 || uk < 0) throw new Error("Urine Na and K must be >= 0");
    if (pna <= 0) throw new Error("Plasma Na must be > 0");
    return Math.round(volume * (1 - (una + uk) / pna) * 100) / 100;
}

function urineAnionGap(una, uk, ucl) {
    // Urine anion gap (mEq/L): UNa + UK − UCl — negative in NAGMA of GI origin (intact NH4+ excretion), positive suggests RTA
    if (![una, uk, ucl].every(Number.isFinite)) throw new Error("Urine Na, K and Cl must be finite numbers");
    if (una < 0 || uk < 0 || ucl < 0) throw new Error("Urine Na, K and Cl must be >= 0");
    return Math.round((una + uk - ucl) * 10) / 10;
}

function urineOsmolalGap(uosm, una, uk, uun, uglucose = 0) {
    // Urine osmolal gap (mOsm/kg): Uosm − (2 × (UNa + UK) + UUN/2.8 + Uglucose/18) — > 100 implies adequate NH4+ excretion (more reliable than UAG)
    if (![uosm, una, uk, uun, uglucose].every(Number.isFinite)) throw new Error("Urine osmolality and solutes must be finite numbers");
    if (uosm < 0 || una < 0 || uk < 0 || uun < 0 || uglucose < 0) throw new Error("Urine osmolality and solutes must be >= 0");
    return Math.round((uosm - (2 * (una + uk) + uun / 2.8 + uglucose / 18)) * 10) / 10;
}

function transtubularPotassiumGradient(uk, pk, uosm, posm) {
    // TTKG: (UK / PK) / (Uosm / Posm) — < 3 in hypokalaemia suggests non-renal loss; < 7 in hyperkalaemia suggests hypoaldosteronism
    if (![uk, pk, uosm, posm].every(Number.isFinite)) throw new Error("Urine and plasma K and osmolality must be finite numbers");
    if (uk < 0) throw new Error("Urine K must be >= 0");
    if (pk <= 0 || uosm <= 0 || posm <= 0) throw new Error("Plasma K, urine and plasma osmolality must be > 0");
    return Math.round(((uk / pk) / (uosm / posm)) * 10) / 10;
}

function serumAscitesAlbuminGradient(serumAlb, ascitesAlb) {
    // SAAG (g/dL): serum albumin − ascitic albumin — >= 1.1 suggests portal hypertension, < 1.1 non-portal causes
    if (![serumAlb, ascitesAlb].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("Serum and ascitic albumin must be >= 0");
    return Math.round((serumAlb - ascitesAlb) * 10) / 10;
}

function bunCreatinineRatio(bun, creatinine) {
    // BUN:creatinine ratio (both mg/dL) — > 20 suggests prerenal azotaemia or upper GI bleed; 10–20 intrinsic renal
    if (![bun, creatinine].every(Number.isFinite)) throw new Error("BUN and creatinine must be finite numbers");
    if (bun < 0) throw new Error("BUN must be >= 0");
    if (creatinine <= 0) throw new Error("Creatinine must be > 0");
    return Math.round((bun / creatinine) * 10) / 10;
}

function maintenanceFluidRate(weight) {
    // Holliday-Segar 4-2-1 rule (mL/h): 4/kg for first 10 kg, 2/kg for next 10 kg, 1/kg thereafter
    if (!(weight > 0)) throw new Error("Weight must be > 0");
    const rate = weight <= 10 ? 4 * weight : weight <= 20 ? 40 + 2 * (weight - 10) : 60 + (weight - 20);
    return Math.round(rate * 10) / 10;
}

function effectiveOsmolality(na, glucose) {
    // Effective osmolality / tonicity (mOsm/kg): 2 × Na + glucose[mg/dL]/18 — urea excluded (ineffective osmole); > 320 supports HHS
    if (![na, glucose].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("Na and glucose must be >= 0");
    return Math.round((2 * na + glucose / 18) * 10) / 10;
}

function fluidOverloadPercent(intakeL, outputL, weight) {
    // Fluid overload % = (cumulative intake[L] − output[L]) / admission weight[kg] × 100 — >= 10% associated with worse outcomes
    if (![intakeL, outputL, weight].every(Number.isFinite)) throw new Error("Intake, output and weight must be finite numbers");
    if (intakeL < 0 || outputL < 0) throw new Error("Intake and output must be >= 0");
    if (weight <= 0) throw new Error("Weight must be > 0");
    return Math.round(((intakeL - outputL) / weight * 100) * 10) / 10;
}

function pfpRatio(pao2, fio2, peep) {
    // P/FP ratio = PaO2 × 10 / (FiO2 × PEEP) — PEEP-adjusted P/F (Palanidurai 2021); equals P/F at PEEP 10
    if (![pao2, fio2, peep].every(Number.isFinite)) throw new Error("PaO2, FiO2 and PEEP must be finite numbers");
    if (fio2 <= 0 || fio2 > 1) throw new Error("FiO2 must be in (0, 1]");
    if (peep <= 0) throw new Error("PEEP must be > 0");
    if (pao2 < 0) throw new Error("PaO2 must be >= 0");
    return Math.round((pao2 * 10 / (fio2 * peep)) * 10) / 10;
}

function alkalosisExpectedPco2(hco3) {
    // Expected PaCO2 in metabolic alkalosis (mmHg): 0.7 × HCO3 + 21 (± 2) — measured above range suggests concurrent respiratory acidosis
    if (!(hco3 > 0)) throw new Error("HCO3 must be > 0");
    return Math.round((0.7 * hco3 + 21) * 10) / 10;
}

function adrogueMadiasSodiumChange(na, infusateNa, weight, sex, infusateK = 0) {
    // Adrogué–Madias: predicted Δ serum Na (mEq/L) per 1 L infusate = (infusate Na + K − serum Na) / (TBW + 1), TBW = weight × 0.6 (male) or 0.5 (female)
    if (![na, infusateNa, weight, infusateK].every(Number.isFinite)) throw new Error("Na, infusate Na and K, and weight must be finite numbers");
    if (weight <= 0) throw new Error("Weight must be > 0");
    if (na < 0 || infusateNa < 0 || infusateK < 0) throw new Error("Sodium and potassium concentrations must be >= 0");
    const tbw = weight * (isFemale(sex) ? 0.5 : 0.6);
    return Math.round(((infusateNa + infusateK - na) / (tbw + 1)) * 10) / 10;
}

function respiratoryAcidosisExpectedHco3(paco2, chronic = false) {
    // Expected HCO3 (mEq/L) in respiratory acidosis: 24 + k × (PaCO2 − 40), k = 0.1 acute or 0.35 chronic — deviation suggests a mixed disorder
    if (!(paco2 > 0)) throw new Error("PaCO2 must be > 0");
    const k = chronic ? 0.35 : 0.1;
    return Math.round((24 + k * (paco2 - 40)) * 10) / 10;
}

function respiratoryAlkalosisExpectedHco3(paco2, chronic = false) {
    // Expected HCO3 (mEq/L) in respiratory alkalosis: 24 − k × (40 − PaCO2), k = 0.2 acute or 0.4 chronic — deviation suggests a mixed disorder
    if (!(paco2 > 0)) throw new Error("PaCO2 must be > 0");
    const k = chronic ? 0.4 : 0.2;
    return Math.round((24 - k * (40 - paco2)) * 10) / 10;
}

function qsofaScore(respRate, sbp, gcs) {
    // qSOFA (0-3): +1 each for RR >= 22/min, SBP <= 100 mmHg, GCS < 15 (altered mentation) — >= 2 flags higher sepsis mortality risk
    if (![respRate, sbp].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("RR and SBP must be >= 0");
    if (!(gcs >= 3 && gcs <= 15)) throw new Error("GCS must be 3-15");
    return (respRate >= 22 ? 1 : 0) + (sbp <= 100 ? 1 : 0) + (gcs < 15 ? 1 : 0);
}

function sirsCriteria(tempC, hr, rr, wbc, paco2 = Infinity) {
    // SIRS count (0-4): temp > 38 or < 36 °C; HR > 90; RR > 20 or PaCO2 < 32 mmHg; WBC > 12 or < 4 ×10^9/L — >= 2 meets SIRS
    if (!Number.isFinite(tempC) || ![hr, rr, wbc].every((v) => Number.isFinite(v) && v >= 0) || paco2 === null || !(paco2 >= 0)) throw new Error("Temperature must be a number; HR, RR, WBC and PaCO2 must be >= 0");
    return (tempC > 38 || tempC < 36 ? 1 : 0) + (hr > 90 ? 1 : 0) + (rr > 20 || paco2 < 32 ? 1 : 0) + (wbc > 12 || wbc < 4 ? 1 : 0);
}

function lightsCriteria(pleuralProtein, serumProtein, pleuralLdh, serumLdh, ldhUln = 222) {
    // Light's criteria: exudate if pleural/serum protein > 0.5, pleural/serum LDH > 0.6, or pleural LDH > 2/3 × serum LDH ULN
    if (![pleuralProtein, serumProtein, pleuralLdh, serumLdh, ldhUln].every(Number.isFinite)) throw new Error("Protein and LDH values must be finite numbers");
    if (pleuralProtein < 0 || pleuralLdh < 0) throw new Error("Pleural protein and LDH must be >= 0");
    if (serumProtein <= 0 || serumLdh <= 0 || ldhUln <= 0) throw new Error("Serum protein, serum LDH and LDH ULN must be > 0");
    return pleuralProtein / serumProtein > 0.5 || pleuralLdh / serumLdh > 0.6 || pleuralLdh > (2 / 3) * ldhUln;
}

function curb65Score(confusion, bun, rr, sbp, dbp, age) {
    // CURB-65 (0-5): +1 each for confusion, BUN > 19 mg/dL (urea > 7 mmol/L), RR >= 30, SBP < 90 or DBP <= 60 mmHg, age >= 65 — >= 3 suggests severe CAP
    if (typeof confusion !== "boolean") throw new Error("Confusion must be true or false");
    if (![bun, rr, sbp, dbp, age].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("BUN, RR, BP and age must be >= 0");
    return (confusion ? 1 : 0) + (bun > 19 ? 1 : 0) + (rr >= 30 ? 1 : 0) + (sbp < 90 || dbp <= 60 ? 1 : 0) + (age >= 65 ? 1 : 0);
}

function ardsBerlinSeverity(pf) {
    // Berlin ARDS oxygenation severity (PEEP/CPAP >= 5 assumed): P/F <= 100 severe, <= 200 moderate, <= 300 mild, else "none"
    if (!Number.isFinite(pf) || pf < 0) throw new Error("P/F ratio must be >= 0");
    return pf <= 100 ? "severe" : pf <= 200 ? "moderate" : pf <= 300 ? "mild" : "none";
}

function glasgowComaScale(eye, verbal, motor) {
    // GCS total (3-15) = eye (1-4) + verbal (1-5) + motor (1-6); <= 8 commonly indicates severe brain injury
    if (![[eye, 4], [verbal, 5], [motor, 6]].every(([v, max]) => Number.isInteger(v) && v >= 1 && v <= max)) throw new Error("GCS components out of range: E 1-4, V 1-5, M 1-6");
    return eye + verbal + motor;
}

function kdigoAkiStage(baselineCr, currentCr) {
    // KDIGO AKI creatinine stage (0-3): >= 3x baseline or rise to >= 4.0 mg/dL (with rise >= 0.3) stage 3, >= 2x stage 2, >= 1.5x or rise >= 0.3 mg/dL stage 1
    if (![baselineCr, currentCr].every(Number.isFinite) || baselineCr <= 0 || currentCr < 0) throw new Error("Baseline creatinine must be > 0 and current creatinine >= 0");
    // Rounded to 6 dp so binary float error cannot miss a threshold (e.g. 1.4 - 1.1 = 0.2999...)
    const round6 = (x) => Math.round(x * 1e6) / 1e6;
    const ratio = round6(currentCr / baselineCr), rise = round6(currentCr - baselineCr);
    return ratio >= 3 || (currentCr >= 4 && rise >= 0.3) ? 3 : ratio >= 2 ? 2 : ratio >= 1.5 || rise >= 0.3 ? 1 : 0;
}

function sofaRespiratoryScore(pf, ventilated = false) {
    // SOFA respiratory (0-4): P/F >= 400 → 0, < 400 → 1, < 300 → 2, < 200 → 3 and < 100 → 4 only with respiratory support (else capped at 2)
    if (!Number.isFinite(pf) || pf < 0) throw new Error("P/F ratio must be >= 0");
    const score = pf < 100 ? 4 : pf < 200 ? 3 : pf < 300 ? 2 : pf < 400 ? 1 : 0;
    return ventilated ? score : Math.min(score, 2);
}

function sofaCoagulationScore(platelets) {
    // SOFA coagulation (0-4) from platelets (x10^3/uL): >= 150 → 0, < 150 → 1, < 100 → 2, < 50 → 3, < 20 → 4
    if (!Number.isFinite(platelets) || platelets < 0) throw new Error("Platelet count must be >= 0");
    return platelets < 20 ? 4 : platelets < 50 ? 3 : platelets < 100 ? 2 : platelets < 150 ? 1 : 0;
}

function sofaLiverScore(bilirubin) {
    // SOFA liver (0-4) from bilirubin (mg/dL): < 1.2 → 0, 1.2-1.9 → 1, 2.0-5.9 → 2, 6.0-11.9 → 3, >= 12 → 4
    if (!Number.isFinite(bilirubin) || bilirubin < 0) throw new Error("Bilirubin must be >= 0");
    return bilirubin >= 12 ? 4 : bilirubin >= 6 ? 3 : bilirubin >= 2 ? 2 : bilirubin >= 1.2 ? 1 : 0;
}

function sofaRenalScore(creatinine, urineOutput) {
    // SOFA renal (0-4): creatinine (mg/dL) < 1.2 → 0, 1.2-1.9 → 1, 2.0-3.4 → 2, 3.5-4.9 → 3, >= 5.0 → 4;
    // optional urine output (mL/day) < 500 → 3, < 200 → 4; the higher score wins
    if (!Number.isFinite(creatinine) || creatinine < 0) throw new Error("Creatinine must be >= 0");
    if (urineOutput !== undefined && (!Number.isFinite(urineOutput) || urineOutput < 0)) throw new Error("Urine output must be >= 0");
    const crScore = creatinine >= 5 ? 4 : creatinine >= 3.5 ? 3 : creatinine >= 2 ? 2 : creatinine >= 1.2 ? 1 : 0;
    const uoScore = urineOutput === undefined ? 0 : urineOutput < 200 ? 4 : urineOutput < 500 ? 3 : 0;
    return Math.max(crScore, uoScore);
}

function sofaCnsScore(gcs) {
    // SOFA CNS (0-4) from Glasgow Coma Scale: 15 → 0, 13-14 → 1, 10-12 → 2, 6-9 → 3, < 6 → 4
    if (!Number.isInteger(gcs) || gcs < 3 || gcs > 15) throw new Error("GCS must be an integer 3-15");
    return gcs < 6 ? 4 : gcs < 10 ? 3 : gcs < 13 ? 2 : gcs < 15 ? 1 : 0;
}

const VASOACTIVE_DRUGS = ["dopamine", "dobutamine", "epinephrine", "norepinephrine", "phenylephrine", "vasopressin", "angiotensin2"];

function checkDrugNames(doses) {
    // Internal: a misspelled or unsupported drug (e.g. "noradrenaline") throws instead of silently counting as no drug
    const unknown = Object.keys(doses).filter((name) => !VASOACTIVE_DRUGS.includes(name));
    if (unknown.length > 0) throw new Error(`Unknown drug: ${unknown.join(", ")} (expected ${VASOACTIVE_DRUGS.join(", ")})`);
}

function sofaCardiovascularScore(map, doses = {}) {
    // SOFA cardiovascular (0-4), doses in ug/kg/min: MAP >= 70 → 0, MAP < 70 → 1, dopamine <= 5 or any dobutamine → 2,
    // dopamine > 5 or epi/norepi <= 0.1 → 3, dopamine > 15 or epi/norepi > 0.1 → 4; other known vasopressors do not score
    checkDrugNames(doses);
    const { dopamine = 0, dobutamine = 0, epinephrine = 0, norepinephrine = 0 } = doses;
    if ([map, dopamine, dobutamine, epinephrine, norepinephrine].some((v) => !Number.isFinite(v) || v < 0)) throw new Error("MAP and vasopressor doses must be >= 0");
    const catechol = Math.max(epinephrine, norepinephrine);
    if (dopamine > 15 || catechol > 0.1) return 4;
    if (dopamine > 5 || catechol > 0) return 3;
    if (dopamine > 0 || dobutamine > 0) return 2;
    return map < 70 ? 1 : 0;
}

function norepinephrineEquivalentDose(doses = {}) {
    // NEE (ug/kg/min, Goradia 2021): NE + Epi + dopamine/100 + phenylephrine/10 + 2.5 × vasopressin[U/min] + 10 × angiotensin II (others in ug/kg/min); dobutamine does not count; 3 dp
    checkDrugNames(doses);
    const { norepinephrine = 0, epinephrine = 0, dopamine = 0, phenylephrine = 0, vasopressin = 0, angiotensin2 = 0 } = doses;
    if (![norepinephrine, epinephrine, dopamine, phenylephrine, vasopressin, angiotensin2].every((v) => Number.isFinite(v) && v >= 0)) throw new Error("Vasopressor doses must be >= 0");
    return Math.round((norepinephrine + epinephrine + dopamine / 100 + phenylephrine / 10 + 2.5 * vasopressin + 10 * angiotensin2) * 1000) / 1000;
}

function sofaTotalScore({ respiratory, coagulation, liver, cardiovascular, cns, renal }) {
    // SOFA total (0-24) = sum of the six organ subscores, each an integer 0-4
    const parts = [respiratory, coagulation, liver, cardiovascular, cns, renal];
    if (parts.some((p) => !Number.isInteger(p) || p < 0 || p > 4)) throw new Error("Each SOFA subscore must be an integer 0-4");
    return parts.reduce((a, b) => a + b, 0);
}

function meldRaw(bilirubin, inr, creatinine, dialysis) {
    // Unrounded MELD shared by meldScore and meldNaScore (internal); inputs floored at 1, creatinine capped at 4 mg/dL (4 if dialysed), score capped at 40 (UNOS)
    const b = Math.max(bilirubin, 1), i = Math.max(inr, 1), cr = dialysis ? 4 : Math.min(Math.max(creatinine, 1), 4);
    return Math.min(3.78 * Math.log(b) + 11.2 * Math.log(i) + 9.57 * Math.log(cr) + 6.43, 40);
}

function meldScore(bilirubin, inr, creatinine, dialysis = false) {
    // Original MELD = 3.78 ln(bili) + 11.2 ln(INR) + 9.57 ln(Cr) + 6.43, rounded to integer;
    // values < 1 set to 1, creatinine capped at 4 mg/dL (set to 4 if dialysed >= 2x in past week)
    if (![bilirubin, inr, creatinine].every(Number.isFinite)) throw new Error("Bilirubin, INR and creatinine must be finite numbers");
    if (bilirubin <= 0 || inr <= 0 || creatinine <= 0) throw new Error("Bilirubin, INR and creatinine must be > 0");
    return Math.round(meldRaw(bilirubin, inr, creatinine, dialysis));
}

function meldNaScore(bilirubin, inr, creatinine, sodium, dialysis = false) {
    // MELD-Na (UNOS 2016): MELD(i) = 3.78 ln(bili) + 11.2 ln(INR) + 9.57 ln(Cr) + 6.43 (same floors/caps as MELD, 1 dp);
    // if MELD(i) > 11: MELD(i) + 1.32 (137 - Na) - 0.033 MELD(i) (137 - Na), Na bounded 125-137 mEq/L; rounded to integer
    if (![bilirubin, inr, creatinine, sodium].every(Number.isFinite)) throw new Error("Bilirubin, INR, creatinine and sodium must be finite numbers");
    if (bilirubin <= 0 || inr <= 0 || creatinine <= 0 || sodium <= 0) throw new Error("Bilirubin, INR, creatinine and sodium must be > 0");
    const meldI = Math.round(meldRaw(bilirubin, inr, creatinine, dialysis) * 10) / 10;
    if (meldI <= 11) return Math.round(meldI);
    const naDiff = 137 - Math.min(Math.max(sodium, 125), 137);
    return Math.round(meldI + 1.32 * naDiff - 0.033 * meldI * naDiff);
}

function childPughScore(bilirubin, albumin, inr, ascites, encephalopathy) {
    // Child-Pugh: bilirubin mg/dL (<2 →1, 2-3 →2, >3 →3), albumin g/dL (>3.5 →1, 2.8-3.5 →2, <2.8 →3),
    // INR (<1.7 →1, 1.7-2.3 →2, >2.3 →3), ascites and encephalopathy grade 0/1/2 (none/mild/severe) → 1/2/3;
    // total 5-15, class A 5-6, B 7-9, C 10-15
    if (![bilirubin, albumin, inr].every(Number.isFinite) || bilirubin < 0 || albumin < 0 || inr <= 0) throw new Error("Bilirubin and albumin must be >= 0, INR > 0");
    if (![ascites, encephalopathy].every((g) => [0, 1, 2].includes(g))) throw new Error("Ascites and encephalopathy grades must be 0, 1 or 2");
    const score = (bilirubin < 2 ? 1 : bilirubin <= 3 ? 2 : 3) + (albumin > 3.5 ? 1 : albumin >= 2.8 ? 2 : 3)
        + (inr < 1.7 ? 1 : inr <= 2.3 ? 2 : 3) + ascites + 1 + encephalopathy + 1;
    return { score, class: score <= 6 ? "A" : score <= 9 ? "B" : "C" };
}

function ckdEpi2021Egfr(creatinine, age, sex) {
    // CKD-EPI 2021 (race-free) eGFR, mL/min/1.73 m²: 142 × min(Scr/κ, 1)^α × max(Scr/κ, 1)^−1.200 × 0.9938^age × 1.012 [female];
    // κ = 0.7 female / 0.9 male, α = −0.241 female / −0.302 male; rounded to 1 dp
    if (![creatinine, age].every(Number.isFinite)) throw new Error("Creatinine and age must be finite numbers");
    if (creatinine <= 0 || age < 0) throw new Error("Creatinine must be > 0 and age >= 0");
    const female = isFemale(sex), k = female ? 0.7 : 0.9, a = female ? -0.241 : -0.302, r = creatinine / k;
    const egfr = 142 * Math.min(r, 1) ** a * Math.max(r, 1) ** -1.2 * 0.9938 ** age * (female ? 1.012 : 1);
    return Math.round(egfr * 10) / 10;
}

function fib4Index(age, ast, alt, platelets) {
    // FIB-4 = age (y) × AST (U/L) / (platelets (10^9/L) × √ALT (U/L)); rounded to 2 dp
    if (![age, ast, alt, platelets].every(Number.isFinite) || age < 0 || ast < 0 || alt <= 0 || platelets <= 0) throw new Error("Age and AST must be >= 0, ALT and platelets > 0");
    return Math.round((age * ast) / (platelets * Math.sqrt(alt)) * 100) / 100;
}

function apriScore(ast, platelets, astUln = 40) {
    // APRI = (AST / AST ULN) / platelets (10^9/L) × 100; rounded to 2 dp (> 1.0 suggests cirrhosis, < 0.5 rules out significant fibrosis)
    if (![ast, platelets, astUln].every(Number.isFinite) || ast < 0 || platelets <= 0 || astUln <= 0) throw new Error("AST must be >= 0, platelets and AST ULN > 0");
    return Math.round((ast / astUln) / platelets * 100 * 100) / 100;
}

function glucoseInfusionRate(dextrosePercent, rateMlPerHour, weightKg) {
    // GIR (mg/kg/min) = dextrose % × rate (mL/h) × 10 / (weight (kg) × 60); rounded to 2 dp
    if (![dextrosePercent, rateMlPerHour, weightKg].every(Number.isFinite)) throw new Error("Dextrose %, rate and weight must be finite numbers");
    if (dextrosePercent < 0 || rateMlPerHour < 0 || weightKg <= 0) throw new Error("Dextrose % and rate must be >= 0, weight > 0");
    return Math.round((dextrosePercent * rateMlPerHour * 10) / (weightKg * 60) * 100) / 100;
}

function absoluteNeutrophilCount(wbc, segsPercent, bandsPercent = 0) {
    // ANC (cells/µL) = WBC (cells/µL) × (segs % + bands %) / 100; < 500 = severe neutropenia
    if (![wbc, segsPercent, bandsPercent].every(Number.isFinite)) throw new Error("WBC, segs % and bands % must be finite numbers");
    if (wbc < 0 || segsPercent < 0 || bandsPercent < 0 || segsPercent + bandsPercent > 100) throw new Error("WBC and percentages must be >= 0, segs + bands <= 100");
    return Math.round(wbc * (segsPercent + bandsPercent) / 100);
}

function allowableBloodLoss(weightKg, initialHct, targetHct, ebvMlPerKg = 70) {
    // Maximum allowable blood loss (mL) = EBV × (Hct initial − Hct target) / Hct initial, EBV = weight × mL/kg (default 70); rounded to integer
    if (![weightKg, initialHct, targetHct, ebvMlPerKg].every(Number.isFinite)) throw new Error("Weight, Hct values and EBV must be finite numbers");
    if (weightKg <= 0 || initialHct <= 0 || targetHct < 0 || ebvMlPerKg <= 0 || targetHct > initialHct) throw new Error("Weight, initial Hct and EBV must be > 0, 0 <= target Hct <= initial Hct");
    return Math.round(weightKg * ebvMlPerKg * (initialHct - targetHct) / initialHct);
}

function correctedPhenytoin(measured, albumin, esrd = false) {
    // Sheiner-Tozer corrected total phenytoin (mg/L) = measured / (0.2 × albumin[g/dL] + 0.1), or 0.1 × albumin + 0.1 if CrCl < 10 / ESRD; 1 dp
    if (![measured, albumin].every(Number.isFinite)) throw new Error("Measured phenytoin and albumin must be finite numbers");
    if (measured < 0 || albumin <= 0) throw new Error("Measured phenytoin must be >= 0 and albumin > 0");
    return Math.round(measured / ((esrd ? 0.1 : 0.2) * albumin + 0.1) * 10) / 10;
}

function spo2ToPao2(spo2) {
    // Estimated PaO2 (mmHg) from SpO2 via Ellis 2002 inversion of the Severinghaus curve: a = 11700 / (1/S − 1), b = √(50³ + a²),
    // PaO2 = ∛(b + a) − ∛(b − a), S = SpO2/100; unreliable when SpO2 > 97%; 1 dp
    if (!(spo2 > 0 && spo2 < 100)) throw new Error("SpO2 must be in (0, 100)");
    const a = 11700 / (100 / spo2 - 1), b = Math.sqrt(50 ** 3 + a * a);
    return Math.round((Math.cbrt(b + a) - Math.cbrt(b - a)) * 10) / 10;
}

function reticulocyteProductionIndex(reticPercent, hct, normalHct = 45) {
    // RPI = corrected retic % / maturation time (Hct >= 36 → 1.0, 26–35 → 1.5, 16–25 → 2.0, < 16 → 2.5); < 2 suggests hypoproliferation; 2 dp
    if (![reticPercent, hct, normalHct].every(Number.isFinite)) throw new Error("Retic %, Hct and normal Hct must be finite numbers");
    if (reticPercent < 0 || hct < 0 || normalHct <= 0) throw new Error("Retic % and Hct must be >= 0, normal Hct > 0");
    const maturation = hct >= 36 ? 1.0 : hct >= 26 ? 1.5 : hct >= 16 ? 2.0 : 2.5;
    return Math.round(reticPercent * hct / normalHct / maturation * 100) / 100;
}
function creatinineClearance(age, weight, creatinine, sex) {
    if (creatinine <= 0) throw new Error("Creatinine must be > 0");
    const crcl = ((140 - age) * weight) / (72 * creatinine);
    const adjusted = sex === "female" ? crcl * 0.85 : crcl;
    return Math.round(adjusted * 10) / 10;
}

module.exports = { DISCLAIMER, meanArterialPressure, pfRatio, anionGap, correctedAnionGap, deltaRatio, wintersExpectedPco2, serumOsmolality, osmolalGap, correctedSodium, sfRatio, aaGradient, shockIndex, modifiedShockIndex, correctedCalcium, freeWaterDeficit, roxIndex, oxygenationIndex, idealBodyWeight, protectiveTidalVolume, tidalVolumePerKg, adjustedBodyWeight, drivingPressure, staticCompliance, dynamicCompliance, airwayResistance, respiratoryTimeConstant, mechanicalPower, ventilatoryRatio, deadSpaceFraction, arterialOxygenContent, oxygenDelivery, oxygenExtractionRatio, oxygenConsumption, fickCardiacOutput, bodySurfaceArea, bodyMassIndex, cardiacIndex, systemicVascularResistance, pulmonaryVascularResistance, cardiacPowerOutput, pulmonaryArteryPulsatilityIndex, rapidShallowBreathingIndex, bicarbonateDeficit, sodiumDeficit, parklandFluid, qtcBazett, qtcFridericia, fractionalExcretionSodium, fractionalExcretionUrea, fractionalExcretionPotassium, strongIonDifference, cerebralPerfusionPressure, meanPerfusionPressure, lactateClearance, urineOutputRate, pulsePressureVariation, strokeVolume, transpulmonaryPressure, oxygenSaturationIndex, pco2Gap, hendersonHasselbalchPh, alveolarOxygen, arterialAlveolarRatio, correctedMinuteVentilation, pulsePressure, electrolyteFreeWaterClearance, urineAnionGap, urineOsmolalGap, transtubularPotassiumGradient, serumAscitesAlbuminGradient, bunCreatinineRatio, maintenanceFluidRate, effectiveOsmolality, fluidOverloadPercent, pfpRatio, alkalosisExpectedPco2, adrogueMadiasSodiumChange, respiratoryAcidosisExpectedHco3, respiratoryAlkalosisExpectedHco3, qsofaScore, sirsCriteria, lightsCriteria, curb65Score, ardsBerlinSeverity, glasgowComaScale, kdigoAkiStage, sofaRespiratoryScore, sofaCoagulationScore, sofaLiverScore, sofaRenalScore, sofaCnsScore, sofaCardiovascularScore, norepinephrineEquivalentDose, sofaTotalScore, meldScore, meldNaScore, childPughScore, ckdEpi2021Egfr, fib4Index, apriScore, glucoseInfusionRate, absoluteNeutrophilCount, allowableBloodLoss, correctedPhenytoin, spo2ToPao2, reticulocyteProductionIndex, creatinineClearance };
