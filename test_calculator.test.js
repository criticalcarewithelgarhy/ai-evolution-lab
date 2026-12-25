/**
 * Evolvable regression tests — agents may add, modify, or remove these.
 * The oracle (test_oracle.test.js) is the locked reference.
 */

const { meanArterialPressure, pfRatio, anionGap, correctedAnionGap, deltaRatio, wintersExpectedPco2, serumOsmolality, osmolalGap, correctedSodium, sfRatio, aaGradient, shockIndex, modifiedShockIndex, correctedCalcium, freeWaterDeficit, roxIndex, oxygenationIndex, idealBodyWeight, protectiveTidalVolume, tidalVolumePerKg, adjustedBodyWeight, drivingPressure, staticCompliance, dynamicCompliance, airwayResistance, respiratoryTimeConstant, mechanicalPower, ventilatoryRatio, deadSpaceFraction, arterialOxygenContent, oxygenDelivery, oxygenExtractionRatio, oxygenConsumption, fickCardiacOutput, bodySurfaceArea, bodyMassIndex, cardiacIndex, systemicVascularResistance, pulmonaryVascularResistance, cardiacPowerOutput, pulmonaryArteryPulsatilityIndex, rapidShallowBreathingIndex, bicarbonateDeficit, sodiumDeficit, parklandFluid, qtcBazett, qtcFridericia, fractionalExcretionSodium, fractionalExcretionUrea, fractionalExcretionPotassium, strongIonDifference, cerebralPerfusionPressure, meanPerfusionPressure, lactateClearance, urineOutputRate, pulsePressureVariation, strokeVolume, transpulmonaryPressure, oxygenSaturationIndex, pco2Gap, hendersonHasselbalchPh, alveolarOxygen, arterialAlveolarRatio, correctedMinuteVentilation, pulsePressure, electrolyteFreeWaterClearance, urineAnionGap, urineOsmolalGap, transtubularPotassiumGradient, serumAscitesAlbuminGradient, bunCreatinineRatio, maintenanceFluidRate, effectiveOsmolality, fluidOverloadPercent, pfpRatio, alkalosisExpectedPco2, adrogueMadiasSodiumChange, respiratoryAcidosisExpectedHco3, respiratoryAlkalosisExpectedHco3, qsofaScore, sirsCriteria, lightsCriteria, curb65Score, ardsBerlinSeverity, glasgowComaScale, kdigoAkiStage, sofaRespiratoryScore, sofaCoagulationScore, sofaLiverScore, sofaRenalScore, sofaCnsScore, sofaCardiovascularScore, sofaTotalScore, meldScore, meldNaScore, childPughScore, ckdEpi2021Egfr, fib4Index, apriScore, glucoseInfusionRate, absoluteNeutrophilCount, allowableBloodLoss, correctedPhenytoin, spo2ToPao2, reticulocyteProductionIndex, creatinineClearance, DISCLAIMER } =
    require("./calculator");

test("MAP typical", () => {
    expect(meanArterialPressure(120, 80)).toBe(93.3);
});

test("MAP hypotension", () => {
    expect(meanArterialPressure(90, 60)).toBe(70.0);
});

test("P/F normal", () => {
    expect(pfRatio(100, 1.0)).toBe(100.0);
});

test("P/F ARDS", () => {
    expect(pfRatio(60, 0.8)).toBe(75.0);
});

test("P/F bad FiO2", () => {
    expect(() => pfRatio(100, 0)).toThrow();
});

test("P/F rejects FiO2 given as a percentage", () => {
    // 100 / 40 = 2.5 was previously returned and would grade as severe ARDS
    expect(() => pfRatio(100, 40)).toThrow();
    expect(pfRatio(100, 0.4)).toBe(250.0);
});

test("anion gap normal", () => {
    expect(anionGap(140, 104, 24)).toBe(12.0);
});

test("anion gap elevated", () => {
    expect(anionGap(138, 98, 10)).toBe(30.0);
});

test("corrected anion gap low albumin", () => {
    // AG 12 + 2.5 × (4.0 − 2.0) = 17.0
    expect(correctedAnionGap(140, 104, 24, 2.0)).toBe(17.0);
});

test("corrected anion gap normal albumin", () => {
    expect(correctedAnionGap(140, 104, 24, 4.0)).toBe(12.0);
});

test("delta ratio pure HAGMA", () => {
    // AG 30, HCO3 10 → (30−12)/(24−10) = 1.29
    expect(deltaRatio(138, 98, 10)).toBe(1.29);
});

test("delta ratio bad HCO3", () => {
    expect(() => deltaRatio(140, 104, 24)).toThrow();
});

test("Winter's formula HCO3 10", () => {
    // 1.5 × 10 + 8 = 23 (21–25)
    expect(wintersExpectedPco2(10)).toEqual({ expected: 23.0, low: 21.0, high: 25.0 });
});

test("Winter's formula HCO3 15", () => {
    // 1.5 × 15 + 8 = 30.5 (28.5–32.5)
    expect(wintersExpectedPco2(15)).toEqual({ expected: 30.5, low: 28.5, high: 32.5 });
});

test("serum osmolality normal", () => {
    // 2×140 + 90/18 + 14/2.8 = 280 + 5 + 5 = 290
    expect(serumOsmolality(140, 90, 14)).toBe(290.0);
});

test("serum osmolality hyperglycemia", () => {
    // 2×130 + 540/18 + 28/2.8 = 260 + 30 + 10 = 300
    expect(serumOsmolality(130, 540, 28)).toBe(300.0);
});

test("osmolal gap normal", () => {
    // 296 − 290 = 6
    expect(osmolalGap(296, 140, 90, 14)).toBe(6.0);
});

test("osmolal gap toxic alcohol", () => {
    // 325 − 290 = 35
    expect(osmolalGap(325, 140, 90, 14)).toBe(35.0);
});

test("corrected sodium hyperglycemia", () => {
    // 130 + 1.6 × (600 − 100)/100 = 138
    expect(correctedSodium(130, 600)).toBe(138.0);
});

test("corrected sodium normoglycemia", () => {
    expect(correctedSodium(140, 100)).toBe(140.0);
});

test("S/F ratio moderate hypoxaemia", () => {
    // 94 / 0.4 = 235
    expect(sfRatio(94, 0.4)).toBe(235.0);
});

test("S/F ratio bad FiO2", () => {
    expect(() => sfRatio(94, 1.5)).toThrow();
});

test("A-a gradient room air", () => {
    // 0.21 × 713 − 40/0.8 − 90 = 9.73 → 9.7
    expect(aaGradient(90, 40, 0.21)).toBe(9.7);
});

test("A-a gradient FiO2 1.0", () => {
    // 713 − 50 − 100 = 563
    expect(aaGradient(100, 40, 1.0)).toBe(563.0);
});

test("shock index normal", () => {
    // 70 / 120 = 0.583 → 0.58
    expect(shockIndex(70, 120)).toBe(0.58);
});

