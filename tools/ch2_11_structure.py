"""Chapters 2–11 in the order and with the headings of a standard medical textbook (owner, 9 Dec 2026: "yes do that", after chapter 1).
Joined topics are split into one disease per topic, or kept under a standard group heading (Diseases of the Pleura, Haematological
Malignancies, Crystal Arthritis …); sections follow Definition → Causes → Clinical features → Investigations → Management → Complications.
Run once from the files of commit 95155a2 (kept in git history). Writes topic files and content/ch2_11_plan.json (new topic list)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
import restructure
from restructure import load, pick, write, check_used, split_at, sec, T
restructure.REV = '95155a2'

PLAN = {}   # chapter no -> [(id, title, short, sub)]
def W(ch, tid, title, short, sub, lead, items):
    PLAN.setdefault(ch, []).append((tid, title, short, sub))
    write(tid, sub, lead, items)
def L(t): return f'<p class="nblead">{t}</p>'

# ---------------- Chapter 2: Respiratory Medicine ----------------
aw, pn, pl, pe, ild, lc, rf = (load(x) for x in ('airways', 'pneumonia', 'pleura', 'pe', 'ild', 'lung-cancer', 'resp-failure'))
W(2, 'asthma', 'Asthma', 'Asthma', 'Definition · diagnosis · control · stepwise treatment · acute severe asthma', L(
  '<b>Asthma</b> is a chronic inflammatory disease of the airways in which the bronchi are <b>over-reactive</b> to many triggers, so they '
  'narrow in episodes that <b>reverse</b> spontaneously or with treatment. It causes wheeze, breathlessness, chest tightness and cough, '
  'typically at night and early in the morning. Most patients are controlled by a regular inhaled corticosteroid, and most deaths from '
  'asthma follow an acute attack whose severity was underestimated.'),
  [pick(aw, 'Definition and triggers', 'Definition and triggers'),
   pick(aw, 'Clinical features and diagnosis', 'Clinical features and diagnosis'),
   pick(aw, 'Obstructive and restrictive lung disease', 'Spirometry: obstructive and restrictive patterns'),
   ('band', 'Management'),
   pick(aw, 'Assessment of asthma control', 'Assessment of asthma control'),
   pick(aw, 'Stepwise treatment of asthma in adults (GINA 2024)', 'Stepwise treatment (GINA 2024)'),
   ('band', 'Acute severe asthma'),
   pick(aw, 'Severity of acute asthma (BTS/SIGN)', 'Severity of acute asthma (BTS/SIGN)'),
   pick(aw, 'Management of acute asthma', 'Management of acute asthma')])
W(2, 'copd', 'Chronic Obstructive Pulmonary Disease', 'COPD', 'Definition · risk factors · investigations · stable treatment · exacerbations', L(
  '<b>Chronic obstructive pulmonary disease (COPD)</b> is persistent, usually progressive airflow limitation caused by long exposure to '
  'noxious particles, above all <b>tobacco smoke</b> and smoke from cooking fuels. The airways become inflamed and narrowed (chronic '
  'bronchitis) and the alveoli are destroyed (emphysema). It causes chronic cough, sputum and breathlessness, it is diagnosed by '
  '<b>spirometry</b>, and acute exacerbations are a common reason for admission and death.'),
  [pick(aw, 'Definition and risk factors', 'Definition and risk factors'),
   pick(aw, 'Chronic bronchitis and emphysema', 'Pathology and clinical types'),
   pick(aw, 'Investigations', 'Investigations'),
   ('band', 'Management'),
   pick(aw, 'Drug treatment of stable COPD (GOLD 2025)', 'Drug treatment of stable COPD (GOLD 2025)'),
   pick(aw, 'Non-drug treatment and long-term oxygen', 'Non-drug treatment and long-term oxygen'),
   pick(aw, 'Acute exacerbation of COPD', 'Acute exacerbation of COPD'),
   pick(aw, 'Asthma and COPD compared', 'Asthma and COPD compared')])
W(2, 'pneumonia', 'Pneumonia', 'Pneumonia', 'Classification · organisms · CURB-65 · antibiotics · complications', L(
  '<b>Pneumonia</b> is an acute infection of the lung parenchyma with new shadowing on the chest X-ray; without the radiological change the '
  'diagnosis is a lower respiratory tract infection. It is one of the commonest reasons for admission and a leading cause of death from '
  'infection. Treatment depends on where it was acquired (community or hospital) and on its <b>severity</b>, which decides where the patient '
  'is treated and which antibiotic is given.'),
  [pick(pn, 'Classification and organisms', 'Classification and organisms'),
   pick(pn, 'Clinical features', 'Clinical features'),
   pick(pn, 'Special features of the organisms', 'Special features of the organisms'),
   pick(pn, 'Investigations', 'Investigations'),
   ('band', 'Management'),
   pick(pn, 'Severity assessment: CURB-65', 'Severity assessment (CURB-65)'),
   pick(pn, 'Treatment of community-acquired pneumonia (NICE 2019, BTS)', 'Treatment of community-acquired pneumonia (NICE 2019, BTS)'),
   pick(pn, 'Hospital-acquired and aspiration pneumonia', 'Hospital-acquired and aspiration pneumonia'),
   pick(pn, 'Complications of pneumonia', 'Complications')])
W(2, 'bronchiectasis', 'Bronchiectasis and Lung Abscess', 'Bronchiectasis', 'Causes · clinical features · CT diagnosis · treatment · lung abscess', L(
  '<b>Suppurative lung disease</b> follows infection that destroys lung tissue. In <b>bronchiectasis</b> the bronchi are permanently dilated '
  'and clear mucus poorly, so chronic purulent sputum and repeated infections follow; in a <b>lung abscess</b> a localised area of lung '
  'necrotises into a cavity of pus. In Sudan tuberculosis is a common cause of both, and a cavity in a smoker must always raise the '
  'question of cancer.'),
  split_at(pn, 'Bronchiectasis', 'Bronchiectasis: definition and causes',
           [('<p><b>Clinical features:</b>', 'Clinical features of bronchiectasis'),
            ('<table class="nbtab"><colgroup><col style="width:26%"><col></colgroup>\n<tr><th>Investigation</th>', 'Investigations'),
            ('<h4>Treatment of bronchiectasis</h4>', 'Treatment of bronchiectasis')])
  + [pick(pn, 'Lung abscess', 'Lung abscess')])
W(2, 'ild', 'Interstitial Lung Disease', 'ILD', 'Causes · idiopathic pulmonary fibrosis · occupational and drug-induced disease', L(
  '<b>Interstitial lung disease (ILD)</b> is a group of disorders that inflame and scar the lung interstitium, the thin tissue between the '
  'alveoli and the capillaries. The scar makes the lungs small and stiff and thickens the barrier to gas exchange, so the patient has '
  'progressive breathlessness, a dry cough, a <b>restrictive</b> pattern on spirometry and a low gas transfer. The cause is found from the '
  'history (occupation, drugs, birds, joint disease) and the pattern on high-resolution CT.'),
  [pick(ild, 'Causes of interstitial lung disease', 'Causes'),
   pick(ild, 'Idiopathic pulmonary fibrosis', 'Idiopathic pulmonary fibrosis'),
   pick(ild, 'Occupational lung disease and hypersensitivity pneumonitis', 'Occupational lung disease and hypersensitivity pneumonitis'),
   pick(ild, 'Drug-induced lung disease', 'Drug-induced lung disease')])
W(2, 'sarcoidosis', 'Sarcoidosis', 'Sarcoidosis', 'Clinical features · investigations · treatment', L(
  '<b>Sarcoidosis</b> is a multisystem disease of unknown cause in which <b>non-caseating granulomas</b> form in many organs, most often the '
  'lungs and the hilar lymph nodes, and also the skin, eyes, heart and nervous system. It mainly affects young adults. Many patients '
  'recover without treatment; corticosteroids are needed when vital organs are involved or the lungs are progressively damaged.'),
  [pick(ild, 'Definition and clinical features', 'Definition and clinical features'),
   pick(ild, 'Investigations', 'Investigations'),
   pick(ild, 'Treatment of sarcoidosis', 'Treatment')])
W(2, 'pe', 'Pulmonary Embolism', 'PE', "Virchow's triad · clinical features · Wells score · imaging · anticoagulation", L(
  '<b>Pulmonary embolism (PE)</b> is the blockage of the pulmonary arteries by thrombus, almost always from a <b>deep vein thrombosis</b> '
  '(DVT) of the leg or pelvis; together they form venous thromboembolism. PE is easy to miss because its features are non-specific, and a '
  'missed PE can kill within hours, so diagnosis follows a fixed pathway of clinical probability, D-dimer and imaging.'),
  [pick(pe, "Risk factors (Virchow's triad)", "Risk factors (Virchow's triad)"),
   pick(pe, 'Clinical features', 'Clinical features'),
   ('band', 'Diagnosis'),
   pick(pe, 'Initial investigations', 'Initial investigations'),
   pick(pe, 'Diagnostic pathway (ESC 2019, NICE)', 'Diagnostic pathway (ESC 2019, NICE)'),
   ('band', 'Management'),
   pick(pe, 'Risk stratification and management', 'Risk stratification and management'),
   pick(pe, 'Anticoagulation', 'Anticoagulation')])
W(2, 'pulm-htn', 'Pulmonary Hypertension', 'Pulmonary hypertension', 'Definition · classification · clinical features · treatment', L(
  '<b>Pulmonary hypertension</b> is a raised pressure in the pulmonary arteries caused by heart, lung, thromboembolic or primary vascular '
  'disease. It strains the right ventricle and ends in right heart failure (<b>cor pulmonale</b>). Treatment is mainly that of the cause, '
  'with specific vasodilator drugs for pulmonary arterial hypertension.'),
  [pick(pe, 'Definition and classification (ESC/ERS 2022)', 'Definition and classification (ESC/ERS 2022)'),
   pick(pe, 'Clinical features and investigations', 'Clinical features and investigations'),
   pick(pe, 'Treatment', 'Treatment')])
W(2, 'pleura', 'Diseases of the Pleura', 'Pleura', "Chest signs · pleural effusion · Light's criteria · pneumothorax · mesothelioma", pl['lead'],
  [pick(pl, 'Chest signs of the common lung lesions', 'Chest signs of the common lung lesions'),
   ('band', 'Pleural effusion'),
   pick(pl, 'Causes of pleural effusion', 'Causes of pleural effusion'),
   pick(pl, 'Investigations', 'Investigations'),
   pick(pl, "Transudate or exudate: Light's criteria", "Transudate or exudate (Light's criteria)"),
   pick(pl, 'Pleural fluid findings and their meaning', 'Pleural fluid findings'),
   pick(pl, 'Management of pleural effusion', 'Management of pleural effusion'),
   ('band', 'Pneumothorax'),
   pick(pl, 'Types and causes', 'Types and causes of pneumothorax'),
   pick(pl, 'Diagnosis', 'Diagnosis of pneumothorax'),
   pick(pl, 'Management (BTS 2023)', 'Management of pneumothorax (BTS 2023)'),
   ('band', 'Pleural tumours'),
   pick(pl, 'Mesothelioma', 'Mesothelioma')])
W(2, 'lung-cancer', 'Lung Cancer', 'Lung cancer', 'Risk factors · types · clinical features · staging · treatment', lc['lead'],
  [pick(lc, 'Risk factors', 'Risk factors'), pick(lc, 'Histological types', 'Histological types'),
   pick(lc, 'Clinical features', 'Clinical features'), pick(lc, 'Paraneoplastic syndromes', 'Paraneoplastic syndromes'),
   pick(lc, 'Investigations', 'Investigations'), ('band', 'Management'),
   pick(lc, 'Treatment of non-small cell lung cancer', 'Treatment of non-small cell lung cancer'),
   pick(lc, 'Treatment of small cell lung cancer', 'Treatment of small cell lung cancer'),
   pick(lc, 'Solitary pulmonary nodule and screening', 'Solitary pulmonary nodule and screening')])
W(2, 'resp-failure', 'Respiratory Failure', 'Respiratory failure', 'Types · blood gases · oxygen · ventilation · ARDS · sleep apnoea', rf['lead'],
  [pick(rf, 'Types and causes', 'Types and causes'),
   pick(rf, 'Interpreting the arterial blood gas', 'Interpreting the arterial blood gas'),
   ('band', 'Management'),
   pick(rf, 'Oxygen therapy (BTS 2017)', 'Oxygen therapy (BTS 2017)'),
   pick(rf, 'Non-invasive ventilation', 'Non-invasive ventilation'),
   pick(rf, 'Indications for intubation and mechanical ventilation', 'Indications for intubation and mechanical ventilation'),
   ('band', 'Related disorders'),
   pick(rf, 'Acute respiratory distress syndrome', 'Acute respiratory distress syndrome'),
   pick(rf, 'Obstructive sleep apnoea', 'Obstructive sleep apnoea')])

# ---------------- Chapter 3: Endocrinology & Diabetes ----------------
dm, de, th, pit, ad, ca = (load(x) for x in ('diabetes', 'dm-emergencies', 'thyroid', 'pituitary', 'adrenal', 'calcium'))
W(3, 'diabetes', 'Diabetes Mellitus', 'Diabetes', 'Classification · diagnosis · targets · drugs · insulin · chronic complications', dm['lead'],
  [pick(dm, 'Classification', 'Classification'), pick(dm, 'Clinical features', 'Clinical features'),
   pick(dm, 'Diagnosis (ADA 2025, WHO)', 'Diagnosis (ADA 2025, WHO)'),
   ('band', 'Management'),
   pick(dm, 'Targets of treatment', 'Targets of treatment'), pick(dm, 'Lifestyle treatment', 'Lifestyle treatment'),
   pick(dm, 'Glucose-lowering drugs', 'Glucose-lowering drugs'),
   pick(dm, 'Treatment plan for type 2 diabetes (ADA 2025)', 'Treatment plan for type 2 diabetes (ADA 2025)'),
   pick(dm, 'Insulin', 'Insulin'), pick(dm, 'Monitoring', 'Monitoring'),
   ('band', 'Chronic complications'),
   pick(dm, 'Diabetic retinopathy', 'Diabetic retinopathy'), pick(dm, 'Diabetic kidney disease', 'Diabetic kidney disease'),
   pick(dm, 'Diabetic neuropathy', 'Diabetic neuropathy'),
   pick(dm, 'Macrovascular disease and the diabetic foot', 'Macrovascular disease and the diabetic foot')])
W(3, 'dm-emergencies', 'Hyperglycaemic Emergencies', 'DKA and HHS', 'Diabetic ketoacidosis · hyperosmolar hyperglycaemic state', L(
  'The two <b>hyperglycaemic emergencies</b> are <b>diabetic ketoacidosis (DKA)</b>, caused by an absolute lack of insulin, usually in type 1 '
  'diabetes, and the <b>hyperosmolar hyperglycaemic state (HHS)</b>, caused by a relative lack of insulin in older patients with type 2 '
  'diabetes. In DKA the body burns fat and makes ketoacids, so acidosis dominates; in HHS enough insulin is left to stop ketosis, but very '
  'high glucose draws water from the cells and causes severe dehydration and high osmolality. Both are treated with fluids, insulin and '
  'potassium, at different speeds, and both are often triggered by infection or missed insulin.'),
  [('band', 'Diabetic ketoacidosis'),
   pick(de, 'Pathophysiology and precipitating factors', 'Pathophysiology and precipitating factors'),
   pick(de, 'Clinical features and diagnosis', 'Clinical features and diagnosis'),
   pick(de, 'Investigations', 'Investigations'),
   pick(de, 'Management of DKA (JBDS 2023)', 'Management of DKA (JBDS 2023)'),
   ('band', 'Hyperosmolar hyperglycaemic state'),
   pick(de, 'Features and diagnosis', 'Clinical features and diagnosis of HHS'),
   pick(de, 'Management of HHS (JBDS 2022)', 'Management of HHS (JBDS 2022)')])
W(3, 'hypoglycaemia', 'Hypoglycaemia', 'Hypoglycaemia', 'Definition · causes · features · treatment', L(
  '<b>Hypoglycaemia</b> is a blood glucose below <b>70 mg/dL (3.9 mmol/L)</b>; it is a medical emergency because the brain depends on '
  'glucose as its fuel. In practice most episodes occur in patients with diabetes treated with insulin or a sulfonylurea. The patient first '
  'has adrenergic warning symptoms (sweating, tremor, palpitations) and then confusion, fits and coma; treatment with oral or intravenous '
  'glucose is quick and effective, and the cause must then be found to prevent a recurrence.'),
  [pick(de, 'Definition, causes and features', 'Definition, causes and clinical features'),
   pick(de, 'Treatment of hypoglycaemia (JBDS)', 'Treatment of hypoglycaemia (JBDS)')])
W(3, 'thyrotoxicosis', 'Thyrotoxicosis', 'Thyrotoxicosis', "Thyroid function tests · Graves' disease · treatment · eye disease · thyroid storm · thyroiditis", L(
  '<b>Thyrotoxicosis</b> is the clinical state caused by too much thyroid hormone; <b>hyperthyroidism</b> is the part of it caused by an '
  'overactive gland. The excess hormone speeds the metabolism, so the patient loses weight, feels hot, has palpitations and tremor, and may '
  'develop atrial fibrillation. <b>Graves\' disease</b> is the commonest cause; the treatment options are antithyroid drugs, radioactive '
  'iodine and surgery, and the diagnosis always rests on thyroid function tests.'),
  [pick(th, 'Thyroid function tests', 'Thyroid function tests'),
   pick(th, 'Causes', 'Causes'), pick(th, 'Clinical features', 'Clinical features'),
   ('band', 'Management'),
   pick(th, 'Treatment of hyperthyroidism', 'Treatment of hyperthyroidism'),
   pick(th, 'Thyroid eye disease and thyroid storm', 'Thyroid eye disease and thyroid storm'),
   pick(th, 'Thyroiditis and other states', 'Thyroiditis and other thyroid states')])
W(3, 'hypothyroidism', 'Hypothyroidism', 'Hypothyroidism', 'Causes · clinical features · thyroxine treatment · myxoedema coma', L(
  '<b>Hypothyroidism</b> is the clinical state caused by too little thyroid hormone. Everything slows: the patient is tired, gains weight, '
  'feels cold and is constipated, and the skin is dry and the reflexes slow to relax. In iodine-sufficient areas the commonest cause is '
  'autoimmune (<b>Hashimoto\'s</b>) thyroiditis, and in the world as a whole it is iodine deficiency. Treatment is lifelong '
  '<b>levothyroxine</b> adjusted by the TSH; the rare myxoedema coma is an emergency.'),
  [pick(th, 'Causes and clinical features', 'Causes and clinical features'),
   pick(th, 'Treatment of hypothyroidism', 'Treatment of hypothyroidism'),
   pick(th, 'Myxoedema coma', 'Myxoedema coma')])
W(3, 'pituitary', 'Pituitary Disease', 'Pituitary', 'Pituitary tumours · prolactinoma · acromegaly · hypopituitarism · SIADH · diabetes insipidus', pit['lead'],
  [pick(pit, 'Pituitary tumours', 'Pituitary tumours'),
   ('band', 'Hormone excess'),
   pick(pit, 'Hyperprolactinaemia and prolactinoma', 'Hyperprolactinaemia and prolactinoma'),
   pick(pit, 'Acromegaly', 'Acromegaly'),
   ('band', 'Hormone deficiency'),
   pick(pit, 'Hypopituitarism', 'Hypopituitarism'),
   ('band', 'Posterior pituitary'),
   pick(pit, 'Syndrome of inappropriate ADH secretion (SIADH)', 'Syndrome of inappropriate ADH secretion (SIADH)'),
   pick(pit, 'Diabetes insipidus', 'Diabetes insipidus')])
W(3, 'cushing', "Cushing's Syndrome", "Cushing's", 'Causes · clinical features · investigations · treatment', L(
  '<b>Cushing\'s syndrome</b> is the clinical state caused by long exposure to too much <b>glucocorticoid</b>. By far the commonest cause '
  'is treatment with corticosteroids; of the natural causes, a pituitary adenoma that makes ACTH (<b>Cushing\'s disease</b>) is the '
  'commonest. The excess cortisol causes central obesity, a round face, thin skin with purple striae, proximal weakness, hypertension, '
  'diabetes and osteoporosis. Diagnosis has two steps: first prove that cortisol is high, then find its source.'),
  [pick(ad, 'Causes and clinical features', 'Causes and clinical features'),
   pick(ad, 'Investigations', 'Investigations'),
   pick(ad, "Treatment of Cushing's syndrome", "Treatment of Cushing's syndrome")])
W(3, 'adrenal-insufficiency', 'Adrenal Insufficiency', 'Adrenal insufficiency', "Addison's disease · Synacthen test · replacement · adrenal crisis", L(
  '<b>Adrenal insufficiency</b> is a lack of cortisol, with or without a lack of aldosterone. In <b>primary</b> insufficiency '
  '(<b>Addison\'s disease</b>) the adrenal glands are destroyed, by autoimmunity or by tuberculosis; in <b>secondary</b> insufficiency ACTH '
  'is lacking, most often after long-term steroids are stopped. The onset is insidious with fatigue, weight loss and low blood pressure, '
  'until infection or surgery triggers an <b>adrenal crisis</b>, which kills unless hydrocortisone and fluids are given at once.'),
  [pick(ad, 'Causes and clinical features #2', 'Causes and clinical features'),
   pick(ad, 'Investigations #2', 'Investigations'),
   pick(ad, 'Treatment', 'Treatment'),
   pick(ad, 'Adrenal crisis', 'Adrenal crisis')])
W(3, 'endocrine-htn', 'Endocrine Hypertension', 'Endocrine hypertension', "Conn's syndrome · phaeochromocytoma · adrenal incidentaloma", L(
  'About one patient in ten with high blood pressure has a cause that can be found, and the adrenal glands are the commonest endocrine '
  'source. <b>Primary hyperaldosteronism</b> (Conn\'s syndrome) causes hypertension with a low or normal potassium; <b>phaeochromocytoma</b> '
  'causes episodes of headache, sweating and palpitations from bursts of catecholamines. Both can be cured by surgery once they are '
  'recognised, and an adrenal mass found by chance on a scan is checked for both.'),
  [pick(ad, "Primary hyperaldosteronism (Conn's syndrome)", "Primary hyperaldosteronism (Conn's syndrome)"),
   pick(ad, 'Phaeochromocytoma', 'Phaeochromocytoma'),
   pick(ad, 'Adrenal incidentaloma', 'Adrenal incidentaloma')])
W(3, 'calcium', 'Disorders of Calcium Metabolism', 'Calcium', 'Hypercalcaemia · hypocalcaemia · hyperparathyroidism · osteoporosis · osteomalacia', ca['lead'],
  [pick(ca, 'Normal calcium and its correction', 'Normal calcium and its correction'),
   pick(ca, 'Hypercalcaemia and hypocalcaemia compared', 'Hypercalcaemia and hypocalcaemia compared'),
   ('band', 'Hypercalcaemia'),
   pick(ca, 'Investigation of hypercalcaemia', 'Investigation of hypercalcaemia'),
   pick(ca, 'Emergency treatment of hypercalcaemia', 'Emergency treatment of hypercalcaemia'),
   pick(ca, 'Hyperparathyroidism', 'Hyperparathyroidism'),
   ('band', 'Metabolic bone disease'),
   pick(ca, 'Metabolic bone disease', 'Osteoporosis, osteomalacia and Paget\'s disease')])

# ---------------- Chapter 4: Gastroenterology & Hepatology ----------------
ug, hp, ci, ib = (load(x) for x in ('upper-gi', 'hepatitis', 'cirrhosis', 'ibd'))
W(4, 'peptic', 'Dyspepsia and Peptic Ulcer Disease', 'Peptic ulcer', 'Dyspepsia · GORD · Helicobacter pylori · peptic ulcer', L(
  '<b>Dyspepsia</b> is pain or discomfort in the upper abdomen, often with fullness, bloating or heartburn; it is one of the commonest '
  'symptoms in medicine. Most patients have functional dyspepsia or <b>gastro-oesophageal reflux disease</b>; a minority have a '
  '<b>peptic ulcer</b>, caused mainly by <b>Helicobacter pylori</b> or NSAIDs, and a few have cancer. The first task is to look for alarm '
  'features that call for endoscopy; the rest are treated by testing for H. pylori and suppressing acid.'),
  [pick(ug, 'Dyspepsia and alarm features', 'Dyspepsia and alarm features'),
   pick(ug, 'Gastro-oesophageal reflux disease', 'Gastro-oesophageal reflux disease'),
   pick(ug, 'Helicobacter pylori', 'Helicobacter pylori'),
   pick(ug, 'Peptic ulcer disease', 'Peptic ulcer disease')])
W(4, 'ugib', 'Upper Gastrointestinal Bleeding', 'GI bleeding', 'Causes · risk scores · resuscitation · endoscopy · variceal bleeding', L(
  '<b>Upper gastrointestinal bleeding</b> is bleeding from the oesophagus, stomach or duodenum, shown by <b>haematemesis</b> (vomited blood or '
  '"coffee grounds") or <b>melaena</b> (black, tarry stool). The commonest causes are peptic ulcer and, in patients with liver disease or '
  'schistosomiasis, <b>oesophageal varices</b>. Management follows a fixed order: resuscitation, risk assessment, then endoscopy within 24 '
  'hours, which both finds and treats the source.'),
  [pick(ug, 'Causes and assessment', 'Causes and assessment'),
   pick(ug, 'Management of upper GI bleeding', 'Management of upper GI bleeding')])
W(4, 'jaundice', 'Jaundice', 'Jaundice', 'Pre-hepatic, hepatic and obstructive jaundice · investigation', L(
  '<b>Jaundice</b> is yellow skin and sclerae caused by a raised serum <b>bilirubin</b>, visible when it is above about 2.5–3 mg/dL '
  '(40–50 µmol/L). It is a sign, not a diagnosis: bilirubin rises when too much is made (haemolysis), when the liver cannot take it up or '
  'conjugate it (hepatitis, cirrhosis) or when bile cannot drain (obstruction). The history, the colour of the urine and stool, the liver '
  'tests and an ultrasound separate the three types.'),
  [pick(hp, 'Types of jaundice', 'Types of jaundice'),
   pick(hp, 'Investigation of jaundice', 'Investigation of jaundice')])
W(4, 'hepatitis', 'Viral Hepatitis', 'Hepatitis', 'Hepatitis A–E · hepatitis B serology and treatment · hepatitis C · acute liver failure', L(
  '<b>Viral hepatitis</b> is inflammation of the liver caused by the hepatitis viruses A, B, C, D and E. Hepatitis A and E are spread by '
  'the faecal–oral route and cause acute illness only; hepatitis B, C and D are spread by blood and body fluids and may become '
  '<b>chronic</b>, leading to cirrhosis and liver cancer. Hepatitis B is common in Sudan; its serology tells the stage of infection, and '
  'both B and C can now be controlled or cured with antiviral drugs.'),
  [pick(hp, 'Hepatitis viruses compared', 'Hepatitis viruses compared'),
   ('band', 'Hepatitis B'),
   pick(hp, 'Hepatitis B serology', 'Hepatitis B serology'),
   pick(hp, 'Chronic hepatitis B', 'Chronic hepatitis B'),
   ('band', 'Hepatitis C'),
   pick(hp, 'Hepatitis C', 'Hepatitis C'),
   ('band', 'Acute liver failure'),
   pick(hp, 'Acute liver failure', 'Acute liver failure')])
W(4, 'cirrhosis', 'Cirrhosis', 'Cirrhosis', 'Causes · clinical features · Child–Pugh · ascites · SBP · encephalopathy · varices', ci['lead'],
  [pick(ci, 'Causes of chronic liver disease', 'Causes of chronic liver disease'),
   pick(ci, 'Clinical features', 'Clinical features'),
   pick(ci, 'Investigations and severity', 'Investigations and severity'),
   ('band', 'Complications'),
   pick(ci, 'Ascites', 'Ascites'),
   pick(ci, 'Spontaneous bacterial peritonitis and hepatorenal syndrome', 'Spontaneous bacterial peritonitis and hepatorenal syndrome'),
   pick(ci, 'Hepatic encephalopathy', 'Hepatic encephalopathy'),
   pick(ci, 'Varices and portal hypertension', 'Varices and portal hypertension'),
   pick(ci, 'Other complications and general care', 'Other complications and general care')])
W(4, 'ibd', 'Inflammatory Bowel Disease', 'IBD', "Crohn's disease and ulcerative colitis · investigations · treatment · surveillance", L(
  '<b>Inflammatory bowel disease (IBD)</b> is chronic, relapsing inflammation of the gut of unknown cause in a genetically susceptible '
  'person. Its two forms are <b>ulcerative colitis</b>, which affects only the colon, from the rectum upwards and only the mucosa, and '
  "<b>Crohn's disease</b>, which may affect any part from mouth to anus, in patches and through the whole wall. Both present with "
  'diarrhoea, often bloody, abdominal pain and weight loss in young adults; treatment induces and then maintains remission.'),
  [pick(ib, "Crohn's disease versus ulcerative colitis", "Crohn's disease and ulcerative colitis compared"),
   pick(ib, 'Extra-intestinal features', 'Extra-intestinal features'),
   pick(ib, 'Investigations', 'Investigations'),
   ('band', 'Management'),
   pick(ib, 'Management of ulcerative colitis', 'Management of ulcerative colitis'),
   pick(ib, "Management of Crohn's disease", "Management of Crohn's disease"),
   pick(ib, 'Colorectal cancer surveillance in IBD', 'Colorectal cancer surveillance')])
W(4, 'malabsorption', 'Malabsorption', 'Malabsorption', 'Causes and features · coeliac disease · other causes · irritable bowel syndrome', L(
  '<b>Malabsorption</b> is the failure to digest or absorb nutrients from the small intestine. It causes chronic diarrhoea, often pale, '
  'bulky and offensive stools (<b>steatorrhoea</b>), weight loss and deficiencies of iron, folate, vitamin B12, calcium and the '
  'fat-soluble vitamins. <b>Coeliac disease</b> is the commonest cause in many countries; tropical sprue, pancreatic insufficiency and '
  'intestinal infections such as giardiasis are other important causes.'),
  [pick(ib, 'Causes and features of malabsorption', 'Causes and clinical features'),
   pick(ib, 'Coeliac disease', 'Coeliac disease'),
   pick(ib, 'Other causes of malabsorption', 'Other causes of malabsorption'),
   pick(ib, 'Irritable bowel syndrome (differential diagnosis)', 'Irritable bowel syndrome')])

# ---------------- Chapter 5: Nephrology ----------------
ak, ck, gl, el = (load(x) for x in ('aki', 'ckd', 'glomerular', 'electrolytes'))
W(5, 'aki', 'Acute Kidney Injury', 'AKI', 'KDIGO staging · causes · assessment · management · hyperkalaemia · dialysis', ak['lead'],
  [pick(ak, 'Definition and staging (KDIGO)', 'Definition and staging (KDIGO)'),
   pick(ak, 'Causes', 'Causes'),
   pick(ak, 'Pre-renal failure versus acute tubular necrosis', 'Pre-renal failure and acute tubular necrosis compared'),
   pick(ak, 'Assessment', 'Assessment'),
   ('band', 'Management'),
   pick(ak, 'Management', 'General management'),
   pick(ak, 'Hyperkalaemia', 'Hyperkalaemia'),
   pick(ak, 'Indications for urgent dialysis', 'Indications for urgent dialysis'),
   pick(ak, 'Special causes of AKI', 'Special causes of AKI')])
W(5, 'ckd', 'Chronic Kidney Disease', 'CKD', 'KDIGO staging · causes · features · slowing progression · complications · dialysis', ck['lead'],
  [pick(ck, 'Definition and staging (KDIGO)', 'Definition and staging (KDIGO)'),
   pick(ck, 'Causes and screening', 'Causes and screening'),
   pick(ck, 'Clinical features', 'Clinical features'),
   ('band', 'Management'),
   pick(ck, 'Slowing progression and reducing cardiovascular risk', 'Slowing progression and reducing cardiovascular risk'),
   pick(ck, 'Complications and their treatment', 'Complications and their treatment'),
   pick(ck, 'Kidney replacement therapy', 'Kidney replacement therapy')])
W(5, 'nephrotic', 'Nephrotic Syndrome', 'Nephrotic syndrome', 'Nephrotic and nephritic syndromes · causes · complications · management', L(
  '<b>Nephrotic syndrome</b> is heavy proteinuria (over 3.5 g a day in adults), a low serum albumin (below 3 g/dL) and oedema, usually with '
  'high cholesterol. It follows damage to the glomerular filter that lets protein through without much inflammation; <b>nephritic</b> '
  'syndrome, by contrast, is inflammation with haematuria, hypertension and a falling kidney function. In adults the commonest causes are '
  'membranous nephropathy, focal segmental glomerulosclerosis and diabetes; the main dangers are infection, thrombosis and kidney failure.'),
  [pick(gl, 'Nephrotic versus nephritic syndrome', 'Nephrotic and nephritic syndromes compared'),
   pick(gl, 'Causes of nephrotic syndrome', 'Causes of nephrotic syndrome'),
   pick(gl, 'Complications and general management of nephrotic syndrome', 'Complications and management')])
W(5, 'glomerulonephritis', 'Glomerulonephritis', 'Glomerulonephritis', 'Post-streptococcal GN · IgA nephropathy · RPGN · other types', L(
  '<b>Glomerulonephritis</b> is inflammation of the glomeruli, usually caused by immune complexes or antibodies. It presents as the '
  '<b>nephritic syndrome</b> (haematuria with red cell casts, hypertension, oedema and a falling kidney function), as painless haematuria, '
  'or as rapidly progressive kidney failure. <b>Post-streptococcal</b> glomerulonephritis is common in children in Sudan and recovers; '
  '<b>rapidly progressive glomerulonephritis</b> destroys the kidneys within weeks unless it is recognised and treated urgently.'),
  [pick(gl, 'Post-streptococcal glomerulonephritis', 'Post-streptococcal glomerulonephritis'),
   pick(gl, 'IgA nephropathy and IgA vasculitis', 'IgA nephropathy and IgA vasculitis'),
   pick(gl, 'Other glomerulonephritides', 'Other glomerulonephritides'),
   pick(gl, 'Rapidly progressive glomerulonephritis', 'Rapidly progressive glomerulonephritis')])
W(5, 'electrolytes', 'Disorders of Sodium and Potassium', 'Sodium and potassium', 'Hyponatraemia · SIADH · hypernatraemia · hypokalaemia · hyperkalaemia', L(
  'Sodium and potassium are the main cations outside and inside the cells. The serum <b>sodium</b> reflects the body\'s <b>water</b> '
  'balance rather than its sodium content, so hyponatraemia usually means too much water; it is the commonest electrolyte disorder in '
  'hospital and, if corrected too fast, can cause permanent brain damage. The serum <b>potassium</b> controls the resting potential of '
  'nerve and muscle, so both a low and a high potassium cause weakness and dangerous arrhythmias.'),
  [pick(el, 'Normal values', 'Normal values'),
   ('band', 'Sodium'),
   pick(el, 'Hyponatraemia: causes', 'Causes of hyponatraemia'),
   pick(el, 'Syndrome of inappropriate ADH secretion', 'Syndrome of inappropriate ADH secretion'),
   pick(el, 'Hyponatraemia: treatment', 'Treatment of hyponatraemia'),
   pick(el, 'Hypernatraemia', 'Hypernatraemia'),
   ('band', 'Potassium'),
   pick(el, 'Hypokalaemia and hyperkalaemia', 'Hypokalaemia and hyperkalaemia')])
W(5, 'acid-base', 'Acid–Base Disorders', 'Acid–base', 'Reading an arterial blood gas · anion gap · causes', L(
  'The body keeps the arterial <b>pH between 7.35 and 7.45</b>: the lungs control the carbon dioxide and the kidneys the bicarbonate. '
  'An acid–base disorder is <b>metabolic</b> when the bicarbonate changes first and <b>respiratory</b> when the carbon dioxide changes '
  'first, and the other system then compensates partly. Reading the arterial blood gas step by step, with the anion gap in a metabolic '
  'acidosis, points to the cause.'),
  [pick(el, 'Reading an arterial blood gas', 'Reading an arterial blood gas'),
   pick(el, 'Causes of acid–base disorders', 'Causes of acid–base disorders')])

# ---------------- Chapter 6: Neurology ----------------
st, ep, cn, sc, nm, mv = (load(x) for x in ('stroke', 'epilepsy', 'cns-infection', 'spinal-cord', 'neuromuscular', 'movement'))
W(6, 'stroke', 'Stroke and Transient Ischaemic Attack', 'Stroke', 'Types · arterial syndromes · thrombolysis · secondary prevention · haemorrhage', st['lead'],
  [pick(st, 'Types and causes', 'Types and causes'),
   pick(st, 'Clinical features by artery', 'Clinical features by artery'),
   ('band', 'Ischaemic stroke and TIA'),
   pick(st, 'Emergency assessment', 'Emergency assessment'),
   pick(st, 'Treatment of acute ischaemic stroke', 'Treatment of acute ischaemic stroke'),
   pick(st, 'Secondary prevention and TIA', 'Secondary prevention and transient ischaemic attack'),
   ('band', 'Haemorrhagic stroke'),
   pick(st, 'Intracerebral haemorrhage', 'Intracerebral haemorrhage'),
   pick(st, 'Subarachnoid haemorrhage', 'Subarachnoid haemorrhage'),
   pick(st, 'Complications of stroke', 'Complications of stroke')])
W(6, 'epilepsy', 'Epilepsy', 'Epilepsy', 'Causes · ILAE classification · differential · drugs · status epilepticus', ep['lead'],
  [pick(ep, 'Causes of seizures', 'Causes of seizures'),
   pick(ep, 'Classification of seizures (ILAE 2017)', 'Classification of seizures (ILAE 2017)'),
   pick(ep, 'Differential diagnosis', 'Differential diagnosis'),
   pick(ep, 'Investigations', 'Investigations'),
   ('band', 'Management'),
   pick(ep, 'Starting treatment and choice of drug', 'Starting treatment and choice of drug'),
   pick(ep, 'Side effects and interactions of antiseizure drugs', 'Side effects and interactions of antiseizure drugs'),
   pick(ep, 'Advice and long-term care', 'Advice and long-term care'),
   ('band', 'Status epilepticus'),
   pick(ep, 'Status epilepticus', 'Management of status epilepticus')])
W(6, 'headache', 'Headache', 'Headache', 'Red flags · migraine · tension-type and cluster headache · idiopathic intracranial hypertension', L(
  '<b>Headache</b> is one of the commonest complaints in medicine. Most headaches are <b>primary</b>: migraine, tension-type and cluster '
  'headache, which are painful but not dangerous. A few are <b>secondary</b> to serious disease, such as subarachnoid haemorrhage, '
  'meningitis, raised intracranial pressure or giant cell arteritis. The history, and above all the red flags, decide which patient '
  'needs urgent imaging or a lumbar puncture.'),
  [pick(cn, 'Red flags in headache', 'Red flags in headache'),
   pick(cn, 'Primary headaches', 'Primary headaches'),
   pick(cn, 'Raised intracranial pressure without a mass', 'Idiopathic intracranial hypertension')])
W(6, 'cns-infection', 'Infections of the Nervous System', 'CNS infection', 'Bacterial meningitis · CSF findings · tuberculous meningitis · encephalitis · brain abscess', L(
  '<b>Meningitis</b> is inflammation of the meninges, and <b>encephalitis</b> inflammation of the brain itself; both are usually caused by '
  'infection. Bacterial meningitis kills within hours, so antibiotics are given at once, before any test that would delay them. '
  'Sudan lies in the African <b>meningitis belt</b>, where meningococcal epidemics occur in the dry season; tuberculous meningitis is '
  'common and slower, and the cerebrospinal fluid separates the causes.'),
  [pick(cn, 'Bacterial meningitis', 'Bacterial meningitis'),
   pick(cn, 'Cerebrospinal fluid findings', 'Cerebrospinal fluid findings'),
   pick(cn, 'Tuberculous meningitis', 'Tuberculous meningitis'),
   pick(cn, 'Encephalitis and brain abscess', 'Encephalitis and brain abscess')])
W(6, 'spinal-cord', 'Diseases of the Spinal Cord', 'Spinal cord', 'Localising a lesion · paraparesis · cord compression · myelopathies · motor neuron disease', sc['lead'],
  [pick(sc, 'Upper versus lower motor neuron lesions', 'Upper and lower motor neuron lesions'),
   pick(sc, 'Localising a cord lesion', 'Localising a cord lesion'),
   pick(sc, 'Causes of paraparesis', 'Causes of paraparesis'),
   ('band', 'Diseases of the spinal cord'),
   pick(sc, 'Spinal cord compression', 'Spinal cord compression'),
   pick(sc, 'Transverse myelitis and schistosomal myelopathy', 'Transverse myelitis and schistosomal myelopathy'),
   pick(sc, 'Subacute combined degeneration and other myelopathies', 'Subacute combined degeneration and other myelopathies'),
   ('band', 'Motor neuron disease'),
   pick(sc, 'Motor neuron disease', 'Motor neuron disease')])
W(6, 'neuropathy', 'Peripheral Neuropathy', 'Neuropathy', 'Locating weakness · causes of neuropathy · Guillain–Barré syndrome', L(
  '<b>Peripheral neuropathy</b> is disease of the peripheral nerves. It causes <b>distal</b> weakness and wasting, sensory loss in a '
  '"glove and stocking" pattern and reduced or absent reflexes. Most chronic neuropathies are caused by diabetes, alcohol, drugs, '
  'vitamin B12 deficiency or HIV, while <b>Guillain–Barré syndrome</b> is an acute ascending paralysis after an infection that may stop the '
  'breathing within days.'),
  [pick(nm, 'Locating lower motor neuron weakness', 'Locating lower motor neuron weakness'),
   pick(nm, 'Peripheral neuropathy', 'Causes and clinical features'),
   ('band', 'Guillain–Barré syndrome'),
   pick(nm, 'Guillain–Barré syndrome', 'Guillain–Barré syndrome')])
W(6, 'neuromuscular', 'Myasthenia Gravis and Myopathies', 'Myasthenia and myopathy', 'Myasthenia gravis · crises · inflammatory and other myopathies', L(
  'Weakness may arise beyond the nerve, at the <b>neuromuscular junction</b> or in the <b>muscle</b> itself. In <b>myasthenia gravis</b> '
  'antibodies block the acetylcholine receptors, so the weakness is <b>fatigable</b> and affects the eyes, face and swallowing, while the '
  'reflexes and sensation are normal. <b>Myopathies</b> cause symmetrical <b>proximal</b> weakness, often with a raised creatine kinase; '
  'the inflammatory myopathies respond to steroids.'),
  [pick(nm, 'Myasthenia gravis', 'Myasthenia gravis'),
   pick(nm, 'Myopathies', 'Myopathies')])
W(6, 'parkinson', "Parkinson's Disease", "Parkinson's", 'Parkinsonism · causes · treatment', L(
  "<b>Parkinson's disease</b> is a degenerative disease of the dopamine-producing neurons of the <b>substantia nigra</b>. It causes slowness "
  '(<b>bradykinesia</b>), rigidity and a resting tremor in older people, often starting on one side. <b>Parkinsonism</b> is the same '
  "picture from other causes, of which drugs are the most important. The symptoms respond well to dopamine replacement, but the disease "
  'progresses and long-term levodopa brings motor fluctuations.'),
  [pick(mv, 'Parkinsonism: features and causes', 'Clinical features and causes'),
   pick(mv, "Treatment of Parkinson's disease", "Treatment of Parkinson's disease")])
W(6, 'ms', 'Multiple Sclerosis', 'MS', 'Clinical features · courses · McDonald criteria · treatment', L(
  '<b>Multiple sclerosis (MS)</b> is an autoimmune disease of the central nervous system in which inflammatory demyelination causes '
  'episodes of neurological dysfunction separated in <b>time and space</b>: optic neuritis, sensory symptoms, weakness, ataxia and bladder '
  'disturbance. It is commonest in young women. MRI shows the plaques; relapses are treated with steroids and the disease course with '
  'disease-modifying drugs.'),
  [pick(mv, 'Multiple sclerosis: features', 'Clinical features'),
   pick(mv, 'Multiple sclerosis: diagnosis and treatment', 'Diagnosis and treatment')])
W(6, 'other-neuro', 'Other Neurological Disorders', 'Other disorders', "Bell's palsy · Wernicke's encephalopathy · cerebellar syndrome · dementia · subdural haematoma", L(
  'Several common neurological disorders do not belong to the larger topics: facial nerve palsy, thiamine deficiency, cerebellar disease, '
  'dementia and chronic subdural haematoma. Each is recognised from a typical picture, and several have a treatable cause that must not '
  'be missed.'),
  [pick(mv, 'Other common neurological conditions', 'Other common neurological disorders')])

# ---------------- Chapter 7: Haematology ----------------
an, sk, bl, hm = (load(x) for x in ('anaemia', 'sickle', 'bleeding', 'haem-malignancy'))
W(7, 'anaemia', 'Anaemia', 'Anaemia', 'Approach by MCV · iron deficiency · megaloblastic anaemia · aplastic anaemia · transfusion', an['lead'],
  [pick(an, 'Clinical features and approach', 'Clinical features and approach'),
   pick(an, 'Iron deficiency anaemia', 'Iron deficiency anaemia'),
   pick(an, 'Megaloblastic anaemia', 'Megaloblastic anaemia'),
   pick(an, 'Aplastic anaemia and pancytopenia', 'Aplastic anaemia and pancytopenia'),
   pick(an, 'Red cell transfusion', 'Red cell transfusion')])
W(7, 'haemolytic', 'Haemolytic Anaemia', 'Haemolysis', 'Recognition of haemolysis · inherited and acquired causes', L(
  '<b>Haemolytic anaemia</b> is anaemia caused by the early destruction of red cells, in the circulation or in the spleen. The marrow '
  'responds with more young red cells (<b>reticulocytes</b>), and the broken cells release haemoglobin, which raises the unconjugated '
  'bilirubin and the LDH. The causes are inherited (sickle cell disease, thalassaemia, G6PD deficiency, spherocytosis) or acquired '
  '(malaria, autoimmune haemolysis, drugs).'),
  [pick(an, 'Haemolytic anaemia: recognition', 'Recognition of haemolysis'),
   pick(an, 'Causes of haemolytic anaemia', 'Causes of haemolytic anaemia')])
W(7, 'sickle', 'Sickle Cell Disease', 'Sickle cell', 'Genetics · diagnosis · acute crises · chronic complications · long-term care', L(
  '<b>Sickle cell disease</b> is an inherited disorder of haemoglobin in which an abnormal β chain (<b>HbS</b>) polymerises when it loses '
  'oxygen, so red cells become rigid and sickle-shaped. The sickled cells block small vessels, causing painful crises and damage to every '
  'organ, and they haemolyse. The disease is common in western Sudan; daily folic acid, penicillin, vaccination and <b>hydroxyurea</b> '
  'prevent many complications.'),
  [pick(sk, 'Genetics and diagnosis', 'Genetics and diagnosis'),
   pick(sk, 'Acute complications', 'Acute complications'),
   pick(sk, 'Management of acute crises', 'Management of acute crises'),
   pick(sk, 'Chronic complications and long-term care', 'Chronic complications and long-term care')])
W(7, 'thalassaemia', 'Thalassaemia', 'Thalassaemia', 'Types · diagnosis · transfusion and iron chelation', L(
  'In <b>thalassaemia</b> too little of one globin chain is made: of the β chain in β-thalassaemia and of the α chain in α-thalassaemia. '
  'The red cells are small and pale, and the unpaired chains damage them in the marrow. The <b>trait</b> causes a microcytosis that is '
  'easily mistaken for iron deficiency; <b>β-thalassaemia major</b> causes severe anaemia from infancy that needs regular transfusion and '
  'iron chelation.'),
  [pick(sk, 'Types of thalassaemia', 'Types of thalassaemia'),
   pick(sk, 'Treatment of transfusion-dependent thalassaemia', 'Treatment of transfusion-dependent thalassaemia')])
W(7, 'bleeding', 'Bleeding Disorders', 'Bleeding', 'Coagulation tests · thrombocytopenia · ITP · haemophilia · von Willebrand disease · DIC', bl['lead'],
  [pick(bl, 'Coagulation tests', 'Coagulation tests'),
   ('band', 'Platelet disorders'),
   pick(bl, 'Thrombocytopenia', 'Thrombocytopenia'),
   pick(bl, 'Immune thrombocytopenia', 'Immune thrombocytopenia'),
   ('band', 'Coagulation disorders'),
   pick(bl, 'Haemophilia and von Willebrand disease', 'Haemophilia and von Willebrand disease'),
   pick(bl, 'Disseminated intravascular coagulation', 'Disseminated intravascular coagulation')])
W(7, 'thrombosis', 'Thrombophilia and Anticoagulant Therapy', 'Thrombosis', 'Thrombophilia · antiphospholipid syndrome · heparin · warfarin · DOACs', L(
  '<b>Thrombophilia</b> is an inherited or acquired tendency to thrombosis; the <b>antiphospholipid syndrome</b> is the most important '
  'acquired form, causing venous and arterial thrombosis and pregnancy loss. <b>Anticoagulants</b> (heparins, warfarin and the direct oral '
  'anticoagulants) prevent and treat thrombosis, and their main risk is bleeding: each has its own monitoring, interactions and '
  'reversal.'),
  [pick(bl, 'Thrombophilia and antiphospholipid syndrome', 'Thrombophilia and antiphospholipid syndrome'),
   pick(bl, 'Anticoagulant drugs', 'Anticoagulant drugs')])
W(7, 'haem-malignancy', 'Haematological Malignancies', 'Haematological cancer', 'Leukaemia · lymphoma · myeloma · myeloproliferative neoplasms · emergencies', hm['lead'],
  [('band', 'Leukaemia'),
   pick(hm, 'Acute leukaemia', 'Acute leukaemia'),
   pick(hm, 'Chronic leukaemia', 'Chronic leukaemia'),
   ('band', 'Lymphoma and myeloma'),
   pick(hm, 'Lymphoma', 'Lymphoma'),
   pick(hm, 'Multiple myeloma', 'Multiple myeloma'),
   ('band', 'Myeloproliferative neoplasms'),
   pick(hm, 'Myeloproliferative neoplasms', 'Myeloproliferative neoplasms'),
   pick(hm, 'Haematological emergencies', 'Haematological emergencies')])

# ---------------- Chapter 8: Infectious & Tropical Diseases ----------------
ml, tb, hv, ka, sh, fv = (load(x) for x in ('malaria', 'tb', 'hiv', 'kala-azar', 'schisto', 'fevers'))
W(8, 'malaria', 'Malaria', 'Malaria', 'Species · clinical features · diagnosis · severe malaria · treatment · prevention', ml['lead'],
  [pick(ml, 'Species and life cycle', 'Species and life cycle'),
   pick(ml, 'Clinical features', 'Clinical features'),
   pick(ml, 'Diagnosis', 'Diagnosis'),
   pick(ml, 'Severe malaria (WHO criteria)', 'Severe malaria (WHO criteria)'),
   pick(ml, 'Special clinical forms', 'Special clinical forms'),
   pick(ml, 'Chronic complications', 'Chronic complications'),
   ('band', 'Management'),
   pick(ml, 'Treatment of uncomplicated malaria (WHO 2024)', 'Treatment of uncomplicated malaria (WHO 2024)'),
   pick(ml, 'Treatment of severe malaria', 'Treatment of severe malaria'),
   pick(ml, 'Monitoring the response', 'Monitoring the response'),
   pick(ml, 'Side effects of antimalarial drugs', 'Side effects of antimalarial drugs'),
   pick(ml, 'Prevention', 'Prevention')])
W(8, 'tb', 'Tuberculosis', 'TB', 'Pathogenesis · clinical features · investigations · treatment · prevention', tb['lead'],
  [pick(tb, 'Pathogenesis', 'Pathogenesis'), pick(tb, 'Clinical features', 'Clinical features'),
   pick(tb, 'Investigations', 'Investigations'), pick(tb, 'Classification of patients', 'Classification of patients'),
   ('band', 'Management'),
   pick(tb, 'Treatment of drug-susceptible TB (WHO 2022)', 'Treatment of drug-susceptible TB (WHO 2022)'),
   pick(tb, 'Side effects of first-line drugs', 'Side effects of first-line drugs'),
   pick(tb, 'Monitoring the response', 'Monitoring the response'),
   pick(tb, 'Special situations', 'Special situations'),
   pick(tb, 'Prevention', 'Prevention')])
W(8, 'hiv', 'HIV Infection', 'HIV', 'Virology · WHO stages · diagnosis · opportunistic infections · ART · prevention', hv['lead'],
  [pick(hv, 'Virology and transmission', 'Virology and transmission'),
   pick(hv, 'Natural history and WHO clinical stages', 'Natural history and WHO clinical stages'),
   pick(hv, 'Diagnosis and baseline tests', 'Diagnosis and baseline tests'),
   ('band', 'Opportunistic infections'),
   pick(hv, 'Opportunistic infections by CD4 count', 'Opportunistic infections by CD4 count'),
   pick(hv, 'Main opportunistic infections', 'Main opportunistic infections'),
   ('band', 'Management'),
   pick(hv, 'Antiretroviral therapy (WHO 2021)', 'Antiretroviral therapy (WHO 2021)'),
   pick(hv, 'Monitoring the response', 'Monitoring the response'),
   pick(hv, 'Prophylaxis and prevention', 'Prophylaxis and prevention')])
W(8, 'kala-azar', 'Visceral Leishmaniasis', 'Kala-azar', 'Transmission · clinical features · diagnosis · treatment · PKDL', ka['lead'],
  [pick(ka, 'Parasite and transmission', 'Parasite and transmission'),
   pick(ka, 'Clinical features', 'Clinical features'),
   pick(ka, 'Investigations', 'Investigations'),
   ('band', 'Management'),
   pick(ka, 'Treatment (WHO 2022, East Africa)', 'Treatment (WHO 2022, East Africa)'),
   pick(ka, 'Monitoring the response', 'Monitoring the response'),
   ('band', 'Related forms'),
   pick(ka, 'Post-kala-azar dermal leishmaniasis (PKDL)', 'Post-kala-azar dermal leishmaniasis (PKDL)'),
   pick(ka, 'Other forms of leishmaniasis', 'Other forms of leishmaniasis'),
   pick(ka, 'Prevention', 'Prevention')])
W(8, 'schisto', 'Schistosomiasis', 'Schistosomiasis', 'Life cycle · clinical stages · investigations · praziquantel', L(
  '<b>Schistosomiasis</b> (bilharzia) is infection with blood flukes whose eggs, trapped in the tissues, provoke granulomas and fibrosis. '
  '<b>S. mansoni</b> damages the gut and liver, causing periportal fibrosis and portal hypertension with a well-preserved liver function, '
  'and <b>S. haematobium</b> damages the bladder and ureters. Both are common along the irrigation schemes of Sudan, such as the Gezira, '
  'and both are treated with a single day of <b>praziquantel</b>.'),
  [pick(sh, 'Life cycle and pathogenesis', 'Life cycle and pathogenesis'),
   pick(sh, 'Clinical stages', 'Clinical stages'),
   pick(sh, 'Investigations', 'Investigations'),
   pick(sh, 'Treatment and monitoring', 'Treatment and monitoring')])
W(8, 'gi-infection', 'Dysentery and Intestinal Parasites', 'Dysentery', 'Amoebic and bacillary dysentery · amoebic liver abscess · intestinal worms', L(
  '<b>Dysentery</b> is diarrhoea with blood and mucus caused by invasion of the colon wall, by <b>Shigella</b> (bacillary dysentery) or by '
  '<b>Entamoeba histolytica</b> (amoebic dysentery); amoebae may also reach the liver and form an <b>amoebic liver abscess</b>. Intestinal '
  'worms and protozoa are common where sanitation is poor and cause anaemia, malabsorption and growth failure. All are spread by the '
  'faecal–oral route and prevented by clean water and sanitation.'),
  [pick(sh, 'Amoebic and bacillary dysentery', 'Amoebic and bacillary dysentery'),
   pick(sh, 'Amoebic liver abscess', 'Amoebic liver abscess'),
   pick(sh, 'Common intestinal parasites', 'Common intestinal parasites')])
W(8, 'typhoid', 'Enteric Fever', 'Typhoid', 'Typhoid and paratyphoid fever · complications · diagnosis · treatment', L(
  '<b>Enteric fever</b> is a systemic infection with <b>Salmonella Typhi</b> (typhoid fever) or <b>Salmonella Paratyphi</b> A, B or C '
  '(paratyphoid fever), spread by food and water contaminated with human faeces. The bacteria invade the Peyer\'s patches of the small '
  'intestine and then the bloodstream, causing a gradually rising fever, headache and abdominal pain; untreated, ulcerated Peyer\'s '
  'patches may bleed or perforate in the third week. Blood culture in the first week makes the diagnosis, and rising drug resistance '
  'guides the choice of antibiotic.'),
  split_at(fv, 'Typhoid and paratyphoid fever', 'Cause and clinical features', [('<h4>Complications of typhoid fever</h4>', 'Complications')])
  + [pick(fv, 'Diagnosis of enteric fever', 'Diagnosis'),
     pick(fv, 'Treatment of enteric fever', 'Treatment'),
     pick(fv, 'Monitoring the response in enteric fever', 'Monitoring the response')])
W(8, 'brucellosis', 'Brucellosis', 'Brucellosis', 'Transmission · clinical features · complications · diagnosis · treatment', L(
  '<b>Brucellosis</b> (undulant or Malta fever) is a zoonosis caused by <b>Brucella</b>, a bacterium of goats, sheep, camels and cattle, '
  'caught from raw milk and cheese or from contact with animals. It causes a prolonged fever with sweats, joint and back pain and an '
  'enlarged spleen, and it may settle in the bones, heart or nervous system. It is common among the herding communities of Sudan and '
  'needs at least 6 weeks of combined antibiotics.'),
  split_at(fv, 'Brucellosis (undulant or Malta fever)', 'Cause and transmission',
           [('<table class="nbtab"><colgroup><col style="width:24%"><col></colgroup>\n<tr><th>Feature</th>', 'Clinical features and complications'),
            ('<h4>Diagnosis of brucellosis</h4>', 'Diagnosis'),
            ('<h4>Treatment of brucellosis</h4>', 'Treatment')]))
W(8, 'viral-fevers', 'Dengue and Viral Haemorrhagic Fevers', 'Viral fevers', 'Dengue (WHO classification) · yellow fever · other viral fevers', L(
  'Several viruses spread by mosquitoes or by contact with blood cause fever outbreaks in Sudan. <b>Dengue</b>, spread by the Aedes '
  'mosquito, comes in large urban outbreaks; most patients recover, but a few develop plasma leakage and shock as the fever falls. The '
  '<b>viral haemorrhagic fevers</b> (yellow fever, Rift Valley fever, Crimean–Congo haemorrhagic fever and others) add bleeding and organ '
  'failure; treatment is mainly supportive, and isolation prevents spread in hospital.'),
  [pick(fv, 'Dengue (WHO classification)', 'Dengue (WHO classification)'),
   pick(fv, 'Other viral and haemorrhagic fevers', 'Other viral and haemorrhagic fevers')])
W(8, 'puo', 'Pyrexia of Unknown Origin', 'PUO', 'Definition · causes · stepwise assessment', L(
  '<b>Pyrexia of unknown origin (PUO)</b> is a fever above 38.3 °C on several occasions for more than 3 weeks without a cause after '
  'basic investigation. Most cases are common diseases presenting atypically: infections (in Sudan above all tuberculosis, brucellosis, '
  'kala-azar and abscesses), cancers (lymphoma) and inflammatory diseases. A careful repeated history and examination, then tests in a '
  'logical order, find the cause in most patients.'),
  [pick(fv, 'Approach to prolonged fever (pyrexia of unknown origin)', 'Causes and assessment')])

# ---------------- Chapter 9: Rheumatology ----------------
ra, sl, sp, va = (load(x) for x in ('ra', 'sle', 'spondylo', 'vasculitis'))
W(9, 'joint-approach', 'Approach to Joint Disease and Septic Arthritis', 'Joint disease', 'Patterns of joint involvement · synovial fluid · septic arthritis', L(
  'The cause of joint pain is found mainly from its <b>pattern</b>: how many joints are involved (one, a few or many), which joints, '
  'whether the pain is inflammatory (morning stiffness, swelling, better with use) or mechanical, and whether there is disease outside '
  'the joints. One <b>acutely hot, swollen joint</b> is septic arthritis until proved otherwise, because infection destroys a joint within '
  'days; joint aspiration is the key test.'),
  [pick(ra, 'Approach to joint disease', 'Approach to joint disease'),
   ('band', 'Septic arthritis'),
   pick(ra, 'Septic arthritis', 'Septic arthritis')])
W(9, 'ra', 'Rheumatoid Arthritis', 'RA', 'Clinical features · investigations · ACR/EULAR criteria · DMARDs', L(
  '<b>Rheumatoid arthritis (RA)</b> is a chronic autoimmune disease in which inflamed synovium (<b>pannus</b>) erodes cartilage and bone. It '
  'causes a symmetrical polyarthritis of the small joints of the hands and feet, with morning stiffness, and often disease outside the '
  'joints. Untreated, it destroys joints within the first 2 years, so disease-modifying drugs, above all <b>methotrexate</b>, are started '
  'as soon as the diagnosis is made.'),
  [pick(ra, 'Rheumatoid arthritis: clinical features', 'Clinical features'),
   pick(ra, 'Investigations and classification', 'Investigations and classification'),
   ('band', 'Management'),
   pick(ra, 'Treatment of rheumatoid arthritis (EULAR 2022)', 'Treatment (EULAR 2022)'),
   pick(ra, 'Monitoring the response', 'Monitoring the response')])
W(9, 'osteoarthritis', 'Osteoarthritis', 'Osteoarthritis', 'Risk factors · joints affected · X-ray · treatment', L(
  '<b>Osteoarthritis</b> is the commonest joint disease. It is a degenerative disease in which the articular cartilage is lost and new bone '
  'forms at the joint margins, so the joint becomes painful and stiff with use. It mainly affects older and overweight people, in the '
  'knees, hips, hands and spine; exercise and weight loss are the core of treatment, and joint replacement relieves severe disease.'),
  split_at(ra, 'Osteoarthritis', 'Definition and risk factors',
           [('<table class="nbtab"><colgroup><col style="width:24%"><col></colgroup>\n<tr><th>Point</th>', 'Clinical features and treatment')]))
W(9, 'sle', 'Systemic Lupus Erythematosus', 'SLE', 'Clinical features · antibodies · treatment · lupus nephritis · pregnancy', sl['lead'],
  [pick(sl, 'Clinical features of SLE', 'Clinical features'),
   pick(sl, 'Investigations', 'Investigations'),
   ('band', 'Management'),
   pick(sl, 'Treatment of SLE (EULAR 2023)', 'Treatment (EULAR 2023)'),
   pick(sl, 'Lupus nephritis', 'Lupus nephritis'),
   pick(sl, 'Monitoring the response', 'Monitoring the response'),
   pick(sl, 'Drug-induced lupus and lupus in pregnancy', 'Drug-induced lupus and lupus in pregnancy')])
W(9, 'ctd', "Systemic Sclerosis and Other Connective Tissue Diseases", 'Connective tissue', "Systemic sclerosis · Sjögren's syndrome · myositis · Raynaud's phenomenon", L(
  'The <b>connective tissue diseases</b> are autoimmune diseases that affect many organs and share features such as Raynaud\'s '
  'phenomenon, arthralgia and positive antinuclear antibodies. Besides SLE, the main ones are <b>systemic sclerosis</b> (thickened skin and '
  'fibrosis of internal organs), <b>Sjögren\'s syndrome</b> (dry eyes and mouth) and the inflammatory myopathies. Each has a typical '
  'antibody that helps the diagnosis.'),
  [pick(sl, 'Other connective tissue diseases', 'Connective tissue diseases'),
   pick(sl, "Raynaud's phenomenon", "Raynaud's phenomenon")])
W(9, 'spa', 'Spondyloarthritis', 'Spondyloarthritis', 'Common features · ankylosing spondylitis · psoriatic and reactive arthritis', L(
  'The <b>spondyloarthritides</b> are a family of inflammatory diseases linked to <b>HLA-B27</b> that inflame the spine and sacroiliac '
  'joints, the sites where tendons attach to bone (<b>enthesitis</b>) and, asymmetrically, a few large joints. <b>Ankylosing spondylitis</b> '
  'is the main example; the others are psoriatic arthritis, reactive arthritis and the arthritis of inflammatory bowel disease. They '
  'cause inflammatory back pain in young adults, and rheumatoid factor is negative.'),
  [pick(sp, 'Common features of spondyloarthritis', 'Common features'),
   pick(sp, 'Ankylosing spondylitis', 'Ankylosing spondylitis')])
W(9, 'gout', 'Gout and Pseudogout', 'Gout', 'Causes · clinical features · diagnosis · treatment · calcium pyrophosphate disease', L(
  '<b>Crystal arthritis</b> is caused by crystals deposited in and around joints. In <b>gout</b> needle-shaped <b>urate</b> crystals form '
  'when the serum urate is high for years; the classic attack is an exquisitely painful, red, swollen big toe. In <b>pseudogout</b> '
  'calcium pyrophosphate crystals inflame a large joint, usually the knee, of an older person. Aspiration of the joint shows the crystals '
  'under polarised light; long-term urate lowering prevents gout attacks and joint damage.'),
  [pick(sp, 'Gout: causes and clinical features', 'Causes and clinical features of gout'),
   pick(sp, 'Diagnosis of gout', 'Diagnosis of gout'),
   pick(sp, 'Treatment of gout (ACR 2020, EULAR 2016)', 'Treatment of gout (ACR 2020, EULAR 2016)'),
   pick(sp, 'Monitoring the response in gout', 'Monitoring the response'),
   ('band', 'Pseudogout'),
   pick(sp, 'Pseudogout (calcium pyrophosphate deposition)', 'Calcium pyrophosphate deposition disease')])
W(9, 'vasculitis', 'Vasculitis', 'Vasculitis', "Classification · giant cell arteritis · Takayasu · PAN · ANCA vasculitis · Behçet's", va['lead'],
  [pick(va, 'Classification', 'Classification'),
   ('band', 'Large and medium vessel vasculitis'),
   pick(va, 'Giant cell arteritis and polymyalgia rheumatica', 'Giant cell arteritis and polymyalgia rheumatica'),
   pick(va, 'Takayasu arteritis and polyarteritis nodosa', 'Takayasu arteritis and polyarteritis nodosa'),
   ('band', 'Small vessel vasculitis'),
   pick(va, 'ANCA-associated vasculitis', 'ANCA-associated vasculitis'),
   pick(va, 'Monitoring the response', 'Monitoring the response'),
   pick(va, 'Cryoglobulinaemic vasculitis', 'Cryoglobulinaemic vasculitis'),
   ('band', 'Variable vessel vasculitis'),
   pick(va, "Behçet's disease", "Behçet's disease")])

# ---------------- Chapter 10: Medical Emergencies ----------------
po, ss = load('poisoning'), load('shock-sepsis')
W(10, 'poisoning', 'Poisoning', 'Poisoning', 'General approach · toxidromes · organophosphates · hair dye · paracetamol · antidotes',
  po['lead'].replace(', and bites by snakes and scorpions', '').replace(' and bites by snakes and scorpions', ''),
  [pick(po, 'General approach to the poisoned patient', 'General approach to the poisoned patient'),
   pick(po, 'Toxidromes', 'Toxidromes'),
   ('band', 'Common poisons'),
   pick(po, 'Organophosphate poisoning', 'Organophosphate poisoning'),
   pick(po, 'Hair dye (paraphenylenediamine) poisoning', 'Hair dye (paraphenylenediamine) poisoning'),
   pick(po, 'Paracetamol poisoning', 'Paracetamol poisoning'),
   pick(po, 'Other common poisons and antidotes', 'Other common poisons and antidotes')])
W(10, 'envenomation', 'Snake Bite and Scorpion Sting', 'Envenomation', 'Snake bite · antivenom · scorpion sting', L(
  'Bites by venomous snakes and stings by scorpions are common in rural Sudan, among farmers, herders and children. <b>Snake venom</b> may '
  'cause local swelling and tissue death, bleeding from a failure of clotting, or paralysis, depending on the species; '
  '<b>antivenom</b> is the only specific treatment and is given for systemic envenoming. <b>Scorpion stings</b> cause severe local pain, '
  'and in children a few cause a dangerous release of catecholamines with heart failure and pulmonary oedema.'),
  [pick(po, 'Snake bite', 'Snake bite'),
   pick(po, 'Scorpion sting', 'Scorpion sting')])
W(10, 'shock', 'Shock', 'Shock', 'Types of shock · general management', L(
  '<b>Shock</b> is acute circulatory failure in which the delivery of oxygen to the tissues does not meet their needs, causing cellular '
  'hypoxia, lactic acidosis and organ failure. It is recognised by low blood pressure and signs of poor perfusion: cold peripheries, '
  'confusion, low urine output and a raised lactate. The type of shock (hypovolaemic, cardiogenic, distributive or obstructive) decides '
  'whether the patient needs fluids, drugs that support the heart, vasopressors or relief of an obstruction.'),
  [pick(ss, 'Types of shock', 'Types of shock'),
   pick(ss, 'General management of shock', 'General management of shock')])
W(10, 'sepsis', 'Sepsis', 'Sepsis', 'Definitions · recognition · Surviving Sepsis Campaign · antibiotics · monitoring', L(
  '<b>Sepsis</b> is life-threatening organ dysfunction caused by a dysregulated host response to infection; <b>septic shock</b> is sepsis '
  'with hypotension that needs vasopressors and a raised lactate despite fluids. It is a leading cause of death in hospital. Every hour '
  'of delay in antibiotics raises the mortality, so sepsis is recognised early with simple bedside scores and treated at once with '
  'cultures, antibiotics, fluids and source control.'),
  [pick(ss, 'Sepsis: definitions and recognition', 'Definitions and recognition'),
   pick(ss, 'Initial management of sepsis (Surviving Sepsis Campaign 2021)', 'Initial management (Surviving Sepsis Campaign 2021)'),
   pick(ss, 'Monitoring the response in sepsis', 'Monitoring the response')])
W(10, 'anaphylaxis', 'Anaphylaxis', 'Anaphylaxis', 'Triggers · clinical features · adrenaline · monitoring', L(
  '<b>Anaphylaxis</b> is a severe, life-threatening, generalised hypersensitivity reaction. Mast cells release histamine and other '
  'mediators within minutes, causing swelling of the airway, bronchospasm and collapse of the circulation, usually with urticaria. '
  '<b>Intramuscular adrenaline</b> given early is the treatment that saves lives; antihistamines and steroids only follow.'),
  split_at(ss, 'Anaphylaxis (Resuscitation Council UK 2021)', 'Definition and triggers',
           [('<table class="nbtab"><colgroup><col style="width:24%"><col></colgroup>\n<tr><th>Problem</th>', 'Clinical features'),
            ('<h4>Treatment of anaphylaxis</h4>', 'Treatment (Resuscitation Council UK 2021)'),
            ('<h4>Monitoring the response</h4>', 'Monitoring the response')]))

check_used()
import pathlib
OLD = ['airways', 'thyroid', 'adrenal', 'upper-gi', 'glomerular', 'movement', 'fevers', 'spondylo', 'shock-sepsis']
for o in OLD:
    p = T / f'{o}.html'
    if p.exists(): p.unlink()
(T.parent / 'ch2_11_plan.json').write_text(json.dumps(PLAN, indent=1, ensure_ascii=False))
print({k: len(v) for k, v in PLAN.items()})
