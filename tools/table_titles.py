"""Medicine (owner, 9 Dec 2026: "not like textbook design … disorganized"): a table that followed another table directly had no title,
so it read as part of the first. Each such table gets its own small title (h4), found by its file and header. Safe to re-run."""
import re, glob, json
T = {
"adrenal|System / Features": "Clinical features of Cushing's syndrome",
"adrenal| / Features of Addison's disease": "Clinical features of Addison's disease",
"airways|GOLD grade / FEV1 (% predicted), with FEV1/FVC below 0.70": "GOLD grades of airflow limitation",
"aki|Step / Treatment (UK Kidney Association 2023)": "Emergency treatment of hyperkalaemia",
"anaemia|MCV / Causes": "Causes of anaemia by red cell size (MCV)",
"anaemia|Iron studies / Iron deficiency / Anaemia of chronic disease / Thalassaemia trait": "Iron studies in microcytic anaemia",
"arrhythmias|Score (without sex) / Decision": "Anticoagulation by CHA₂DS₂-VASc score",
"bleeding|Disorder / Platelets / PT / APTT / Other": "Coagulation tests in common bleeding disorders",
"bleeding|High INR on warfarin / Action (BSH)": "Management of a high INR on warfarin",
"cirrhosis|Treatment (EASL, AASLD) / Details": "Treatment of ascites",
"cirrhosis| / Details": "Hepatic encephalopathy",
"ckd|Stage / Urine albumin : creatinine ratio / Description": "Albuminuria categories",
"cns-infection|Step / Management (NICE 2024, ESCMID)": "Initial management of suspected meningitis",
"diabetes| / Type 1 / Type 2": "Type 1 and type 2 diabetes compared",
"diabetes|Regimen / Details": "Insulin regimens",
"dm-emergencies|Criterion (JBDS 2023, ADA 2024) / Value": "Diagnostic criteria for DKA",
"dm-emergencies| / Details": "Causes and features of hypoglycaemia",
"fevers|System / Complications": "Complications of typhoid fever",
"fevers|Test / Use": "Diagnosis of brucellosis",
"fevers|Category / Definition and care": "Dengue categories and care",
"fevers|Step / Assessment": "Stepwise assessment",
"fevers|Situation / Treatment": "Treatment of brucellosis",
"anaemia|Step / Treatment (BSG 2021)": "Treatment of iron deficiency",
"osce-neuro|Feature / Upper motor neuron lesion / Lower motor neuron lesion": "Upper and lower motor neuron lesions compared",
"pituitary|Treatment / Details": "Treatment of SIADH",
"ra|Synovial fluid / White cells per µL and other findings": "Synovial fluid analysis",
"glomerular|Measure / Details": "General measures in nephrotic syndrome",
"heart-failure|NYHA class / Breathlessness": "NYHA functional classification",
"heart-failure|Added treatment / When": "Further treatment in heart failure with reduced ejection fraction",
"hiv|Drug / Main side effects": "Side effects of antiretroviral drugs",
"hypertension|Retinopathy grade / Findings": "Grades of hypertensive retinopathy (Keith–Wagener–Barker)",
"ibd|Situation / Treatment (ECCO, BSG)": "Treatment of ulcerative colitis",
"ibd|Deficiency / Clinical result": "Deficiencies in malabsorption",
"ild|Treatment / Details": "Treatment of idiopathic pulmonary fibrosis",
"ild|Syndrome / Features": "Acute sarcoidosis syndromes",
"kala-azar|Drug / Main side effects": "Side effects of antileishmanial drugs",
"lung-cancer|Contraindications to surgery / Details": "Contraindications to surgery",
"movement|Cause / Clues": "Causes of parkinsonism",
"movement|Course / Details": "Clinical courses of multiple sclerosis",
"neuromuscular| / Myasthenic crisis / Cholinergic crisis": "Myasthenic and cholinergic crises compared",
"osce-abdomen|Stigmata of chronic liver disease / Signs": "Stigmata of chronic liver disease",
"osce-abdomen|Character of the liver / Likely causes": "Character of the liver and its causes",
"osce-abdomen|Size of the spleen / Causes": "Causes of splenomegaly by size",
"osce-cvs|Grade (Levine) / Description": "Grading of murmurs (Levine scale)",
"osce-neuro|Speech disorder / Features and site": "Disorders of speech",
"osce-neuro|Eye and pupil sign / Meaning": "Eye and pupil signs",
"osce-neuro|MRC grade / Power / MRC grade / Power": "MRC scale of muscle power",
"osce-neuro|Reflex / Root value": "Root values of the reflexes",
"osce-neuro|Landmark dermatome / Area": "Dermatome landmarks",
"osce-neuro|Sign of parkinsonism / Description": "Signs of parkinsonism",
"osce-resp|Respiratory causes of clubbing / Examples": "Respiratory causes of clubbing",
"pe|Wells score / Next step": "Next step by Wells score",
"pe|Duration / Details": "Duration of anticoagulation",
"pituitary|Diagnostic criteria / Value": "Diagnostic criteria for SIADH",
"pneumonia|Treatment / Details (BTS 2019)": "Treatment of bronchiectasis",
"poisoning|Step / Management": "Management of hair dye poisoning",
"ra|Pattern / Likely causes": "Causes by pattern of joint involvement",
"ra|System / Extra-articular features": "Extra-articular features of rheumatoid arthritis",
"ra|ACR/EULAR 2010 criteria (score 6 or more of 10 = RA) / Points": "ACR/EULAR 2010 classification criteria",
"ra|Drug / Main side effects and monitoring": "Side effects and monitoring of DMARDs",
"shock-sepsis|Likely source / Empirical antibiotics (adjust to local resistance)": "Empirical antibiotics by source",
"shock-sepsis|Step / Treatment": "Treatment of anaphylaxis",
"sickle|Measure / Details": "Long-term care in sickle cell disease",
"spinal-cord|Cord syndrome / Features": "Spinal cord syndromes",
"spinal-cord|Step / Details": "Diagnosis and treatment of motor neuron disease",
"spondylo|Stage / Features": "Stages and complications of gout",
"stroke|Brainstem syndrome / Features": "Brainstem stroke syndromes",
"stroke|Contraindications to thrombolysis / Examples": "Contraindications to thrombolysis",
"thyroid|Step / Treatment of thyroid storm (ICU)": "Treatment of thyroid storm",
"thyroid|System / Features": "Clinical features of hypothyroidism",
"upper-gi|Patient without alarm features / Management": "Management of dyspepsia without alarm features",
"upper-gi|Eradication (Maastricht VI 2022) / Regimen, all for 14 days": "Helicobacter pylori eradication regimens",
"upper-gi|Suspected variceal bleeding / Management (Baveno VII)": "Management of suspected variceal bleeding"
}
miss = 0
def t(h): return re.sub(r'<[^>]+>', '', h).strip()
for f in sorted(glob.glob('content/topics/*.html')):
    s = open(f).read(); fid = f.split('/')[-1][:-5]
    def rep(m):
        global miss
        ths = re.findall(r'<th[^>]*>(.*?)</th>', m.group(3), re.S)
        hd = ' / '.join(t(x) for x in ths)
        if 'Monitoring' in ths[0]:
            ttl = t(ths[0]); tab = m.group(2).replace('<th>' + ths[0] + '</th>', '<th>Assessment</th>', 1)
        else:
            ttl = T.get(fid + '|' + hd); tab = m.group(2)
            if not ttl: miss += 1; print('no title:', fid, hd); return m.group(0)
        return m.group(1) + '\n<h4>' + ttl + '</h4>\n' + tab
    s2 = re.sub(r'(</table>)\s*(<table[^>]*>\s*(?:<colgroup>.*?</colgroup>)?\s*<tr>(.*?)</tr>)', rep, s, flags=re.S)
    if s2 != s: open(f, 'w').write(s2)
print('missing', miss)