test("shock index shock", () => {
    // 120 / 80 = 1.5
    expect(shockIndex(120, 80)).toBe(1.5);
});

test("modified shock index", () => {
    // 120 / 70 = 1.714 → 1.71; 80 / 93.3 = 0.857 → 0.86
    expect(modifiedShockIndex(120, 70)).toBe(1.71);
    expect(modifiedShockIndex(80, 93.3)).toBe(0.86);
});

test("modified shock index invalid input", () => {
    expect(() => modifiedShockIndex(100, 0)).toThrow();
    expect(() => modifiedShockIndex(-1, 70)).toThrow();
});

test("corrected calcium low albumin", () => {
    // 7.6 + 0.8 × (4.0 − 2.0) = 9.2
    expect(correctedCalcium(7.6, 2.0)).toBe(9.2);
});

test("corrected calcium normal albumin", () => {
    expect(correctedCalcium(9.5, 4.0)).toBe(9.5);
});

test("free water deficit male hypernatremia", () => {
    // 70 × 0.6 × (160/140 − 1) = 42 × 0.142857 = 6.0
    expect(freeWaterDeficit(160, 70, "male")).toBe(6.0);
});

test("free water deficit female hypernatremia", () => {
    // 60 × 0.5 × (154/140 − 1) = 30 × 0.1 = 3.0
    expect(freeWaterDeficit(154, 60, "female")).toBe(3.0);
});

test("ROX index favourable", () => {
    // (92 / 0.5) / 20 = 9.2
    expect(roxIndex(92, 0.5, 20)).toBe(9.2);
});

test("ROX index HFNC failure risk", () => {
    // (88 / 0.8) / 30 = 3.667 → 3.67
    expect(roxIndex(88, 0.8, 30)).toBe(3.67);
});

test("oxygenation index moderate", () => {
    // (0.6 × 100 × 15) / 60 = 15.0
    expect(oxygenationIndex(0.6, 15, 60)).toBe(15.0);
});

test("oxygenation index bad PaO2", () => {
    expect(() => oxygenationIndex(0.6, 15, 0)).toThrow();
});

test("ideal body weight male", () => {
    // 175 cm = 68.9 in → 50 + 2.3 × 8.9 = 70.46 → 70.5
    expect(idealBodyWeight(175, "male")).toBe(70.5);
});

test("ideal body weight female", () => {
    // 160 cm = 62.99 in → 45.5 + 2.3 × 2.99 = 52.38 → 52.4
    expect(idealBodyWeight(160, "female")).toBe(52.4);
});

test("ideal body weight rejects heights giving a non-positive weight", () => {
    // male 80 cm: 50 + 2.3 × (31.5 − 60) = −15.6 kg, previously returned (and gave a negative tidal volume)
    expect(() => idealBodyWeight(80, "male")).toThrow();
    expect(() => protectiveTidalVolume(80, "male")).toThrow();
    expect(idealBodyWeight(100, "male")).toBe(2.6);
});

test("protective tidal volume default 6 mL/kg", () => {
    // IBW 70.5 kg (175 cm male) × 6 = 423
    expect(protectiveTidalVolume(175, "male")).toBe(423);
});

test("protective tidal volume out-of-range mL/kg", () => {
    expect(() => protectiveTidalVolume(175, "male", 10)).toThrow();
});

test("tidal volume per kg PBW", () => {
    // IBW 70.5 kg (175 cm male); 500 / 70.5 = 7.09 → 7.1
    expect(tidalVolumePerKg(500, 175, "male")).toBe(7.1);
    // IBW 52.4 kg (160 cm female); 420 / 52.4 = 8.02 → 8.0
    expect(tidalVolumePerKg(420, 160, "female")).toBe(8.0);
});

test("tidal volume per kg bad Vt", () => {
    expect(() => tidalVolumePerKg(0, 175, "male")).toThrow();
});

test("adjusted body weight obese male", () => {
    // IBW 70.5 (175 cm male); 70.5 + 0.4 × (100 − 70.5) = 82.3
    expect(adjustedBodyWeight(175, "male", 100)).toBe(82.3);
});

test("adjusted body weight bad weight", () => {
    expect(() => adjustedBodyWeight(175, "male", 0)).toThrow();
});

test("driving pressure lung-protective", () => {
    // 24 − 10 = 14
    expect(drivingPressure(24, 10)).toBe(14.0);
});

test("driving pressure Pplat below PEEP", () => {
    expect(() => drivingPressure(5, 10)).toThrow();
});

test("static compliance ARDS", () => {
    // 420 / (24 − 10) = 30
    expect(staticCompliance(420, 24, 10)).toBe(30.0);
});

test("static compliance zero driving pressure", () => {
    expect(() => staticCompliance(420, 10, 10)).toThrow();
});

test("dynamic compliance bronchospasm", () => {
    // 450 / (40 − 10) = 15
    expect(dynamicCompliance(450, 40, 10)).toBe(15.0);
});

test("dynamic compliance Ppeak not above PEEP", () => {
    expect(() => dynamicCompliance(450, 10, 10)).toThrow();
});

test("airway resistance bronchospasm", () => {
    // (40 − 22) / 1.0 L/s = 18 cmH2O/L/s
    expect(airwayResistance(40, 22, 1.0)).toBe(18.0);
});

test("airway resistance bad inputs", () => {
    expect(() => airwayResistance(30, 20, 0)).toThrow();
    expect(() => airwayResistance(20, 25, 1)).toThrow();
});

test("respiratory time constant normal", () => {
    // Cstat = 0.5 L / 10 = 0.05 L/cmH2O; Raw = 10 / 1 = 10 → τ = 0.50 s
    expect(respiratoryTimeConstant(500, 30, 20, 10, 1.0)).toBe(0.5);
});

test("respiratory time constant obstructive and bad inputs", () => {
    // Cstat = 0.45 / 20 = 0.0225; Raw = 10 / 0.5 = 20 → τ = 0.45 s
    expect(respiratoryTimeConstant(450, 35, 25, 5, 0.5)).toBe(0.45);
    expect(() => respiratoryTimeConstant(500, 30, 20, 20, 1)).toThrow();
    expect(() => respiratoryTimeConstant(500, 30, 20, 10, 0)).toThrow();
});

test("mechanical power typical ARDS", () => {
    // 0.098 × 20 × 0.5 × (25 − 0.5 × (20 − 10)) = 0.98 × 20 = 19.6
    expect(mechanicalPower(20, 500, 25, 20, 10)).toBe(19.6);
});

test("mechanical power Ppeak below Pplat", () => {
    expect(() => mechanicalPower(20, 500, 18, 20, 10)).toThrow();
});

test("ventilatory ratio elevated dead space", () => {
    // (10000 × 60) / (70 × 100 × 37.5) = 600000 / 262500 = 2.2857 → 2.29
    expect(ventilatoryRatio(10000, 60, 70)).toBe(2.29);
});

test("ventilatory ratio bad PBW", () => {
    expect(() => ventilatoryRatio(10000, 60, 0)).toThrow();
});

