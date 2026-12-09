import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from mk import S, card

card('poisoning', 'Poisoning is a common medical emergency; locally the important poisons are <b>organophosphates</b>, <b>hair dye (paraphenylenediamine)</b>, <b>paracetamol</b>, snake bite and scorpion stings. Treatment is resuscitation first, then decontamination and specific antidotes.', [
 S('General approach to the poisoned patient', ['<b>ABC</b>, glucose, GCS; history of what, how much and when; examine for a toxidrome',
   '<b>Activated charcoal 50 g</b> within <b>1 hour</b> if the airway is safe (not for iron, lithium, alcohols, acids, alkalis, hydrocarbons)',
   'Paracetamol and salicylate levels in every overdose; ECG (QRS and QT); psychiatric assessment after recovery']),
 S('Toxidromes', ['<b>Cholinergic</b> (organophosphates): pinpoint pupils, secretions, bradycardia, fasciculation', '<b>Anticholinergic</b> (antihistamines, tricyclics): hot, dry, flushed, dilated pupils, urinary retention, delirium',
   '<b>Opioid</b>: pinpoint pupils, slow breathing, coma; <b>naloxone</b>', '<b>Sympathomimetic</b> (amphetamines): agitation, sweating, dilated pupils, tachycardia']),
 S('Organophosphate poisoning', ['Inhibits acetylcholinesterase: muscarinic (DUMBELS: diarrhoea, urination, miosis, bronchorrhoea and bradycardia, emesis, lacrimation, salivation), nicotinic (fasciculation, weakness, paralysis), CNS',
   'Decontaminate (remove clothes, wash skin) with gloves', '<b>Atropine 1.8–3 mg IV</b>, <b>doubling every 5 minutes</b> until atropinised, then an infusion of 10–20% of the total dose per hour',
   'Pralidoxime (oxime) early, especially with nicotinic features', 'Intermediate syndrome (1–4 days): proximal and respiratory weakness; watch the neck flexion and breathing'],
   tr=['End-points of atropinisation: <b>clear chest</b>, heart rate over 80/min, systolic BP over 80 mmHg, dry axillae, pupils no longer pinpoint; tachycardia is not a reason to stop', 'Pupil size is not a target']),
 S('Hair dye (paraphenylenediamine) poisoning', ['Rapid <b>swelling of the face, tongue and neck</b> (airway obstruction), chocolate-brown urine from <b>rhabdomyolysis</b>, acute kidney injury, myocarditis',
   'Secure the airway early (<b>tracheostomy</b> may be needed), steroids and antihistamines for oedema, IV fluids, dialysis for AKI'],
   tr=['Sodium bicarbonate to alkalinise the urine is used locally; there is no specific antidote']),
 S('Paracetamol poisoning', ['Toxic metabolite NAPQI; liver failure at 3–4 days; early symptoms are few', 'Level at <b>4 hours or later</b> plotted on the nomogram (treatment line 100 mg/L at 4 hours)',
   '<b>N-acetylcysteine</b> (21-hour regimen) if above the line, staggered overdose, unknown time, or more than 150 mg/kg; most effective within <b>8 hours</b>',
   '<b>King\'s College criteria</b> for transplant: pH under 7.3 after fluids, or INR over 6.5 with creatinine over 3.4 mg/dL and grade 3–4 encephalopathy'],
   tr=['NAC reactions (rash, wheeze) are not allergic: stop, give antihistamine, restart slower']),
 S('Other common poisons and antidotes', ['Opioids: <b>naloxone</b> · Benzodiazepines: flumazenil (rarely; seizure risk) · Warfarin: vitamin K · Heparin: protamine',
   'β-blockers: glucagon · Digoxin: digoxin-specific antibody · Iron: desferrioxamine · Methanol and ethylene glycol: <b>fomepizole</b> or ethanol, dialysis',
   'Tricyclics: <b>sodium bicarbonate</b> for wide QRS · Salicylates: urine alkalinisation, dialysis · Carbon monoxide: <b>100% oxygen</b>, saturation readings are falsely normal']),
 S('Snake bite', ['Local swelling, <b>bleeding</b> (gums, wounds: viper), neurotoxicity (ptosis, paralysis: cobra, mamba)', '<b>20-minute whole blood clotting test (20WBCT)</b>: blood still liquid at 20 minutes = coagulopathy',
   'Immobilise the limb; no tourniquet, cutting or sucking', '<b>Antivenom</b> for systemic envenoming (coagulopathy, neurotoxicity, shock, AKI) or rapidly spreading swelling; adrenaline ready; repeat 20WBCT every 6 hours'],
   tr=['Antivenom is not given for a bite without signs of envenoming']),
 S('Scorpion sting', ['Severe local pain; autonomic storm in children: sweating, vomiting, hypertension, pulmonary oedema, myocarditis', 'Local anaesthetic for pain; <b>prazosin</b> for autonomic storm; antivenom where available']),
])

