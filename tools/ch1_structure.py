"""Chapter 1 in the order and with the headings of a standard medical textbook (owner, Dec 2026: "the titles are bad … a real book is
not like this"). Joined topics are split: Stable Angina / Acute Coronary Syndromes, Acute Rheumatic Fever / Valvular Heart Disease,
Cardiomyopathies / Pericardial Disease. Run once from the original files (kept in git history)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from restructure import load, pick, write, check_used, T

ihd, hf, val, ie, arr, ht, mp, ao = (load(x) for x in ('ihd', 'heart-failure', 'valvular', 'endocarditis', 'arrhythmias', 'hypertension', 'myo-peri', 'aorta'))

write('angina', 'Causes · risk factors · investigation · drug treatment · revascularisation',
      '<p class="nblead"><b>Angina pectoris</b> is chest discomfort caused by <b>myocardial ischaemia</b>, the supply of too little oxygen to the '
      'heart muscle for its needs. It is almost always due to <b>atherosclerosis</b> of the coronary arteries. In <b>stable angina</b> (chronic '
      'coronary syndrome) a fixed plaque limits flow only on exertion, so the pain comes with effort and settles with rest. Ischaemic heart '
      'disease is the commonest cause of death in adults worldwide, and stable angina is often its first presentation.</p>',
      [pick(ihd, 'Causes of angina', 'Causes of myocardial ischaemia'),
       pick(ihd, 'Risk factors', 'Risk factors for coronary artery disease'),
       pick(ihd, 'Cardiac chest pain', 'Clinical features'),
       pick(ihd, 'Investigations in stable angina', 'Investigations'),
       pick(ihd, 'Severity of stable coronary disease', 'Classification of severity'),
       ('band', 'Management'),
       pick(ihd, 'Treatment of stable angina', 'Drug treatment'),
       pick(ihd, 'Nitrates', 'Nitrate therapy'),
       pick(ihd, 'Revascularisation: PCI and CABG', 'Coronary revascularisation'),
       ('band', 'Variant forms of angina'),
       pick(ihd, 'Vasospastic and microvascular angina', 'Vasospastic and microvascular angina')])

write('acs', 'Classification · diagnosis · reperfusion · secondary prevention · complications',
      '<p class="nblead">An <b>acute coronary syndrome</b> follows the <b>rupture or erosion of a coronary plaque</b>: a thrombus forms on it and '
      'suddenly reduces or stops the flow of blood. The syndromes are <b>unstable angina</b>, <b>non-ST-elevation myocardial infarction</b> '
      '(NSTEMI) and <b>ST-elevation myocardial infarction</b> (STEMI). Heart muscle begins to die within minutes of complete occlusion, so '
      'diagnosis and reperfusion are a race against time: every patient with acute chest pain needs an <b>ECG within 10 minutes</b>.</p>',
      [pick(ihd, 'Types of ischaemic heart disease', 'Classification of ischaemic heart disease'),
       pick(ihd, 'Silent ischaemia', 'Painless (silent) myocardial infarction'),
       ('band', 'Diagnosis'),
       pick(ihd, 'Definition of myocardial infarction', 'Universal definition of myocardial infarction'),
       pick(ihd, 'ECG in STEMI', 'Electrocardiography'),
       pick(ihd, 'Cardiac biomarkers', 'Cardiac biomarkers'),
       ('band', 'Management'),
       pick(ihd, 'Immediate management of every ACS', 'Initial management'),
       pick(ihd, 'STEMI: reperfusion', 'Reperfusion in STEMI'),
       pick(ihd, 'Fibrinolytic drugs and contraindications', 'Fibrinolytic therapy'),
       pick(ihd, 'NSTEMI and unstable angina', 'Management of NSTEMI and unstable angina'),
       pick(ihd, 'Secondary prevention after ACS', 'Secondary prevention'),
       ('band', 'Complications'),
       pick(ihd, 'Complications of myocardial infarction', 'Complications of myocardial infarction'),
       pick(ihd, 'Killip classification', 'Killip classification'),
       pick(ihd, 'Inferior and right ventricular infarction', 'Inferior and right ventricular infarction')])

write('heart-failure', 'Classification · causes · clinical features · acute and chronic management',
      hf['lead'],
      [pick(hf, 'Classification', 'Definition and classification'),
       pick(hf, 'Causes', 'Causes'),
       pick(hf, 'Precipitating factors', 'Precipitating factors'),
       pick(hf, 'Clinical features', 'Clinical features'),
       pick(hf, 'Investigations', 'Investigations'),
       pick(hf, 'Chest X-ray in pulmonary oedema (ABCDE)', 'Chest X-ray in pulmonary oedema'),
       ('band', 'Acute heart failure'),
       pick(hf, 'Acute heart failure (pulmonary oedema)', 'Management of acute pulmonary oedema'),
       pick(hf, 'Monitoring the response in acute heart failure', 'Monitoring the response to treatment'),
       ('band', 'Chronic heart failure'),
       pick(hf, 'General measures', 'General measures'),
       pick(hf, 'Drug treatment of HFrEF', 'Drug treatment of heart failure with reduced ejection fraction'),
       pick(hf, 'HFpEF', 'Heart failure with preserved ejection fraction'),
       pick(hf, 'Side effects of the main drugs', 'Adverse effects of heart failure drugs'),
       pick(hf, 'Digoxin toxicity', 'Digoxin toxicity'),
       ('band', 'Complications and prognosis'),
       pick(hf, 'Complications of heart failure', 'Complications'),
       pick(hf, 'Poor prognostic features', 'Poor prognostic features')])

write('rheumatic-fever', 'Pathogenesis · clinical features · Jones criteria · treatment · secondary prophylaxis',
      '<p class="nblead"><b>Acute rheumatic fever</b> is an immune reaction to a <b>group A streptococcal sore throat</b>: antibodies against the '
      'bacterium cross-react with the heart, joints, skin and brain (molecular mimicry). It affects children and young people, mostly between '
      '5 and 15 years, two to four weeks after the throat infection. Repeated attacks scar the valves and leave <b>rheumatic heart disease</b>, '
      'still the commonest cause of valve disease in young adults in Sudan.</p>',
      [pick(val, 'Clinical features', 'Clinical features'),
       pick(val, 'Revised Jones criteria (moderate and high-risk populations)', 'Diagnosis: revised Jones criteria'),
       pick(val, 'Management of acute rheumatic fever', 'Management'),
       pick(val, 'Secondary prophylaxis', 'Secondary prophylaxis')])

write('valvular', 'Clinical assessment · mitral and aortic valve disease · prosthetic valves',
      '<p class="nblead"><b>Valvular heart disease</b> is narrowing (<b>stenosis</b>) or leaking (<b>regurgitation</b>) of a heart valve. A stenosis '
      'puts a pressure load on the chamber behind the valve; a regurgitation puts a volume load on the chambers on both sides of it. In Sudan '
      'most valve disease in young adults is <b>rheumatic</b> (see 1.4), while in older patients degenerative calcific aortic stenosis is commoner. '
      'Valve lesions are the commonest station in the cardiovascular OSCE.</p>',
      [pick(val, 'Principles for the examination', 'Clinical assessment of valve disease'),
       pick(val, 'The four main lesions', 'Clinical features of the main valve lesions'),
       pick(val, 'Named murmurs and signs', 'Eponymous murmurs and signs'),
       pick(val, 'Dynamic manoeuvres', 'Effect of manoeuvres on murmurs'),
       ('band', 'Mitral valve disease'),
       pick(val, 'Mitral stenosis', 'Mitral stenosis'),
       pick(val, 'Treatment of mitral stenosis', 'Management of mitral stenosis'),
       pick(val, 'Mitral regurgitation', 'Mitral regurgitation'),
       pick(val, 'Mitral valve prolapse', 'Mitral valve prolapse'),
       ('band', 'Aortic valve disease'),
       pick(val, 'Aortic stenosis', 'Aortic stenosis'),
       pick(val, 'Aortic regurgitation', 'Aortic regurgitation'),
       ('band', 'Right-sided and prosthetic valves'),
       pick(val, 'Right-sided valve disease', 'Tricuspid and pulmonary valve disease'),
       pick(val, 'Prosthetic valves', 'Prosthetic heart valves')])

write('endocarditis', 'Organisms · clinical features · Duke criteria · antibiotics · surgery',
      ie['lead'],
      [pick(ie, 'Acute and subacute endocarditis', 'Classification'),
       pick(ie, 'Risk factors', 'Predisposing factors'),
       pick(ie, 'Organisms', 'Microbiology'),
       pick(ie, 'Clinical features', 'Clinical features'),
       pick(ie, 'Investigations', 'Investigations'),
       pick(ie, 'Duke criteria', 'Diagnosis: modified Duke criteria'),
       pick(ie, 'Culture-negative endocarditis', 'Culture-negative endocarditis'),
       ('band', 'Management'),
       pick(ie, 'Antibiotic treatment', 'Antibiotic treatment'),
       pick(ie, 'Monitoring the response', 'Monitoring the response to treatment'),
       pick(ie, 'Indications for surgery', 'Indications for surgery'),
       pick(ie, 'Prevention', 'Prophylaxis')])

write('arrhythmias', 'Rhythm strip · atrial fibrillation · SVT · ventricular arrhythmias · heart block',
      arr['lead'],
      [pick(arr, 'Reading the rhythm strip', 'Approach to the rhythm strip'),
       pick(arr, 'Adverse features', 'Adverse features'),
       ('band', 'Supraventricular arrhythmias'),
       pick(arr, 'Narrow-complex tachycardias', 'Narrow-complex tachycardias'),
       pick(arr, 'Supraventricular tachycardia', 'Supraventricular tachycardia'),
       pick(arr, 'Causes and types of atrial fibrillation', 'Atrial fibrillation: causes and classification'),
       pick(arr, 'Stroke prevention', 'Atrial fibrillation: prevention of stroke'),
       pick(arr, 'Rate and rhythm control', 'Atrial fibrillation: rate and rhythm control'),
       ('band', 'Ventricular arrhythmias'),
       pick(arr, 'Ventricular tachycardia', 'Ventricular tachycardia'),
       pick(arr, 'Torsades de pointes and long QT', 'Torsades de pointes and the long QT syndrome'),
       pick(arr, 'Cardiac arrest rhythms', 'Cardiac arrest rhythms'),
       ('band', 'Bradyarrhythmias'),
       pick(arr, 'Bradycardia and heart block', 'Sinus bradycardia and atrioventricular block'),
       ('band', 'Antiarrhythmic drugs'),
       pick(arr, 'Amiodarone', 'Amiodarone')])

write('hypertension', 'Diagnosis · secondary causes · drug treatment · hypertensive emergencies',
      ht['lead'],
      [pick(ht, 'Measurement and diagnosis', 'Definition and diagnosis'),
       pick(ht, 'Causes of secondary hypertension', 'Causes of secondary hypertension'),
       pick(ht, 'Assessment of organ damage and risk', 'Investigations and target-organ damage'),
       ('band', 'Management'),
       pick(ht, 'Who to treat and targets', 'Indications for treatment and targets'),
       pick(ht, 'Drug treatment steps (NICE)', 'Drug treatment (NICE)'),
       pick(ht, 'Choosing a drug for associated conditions', 'Choice of drug in associated conditions'),
       pick(ht, 'Side effects of antihypertensives', 'Adverse effects of antihypertensive drugs'),
       pick(ht, 'Hypertensive emergency and urgency', 'Hypertensive emergency and urgency'),
       pick(ht, 'Monitoring the response', 'Monitoring the response to treatment')])

write('cardiomyopathy', 'Dilated · hypertrophic · restrictive · myocarditis',
      '<p class="nblead">A <b>cardiomyopathy</b> is a disease of the heart muscle itself that is not explained by coronary disease, hypertension or '
      'valve disease. The three classic forms are <b>dilated</b> (a large weak ventricle), <b>hypertrophic</b> (a thick ventricle) and '
      '<b>restrictive</b> (a stiff ventricle). They present as heart failure, arrhythmia, or <b>sudden death</b> in a young person, and several '
      'forms are inherited, so the family must be examined too.</p>',
      [pick(mp, 'Types of cardiomyopathy', 'Classification'),
       pick(mp, 'Hypertrophic cardiomyopathy', 'Hypertrophic cardiomyopathy'),
       pick(mp, 'Dilated cardiomyopathy and its forms', 'Dilated cardiomyopathy'),
       pick(mp, 'Myocarditis', 'Myocarditis')])

write('pericardial', 'Acute pericarditis · effusion and tamponade · constrictive pericarditis',
      '<p class="nblead">The <b>pericardium</b> is the two-layered sac around the heart. Its diseases are <b>inflammation</b> (acute pericarditis), '
      '<b>fluid</b> that collects in the sac and may compress the heart (pericardial effusion and cardiac tamponade), and a <b>rigid scar</b> '
      'that prevents filling (constrictive pericarditis). In Sudan <b>tuberculosis</b> is an important cause of pericardial effusion and '
      'constriction.</p>',
      [pick(mp, 'Acute pericarditis', 'Acute pericarditis'),
       pick(mp, 'Treatment of acute pericarditis', 'Management of acute pericarditis'),
       pick(mp, 'Pericardial effusion and tamponade', 'Pericardial effusion and cardiac tamponade'),
       pick(mp, 'Constrictive pericarditis', 'Constrictive pericarditis')])

write('aorta', 'Aortic aneurysm · aortic dissection · Marfan syndrome',
      ao['lead'],
      [('band', 'Aortic aneurysm'),
       pick(ao, 'Abdominal and thoracic aneurysms', 'Types and clinical features'),
       pick(ao, 'Management of AAA', 'Management of abdominal aortic aneurysm'),
       pick(ao, 'Ruptured aneurysm', 'Ruptured abdominal aortic aneurysm'),
       ('band', 'Aortic dissection'),
       pick(ao, 'Causes and classification', 'Causes and classification'),
       pick(ao, 'Clinical features', 'Clinical features'),
       pick(ao, 'Investigations', 'Investigations'),
       pick(ao, 'Treatment', 'Management'),
       pick(ao, 'Marfan syndrome', 'Marfan syndrome')])

check_used()
for old in ('ihd', 'myo-peri'):
    (T / f'{old}.html').unlink()
print('chapter 1 restructured')