test("dead space fraction ARDS", () => {
    // (50 − 20) / 50 = 0.6
    expect(deadSpaceFraction(50, 20)).toBe(0.6);
});

test("dead space fraction PECO2 above PaCO2", () => {
    expect(() => deadSpaceFraction(40, 45)).toThrow();
});

test("arterial O2 content normal", () => {
    // 1.34 × 15 × 0.98 + 0.003 × 100 = 19.698 + 0.3 = 19.998 → 20.0
    expect(arterialOxygenContent(15, 98, 100)).toBe(20.0);
});

test("arterial O2 content bad SaO2", () => {
    expect(() => arterialOxygenContent(15, 120, 100)).toThrow();
});

test("oxygen delivery normal", () => {
    // CaO2 19.998 × CO 5 × 10 = 999.9 → 1000
    expect(oxygenDelivery(15, 98, 100, 5)).toBe(1000);
});

test("oxygen delivery bad CO", () => {
    expect(() => oxygenDelivery(15, 98, 100, 0)).toThrow();
});

test("O2 extraction ratio septic shock", () => {
    // (98 − 49) / 98 = 0.5
    expect(oxygenExtractionRatio(98, 49)).toBe(0.5);
});

test("O2 extraction ratio SvO2 above SaO2", () => {
    expect(() => oxygenExtractionRatio(90, 95)).toThrow();
});

test("O2 consumption normal", () => {
    // 5 × 1.34 × 15 × (98 − 73)/100 × 10 = 251.25 → 251
    expect(oxygenConsumption(15, 98, 73, 5)).toBe(251);
});

test("O2 consumption SvO2 above SaO2", () => {
    expect(() => oxygenConsumption(15, 90, 95, 5)).toThrow();
});

test("BSA Mosteller 180 cm 80 kg", () => {
    // √(180 × 80 / 3600) = √4 = 2.0
    expect(bodySurfaceArea(180, 80)).toBe(2.0);
});

test("BSA Mosteller bad weight", () => {
    expect(() => bodySurfaceArea(170, 0)).toThrow();
});

test("cardiac index normal", () => {
    // BSA √(180 × 80 / 3600) = 2.0; CI = 5 / 2.0 = 2.5
    expect(cardiacIndex(5, 180, 80)).toBe(2.5);
});

test("cardiac index bad CO", () => {
    expect(() => cardiacIndex(0, 180, 80)).toThrow();
});

test("SVR normal", () => {
    // 80 × (93 − 8) / 5 = 1360
    expect(systemicVascularResistance(93, 8, 5)).toBe(1360);
});

test("SVR bad CO", () => {
    expect(() => systemicVascularResistance(65, 8, 0)).toThrow();
});

test("PVR pulmonary hypertension", () => {
    // 80 × (35 − 10) / 5 = 400
    expect(pulmonaryVascularResistance(35, 10, 5)).toBe(400);
});

test("PVR PAWP above mPAP", () => {
    expect(() => pulmonaryVascularResistance(15, 20, 5)).toThrow();
});

test("cardiac power output cardiogenic shock", () => {
    // 60 × 3 / 451 = 0.3991 → 0.4
    expect(cardiacPowerOutput(60, 3)).toBe(0.4);
});

test("cardiac power output bad CO", () => {
    expect(() => cardiacPowerOutput(90, 0)).toThrow();
});

test("PAPi normal and RV failure", () => {
    // (25 − 10) / 5 = 3.0; (30 − 20) / 15 = 0.667 → 0.67
    expect(pulmonaryArteryPulsatilityIndex(25, 10, 5)).toBe(3);
    expect(pulmonaryArteryPulsatilityIndex(30, 20, 15)).toBe(0.67);
});

test("PAPi invalid input", () => {
    expect(() => pulmonaryArteryPulsatilityIndex(25, 10, 0)).toThrow();
    expect(() => pulmonaryArteryPulsatilityIndex(10, 25, 5)).toThrow();
});

test("RSBI weaning failure risk", () => {
    // 30 / 0.25 = 120
    expect(rapidShallowBreathingIndex(30, 250)).toBe(120);
});

test("RSBI bad Vt", () => {
    expect(() => rapidShallowBreathingIndex(20, 0)).toThrow();
});

test("bicarbonate deficit severe acidosis", () => {
    // 0.5 × 70 × (24 − 10) = 490
    expect(bicarbonateDeficit(70, 10)).toBe(490);
});

test("bicarbonate deficit bad weight", () => {
    expect(() => bicarbonateDeficit(0, 10)).toThrow();
});

test("sodium deficit male hyponatraemia", () => {
    // 70 × 0.6 × (130 − 120) = 420
    expect(sodiumDeficit(120, 70, "male")).toBe(420);
});

test("sodium deficit Na above target", () => {
    expect(() => sodiumDeficit(135, 70, "male")).toThrow();
});

test("Parkland formula 70 kg 40% TBSA", () => {
    // 4 × 70 × 40 = 11200 mL; first 8 h = 5600
    expect(parklandFluid(70, 40)).toEqual({ total: 11200, first8h: 5600 });
});

test("Parkland formula bad TBSA", () => {
    expect(() => parklandFluid(70, 120)).toThrow();
});

test("QTc Bazett HR 100", () => {
    // RR 0.6 s; 400 / √0.6 = 516.4 → 516
    expect(qtcBazett(400, 100)).toBe(516);
});

test("QTc Bazett bad HR", () => {
    expect(() => qtcBazett(400, 0)).toThrow();
});

test("QTc Fridericia HR 100", () => {
    // RR 0.6 s; 400 / ∛0.6 = 474.3 → 474
    expect(qtcFridericia(400, 100)).toBe(474);
});

test("QTc Fridericia bad HR", () => {
    expect(() => qtcFridericia(400, -5)).toThrow();
});

test("FENa prerenal", () => {
    // (20 × 2) / (140 × 100) × 100 = 0.2857 → 0.29
    expect(fractionalExcretionSodium(20, 2, 140, 100)).toBe(0.29);
});

test("FENa bad UCr", () => {
    expect(() => fractionalExcretionSodium(20, 2, 140, 0)).toThrow();
});

test("FEUrea prerenal on diuretics", () => {
    // (300 × 2) / (40 × 100) × 100 = 15
    expect(fractionalExcretionUrea(300, 2, 40, 100)).toBe(15);
});

test("FEUrea bad PUrea", () => {
    expect(() => fractionalExcretionUrea(300, 2, 0, 100)).toThrow();
});

test("SIDa hyperchloraemic acidosis", () => {
    // (140 + 4) − (115 + 2) = 27
    expect(strongIonDifference(140, 4, 115, 2)).toBe(27.0);
});

test("SIDa negative ion", () => {
    expect(() => strongIonDifference(140, -1, 104)).toThrow();
});

test("CPP intracranial hypertension", () => {
    // 85 − 25 = 60
    expect(cerebralPerfusionPressure(85, 25)).toBe(60.0);
});

