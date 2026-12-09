"""Chapters 2–10 Rapid Review cards follow the restructured topics (Dec 2026, as ch1_split.py): the cards written by ch2.py … ch10.py for
the old joined topics are split and renamed to the new topics. `run(ch)` is called at the end of each chapter script."""
import os
from ch1_split import rd, wr, take, done, OUT

def rm(*ids):
    for i in ids:
        p = os.path.join(OUT, i + '.json')
        if os.path.exists(p): os.remove(p)

def run(ch):
    if ch == 2:
        aw, pn, pe, ild = rd('airways'), rd('pneumonia'), rd('pe'), rd('ild')
        wr('asthma', 'Asthma is <b>chronic airway inflammation with variable, reversible airflow obstruction</b> and over-reactive bronchi.',
           take(aw, [('Asthma: definition and triggers', 'Definition and triggers'), ('Clinical features and diagnosis', 'Clinical features and diagnosis'),
                     ('Obstructive and restrictive lung disease', 'Spirometry: obstructive and restrictive patterns'),
                     ('Stepwise treatment of asthma (GINA 2024)', 'Stepwise treatment (GINA 2024)'),
                     ('Severity of acute asthma (BTS/SIGN)', 'Severity of acute asthma (BTS/SIGN)'), ('Management of acute asthma', 'Management of acute asthma')]))
        wr('copd', 'COPD is <b>persistent, progressive airflow limitation from long exposure to smoke</b>, with chronic bronchitis and emphysema.',
           take(aw, [('COPD: definition, types and investigations', 'Definition, types and investigations'),
                     ('Drug treatment of stable COPD (GOLD 2025)', 'Drug treatment of stable COPD (GOLD 2025)'),
                     ('Non-drug treatment and long-term oxygen', 'Non-drug treatment and long-term oxygen'),
                     ('Acute exacerbation of COPD', 'Acute exacerbation of COPD'), ('Asthma and COPD compared', 'Asthma and COPD compared')]))
        done(aw)
        wr('pneumonia', pn['lead'], take(pn, [(s, s) for s in ['Classification and organisms', 'Clinical features', 'Special features of the organisms',
                     'Investigations', 'Severity assessment: CURB-65', 'Treatment of community-acquired pneumonia',
                     'Hospital-acquired and aspiration pneumonia']] + [('Complications of pneumonia', 'Complications')]))
        wr('bronchiectasis', 'Bronchiectasis is <b>permanent dilatation of the bronchi with chronic purulent sputum</b>; a lung abscess is a <b>pus-filled cavity of necrotic lung</b>.',
           take(pn, [('Bronchiectasis', 'Bronchiectasis'), ('Lung abscess', 'Lung abscess')]))
        done(pn)
        wr('pe', pe['lead'], take(pe, [(s, s) for s in ["Risk factors (Virchow's triad)", 'Clinical features', 'Initial investigations',
                     'Diagnostic pathway (ESC 2019, NICE)', 'Risk stratification and management', 'Anticoagulation']]))
        wr('pulm-htn', 'Pulmonary hypertension is a <b>raised pulmonary artery pressure</b> from heart, lung, thromboembolic or vascular disease, ending in cor pulmonale.',
           take(pe, [('Pulmonary hypertension', 'Definition, causes and treatment')]))
        done(pe)
        wr('ild', ild['lead'], take(ild, [(s, s) for s in ['Causes of interstitial lung disease', 'Idiopathic pulmonary fibrosis',
                     'Occupational lung disease and hypersensitivity pneumonitis', 'Drug-induced lung disease']]))
        wr('sarcoidosis', 'Sarcoidosis is a <b>multisystem disease of non-caseating granulomas</b>, mainly in the lungs and hilar nodes of young adults.',
           take(ild, [('Sarcoidosis: features and investigations', 'Clinical features and investigations'), ('Treatment of sarcoidosis', 'Treatment')]))
        done(ild); rm('airways')
    if ch == 3:
        de, th, ad = rd('dm-emergencies'), rd('thyroid'), rd('adrenal')
        wr('dm-emergencies', 'The hyperglycaemic emergencies are <b>diabetic ketoacidosis</b> (no insulin, ketoacidosis) and the <b>hyperosmolar hyperglycaemic state</b> (severe dehydration, high osmolality).',
           take(de, [('DKA: pathophysiology and precipitants', 'Pathophysiology and precipitating factors'),
                     ('DKA: clinical features and diagnosis', 'Clinical features and diagnosis of DKA'), ('Management of DKA (JBDS 2023)', 'Management of DKA (JBDS 2023)'),
                     ('Monitoring and complications of DKA treatment', 'Monitoring and complications of DKA treatment'),
                     ('Hyperosmolar hyperglycaemic state', 'Clinical features and diagnosis of HHS'), ('Management of HHS (JBDS 2022)', 'Management of HHS (JBDS 2022)')]))
        wr('hypoglycaemia', 'Hypoglycaemia is a <b>blood glucose below 70 mg/dL (3.9 mmol/L)</b>, usually from insulin or a sulfonylurea.',
           take(de, [('Hypoglycaemia: causes and features', 'Definition, causes and clinical features'), ('Treatment of hypoglycaemia (JBDS)', 'Treatment of hypoglycaemia (JBDS)')]))
        done(de)
        wr('thyrotoxicosis', "Thyrotoxicosis is the <b>clinical state caused by too much thyroid hormone</b>; Graves' disease is the commonest cause.",
           take(th, [('Thyroid function tests', 'Thyroid function tests'), ('Causes of hyperthyroidism', 'Causes'), ('Clinical features of hyperthyroidism', 'Clinical features'),
                     ('Treatment of hyperthyroidism', 'Treatment of hyperthyroidism'), ('Thyroid eye disease and thyroid storm', 'Thyroid eye disease and thyroid storm'),
                     ('Thyroiditis and other states', 'Thyroiditis and other thyroid states')]))
        wr('hypothyroidism', "Hypothyroidism is the <b>clinical state caused by too little thyroid hormone</b>, most often from Hashimoto's thyroiditis or iodine deficiency.",
           take(th, [('Hypothyroidism: causes and features', 'Causes and clinical features'), ('Treatment of hypothyroidism', 'Treatment of hypothyroidism'),
                     ('Myxoedema coma', 'Myxoedema coma')]))
        done(th)
        wr('cushing', "Cushing's syndrome is <b>long exposure to too much glucocorticoid</b>; steroid treatment is the commonest cause.",
           take(ad, [("Cushing's syndrome: causes and features", 'Causes and clinical features'), ("Investigations of Cushing's syndrome", 'Investigations'),
                     ("Treatment of Cushing's syndrome", "Treatment of Cushing's syndrome")]))
        wr('adrenal-insufficiency', "Adrenal insufficiency is a <b>lack of cortisol</b>, with a lack of aldosterone too when the adrenals are destroyed (Addison's disease).",
           take(ad, [('Adrenal insufficiency: causes and features', 'Causes and clinical features'),
                     ('Investigations and treatment of adrenal insufficiency', 'Investigations and treatment'), ('Adrenal crisis', 'Adrenal crisis')]))
        wr('endocrine-htn', 'Endocrine hypertension is <b>high blood pressure caused by hormone excess</b>, above all primary hyperaldosteronism and phaeochromocytoma.',
           take(ad, [(s, s) for s in ["Primary hyperaldosteronism (Conn's syndrome)", 'Phaeochromocytoma', 'Adrenal incidentaloma']]))
        done(ad); rm('thyroid', 'adrenal')
    if ch == 4:
        ug, hp, ib = rd('upper-gi'), rd('hepatitis'), rd('ibd')
        wr('peptic', 'Dyspepsia is <b>upper abdominal pain or discomfort</b>; a peptic ulcer is a <b>break in the gastric or duodenal mucosa</b>, mainly from H. pylori or NSAIDs.',
           take(ug, [(s, s) for s in ['Dyspepsia and alarm features', 'Gastro-oesophageal reflux disease', 'Helicobacter pylori', 'Peptic ulcer disease']]))
        wr('ugib', 'Upper GI bleeding is <b>bleeding from the oesophagus, stomach or duodenum</b>, shown by haematemesis or melaena.',
           take(ug, [('Upper GI bleeding: causes and assessment', 'Causes and assessment'), ('Management of upper GI bleeding', 'Management of upper GI bleeding')]))
        done(ug)
        wr('jaundice', 'Jaundice is <b>yellow skin and sclerae from a raised bilirubin</b>: pre-hepatic, hepatic or obstructive.',
           take(hp, [('Types of jaundice', 'Types of jaundice'), ('Investigation of jaundice', 'Investigation of jaundice')]))
        wr('hepatitis', 'Viral hepatitis is <b>liver inflammation caused by the hepatitis viruses A–E</b>; B, C and D may become chronic.',
           take(hp, [(s, s) for s in ['Hepatitis viruses compared', 'Hepatitis B serology', 'Chronic hepatitis B', 'Hepatitis C', 'Acute liver failure']]))
        done(hp)
        wr('ibd', "Inflammatory bowel disease is <b>chronic relapsing gut inflammation</b>: ulcerative colitis (colon, mucosa) and Crohn's disease (any part, whole wall).",
           take(ib, [("Crohn's disease versus ulcerative colitis", "Crohn's disease and ulcerative colitis compared"), ('Extra-intestinal features', 'Extra-intestinal features'),
                     ('Investigations', 'Investigations'), ('Management of ulcerative colitis', 'Management of ulcerative colitis'),
                     ("Management of Crohn's disease", "Management of Crohn's disease"), ('Colorectal cancer surveillance in IBD', 'Colorectal cancer surveillance')]))
        wr('malabsorption', 'Malabsorption is <b>failure to digest or absorb nutrients</b> in the small intestine, with steatorrhoea, weight loss and deficiencies.',
           take(ib, [('Malabsorption: causes and features', 'Causes and clinical features'), ('Coeliac disease', 'Coeliac disease'),
                     ('Irritable bowel syndrome (differential diagnosis)', 'Irritable bowel syndrome')]))
        done(ib); rm('upper-gi')
    if ch == 5:
        gl, el = rd('glomerular'), rd('electrolytes')
        wr('nephrotic', 'Nephrotic syndrome is <b>proteinuria over 3.5 g a day, albumin below 3 g/dL and oedema</b>, usually with high cholesterol.',
           take(gl, [('Nephrotic versus nephritic syndrome', 'Nephrotic and nephritic syndromes compared'), ('Causes of nephrotic syndrome', 'Causes of nephrotic syndrome'),
                     ('Complications and management of nephrotic syndrome', 'Complications and management')]))
        wr('glomerulonephritis', 'Glomerulonephritis is <b>immune inflammation of the glomeruli</b>, presenting as the nephritic syndrome, haematuria or rapidly progressive kidney failure.',
           take(gl, [(s, s) for s in ['Post-streptococcal glomerulonephritis', 'IgA nephropathy and IgA vasculitis', 'Other glomerulonephritides',
                                      'Rapidly progressive glomerulonephritis']]))
        done(gl)
        wr('electrolytes', 'The serum sodium reflects <b>water balance</b>; the serum potassium controls the <b>resting potential of nerve and muscle</b>.',
           take(el, [('Normal values', 'Normal values'), ('Hyponatraemia: causes', 'Causes of hyponatraemia'), ('Hyponatraemia: treatment', 'Treatment of hyponatraemia'),
                     ('Hypernatraemia', 'Hypernatraemia'), ('Hypokalaemia and hyperkalaemia', 'Hypokalaemia and hyperkalaemia')]))
        wr('acid-base', 'The arterial pH is kept at <b>7.35–7.45</b> by the lungs (carbon dioxide) and the kidneys (bicarbonate).',
           take(el, [('Reading an arterial blood gas', 'Reading an arterial blood gas'), ('Causes of acid–base disorders', 'Causes of acid–base disorders')]))
        done(el); rm('glomerular')
    if ch == 6:
        cn, nm, mv = rd('cns-infection'), rd('neuromuscular'), rd('movement')
        wr('headache', 'Most headaches are <b>primary</b> (migraine, tension-type, cluster); red flags point to a <b>secondary</b>, dangerous cause.',
           take(cn, [('Red flags in headache', 'Red flags in headache'), ('Primary headaches', 'Primary headaches'),
                     ('Raised intracranial pressure without a mass', 'Idiopathic intracranial hypertension')]))
        wr('cns-infection', 'Meningitis is <b>inflammation of the meninges</b>, encephalitis <b>inflammation of the brain</b>; bacterial meningitis needs antibiotics at once.',
           take(cn, [(s, s) for s in ['Bacterial meningitis', 'Cerebrospinal fluid findings', 'Tuberculous meningitis', 'Encephalitis and brain abscess']]))
        done(cn)
        wr('neuropathy', 'Peripheral neuropathy is <b>disease of the peripheral nerves</b>: distal weakness, glove-and-stocking sensory loss, reduced reflexes.',
           take(nm, [('Locating lower motor neuron weakness', 'Locating lower motor neuron weakness'), ('Peripheral neuropathy', 'Causes and clinical features'),
                     ('Guillain–Barré syndrome', 'Guillain–Barré syndrome')]))
        wr('neuromuscular', 'Myasthenia gravis causes <b>fatigable weakness</b> from antibodies to acetylcholine receptors; myopathies cause <b>proximal weakness</b>.',
           take(nm, [('Myasthenia gravis', 'Myasthenia gravis'), ('Myopathies', 'Myopathies')]))
        done(nm)
        wr('parkinson', "Parkinson's disease is <b>degeneration of the dopamine neurons of the substantia nigra</b>: bradykinesia, rigidity and resting tremor.",
           take(mv, [('Parkinsonism: features and causes', 'Clinical features and causes'), ("Treatment of Parkinson's disease", "Treatment of Parkinson's disease")]))
        wr('ms', 'Multiple sclerosis is <b>autoimmune demyelination of the central nervous system</b>, with lesions separated in time and space.',
           take(mv, [('Multiple sclerosis: features', 'Clinical features'), ('Multiple sclerosis: diagnosis and treatment', 'Diagnosis and treatment')]))
        wr('other-neuro', "Bell's palsy, Wernicke's encephalopathy, cerebellar disease, dementia and chronic subdural haematoma are <b>recognised from a typical picture</b>.",
           take(mv, [('Other common neurological conditions', 'Other common neurological disorders')]))
        done(mv); rm('movement')
    if ch == 7:
        an, sk, bl = rd('anaemia'), rd('sickle'), rd('bleeding')
        wr('anaemia', an['lead'], take(an, [(s, s) for s in ['Clinical features and approach', 'Iron deficiency anaemia', 'Megaloblastic anaemia',
                     'Aplastic anaemia and pancytopenia', 'Red cell transfusion']]))
        wr('haemolytic', 'Haemolytic anaemia is anaemia from <b>early destruction of red cells</b>, with reticulocytosis, raised unconjugated bilirubin and LDH.',
           take(an, [('Haemolytic anaemia: recognition', 'Recognition of haemolysis'), ('Causes of haemolytic anaemia', 'Causes of haemolytic anaemia')]))
        done(an)
        wr('sickle', 'Sickle cell disease is an <b>inherited haemoglobin disorder (HbS)</b>: rigid sickled cells block small vessels and haemolyse.',
           take(sk, [(s, s) for s in ['Genetics and diagnosis', 'Acute complications', 'Management of acute crises', 'Chronic complications and long-term care']]))
        wr('thalassaemia', 'In thalassaemia <b>too little of one globin chain is made</b>: small, pale red cells; the major form needs transfusion and chelation.',
           take(sk, [('Types of thalassaemia', 'Types of thalassaemia'), ('Treatment of transfusion-dependent thalassaemia', 'Treatment of transfusion-dependent thalassaemia')]))
        done(sk)
        wr('bleeding', bl['lead'], take(bl, [(s, s) for s in ['Coagulation tests', 'Thrombocytopenia', 'Immune thrombocytopenia',
                     'Haemophilia and von Willebrand disease', 'Disseminated intravascular coagulation']]))
        wr('thrombosis', 'Thrombophilia is a <b>tendency to thrombosis</b>; anticoagulants prevent and treat thrombosis at the cost of bleeding.',
           take(bl, [('Thrombophilia and antiphospholipid syndrome', 'Thrombophilia and antiphospholipid syndrome'), ('Anticoagulant drugs', 'Anticoagulant drugs')]))
        done(bl)
    if ch == 8:
        sh, fv = rd('schisto'), rd('fevers')
        wr('schisto', 'Schistosomiasis is infection with <b>blood flukes whose trapped eggs cause granulomas and fibrosis</b> of the liver, gut or bladder.',
           take(sh, [(s, s) for s in ['Life cycle and pathogenesis', 'Clinical stages', 'Investigations', 'Treatment and monitoring']]))
        wr('gi-infection', 'Dysentery is <b>diarrhoea with blood and mucus</b> from Shigella or Entamoeba histolytica; amoebae may cause a liver abscess.',
           take(sh, [(s, s) for s in ['Amoebic and bacillary dysentery', 'Amoebic liver abscess', 'Common intestinal parasites']]))
        done(sh)
        wr('typhoid', 'Enteric fever is <b>systemic infection with Salmonella Typhi or Paratyphi</b>, spread by contaminated food and water.',
           take(fv, [('Typhoid and paratyphoid fever', 'Cause, clinical features and complications'), ('Diagnosis of enteric fever', 'Diagnosis'),
                     ('Treatment of enteric fever', 'Treatment'), ('Monitoring the response in enteric fever', 'Monitoring the response')]))
        wr('brucellosis', 'Brucellosis is a <b>zoonosis from raw milk and animal contact</b>: undulant fever, sweats, back pain, splenomegaly.',
           take(fv, [('Brucellosis (undulant or Malta fever)', 'Clinical features, diagnosis and treatment')]))
        wr('viral-fevers', 'Dengue and the viral haemorrhagic fevers are <b>mosquito- or blood-borne viral fevers</b> that cause outbreaks; care is mainly supportive.',
           take(fv, [('Dengue (WHO classification)', 'Dengue (WHO classification)'), ('Other viral and haemorrhagic fevers', 'Other viral and haemorrhagic fevers')]))
        wr('puo', 'Pyrexia of unknown origin is <b>fever over 38.3 °C for more than 3 weeks</b> without a cause after basic investigation.',
           take(fv, [('Approach to prolonged fever (pyrexia of unknown origin)', 'Causes and assessment')]))
        done(fv); rm('fevers')
    if ch == 9:
        ra, sl, sp = rd('ra'), rd('sle'), rd('spondylo')
        wr('joint-approach', 'Joint disease is diagnosed from its <b>pattern</b>; one acutely hot, swollen joint is <b>septic arthritis</b> until proved otherwise.',
           take(ra, [('Approach to joint disease', 'Approach to joint disease'), ('Septic arthritis', 'Septic arthritis')]))
        wr('ra', 'Rheumatoid arthritis is a <b>chronic autoimmune synovitis</b>: symmetrical small-joint polyarthritis that erodes bone unless treated early.',
           take(ra, [('Rheumatoid arthritis: clinical features', 'Clinical features'), ('Investigations and classification', 'Investigations and classification'),
                     ('Treatment of rheumatoid arthritis (EULAR 2022)', 'Treatment (EULAR 2022)'), ('Monitoring the response', 'Monitoring the response')]))
        wr('osteoarthritis', 'Osteoarthritis is <b>loss of articular cartilage with new bone at the joint margins</b>, the commonest joint disease.',
           take(ra, [('Osteoarthritis', 'Clinical features and treatment')]))
        done(ra)
        wr('sle', sl['lead'], take(sl, [('Clinical features of SLE', 'Clinical features'), ('Investigations', 'Investigations'), ('Treatment of SLE (EULAR 2023)', 'Treatment (EULAR 2023)'),
                     ('Lupus nephritis', 'Lupus nephritis'), ('Monitoring the response', 'Monitoring the response'),
                     ('Drug-induced lupus and lupus in pregnancy', 'Drug-induced lupus and lupus in pregnancy')]))
        wr('ctd', "The other connective tissue diseases are <b>systemic sclerosis, Sjögren's syndrome and the inflammatory myopathies</b>, each with a typical antibody.",
           take(sl, [('Other connective tissue diseases', "Systemic sclerosis, Sjögren's syndrome and myositis"), ("Raynaud's phenomenon", "Raynaud's phenomenon")]))
        done(sl)
        wr('spa', 'The spondyloarthritides are <b>HLA-B27-linked inflammatory diseases of the spine, sacroiliac joints and entheses</b>.',
           take(sp, [('Common features of spondyloarthritis', 'Common features'), ('Ankylosing spondylitis', 'Ankylosing spondylitis')]))
        wr('gout', 'Gout is arthritis from <b>urate crystals</b>; pseudogout from <b>calcium pyrophosphate crystals</b>.',
           take(sp, [('Gout: causes and clinical features', 'Causes and clinical features of gout'), ('Diagnosis of gout', 'Diagnosis of gout'),
                     ('Treatment of gout (ACR 2020, EULAR 2016)', 'Treatment of gout (ACR 2020, EULAR 2016)'), ('Monitoring the response in gout', 'Monitoring the response'),
                     ('Pseudogout (calcium pyrophosphate deposition)', 'Calcium pyrophosphate deposition disease')]))
        done(sp); rm('spondylo')
    if ch == 10:
        po, ss = rd('poisoning'), rd('shock-sepsis')
        wr('poisoning', po['lead'], take(po, [(s, s) for s in ['General approach to the poisoned patient', 'Toxidromes', 'Organophosphate poisoning',
                     'Hair dye (paraphenylenediamine) poisoning', 'Paracetamol poisoning', 'Other common poisons and antidotes']]))
        wr('envenomation', 'Snake venom causes <b>local tissue damage, bleeding or paralysis</b>; antivenom is the only specific treatment.',
           take(po, [('Snake bite', 'Snake bite'), ('Scorpion sting', 'Scorpion sting')]))
        done(po)
        wr('shock', 'Shock is <b>acute circulatory failure</b> in which oxygen delivery does not meet the needs of the tissues.',
           take(ss, [('Types of shock', 'Types of shock'), ('General management of shock', 'General management of shock')]))
        wr('sepsis', 'Sepsis is <b>life-threatening organ dysfunction from a dysregulated response to infection</b>.',
           take(ss, [('Sepsis: definitions and recognition', 'Definitions and recognition'), ('Initial management of sepsis (SSC 2021)', 'Initial management (Surviving Sepsis Campaign 2021)'),
                     ('Monitoring the response in sepsis', 'Monitoring the response')]))
        wr('anaphylaxis', 'Anaphylaxis is a <b>severe, life-threatening, generalised hypersensitivity reaction</b>; IM adrenaline saves lives.',
           take(ss, [('Anaphylaxis (Resuscitation Council UK 2021)', 'Recognition and treatment')]))
        done(ss); rm('shock-sepsis')
