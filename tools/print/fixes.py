"""Medicine Master Review print book wording (same file shape as Surgery's).
Print book wording (owner, 9 Dec 2026: «standard text book and professional even in the language inside … learn from the medicine
book»). The box labels below now match the app (11 Dec 2026).

LABEL_FIX: box titles in the words of the Medicine book (no «exam» wording): Key point(s) · Common mistake(s) · Clinical caution ·
Next step in management · Mnemonic · Distinguishing features · Local practice.
FIX: exact old → new pairs per topic id (the build stops if an old text is not found, so a change in the app text is noticed).
"""

LABEL_FIX = [
    (r'^Exam traps\b', 'Common mistakes'),
    (r'^Exam trap\b', 'Common mistake'),
    (r'^Exam points\b', 'Key points'),
    (r'^Exam point\b', 'Key point'),
    (r'^Best next step\b', 'Next step in management'),
    (r'^Memory aid\b', 'Mnemonic'),
]

CHAPTER_INTRO = {}

TOPIC_SUB = {}

AB_FIX = {        # tidy meanings for the book's Abbreviations list
    'QRS': 'QRS complex (ECG)',
    'QT': 'QT interval (ECG)',
}

# (owner, 11 Dec 2026: «the app also needs the clean textbook wording we did for the book»): the word and sentence fixes made for the
# print (66 pairs, «older notes» → «older texts», «huge» → «massive», «big» → «large», no MCQ wording, no arrows for verbs, standard
# section titles, full sentences in Distinguishing features boxes) were written into content/topics/*.html, so the app and the print
# share them. New print-only changes go here.
WORD_FIX = []
FIX = {}