test("CPP ICP above MAP", () => {
    expect(() => cerebralPerfusionPressure(50, 60)).toThrow();
});

test("lactate clearance sepsis resuscitation", () => {
    // (4.0 − 2.5) / 4.0 × 100 = 37.5
    expect(lactateClearance(4.0, 2.5)).toBe(37.5);
});

test("lactate clearance bad initial", () => {
    expect(() => lactateClearance(0, 2)).toThrow();
});

test("urine output oliguria", () => {
    // 210 / (70 × 6) = 0.5
    expect(urineOutputRate(210, 70, 6)).toBe(0.5);
});

test("urine output bad hours", () => {
    expect(() => urineOutputRate(210, 70, 0)).toThrow();
});

test("PPV fluid responsive", () => {
    // (55 − 45) / 50 × 100 = 20
    expect(pulsePressureVariation(55, 45)).toBe(20.0);
});

test("PPV max below min", () => {
    expect(() => pulsePressureVariation(40, 45)).toThrow();
});

test("stroke volume normal", () => {
    // 5.0 × 1000 / 70 = 71.43 → 71.4
    expect(strokeVolume(5.0, 70)).toBe(71.4);
});

test("stroke volume bad HR", () => {
    expect(() => strokeVolume(5.0, 0)).toThrow();
});

test("transpulmonary pressure end-inspiratory", () => {
    // Pplat 28 − Pes 12.5 = 15.5 cmH2O
    expect(transpulmonaryPressure(28, 12.5)).toBe(15.5);
});

test("transpulmonary pressure bad input", () => {
    expect(() => transpulmonaryPressure(28, NaN)).toThrow();
});

test("oxygen saturation index moderate", () => {
    // (0.6 × 100 × 15) / 90 = 10.0
    expect(oxygenSaturationIndex(0.6, 15, 90)).toBe(10.0);
});

test("oxygen saturation index bad SpO2", () => {
    expect(() => oxygenSaturationIndex(0.6, 15, 0)).toThrow();
});

test("PCO2 gap low-flow state", () => {
    // 52 − 43.5 = 8.5 mmHg
    expect(pco2Gap(52, 43.5)).toBe(8.5);
});

test("PCO2 gap negative input", () => {
    expect(() => pco2Gap(-1, 40)).toThrow();
});

test("Henderson-Hasselbalch pH normal", () => {
    // 6.1 + log10(24 / 1.2) = 7.401 → 7.40
    expect(hendersonHasselbalchPh(24, 40)).toBe(7.4);
});

test("Henderson-Hasselbalch pH metabolic acidosis", () => {
    // 6.1 + log10(12 / 0.9) = 7.225 → 7.22
    expect(hendersonHasselbalchPh(12, 30)).toBe(7.22);
    expect(() => hendersonHasselbalchPh(24, 0)).toThrow();
});

test("alveolar oxygen room air", () => {
    // 0.21 × 713 − 40 / 0.8 = 149.73 − 50 = 99.73 → 99.7
    expect(alveolarOxygen(0.21, 40)).toBe(99.7);
});

test("alveolar oxygen bad FiO2", () => {
    expect(() => alveolarOxygen(0, 40)).toThrow();
});

test("a/A ratio room air", () => {
    // PAO2 = 0.21 × 713 − 40 / 0.8 = 99.7; 90 / 99.7 = 0.903 → 0.90
    expect(arterialAlveolarRatio(90, 0.21, 40)).toBe(0.9);
});

test("a/A ratio shunt on FiO2 1.0", () => {
    // PAO2 = 713 − 50 = 663; 200 / 663 = 0.302 → 0.30
    expect(arterialAlveolarRatio(200, 1.0, 40)).toBe(0.3);
    expect(() => arterialAlveolarRatio(-1, 0.21, 40)).toThrow();
});

test("mean perfusion pressure septic shock", () => {
    // 65 − 12.5 = 52.5 mmHg
    expect(meanPerfusionPressure(65, 12.5)).toBe(52.5);
});

test("mean perfusion pressure negative input", () => {
    expect(() => meanPerfusionPressure(65, -1)).toThrow();
});

test("corrected minute ventilation hypercapnia", () => {
    // 12 × 50 / 40 = 15.0 L/min
    expect(correctedMinuteVentilation(12, 50)).toBe(15.0);
    expect(correctedMinuteVentilation(8, 35)).toBe(7.0);
});

test("corrected minute ventilation negative input", () => {
    expect(() => correctedMinuteVentilation(-1, 40)).toThrow();
    expect(() => correctedMinuteVentilation(8, -1)).toThrow();
});

test("body mass index normal", () => {
    // 70 / 1.75² = 22.86 → 22.9
    expect(bodyMassIndex(175, 70)).toBe(22.9);
});

test("body mass index bad height", () => {
    expect(() => bodyMassIndex(0, 70)).toThrow();
});

test("pulse pressure normal and narrow", () => {
    // 120 − 80 = 40; 90 − 75 = 15 mmHg
    expect(pulsePressure(120, 80)).toBe(40);
    expect(pulsePressure(90, 75)).toBe(15);
});

test("pulse pressure invalid input", () => {
    expect(() => pulsePressure(80, 120)).toThrow();
    expect(() => pulsePressure(120, -1)).toThrow();
});

test("Fick cardiac output normal", () => {
    // 250 / (1.34 × 15 × 25/100 × 10) = 250 / 50.25 = 4.975 → 4.98 L/min
    expect(fickCardiacOutput(250, 15, 98, 73)).toBe(4.98);
});

test("Fick cardiac output invalid input", () => {
    expect(() => fickCardiacOutput(250, 15, 70, 70)).toThrow();
    expect(() => fickCardiacOutput(0, 15, 98, 73)).toThrow();
});

test("electrolyte-free water clearance", () => {
    // 2 × (1 − (50 + 30) / 160) = 2 × 0.5 = 1.0 L
    expect(electrolyteFreeWaterClearance(2, 50, 30, 160)).toBe(1.0);
});

test("electrolyte-free water clearance invalid input", () => {
    expect(() => electrolyteFreeWaterClearance(2, 50, 30, 0)).toThrow();
    expect(() => electrolyteFreeWaterClearance(-1, 50, 30, 140)).toThrow();
});

test("urine anion gap", () => {
    // 40 + 30 − 90 = −20 mEq/L (GI bicarbonate loss pattern)
    expect(urineAnionGap(40, 30, 90)).toBe(-20.0);
});

test("urine anion gap invalid input", () => {
    expect(() => urineAnionGap(-1, 30, 90)).toThrow();
    expect(() => urineAnionGap(40, 30, -5)).toThrow();
});

test("urine osmolal gap", () => {
    // 400 − (2 × (40 + 30) + 280/2.8 + 0/18) = 400 − 240 = 160 mOsm/kg
    expect(urineOsmolalGap(400, 40, 30, 280)).toBe(160.0);
});

test("urine osmolal gap invalid input", () => {
    expect(() => urineOsmolalGap(-1, 40, 30, 280)).toThrow();
    expect(() => urineOsmolalGap(400, 40, 30, 280, -5)).toThrow();
});

