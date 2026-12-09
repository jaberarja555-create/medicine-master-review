"""Pictures from the owner's resources (owner, 9 Dec 2026: "can't you add images from the resources I gave you").
Source pictures were extracted into SRC (owner's OneNote notes: own/, Kibreet part 1: kb1/, part 2: kb2/) and are copied to
content/img/r_<name>.jpg (cropped where a printed label, slide title or copyright line was baked in, at most 900 px wide).
Each picture goes at the end of its section; pictures of one section stand in one row. Re-running replaces what an earlier run added.
Figures in every topic are then numbered in reading order (Figure <topic no>.<n>)."""
import re, os, sys, json, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
T = ROOT / 'content' / 'topics'
IMG = ROOT / 'content' / 'img'

# (source, name, topic, section, caption, crop (left, top, right, bottom) as fractions)
F = [
 # Cardiology
 ('kb1/k-055-117731.png', 'ie_splinter', 'endocarditis', 'Clinical features', '<b>Splinter haemorrhages</b>: thin red-brown lines under the nail.'),
 ('kb1/k-055-117732.png', 'ie_osler', 'endocarditis', 'Clinical features', '<b>Osler node</b>: a tender red nodule on the finger pulp.'),
 ('kb1/k-055-117733.png', 'ie_janeway', 'endocarditis', 'Clinical features', '<b>Janeway lesions</b>: painless red macules on the palm.'),
 ('kb1/k-064-137503.png', 'ms_cxr', 'valvular', 'Mitral stenosis', 'Chest X-ray in mitral stenosis: the enlarged left atrium gives a <b>double contour</b> at the right heart border and a straight left heart border (enlarged left atrial appendage).', (0.03, 0.13, 0.97, 0.79)),
 ('kb1/k-063-135305.png', 'ms_pmitrale', 'valvular', 'Mitral stenosis', 'ECG lead II: broad, notched P waves (<b>P mitrale</b>) from left atrial enlargement.'),
 ('kb1/k-074-159464.png', 'hf_cxr', 'heart-failure', 'Chest X-ray in pulmonary oedema', 'Chest X-ray in heart failure: cardiomegaly, upper lobe diversion, Kerley B lines and pleural effusions.'),
 ('kb1/k-074-159465.png', 'hf_cxr_draw', 'heart-failure', 'Chest X-ray in pulmonary oedema', 'The same signs drawn: bat\'s-wing alveolar oedema, Kerley B lines, cardiomegaly and effusion.'),
 ('kb2/k-041-070.png', 'ecg_flutter', 'arrhythmias', 'Narrow-complex tachycardias', 'Atrial flutter with 2:1 block: saw-tooth flutter waves (arrows) and a regular ventricular rate of about 150/min.'),
 ('kb2/k-037-069.png', 'ecg_af', 'arrhythmias', 'Atrial fibrillation: causes and classification', 'Atrial fibrillation (top): no P waves and an irregularly irregular rhythm. Atrial flutter (bottom): regular saw-tooth waves.'),
 ('kb2/k-042-072.png', 'ecg_vt', 'arrhythmias', 'Ventricular tachycardia', 'Ventricular tachycardia: a regular, broad-complex tachycardia.'),
 ('kb2/k-043-073.png', 'ecg_tdp', 'arrhythmias', 'Torsades de pointes and the long QT syndrome', 'Torsades de pointes: broad complexes that twist around the baseline, changing in height.'),
 ('kb2/k-044-074.png', 'ecg_avblock', 'arrhythmias', 'Sinus bradycardia and atrioventricular block', 'Second-degree AV block: Mobitz I (PR lengthens until a beat is dropped), Mobitz II (sudden dropped beat with a fixed PR) and 2:1 block.'),
 ('kb1/k-089-192410.png', 'hcm_draw', 'cardiomyopathy', 'Hypertrophic cardiomyopathy', 'Normal heart (left) and hypertrophic cardiomyopathy (right): a thick interventricular septum and a small left ventricular cavity.'),
 ('own/image53.jpeg', 'aorta_dissection', 'aorta', 'Causes and classification', 'Stanford classification of aortic dissection: <b>type A</b> involves the ascending aorta (emergency surgery); <b>type B</b> starts beyond the left subclavian artery (usually medical treatment). The labels show the effects of the dissection.', (0.0, 0.0, 1.0, 0.96)),
 ('own/image52.jpeg', 'aorta_aneurysm', 'aorta', 'Types and clinical features', 'Types of aortic aneurysm (abdominal, dilated thoracic, saccular thoracic) and their local effects: compression, aortic regurgitation, thrombosis and embolism.'),
 # Respiratory
 ('kb1/k-205-445011.png', 'spiro_curves', 'airways', 'Obstructive and restrictive lung disease', 'Spirometry curves: obstruction lowers FEV1 more than FVC (low ratio); restriction lowers both (normal or high ratio).'),
 ('kb1/k-189-409872.png', 'pleura_effusion', 'pleura', 'Investigations', 'Large right pleural effusion: dense opacity with a meniscus, the trachea and mediastinum pushed to the opposite side.', (0.005, 0.02, 0.53, 0.66)),
 ('kb1/k-192-416461.png', 'pneumothorax', 'pleura', 'Diagnosis', 'Pneumothorax: no lung markings beyond the edge of the collapsed lung (arrows).'),
 ('kb1/k-226-491131.png', 'ipf_hrct', 'ild', 'Idiopathic pulmonary fibrosis', 'High-resolution CT in idiopathic pulmonary fibrosis: basal, subpleural <b>honeycombing</b> and traction bronchiectasis.'),
 ('kb1/k-224-486738.png', 'lupus_pernio', 'ild', 'Definition and clinical features', '<b>Lupus pernio</b>: a violaceous plaque on the nose in chronic sarcoidosis.'),
 ('kb1/k-119-258309.png', 'tb_cxr', 'tb', 'Investigations', 'Chest X-ray in post-primary tuberculosis: patchy consolidation with cavitation in the right upper zone.'),
 # Endocrinology
 ('kb1/k-009-15547.png', 'acro_face', 'pituitary', 'Acromegaly', 'Acromegaly: coarse features, large nose and jaw (prognathism).'),
 ('kb1/k-009-15545.png', 'acro_hands', 'pituitary', 'Acromegaly', 'Large, spade-like hands in acromegaly.', (0.04, 0.0, 1.0, 1.0)),
 ('kb1/k-009-15546.png', 'acro_teeth', 'pituitary', 'Acromegaly', 'Widely spaced teeth from growth of the mandible.'),
 ('kb1/k-024-48501.png', 'goitre', 'thyroid', 'Clinical features', 'Diffuse goitre.', (0.0, 0.0, 1.0, 0.82)),
 ('kb1/k-017-33126.png', 'graves_eyes', 'thyroid', 'Thyroid eye disease and thyroid storm', 'Bilateral lid retraction in Graves\' disease: the sclera shows above the iris.', (0.0, 0.0, 1.0, 0.86)),
 ('kb1/k-021-41912.png', 'myxoedema', 'thyroid', 'Causes and clinical features', 'Hypothyroidism: puffy, pale face with periorbital oedema.'),
 ('kb1/k-021-41911.png', 'hypothyroid_draw', 'thyroid', 'Causes and clinical features', 'Facial signs of hypothyroidism: dry, coarse hair, thin lateral eyebrows, periorbital oedema and a puffy face.'),
 ('kb1/k-032-66379.png', 'cushing', 'adrenal', 'Causes and clinical features', 'Cushing\'s syndrome: central obesity, a rounded face and wide purple striae.', (0.0, 0.0, 1.0, 0.95)),
 ('kb1/k-029-59789.png', 'carpopedal', 'calcium', 'Hypercalcaemia and hypocalcaemia compared', 'Carpal spasm in hypocalcaemia (Trousseau\'s sign).'),
 ('kb1/k-046-97262.png', 'necrobiosis', 'diabetes', 'Clinical features', '<b>Necrobiosis lipoidica</b> on the shin: a shiny yellow-brown plaque, a skin marker of diabetes.'),
 # Gastroenterology
 ('kb1/k-154-335181.png', 'jaundice', 'hepatitis', 'Types of jaundice', 'Jaundice: yellow sclerae.'),
 ('kb1/k-154-335183.png', 'kf_ring', 'cirrhosis', 'Causes of chronic liver disease', '<b>Kayser–Fleischer ring</b>: a brown rim at the edge of the cornea in Wilson\'s disease.'),
 ('kb1/k-154-335182.png', 'ascites', 'cirrhosis', 'Ascites', 'Tense ascites: a distended abdomen with an everted umbilicus.'),
 ('kb1/k-154-335184.png', 'aphthous', 'ibd', 'Extra-intestinal features', 'Aphthous ulcers in the mouth in Crohn\'s disease.'),
 # Haematology
 ('kb2/k-017-049.png', 'bite_cells', 'anaemia', 'Causes of haemolytic anaemia', '<b>Bite cells</b> (arrows) in G6PD deficiency.'),
 ('kb2/k-017-048.png', 'heinz', 'anaemia', 'Causes of haemolytic anaemia', '<b>Heinz bodies</b>: denatured haemoglobin inside red cells in G6PD deficiency.'),
 ('kb2/k-013-041.png', 'aplastic', 'anaemia', 'Aplastic anaemia and pancytopenia', 'Bone marrow biopsy in aplastic anaemia: hypocellular, mostly fat spaces.'),
 ('kb2/k-034-062.png', 'auer', 'haem-malignancy', 'Acute leukaemia', 'Myeloblast with an <b>Auer rod</b> (arrow): acute myeloid leukaemia.'),
 ('kb2/k-034-056.png', 'smudge', 'haem-malignancy', 'Chronic leukaemia', '<b>Smudge cells</b> (arrows) in chronic lymphocytic leukaemia.'),
 ('kb2/k-034-063.png', 'reed_sternberg', 'haem-malignancy', 'Lymphoma', '<b>Reed–Sternberg cell</b> ("owl\'s eye"): Hodgkin lymphoma.'),
 ('kb2/k-034-058.png', 'starry_sky', 'haem-malignancy', 'Lymphoma', '"<b>Starry sky</b>" appearance of Burkitt lymphoma.'),
 ('kb2/k-034-060.png', 'rouleaux', 'haem-malignancy', 'Multiple myeloma', '<b>Rouleaux</b>: red cells stacked like coins in multiple myeloma.'),
 ('kb2/k-034-061.png', 'myeloma_skull', 'haem-malignancy', 'Multiple myeloma', 'Skull X-ray: multiple punched-out lytic lesions ("pepper-pot skull") in myeloma.'),
 ('kb2/k-034-059.png', 'haemarthrosis', 'bleeding', 'Haemophilia and von Willebrand disease', 'Haemarthrosis of the knee in haemophilia.'),
 # Infectious and tropical
 ('kb1/k-114-247324.png', 'malaria_rings', 'malaria', 'Diagnosis', 'Thin blood film: ring forms of <i>Plasmodium falciparum</i> inside red cells.'),
 ('kb1/k-113-245126.png', 'spleen_marked', 'malaria', 'Chronic complications', 'Massive splenomegaly with its edge marked on the abdomen.'),
 ('kb1/k-113-245127.png', 'spleen_ct', 'malaria', 'Chronic complications', 'CT: massive splenomegaly (arrows).'),
 ('kb1/k-117-253914.png', 'ld_bodies', 'kala-azar', 'Investigations', 'Bone marrow aspirate: <b>Leishman–Donovan bodies</b> (amastigotes) in and around a macrophage.'),
 ('kb1/k-117-253913.png', 'pkdl', 'kala-azar', 'Post-kala-azar dermal leishmaniasis (PKDL)', 'Nodular post-kala-azar dermal leishmaniasis of the face.'),
 ('kb1/k-101-218771.png', 'schisto_eggs', 'schisto', 'Investigations', 'Schistosome eggs: <i>S. mansoni</i> (lateral spine, stool), <i>S. haematobium</i> (terminal spine, urine) and <i>S. japonicum</i> (small spine, stool).'),
 # Neurology
 ('kb1/k-161-350568.png', 'circle_willis', 'stroke', 'Clinical features by artery', 'The circle of Willis and the main cerebral arteries.'),
 ('kb1/k-170-368138.png', 'brown_sequard', 'spinal-cord', 'Localising a cord lesion', 'Brown-Séquard syndrome (hemisection of the cord): weakness and loss of joint position and vibration on the side of the lesion; loss of pain and temperature on the opposite side.'),
 ('kb1/k-180-390101.png', 'mg_ptosis', 'neuromuscular', 'Myasthenia gravis', 'Myasthenia gravis: bilateral ptosis and a sternotomy scar from thymectomy.'),
 ('kb1/k-178-385708.png', 'gowers', 'neuromuscular', 'Myopathies', '<b>Gowers\' sign</b>: the patient climbs up the legs with the hands to stand, a sign of proximal weakness.'),
 ('kb1/k-187-405474.png', 'cp_angle', 'osce-neuro', 'Cranial nerves', 'Left lower motor neuron facial palsy from a cerebellopontine angle tumour (acoustic neuroma on MRI).'),
 ('kb1/k-187-405475.png', 'hypoglossal', 'osce-neuro', 'Cranial nerves', 'Right hypoglossal nerve palsy: the tongue deviates to the side of the lesion.', (0.04, 0.28, 0.96, 0.97)),
 # Rheumatology
 ('kb1/k-252-548233.png', 'ra_deform', 'ra', 'Rheumatoid arthritis: clinical features', 'Finger deformities in rheumatoid arthritis: <b>boutonnière</b> and <b>swan-neck</b>.'),
 ('kb1/k-254-552628.png', 'ra_hands', 'ra', 'Rheumatoid arthritis: clinical features', 'Symmetrical swelling of the metacarpophalangeal and proximal interphalangeal joints.'),
 ('kb1/k-254-552627.png', 'ra_nodules', 'ra', 'Rheumatoid arthritis: clinical features', '<b>Rheumatoid nodules</b> over the extensor surface of the forearm.'),
 ('kb1/k-255-554826.png', 'malar', 'sle', 'Clinical features of SLE', '<b>Malar (butterfly) rash</b> sparing the nasolabial folds.'),
 ('kb1/k-187-405476.png', 'gottron', 'sle', 'Other connective tissue diseases', 'Dermatomyositis: <b>Gottron\'s papules</b> over the knuckles.', (0.0, 0.0, 1.0, 0.94)),
 ('kb1/k-187-405477.png', 'heliotrope', 'sle', 'Other connective tissue diseases', 'Dermatomyositis: violaceous <b>heliotrope rash</b> of the eyelid.'),
 ('kb1/k-258-561415.png', 'podagra', 'spondylo', 'Gout: causes and clinical features', 'Acute gout of the first metatarsophalangeal joint (<b>podagra</b>).'),
 ('kb1/k-258-561416.png', 'tophi', 'spondylo', 'Gout: causes and clinical features', 'Chronic tophaceous gout: tophi over the finger joints.'),
 ('kb1/k-233-506506.png', 'purpura', 'vasculitis', 'Classification', '<b>Palpable purpura</b> on the legs in small-vessel vasculitis (e.g. IgA vasculitis).', (0.0, 0.0, 1.0, 0.655)),
 # Electrolytes
 ('kb1/k-247-537252.png', 'k_ecg', 'electrolytes', 'Hypokalaemia and hyperkalaemia', 'ECG in potassium disorders. High: tall peaked T waves, flat P waves, long PR, wide QRS. Low: flat or inverted T waves and U waves.', (0.0, 0.0, 1.0, 0.86)),
 # Examination
 ('kb1/k-058-124322.png', 'jvp', 'osce-cvs', 'Jugular venous pressure', 'Measuring the JVP at 45°: vertical height above the sternal angle (normally under 3–4 cm); the venous waveform with its a, c and v waves and x and y descents.'),
 ('kb1/k-199-431834.png', 'clubbing', 'osce-resp', 'General inspection and hands', 'Finger clubbing: loss of the nail-fold angle and a bulbous fingertip.'),
 ('own/image10.jpeg', 'chest_expansion', 'osce-resp', 'Palpation', 'Testing chest expansion: thumbs meet in the midline; they move apart as the patient breathes in.'),
 ('own/image8.jpeg', 'auscult_sites', 'osce-resp', 'Auscultation', 'Sites for percussion and auscultation on the front of the chest, compared side to side from top to bottom.'),
]

