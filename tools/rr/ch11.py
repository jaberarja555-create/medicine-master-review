import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from mk import S, card

card('osce-history', 'The medical history is taken in a <b>fixed order</b>, and the long case is presented as a short story that ends with a <b>diagnosis in four parts</b>: the disease, its cause, its complications and the functional state.', [
 S('History order', ['Personal data → <b>presenting complaint</b> with duration → history of presenting illness → systemic review → past medical and surgical history → drugs and allergies → family history → social history (smoking, alcohol, occupation, travel, residence)']),
 S('History of the presenting illness', ['Analyse pain with <b>SOCRATES</b>: site, onset, character, radiation, associated symptoms, timing, exacerbating and relieving factors, severity',
   'Ask about risk factors, previous episodes, investigations and treatment, and the effect on daily life']),
 S('Symptoms of each system', ['Cardiovascular: chest pain, breathlessness, orthopnoea, PND, palpitations, syncope, oedema', 'Respiratory: cough, sputum, haemoptysis, wheeze, chest pain',
   'GI: dysphagia, vomiting, haematemesis, melaena, jaundice, abdominal pain, bowel change', 'Neurological: headache, fits, weakness, numbness, speech, vision, sphincters']),
 S('Presenting a long case', ['Name, age, occupation, residence, presenting complaint and duration', 'Positive findings first, then relevant negatives', 'Summary in one or two sentences, then the diagnosis and differential, then a plan'],
   sc=['"A 45-year-old farmer from an irrigated area presents with haematemesis…" → finish with <b>disease, cause, complications and functional state</b>']),
])

card('osce-cvs', 'The cardiovascular examination moves from the <b>general and peripheral signs</b> (hands, pulse, BP, face, JVP) to the <b>precordium</b> (inspection, palpation, auscultation), then the lung bases, liver and ankles.', [
 S('Preparation and peripheral signs', ['Wash hands, introduce, consent, patient at <b>45°</b>, chest exposed', 'Hands: <b>clubbing</b> (endocarditis, cyanotic heart disease), splinter haemorrhages, Osler\'s nodes, Janeway lesions, tar staining, xanthomata',
   'Face: malar flush (mitral stenosis), central cyanosis, xanthelasma, corneal arcus']),
 S('Pulse and blood pressure', ['Rate, rhythm, character, volume, radio-radial and radio-femoral delay', '<b>Slow-rising</b>: aortic stenosis · <b>Collapsing</b>: aortic regurgitation · <b>Bisferiens</b>: mixed aortic disease, HCM · <b>Pulsus alternans</b>: severe LV failure · <b>Pulsus paradoxus</b>: tamponade, severe asthma']),
 S('Jugular venous pressure', ['Patient at 45°, head turned left; vertical height above the sternal angle (normal under 3–4 cm)', '<b>Raised</b>: right heart failure, fluid overload, tamponade, constrictive pericarditis, SVC obstruction (non-pulsatile)',
   'Giant <b>V waves</b>: tricuspid regurgitation · <b>Cannon waves</b>: complete heart block · Absent a wave: AF · <b>Kussmaul\'s sign</b>: constrictive pericarditis']),
 S('Precordium and auscultation', ['Apex: displaced (volume overload: MR, AR, dilated ventricle), <b>heaving</b> (pressure overload: AS, hypertension), <b>tapping</b> (mitral stenosis)', 'Parasternal heave: right ventricular hypertrophy; thrills',
   'Listen in all four areas with the diaphragm and the bell (apex with the patient on the <b>left side</b> for mitral stenosis; left sternal edge sitting forward in expiration for aortic regurgitation)',
   'Third sound: heart failure, MR · Fourth sound: stiff ventricle (hypertension, AS)']),
 S('Murmurs', ['Ejection systolic: <b>aortic stenosis</b> (radiates to carotids), pulmonary stenosis, flow murmur, HCM', 'Pansystolic: <b>mitral regurgitation</b> (to axilla), tricuspid regurgitation, VSD',
   'Early diastolic: <b>aortic regurgitation</b>, pulmonary regurgitation (Graham Steell) · Mid-diastolic: <b>mitral stenosis</b>, Austin Flint',
   'Levine grades 1–6 (grade 4 and above have a thrill); describe timing, site, radiation, grade, pitch and manoeuvres']),
 S('Signs of severity and the full diagnosis', ['Severity: symptoms, pulse character, apex position, heart failure, pulmonary hypertension (loud P2), AF', 'Full diagnosis: <b>lesion, cause, complications, functional class</b>'],
   sc=['"Rheumatic mitral stenosis, severe, in atrial fibrillation with pulmonary hypertension, NYHA class III" → a complete cardiovascular diagnosis']),
])