test("transtubular potassium gradient", () => {
    // (40 / 4) / (600 / 300) = 10 / 2 = 5.0
    expect(transtubularPotassiumGradient(40, 4, 600, 300)).toBe(5.0);
});

test("transtubular potassium gradient invalid input", () => {
    expect(() => transtubularPotassiumGradient(40, 0, 600, 300)).toThrow();
    expect(() => transtubularPotassiumGradient(-1, 4, 600, 300)).toThrow();
});

test("fractional excretion potassium", () => {
    // (40 × 1.0) / (4 × 100) × 100 = 10%
    expect(fractionalExcretionPotassium(40, 1.0, 4, 100)).toBe(10);
});

test("fractional excretion potassium invalid input", () => {
    expect(() => fractionalExcretionPotassium(40, 1.0, 0, 100)).toThrow();
    expect(() => fractionalExcretionPotassium(-1, 1.0, 4, 100)).toThrow();
});

test("serum-ascites albumin gradient", () => {
    // 3.5 − 1.2 = 2.3 g/dL (portal hypertension)
    expect(serumAscitesAlbuminGradient(3.5, 1.2)).toBe(2.3);
});

test("serum-ascites albumin gradient invalid input", () => {
    expect(() => serumAscitesAlbuminGradient(-1, 1.2)).toThrow();
    expect(() => serumAscitesAlbuminGradient(3.5, -0.1)).toThrow();
});

test("BUN:creatinine ratio", () => {
    // 40 / 1.5 = 26.67 → 26.7 (prerenal pattern)
    expect(bunCreatinineRatio(40, 1.5)).toBe(26.7);
});

test("BUN:creatinine ratio invalid input", () => {
    expect(() => bunCreatinineRatio(20, 0)).toThrow();
    expect(() => bunCreatinineRatio(-1, 1.0)).toThrow();
});

test("maintenance fluid rate 4-2-1", () => {
    // 70 kg → 40 + 20 + 50 = 110 mL/h; 8 kg → 32; 15 kg → 50
    expect(maintenanceFluidRate(70)).toBe(110);
    expect(maintenanceFluidRate(8)).toBe(32);
    expect(maintenanceFluidRate(15)).toBe(50);
});

test("maintenance fluid rate invalid weight", () => {
    expect(() => maintenanceFluidRate(0)).toThrow();
});

test("effective osmolality typical", () => {
    // 2×140 + 180/18 = 290; 2×150 + 900/18 = 350
    expect(effectiveOsmolality(140, 180)).toBe(290);
    expect(effectiveOsmolality(150, 900)).toBe(350);
});

test("effective osmolality invalid input", () => {
    expect(() => effectiveOsmolality(-1, 100)).toThrow();
    expect(() => effectiveOsmolality(140, -5)).toThrow();
});

test("fluid overload percent typical", () => {
    // (10 − 3) / 70 × 100 = 10.0; (2 − 4) / 80 × 100 = −2.5
    expect(fluidOverloadPercent(10, 3, 70)).toBe(10);
    expect(fluidOverloadPercent(2, 4, 80)).toBe(-2.5);
});

test("fluid overload percent invalid input", () => {
    expect(() => fluidOverloadPercent(5, 2, 0)).toThrow();
    expect(() => fluidOverloadPercent(-1, 2, 70)).toThrow();
});

test("P/FP ratio typical", () => {
    // 80 × 10 / (0.5 × 10) = 160; 90 × 10 / (0.6 × 15) = 100
    expect(pfpRatio(80, 0.5, 10)).toBe(160);
    expect(pfpRatio(90, 0.6, 15)).toBe(100);
});

test("P/FP ratio invalid input", () => {
    expect(() => pfpRatio(80, 0, 10)).toThrow();
    expect(() => pfpRatio(80, 0.5, 0)).toThrow();
    expect(() => pfpRatio(-1, 0.5, 10)).toThrow();
});

test("alkalosis expected PaCO2 typical", () => {
    // 0.7 × 34 + 21 = 44.8; 0.7 × 40 + 21 = 49
    expect(alkalosisExpectedPco2(34)).toBe(44.8);
    expect(alkalosisExpectedPco2(40)).toBe(49);
});

test("alkalosis expected PaCO2 invalid input", () => {
    expect(() => alkalosisExpectedPco2(0)).toThrow();
    expect(() => alkalosisExpectedPco2(-5)).toThrow();
});

test("Adrogue-Madias sodium change typical", () => {
    // 3% saline in 70 kg male, Na 120: (513 − 120) / (42 + 1) = 9.14 → 9.1
    expect(adrogueMadiasSodiumChange(120, 513, 70, "male")).toBe(9.1);
    // D5W in 60 kg female, Na 160: (0 − 160) / (30 + 1) = −5.16 → −5.2; with K 20 in 0.45% saline: (77 + 20 − 160) / 31 = −2.03 → −2
    expect(adrogueMadiasSodiumChange(160, 0, 60, "female")).toBe(-5.2);
    expect(adrogueMadiasSodiumChange(160, 77, 60, "female", 20)).toBe(-2);
});

test("Adrogue-Madias sodium change invalid input", () => {
    expect(() => adrogueMadiasSodiumChange(120, 513, 0, "male")).toThrow();
    expect(() => adrogueMadiasSodiumChange(-1, 513, 70, "male")).toThrow();
    expect(() => adrogueMadiasSodiumChange(120, 154, 70, "male", -5)).toThrow();
});

test("Respiratory acidosis expected HCO3", () => {
    // PaCO2 60 acute: 24 + 0.1 × 20 = 26; chronic: 24 + 0.35 × 20 = 31
    expect(respiratoryAcidosisExpectedHco3(60)).toBe(26);
    expect(respiratoryAcidosisExpectedHco3(60, true)).toBe(31);
    // PaCO2 75 chronic: 24 + 0.35 × 35 = 36.25 → 36.3
    expect(respiratoryAcidosisExpectedHco3(75, true)).toBe(36.3);
});

test("Respiratory acidosis expected HCO3 invalid input", () => {
    expect(() => respiratoryAcidosisExpectedHco3(0)).toThrow();
    expect(() => respiratoryAcidosisExpectedHco3(-10, true)).toThrow();
});

test("Respiratory alkalosis expected HCO3", () => {
    // PaCO2 30 acute: 24 − 0.2 × 10 = 22; chronic: 24 − 0.4 × 10 = 20
    expect(respiratoryAlkalosisExpectedHco3(30)).toBe(22);
    expect(respiratoryAlkalosisExpectedHco3(30, true)).toBe(20);
    // PaCO2 25 chronic: 24 − 0.4 × 15 = 18
    expect(respiratoryAlkalosisExpectedHco3(25, true)).toBe(18);
});

test("Respiratory alkalosis expected HCO3 invalid input", () => {
    expect(() => respiratoryAlkalosisExpectedHco3(0)).toThrow();
    expect(() => respiratoryAlkalosisExpectedHco3(-5, true)).toThrow();
});