def crop_save(src, name, box):
    im = Image.open(src).convert('RGB')
    if box:
        w, h = im.size
        im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    if im.width > 900:
        im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
    im.save(IMG / f'r_{name}.jpg', quality=86)
    return im.size

def sec_end(body, title):
    i = body.find(f'<span class="nbn"></span>{title}</div>')
    assert i >= 0, title
    st = body.rfind('<div class="mnb nbs">', 0, i)
    d, j = 0, st
    while True:
        n = re.compile(r'<div\b|</div>').search(body, j)
        d += 1 if n.group(0) == '<div' else -1
        j = n.end()
        if d == 0:
            return j - len('</div>')

def main():
    by = {}
    for row in F:
        src, name, tid, sec, cap = row[:5]
        box = row[5] if len(row) > 5 else None
        if SRC:
            crop_save(SRC / src, name, box)
        by.setdefault(tid, []).append((name, sec, cap))
    for f in T.glob('*.html'):
        s = f.read_text(); o = s
        s = re.sub(r'\s*<figure class="nbfig"><img src="img/r_[^"]+"[^>]*><figcaption>.*?</figcaption></figure>', '', s, flags=re.S)
        tid = f.stem
        for name, sec, cap in by.get(tid, []):
            j = sec_end(s, sec)
            alt = re.sub(r'<[^>]+>', '', cap).split(':')[0][:80].replace('"', '')
            fig = f'\n<figure class="nbfig"><img src="img/r_{name}.jpg" alt="{alt}"><figcaption><b>Figure</b> {cap}</figcaption></figure>'
            s = s[:j] + fig + s[j:]
        if s != o:
            f.write_text(s)
    # number every topic's figures in reading order
    b = json.load(open(ROOT / 'content' / 'book.json'))
    num = {t['id']: t.get('no') or t.get('n') for c in b['chapters'] for t in c['topics']}
    for f in T.glob('*.html'):
        s = f.read_text(); k = [0]; no = num.get(f.stem)
        if not no or '<figcaption>' not in s:
            continue
        def rn(m):
            k[0] += 1
            return f'<figcaption><b>Figure {no}.{k[0]}</b>'
        s2 = re.sub(r'<figcaption><b>Figure[\s\d.]*</b>', rn, s)
        if s2 != s:
            f.write_text(s2)

main()