card('osce-resp', 'The respiratory examination gathers the <b>trachea, chest movement, percussion note, breath sounds and vocal resonance</b> into one pattern that names the lung or pleural lesion, always comparing the two sides.', [
 S('General inspection and hands', ['Respiratory rate (12–20/min), accessory muscles, cyanosis, sputum pot, inhalers and oxygen', 'Hands: clubbing, tar staining, wasting of small hand muscles (Pancoast), <b>flapping tremor</b> (CO2 retention)',
   'Face and neck: Horner\'s syndrome, SVC obstruction, raised JVP (cor pulmonale), lymph nodes'],
   tr=['Clubbing is not caused by uncomplicated COPD, asthma or TB']),
 S('Inspection of the chest', ['Barrel chest (hyperinflation), kyphoscoliosis, scars (thoracotomy, drains), reduced movement on one side (the side of the lesion)']),
 S('Palpation and percussion', ['<b>Trachea</b> central or deviated; expansion (normally 5 cm or more); tactile fremitus',
   'Percussion: <b>stony dull</b> (effusion), dull (consolidation, collapse, fibrosis), <b>hyper-resonant</b> (pneumothorax, emphysema)']),
 S('Auscultation', ['<b>Bronchial breathing</b>: consolidation, collapse with a patent bronchus, above an effusion, dense fibrosis', '<b>Fine end-inspiratory crackles</b>: fibrosis, pulmonary oedema · <b>Coarse crackles</b>: bronchiectasis, pneumonia',
   'Wheeze: asthma, COPD; fixed monophonic wheeze: a narrowed bronchus · Stridor: upper airway obstruction (emergency)', 'Vocal resonance increased (with <b>whispering pectoriloquy</b>) over consolidation, reduced over effusion and pneumothorax']),
 S('Patterns of physical signs', ['<b>Consolidation</b>: trachea central, dull, bronchial breathing, increased vocal resonance', '<b>Pleural effusion</b>: trachea pushed away (large), stony dull, absent breath sounds and vocal resonance',
   '<b>Pneumothorax</b>: hyper-resonant, absent breath sounds, trachea pushed away in tension', '<b>Collapse</b> (blocked bronchus): trachea <b>pulled towards</b>, dull, reduced breath sounds',
   '<b>Fibrosis</b>: trachea pulled towards (upper lobe), fine crackles · <b>COPD</b>: hyperinflation, hyper-resonant, reduced breath sounds, wheeze']),
 S('Completing the examination', ['Examine the back sitting forward; sacral and ankle oedema, JVP, calves', 'Mention saturation, peak flow, sputum, temperature chart and the chest X-ray']),
])

card('osce-abdomen', 'The medical abdominal examination looks for <b>chronic liver disease, portal hypertension, enlarged organs and ascites</b>; the hands, face and chest often give the diagnosis before the abdomen is touched.', [
 S('Preparation and general inspection', ['Patient flat with one pillow; expose from nipples to groins', 'Hands: clubbing, leukonychia, palmar erythema, Dupuytren\'s contracture, <b>flapping tremor</b>',
   'Face: jaundice, pallor, Kayser–Fleischer rings, xanthelasma, parotid swelling · Chest: spider naevi, gynaecomastia, Virchow\'s node'],
   tr=['<b>Schistosomal periportal fibrosis</b>: huge spleen, left-lobe liver, varices but no stigmata of chronic liver disease']),
 S('Inspection of the abdomen', ['Distension (fat, fluid, flatus, faeces, fetus), everted umbilicus, scars', 'Dilated veins: flow <b>away from the umbilicus</b> = portal hypertension; flow <b>upwards</b> = IVC obstruction']),
 S('Palpation and the liver', ['Start in the <b>right iliac fossa</b> and move up with each breath', 'Describe size (cm below costal margin, span), edge, surface, consistency, tenderness, pulsation, bruit',
   'Tender smooth liver: right heart failure, hepatitis, abscess · Hard irregular: metastases, HCC · <b>Pulsatile</b>: tricuspid regurgitation · Left lobe enlargement: schistosomiasis, HCC'],
   tr=['A liver below the costal margin may be pushed down by hyperinflation: percuss the upper border']),
 S('The spleen and the kidneys', ['Spleen: from the right iliac fossa towards the left costal margin; notch, cannot get above it, dull, not ballotable', 'Kidney: ballotable, can get above it, resonant (bowel in front)',
   '<b>Massive splenomegaly</b> (over 8 cm): hyper-reactive malarial splenomegaly, kala-azar, CML, myelofibrosis, schistosomal portal hypertension', 'Both kidneys enlarged: adult polycystic kidney disease']),
 S('Percussion and ascites', ['<b>Shifting dullness</b>: most reliable sign of moderate ascites · <b>Fluid thrill</b>: large tense ascites only', '<b>SAAG 1.1 g/dL or more</b>: portal hypertension (cirrhosis, heart failure, Budd–Chiari); under 1.1: TB peritonitis, malignancy, nephrotic syndrome',
   'Diagnostic tap: neutrophils 250/mm³ or more = spontaneous bacterial peritonitis'],
   tr=['Ultrasound detects about 100 mL; absent signs do not exclude ascites']),
 S('Auscultation and completing the examination', ['Bowel sounds; <b>bruit over the liver</b> (HCC, alcoholic hepatitis); venous hum (portal hypertension); friction rub (splenic infarct)', 'Hernial orifices, genitalia, rectal examination, legs, urine dipstick']),
])