test("qSOFA score", () => {
    expect(qsofaScore(16, 120, 15)).toBe(0);
    // RR 22 and SBP 100 meet thresholds exactly → 2
    expect(qsofaScore(22, 100, 15)).toBe(2);
    expect(qsofaScore(30, 85, 13)).toBe(3);
});

test("qSOFA score invalid input", () => {
    expect(() => qsofaScore(-1, 120, 15)).toThrow();
    expect(() => qsofaScore(20, 120, 2)).toThrow();
    expect(() => qsofaScore(20, 120, 16)).toThrow();
});

test("SIRS criteria", () => {
    expect(sirsCriteria(37, 80, 16, 8)).toBe(0);
    // thresholds are strict: 38 °C, HR 90, RR 20, WBC 12 → 0
    expect(sirsCriteria(38, 90, 20, 12)).toBe(0);
    // RR normal but PaCO2 28 counts; temp 35.5, HR 110, WBC 3 → 4
    expect(sirsCriteria(35.5, 110, 18, 3, 28)).toBe(4);
});

test("SIRS criteria invalid input", () => {
    expect(() => sirsCriteria(37, -1, 16, 8)).toThrow();
    expect(() => sirsCriteria(37, 80, 16, -2)).toThrow();
});

test("Light's criteria", () => {
    // protein 2/7 = 0.29, LDH 100/200 = 0.5, 100 < 148 → transudate
    expect(lightsCriteria(2, 7, 100, 200)).toBe(false);
    // protein 4/7 = 0.57 > 0.5 → exudate
    expect(lightsCriteria(4, 7, 100, 200)).toBe(true);
    // pleural LDH 150 > 2/3 × 222 = 148 → exudate
    expect(lightsCriteria(2, 7, 150, 300)).toBe(true);
});

test("Light's criteria invalid input", () => {
    expect(() => lightsCriteria(2, 0, 100, 200)).toThrow();
    expect(() => lightsCriteria(-1, 7, 100, 200)).toThrow();
});

test("CURB-65 score", () => {
    // alert, BUN 15, RR 18, BP 120/80, age 40 → 0
    expect(curb65Score(false, 15, 18, 120, 80, 40)).toBe(0);
    // confused, BUN 25, RR 32, BP 85/55, age 70 → 5
    expect(curb65Score(true, 25, 32, 85, 55, 70)).toBe(5);
    // only DBP 60 and age 65 → 2
    expect(curb65Score(false, 19, 29, 120, 60, 65)).toBe(2);
});

test("CURB-65 invalid input", () => {
    expect(() => curb65Score(false, -1, 18, 120, 80, 40)).toThrow();
    expect(() => curb65Score(false, 15, 18, 120, 80, -5)).toThrow();
});

test("Berlin ARDS severity", () => {
    expect(ardsBerlinSeverity(350)).toBe("none");
    expect(ardsBerlinSeverity(300)).toBe("mild");
    expect(ardsBerlinSeverity(150)).toBe("moderate");
    expect(ardsBerlinSeverity(100)).toBe("severe");
});

test("Berlin ARDS severity invalid input", () => {
    expect(() => ardsBerlinSeverity(-1)).toThrow();
});

test("Glasgow Coma Scale", () => {
    expect(glasgowComaScale(4, 5, 6)).toBe(15);
    expect(glasgowComaScale(1, 1, 1)).toBe(3);
    expect(glasgowComaScale(2, 2, 4)).toBe(8);
});

test("Glasgow Coma Scale invalid input", () => {
    expect(() => glasgowComaScale(5, 5, 6)).toThrow();
    expect(() => glasgowComaScale(4, 0, 6)).toThrow();
    expect(() => glasgowComaScale(4, 5, 2.5)).toThrow();
});

test("KDIGO AKI stage", () => {
    expect(kdigoAkiStage(1.0, 1.1)).toBe(0);
    expect(kdigoAkiStage(1.0, 1.3)).toBe(1);
    expect(kdigoAkiStage(1.0, 2.0)).toBe(2);
    expect(kdigoAkiStage(1.0, 3.0)).toBe(3);
    expect(kdigoAkiStage(2.0, 4.2)).toBe(3);
});

test("KDIGO AKI stage exact thresholds despite float error", () => {
    // 1.4 − 1.1 = 0.2999… and 3.3 / 1.1 = 2.9999… in binary floating point
    expect(kdigoAkiStage(1.1, 1.4)).toBe(1);
    expect(kdigoAkiStage(1.1, 3.3)).toBe(3);
    expect(kdigoAkiStage(1.1, 1.39)).toBe(0);
});

test("KDIGO AKI stage invalid input", () => {
    expect(() => kdigoAkiStage(0, 1.0)).toThrow();
    expect(() => kdigoAkiStage(1.0, -1)).toThrow();
});

test("bedside scores reject missing values instead of scoring them as normal", () => {
    // e.g. ardsBerlinSeverity(NaN) was "none", kdigoAkiStage(1.0, undefined) was 0, a missing qSOFA RR scored 0
    const cases = [[qsofaScore, [16, 120, 15]], [sirsCriteria, [37, 80, 16, 8]], [curb65Score, [false, 15, 18, 120, 80, 40], 1], [ardsBerlinSeverity, [350]], [kdigoAkiStage, [1.0, 1.1]]];
    for (const [score, args, first = 0] of cases) {
        expect(() => score(...args)).not.toThrow();
        for (let i = first; i < args.length; i++) {
            for (const missing of [undefined, null, NaN]) expect(() => score(...args.with(i, missing))).toThrow();
        }
    }
    expect(() => sirsCriteria(37, 80, 16, 8, NaN)).toThrow();
});

test("SOFA respiratory score", () => {
    expect(sofaRespiratoryScore(450)).toBe(0);
    expect(sofaRespiratoryScore(350)).toBe(1);
    expect(sofaRespiratoryScore(250)).toBe(2);
    expect(sofaRespiratoryScore(150, true)).toBe(3);
    expect(sofaRespiratoryScore(80, true)).toBe(4);
    expect(sofaRespiratoryScore(80, false)).toBe(2);
});

test("SOFA respiratory score invalid input", () => {
    expect(() => sofaRespiratoryScore(-1)).toThrow();
});

test("SOFA coagulation score", () => {
    expect(sofaCoagulationScore(200)).toBe(0);
    expect(sofaCoagulationScore(150)).toBe(0);
    expect(sofaCoagulationScore(120)).toBe(1);
    expect(sofaCoagulationScore(75)).toBe(2);
    expect(sofaCoagulationScore(30)).toBe(3);
    expect(sofaCoagulationScore(10)).toBe(4);
});

test("SOFA coagulation score invalid input", () => {
    expect(() => sofaCoagulationScore(-1)).toThrow();
});