# the Abbreviations list and the first use of each abbreviation in a chapter (Obstetrics print book, owner, 2 Dec 2026): a line of
# content/abbreviations.txt that names several abbreviations («ALT / AST | Alanine / aspartate aminotransferase») is written out here,
# one full meaning per abbreviation
AB_PAIR = {
    'ALT': 'Alanine aminotransferase', 'AST': 'Aspartate aminotransferase',
    'CO': 'Carbon monoxide', 'COHb': 'Carboxyhaemoglobin',
    'CT': 'Computed tomography', 'CTA': 'Computed tomography angiography',
    'EMR': 'Endoscopic mucosal resection', 'ESD': 'Endoscopic submucosal dissection',
    'ER': 'Oestrogen receptor',
    'FNA': 'Fine-needle aspiration', 'FNAC': 'Fine-needle aspiration cytology',
    'FTSG': 'Full-thickness skin graft', 'STSG': 'Split-thickness skin graft',
    'IM': 'Intramuscular', 'IV': 'Intravenous',
    'IMA': 'Inferior mesenteric artery', 'IMV': 'Inferior mesenteric vein',
    'LBO': 'Large bowel obstruction', 'SBO': 'Small bowel obstruction',
    'LGIB': 'Lower gastrointestinal bleeding', 'UGIB': 'Upper gastrointestinal bleeding',
    'LIF': 'Left iliac fossa', 'RIF': 'Right iliac fossa',
    'LUQ': 'Left upper quadrant', 'RUQ': 'Right upper quadrant',
    'NG': 'Nasogastric', 'NJ': 'Nasojejunal',
    'SMA': 'Superior mesenteric artery', 'SMV': 'Superior mesenteric vein',
    'BRCA': 'Breast cancer genes', 'BRCA1': 'Breast cancer gene 1', 'BRCA2': 'Breast cancer gene 2',
    'ABC': 'Airway, Breathing, Circulation', 'ABCDE': 'Airway, Breathing, Circulation, Disability, Exposure',
    'B1': 'Vitamin B1 (thiamine)', 'B12': 'Vitamin B12 (cobalamin)',
    'CA 19-9': 'Cancer antigen 19-9 (tumour marker)', 'CA 125': 'Cancer antigen 125 (tumour marker)',
    'CLL': 'Chronic lymphocytic leukaemia', 'CML': 'Chronic myeloid leukaemia',
    'DD': 'Differential diagnosis', 'DDx': 'Differential diagnosis',
    'ECF': 'Extracellular fluid', 'ICF': 'Intracellular fluid',
    'IgA': 'Immunoglobulin A', 'IgG': 'Immunoglobulin G', 'IgM': 'Immunoglobulin M',
    'IP': 'Interphalangeal (joint)', 'MCP': 'Metacarpophalangeal (joint)',
    'ITA': 'Inferior thyroid artery', 'STA': 'Superior thyroid artery',
    'MEN1': 'Multiple endocrine neoplasia type 1', 'MEN2': 'Multiple endocrine neoplasia type 2',
    'NF1': 'Neurofibromatosis type 1', 'NF2': 'Neurofibromatosis type 2',
    'PU': 'Peptic ulcer', 'PUD': 'Peptic ulcer disease',
    'QT': 'QT interval (ECG)', 'QRS': 'QRS complex (ECG)',
    'VIP': 'Vasoactive intestinal peptide', 'VIPoma': 'Tumour that secretes vasoactive intestinal peptide',
    'O₂': 'Oxygen', 'O2': 'Oxygen', 'CO₂': 'Carbon dioxide', 'CO2': 'Carbon dioxide',
    'HCO₃': 'Bicarbonate', 'HCO3': 'Bicarbonate', 'HCO₃⁻': 'Bicarbonate',
    'PCO₂': 'Partial pressure of carbon dioxide', 'PCO2': 'Partial pressure of carbon dioxide',
    'PaCO₂': 'Partial pressure of carbon dioxide in arterial blood', 'PaCO2': 'Partial pressure of carbon dioxide in arterial blood',
    'PaO₂': 'Partial pressure of oxygen in arterial blood', 'PaO2': 'Partial pressure of oxygen in arterial blood',
    'FiO₂': 'Fraction of inspired oxygen (21% in room air)', 'FiO2': 'Fraction of inspired oxygen (21% in room air)',
    'CHOP': 'Cyclophosphamide, doxorubicin, vincristine and prednisolone (lymphoma chemotherapy)',
    'R-CHOP': 'Rituximab with CHOP (lymphoma chemotherapy)',
    'MLH1': 'Mismatch-repair gene MLH1 (Lynch syndrome)', 'MSH2': 'Mismatch-repair gene MSH2 (Lynch syndrome)',
    'I & D': 'Incision and drainage', 'I&D': 'Incision and drainage',
}
# abbreviations with more than one meaning, in the list (the first is the usual one)
AB_ONLY = {
    'PR': ['Per rectum (rectal examination)', 'Progesterone receptor'],
    'D1': ['First part of the duodenum', 'Limited (D1) lymph node dissection in gastric cancer'],
    'D2': ['Second part of the duodenum', 'Extended (D2) lymph node dissection in gastric cancer'],
    'D3': ['Third part of the duodenum'],
}
# the meaning in one chapter when it differs from the usual one
AB_CHAPTER = {}
# never written out in the text: stage and grade labels, spinal segments, letters of a mnemonic, gene names read as names
NO_EXPAND = {'T1', 'T1a', 'T1b', 'T2', 'T3', 'T4', 'T4a', 'T4b', 'T4d', 'N0', 'N1', 'N2', 'N3', 'M0', 'M1', 'C1', 'C3', 'C5', 'L1', 'B3',
             'CE1', 'CE2', 'CE4', 'CE5', 'D1', 'D2', 'D3', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'FC', 'ZE', 'KIT', 'Vi',
             'R0', 'QT', 'QRS', 'ST', 'MLH1', 'MSH2', 'BRCA1', 'BRCA2', 'O₂', 'O2', 'CO₂', 'CO2', 'H2', 'D5', 'DNA'}