card('osce-neuro', 'The neurological examination asks <b>where the lesion is</b> (brain, brainstem, cord, root, nerve, junction or muscle) from the pattern of signs, and <b>what it is</b> from the history.', [
 S('Higher functions and speech', ['GCS (8 or less = coma), orientation, handedness', '<b>Dysarthria</b>: articulation (cerebellar, bulbar, pseudobulbar, parkinsonian)',
   '<b>Expressive (Broca\'s) aphasia</b>: non-fluent, understanding kept · <b>Receptive (Wernicke\'s)</b>: fluent but meaningless, poor understanding']),
 S('Cranial nerves', ['II: acuity, fields (<b>bitemporal hemianopia</b> = chiasm; homonymous = tract or radiation), pupils, fundi', 'III palsy: ptosis, eye down and out; <b>dilated pupil = compression</b> (aneurysm); pupil spared = diabetes',
   'VI palsy: false localising sign of raised ICP', 'VII: UMN palsy <b>spares the forehead</b>; LMN (Bell\'s) involves it',
   'Jaw (V) and tongue (XII) deviate <b>towards</b> the lesion; uvula (X) is pulled <b>away</b>']),
 S('Motor examination of the limbs', ['Inspection, pronator drift, tone, power (MRC 0–5), reflexes, plantars, coordination', 'UMN: spasticity, brisk reflexes, clonus, extensor plantar · LMN: wasting, fasciculation, flaccidity, absent reflexes',
   'Spasticity (pyramidal, clasp-knife) versus rigidity (extrapyramidal, lead-pipe or cogwheel)', 'Root values: ankle S1–2, knee L3–4, biceps C5–6, triceps C7–8'],
   tr=['Early after stroke or cord injury the limb is flaccid with absent reflexes (shock phase)', 'MND: mixed UMN and LMN signs with no sensory loss']),
 S('Sensory examination', ['Spinothalamic (pain, temperature) crosses at the cord level; dorsal columns (vibration, position) cross in the medulla', 'Glove and stocking: neuropathy · Sensory level: cord · Dissociated loss: syringomyelia',
   'Landmarks: C6 thumb, C7 middle finger, C8 little finger, T4 nipple, T10 umbilicus, L5 big toe, S1 lateral foot']),
 S('Cerebellar signs and gait', ['<b>DANISH</b>: dysdiadochokinesia, ataxia, nystagmus, intention tremor, slurred speech, hypotonia; same side as the lesion',
   'Gaits: hemiplegic (circumduction), parkinsonian (shuffling, festination), cerebellar (broad-based), sensory ataxic (stamping), high-stepping (foot drop), waddling (proximal myopathy)'],
   tr=['<b>Romberg\'s test</b> is positive in sensory ataxia (dorsal columns, neuropathy), not in cerebellar disease']),
 S('Localising the lesion', ['Hemiplegia with UMN facial palsy on the same side: <b>opposite hemisphere</b>', '<b>Crossed signs</b>: brainstem', 'Paraplegia with a sensory level and bladder loss: <b>spinal cord</b>',
   'Ascending flaccid weakness, absent reflexes: <b>Guillain–Barré</b> · Fatigable ptosis and diplopia: <b>myasthenia</b> · Proximal weakness with normal sensation: <b>myopathy</b>']),
])
print('ch11 done')