test("SOFA liver score bands", () => {
    expect(sofaLiverScore(0.8)).toBe(0);
    expect(sofaLiverScore(1.2)).toBe(1);
    expect(sofaLiverScore(1.9)).toBe(1);
    expect(sofaLiverScore(2.0)).toBe(2);
    expect(sofaLiverScore(5.9)).toBe(2);
    expect(sofaLiverScore(6.0)).toBe(3);
    expect(sofaLiverScore(12)).toBe(4);
});

test("SOFA liver score invalid input", () => {
    expect(() => sofaLiverScore(-0.1)).toThrow();
});

test("SOFA renal score thresholds", () => {
    expect(sofaRenalScore(1.1)).toBe(0);
    expect(sofaRenalScore(1.2)).toBe(1);
    expect(sofaRenalScore(2.0)).toBe(2);
    expect(sofaRenalScore(3.5)).toBe(3);
    expect(sofaRenalScore(5.0)).toBe(4);
    expect(sofaRenalScore(1.0, 450)).toBe(3);
    expect(sofaRenalScore(1.0, 150)).toBe(4);
    expect(sofaRenalScore(3.6, 800)).toBe(3);
});

test("SOFA renal score invalid input", () => {
    expect(() => sofaRenalScore(-0.1)).toThrow();
    expect(() => sofaRenalScore(1.0, -1)).toThrow();
});

test("SOFA CNS score thresholds", () => {
    expect(sofaCnsScore(15)).toBe(0);
    expect(sofaCnsScore(13)).toBe(1);
    expect(sofaCnsScore(12)).toBe(2);
    expect(sofaCnsScore(10)).toBe(2);
    expect(sofaCnsScore(9)).toBe(3);
    expect(sofaCnsScore(6)).toBe(3);
    expect(sofaCnsScore(5)).toBe(4);
    expect(sofaCnsScore(3)).toBe(4);
});

test("SOFA CNS score invalid input", () => {
    expect(() => sofaCnsScore(2)).toThrow();
    expect(() => sofaCnsScore(16)).toThrow();
    expect(() => sofaCnsScore(12.5)).toThrow();
});

test("SOFA cardiovascular score thresholds", () => {
    expect(sofaCardiovascularScore(75)).toBe(0);
    expect(sofaCardiovascularScore(65)).toBe(1);
    expect(sofaCardiovascularScore(65, { dopamine: 5 })).toBe(2);
    expect(sofaCardiovascularScore(80, { dobutamine: 3 })).toBe(2);
    expect(sofaCardiovascularScore(65, { dopamine: 6 })).toBe(3);
    expect(sofaCardiovascularScore(65, { norepinephrine: 0.1 })).toBe(3);
    expect(sofaCardiovascularScore(65, { dopamine: 16 })).toBe(4);
    expect(sofaCardiovascularScore(65, { epinephrine: 0.2 })).toBe(4);
});

test("SOFA cardiovascular score invalid input", () => {
    expect(() => sofaCardiovascularScore(-1)).toThrow();
    expect(() => sofaCardiovascularScore(65, { norepinephrine: -0.1 })).toThrow();
});

test("SOFA subscores reject missing values instead of scoring them as normal", () => {
    // undefined and NaN previously passed the < 0 checks and scored 0
    for (const missing of [undefined, null, NaN]) {
        for (const score of [sofaRespiratoryScore, sofaCoagulationScore, sofaLiverScore, sofaRenalScore, sofaCardiovascularScore]) {
            expect(() => score(missing)).toThrow();
        }
    }
    expect(() => sofaRenalScore(1.0, NaN)).toThrow();
    expect(() => sofaCardiovascularScore(75, { norepinephrine: NaN })).toThrow();
});

test("SOFA total score sums subscores", () => {
    expect(sofaTotalScore({ respiratory: 0, coagulation: 0, liver: 0, cardiovascular: 0, cns: 0, renal: 0 })).toBe(0);
    expect(sofaTotalScore({ respiratory: 2, coagulation: 1, liver: 0, cardiovascular: 3, cns: 1, renal: 2 })).toBe(9);
    expect(sofaTotalScore({ respiratory: 4, coagulation: 4, liver: 4, cardiovascular: 4, cns: 4, renal: 4 })).toBe(24);
});

test("SOFA total score invalid input", () => {
    expect(() => sofaTotalScore({ respiratory: 5, coagulation: 0, liver: 0, cardiovascular: 0, cns: 0, renal: 0 })).toThrow();
    expect(() => sofaTotalScore({ respiratory: 1, coagulation: 0, liver: 0, cardiovascular: 0, cns: 0 })).toThrow();
});

test("MELD score typical and floors/caps", () => {
    expect(meldScore(1, 1, 1)).toBe(6);
    expect(meldScore(0.5, 0.9, 0.7)).toBe(6);
    // 3.78 ln2 + 11.2 ln1.5 + 9.57 ln1.8 + 6.43 = 19.2 → 19
    expect(meldScore(2, 1.5, 1.8)).toBe(19);
    expect(meldScore(1, 1, 6)).toBe(meldScore(1, 1, 4));
    expect(meldScore(1, 1, 1, true)).toBe(meldScore(1, 1, 4));
});

test("MELD score invalid input", () => {
    expect(() => meldScore(0, 1, 1)).toThrow();
    expect(() => meldScore(1, -1, 1)).toThrow();
});

test("MELD-Na typical and sodium bounds", () => {
    // MELD(i) 19.2; 19.2 + 1.32×7 − 0.033×19.2×7 = 24.0 → 24
    expect(meldNaScore(2, 1.5, 1.8, 130)).toBe(24);
    expect(meldNaScore(2, 1.5, 1.8, 120)).toBe(meldNaScore(2, 1.5, 1.8, 125));
    expect(meldNaScore(2, 1.5, 1.8, 145)).toBe(19);
    // MELD(i) <= 11 → no sodium adjustment
    expect(meldNaScore(1, 1, 1, 125)).toBe(6);
});

test("MELD-Na invalid input", () => {
    expect(() => meldNaScore(1, 1, 1, 0)).toThrow();
    expect(() => meldNaScore(0, 1, 1, 135)).toThrow();
});

test("MELD and MELD-Na capped at 40", () => {
    // uncapped: 3.78 ln30 + 11.2 ln5 + 9.57 ln4 + 6.43 = 50.6; low Na then lowered MELD-Na (46 at Na 125 vs 51 at 137)
    expect(meldScore(30, 5, 4)).toBe(40);
    expect(meldNaScore(30, 5, 4, 137)).toBe(40);
    expect(meldNaScore(30, 5, 4, 125)).toBe(40);
});

test("Child-Pugh score and class", () => {
    expect(childPughScore(1, 4, 1.1, 0, 0)).toEqual({ score: 5, class: "A" });
    // bili 2.5 →2, alb 3.0 →2, INR 1.8 →2, mild ascites →2, no HE →1 = 9 → B
    expect(childPughScore(2.5, 3.0, 1.8, 1, 0)).toEqual({ score: 9, class: "B" });
    expect(childPughScore(4, 2.5, 2.5, 2, 2)).toEqual({ score: 15, class: "C" });
});