card('shock-sepsis', '<b>Shock</b> is acute circulatory failure with inadequate tissue perfusion; <b>sepsis</b> is life-threatening organ dysfunction caused by a dysregulated response to infection; <b>anaphylaxis</b> is a severe, life-threatening hypersensitivity reaction.', [
 S('Types of shock', ['<b>Hypovolaemic</b> (bleeding, diarrhoea): cold, low JVP', '<b>Cardiogenic</b> (MI): cold, high JVP, pulmonary oedema',
   '<b>Distributive</b> (sepsis, anaphylaxis, neurogenic): warm peripheries early, low JVP', '<b>Obstructive</b> (tension pneumothorax, tamponade, massive PE): high JVP']),
 S('General management of shock', ['Oxygen, large IV access, <b>fluid bolus</b> (crystalloid 500 mL over 15 minutes in adults, reassess)', 'Targets: <b>MAP 65 mmHg or more</b>, urine over 0.5 mL/kg/hour, lactate falling, capillary refill under 3 seconds',
   'Vasopressor: <b>noradrenaline</b>; inotrope for cardiogenic shock (dobutamine); treat the cause']),
 S('Sepsis: definitions and recognition', ['<b>Sepsis-3</b>: infection with organ dysfunction (rise in SOFA score of 2 or more)', '<b>Septic shock</b>: vasopressors needed for MAP 65 mmHg and <b>lactate over 2 mmol/L</b> despite fluids',
   'Screening: <b>qSOFA</b> (respiratory rate 22 or more, altered mentation, systolic 100 or less) or NEWS2'],
   tr=['SIRS criteria are no longer used to define sepsis']),
 S('Initial management of sepsis (SSC 2021)', ['Within <b>1 hour</b>: blood cultures before antibiotics, <b>broad-spectrum IV antibiotics</b>, measure lactate, <b>30 mL/kg crystalloid</b> for hypotension or lactate 4 or more, vasopressors for MAP under 65',
   'Source control (drain abscesses, remove infected lines)', 'Empirical antibiotics by source: pneumonia (see 2.2), urinary, abdominal (with anaerobic cover), meningitis, unknown source (piperacillin–tazobactam or a carbapenem)'],
   tr=['Locally ceftriaxone with metronidazole is the usual empirical choice for unknown or abdominal sources']),
 S('Monitoring the response in sepsis', ['First signs: <b>rising BP, falling heart rate</b>, better mental state, <b>urine output over 0.5 mL/kg/hour</b>', 'Lactate rechecked within 2–4 hours; aim to normalise',
   '<b>De-escalate</b> antibiotics with culture results; usual course 5–7 days', 'Failure: rising lactate, more vasopressor, new organ failure: look for an undrained source, resistant organism, fungal infection']),
 S('Anaphylaxis (Resuscitation Council UK 2021)', ['Sudden airway, breathing or circulation problems, usually with skin or mucosal changes, after a trigger (drugs, foods, stings)',
   '<b>IM adrenaline 0.5 mg</b> (0.5 mL of 1 mg/mL) into the anterolateral thigh; repeat after <b>5 minutes</b> if no improvement', 'Lie flat (legs raised), oxygen, IV fluid bolus',
   'Refractory (two IM doses without response): <b>adrenaline infusion</b> with expert help', 'Mast cell <b>tryptase</b> at once and at 1–2 hours; observe 6–12 hours; adrenaline auto-injector and allergy referral'],
   tr=['Antihistamines and steroids are not first-line treatment', 'IV bolus adrenaline is for cardiac arrest or experts only']),
])
print('ch10 done')

import ch2_11_split
ch2_11_split.run(10)