test("Child-Pugh invalid input", () => {
    expect(() => childPughScore(1, 4, 0, 0, 0)).toThrow();
    expect(() => childPughScore(1, 4, 1, 3, 0)).toThrow();
});

test("Light's criteria and Child-Pugh reject missing values", () => {
    // a missing pleural LDH read as a transudate, null bilirubin scored 1 (normal) and undefined bilirubin scored 3
    for (const [score, args, n] of [[lightsCriteria, [2, 7, 100, 200, 222], 5], [childPughScore, [1, 4, 1.1, 0, 0], 3]]) {
        for (let i = 0; i < n; i++) {
            // an undefined LDH ULN (index 4) legitimately falls back to its default
            for (const missing of i === 4 ? [null, NaN] : [undefined, null, NaN]) expect(() => score(...args.with(i, missing))).toThrow();
        }
    }
});

test("CKD-EPI 2021 eGFR male and female", () => {
    // male 50y Cr 1.0: 142 × (1/0.9)^−1.2 × 0.9938^50 ≈ 91.7
    expect(ckdEpi2021Egfr(1.0, 50, "male")).toBe(91.7);
    // female 60y Cr 0.6: 142 × (0.6/0.7)^−0.241 × 0.9938^60 × 1.012 ≈ 102.7
    expect(ckdEpi2021Egfr(0.6, 60, "female")).toBe(102.7);
});

test("CKD-EPI 2021 eGFR invalid input", () => {
    expect(() => ckdEpi2021Egfr(0, 50, "male")).toThrow();
    expect(() => ckdEpi2021Egfr(1, -1, "female")).toThrow();
});

test("FIB-4 index typical values", () => {
    // 50 × 40 / (200 × √25) = 2.0
    expect(fib4Index(50, 40, 25, 200)).toBe(2);
    // 60 × 90 / (100 × √36) = 9.0
    expect(fib4Index(60, 90, 36, 100)).toBe(9);
});

test("FIB-4 index invalid input", () => {
    expect(() => fib4Index(50, 40, 0, 200)).toThrow();
    expect(() => fib4Index(50, 40, 25, 0)).toThrow();
});

test("APRI typical values", () => {
    // (80 / 40) / 200 × 100 = 1.0
    expect(apriScore(80, 200)).toBe(1);
    // (60 / 30) / 400 × 100 = 0.5 with custom ULN
    expect(apriScore(60, 400, 30)).toBe(0.5);
});

test("APRI invalid input", () => {
    expect(() => apriScore(-1, 200)).toThrow();
    expect(() => apriScore(40, 0)).toThrow();
    expect(() => apriScore(40, 200, 0)).toThrow();
});

test("GIR typical values", () => {
    // D10 at 42 mL/h, 7 kg: 10 × 42 × 10 / (7 × 60) = 10
    expect(glucoseInfusionRate(10, 42, 7)).toBe(10);
    // D5 at 100 mL/h, 70 kg: 5000 / 4200 = 1.19
    expect(glucoseInfusionRate(5, 100, 70)).toBe(1.19);
});

test("GIR invalid input", () => {
    expect(() => glucoseInfusionRate(-1, 50, 70)).toThrow();
    expect(() => glucoseInfusionRate(10, -1, 70)).toThrow();
    expect(() => glucoseInfusionRate(10, 50, 0)).toThrow();
});

test("ANC with bands", () => {
    // 4000 × (40 + 10) / 100 = 2000; default bands 0: 4000 × 40 / 100 = 1600
    expect(absoluteNeutrophilCount(4000, 40, 10)).toBe(2000);
    expect(absoluteNeutrophilCount(4000, 40)).toBe(1600);
});

test("ANC invalid input", () => {
    expect(() => absoluteNeutrophilCount(-1, 40)).toThrow();
    expect(() => absoluteNeutrophilCount(4000, 90, 20)).toThrow();
});

test("ABL typical values", () => {
    // 70 kg × 70 mL/kg = 4900 mL; Hct 40 → 30: 4900 × 10 / 40 = 1225; EBV 65: 4550 × 0.25 = 1137.5 → 1138
    expect(allowableBloodLoss(70, 40, 30)).toBe(1225);
    expect(allowableBloodLoss(70, 40, 30, 65)).toBe(1138);
});

test("ABL invalid input", () => {
    expect(() => allowableBloodLoss(0, 40, 30)).toThrow();
    expect(() => allowableBloodLoss(70, 30, 40)).toThrow();
});

test("corrected phenytoin typical", () => {
    // 10 / (0.2 × 2.0 + 0.1) = 20.0; ESRD: 10 / (0.1 × 2.0 + 0.1) = 33.3
    expect(correctedPhenytoin(10, 2.0)).toBe(20.0);
    expect(correctedPhenytoin(10, 2.0, true)).toBe(33.3);
});

test("corrected phenytoin invalid input", () => {
    expect(() => correctedPhenytoin(10, 0)).toThrow();
    expect(() => correctedPhenytoin(-1, 3.5)).toThrow();
});

test("SpO2 to PaO2 Severinghaus-Ellis", () => {
    // SpO2 90% ≈ 58.7 mmHg, 80% ≈ 44.3, 95% ≈ 75.7
    expect(spo2ToPao2(90)).toBe(58.7);
    expect(spo2ToPao2(80)).toBe(44.3);
    expect(spo2ToPao2(95)).toBe(75.7);
});

test("SpO2 to PaO2 invalid input", () => {
    expect(() => spo2ToPao2(100)).toThrow();
    expect(() => spo2ToPao2(0)).toThrow();
});

test("Reticulocyte production index", () => {
    // 3% × 30/45 = 2.0 / 1.5 = 1.33; 2% × 40/45 = 1.78 / 1.0; 10% × 15/45 = 3.33 / 2.5 = 1.33
    expect(reticulocyteProductionIndex(3, 30)).toBe(1.33);
    expect(reticulocyteProductionIndex(2, 40)).toBe(1.78);
    expect(reticulocyteProductionIndex(10, 15)).toBe(1.33);
    expect(reticulocyteProductionIndex(6, 20)).toBe(1.33);
});

test("Reticulocyte production index invalid input", () => {
    expect(() => reticulocyteProductionIndex(-1, 30)).toThrow();
    expect(() => reticulocyteProductionIndex(3, 30, 0)).toThrow();
});

test("CrCl male", () => {
    // 50yo, 70kg, Cr 1.0 → (90×70)/72 = 87.5
    expect(creatinineClearance(50, 70, 1.0, "male")).toBe(87.5);
});

test("CrCl female", () => {
    // 87.5 × 0.85 = 74.375 → 74.4
    expect(creatinineClearance(50, 70, 1.0, "female")).toBe(74.4);
});

test("CrCl bad creatinine", () => {
    expect(() => creatinineClearance(50, 70, 0, "male")).toThrow();
});

test("disclaimer present", () => {
    expect(DISCLAIMER).toContain("NOT FOR CLINICAL USE");
});
