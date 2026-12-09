"""Chapter 1 Rapid Review cards follow the restructured topics (Dec 2026): the cards written by ch1.py for the old joined topics are split,
their sections renamed to the topics' own headings and put in the topics' order. Called at the end of ch1.py."""
import json, os

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'rr')


def rd(t):
    return json.load(open(os.path.join(OUT, t + '.json')))


def wr(t, lead, secs):
    json.dump({'lead': lead, 'f': secs}, open(os.path.join(OUT, t + '.json'), 'w'), ensure_ascii=False, indent=1)


def take(card, plan):
    """plan: [(old title, new title)] in the new order; every section of the card must be used once over all calls."""
    by = {s[0]: s for s in card['f']}
    out = []
    for old, new in plan:
        s = list(by[old]); s[0] = new; out.append(s); card.setdefault('_used', set()).add(old)
    return out


def done(card):
    left = {s[0] for s in card['f']} - card.get('_used', set())
    assert not left, left


def run():
    ihd = rd('ihd')
    wr('angina', 'Stable angina is <b>chest discomfort from myocardial ischaemia on exertion</b>, caused by a fixed atherosclerotic plaque that limits coronary flow.',
       take(ihd, [('Causes and risk factors', 'Causes and risk factors'), ('Cardiac chest pain', 'Clinical features'),
                  ('Investigations in stable angina', 'Investigations'), ('Treatment of stable angina', 'Drug treatment'),
                  ('Revascularisation: PCI and CABG', 'Coronary revascularisation'),
                  ('Vasospastic and microvascular angina', 'Vasospastic and microvascular angina')]))
    wr('acs', 'An acute coronary syndrome is <b>sudden myocardial ischaemia from rupture of a coronary plaque with thrombus</b>: unstable angina, NSTEMI or STEMI.',
       take(ihd, [('Types of ischaemic heart disease', 'Classification of ischaemic heart disease'),
                  ('Definition of myocardial infarction', 'Universal definition of myocardial infarction'),
                  ('ECG in STEMI', 'Electrocardiography'), ('Cardiac biomarkers', 'Cardiac biomarkers'),
                  ('Immediate management of every ACS', 'Initial management'), ('STEMI: reperfusion', 'Reperfusion in STEMI'),
                  ('NSTEMI and unstable angina', 'Management of NSTEMI and unstable angina'),
                  ('Secondary prevention after ACS', 'Secondary prevention'),
                  ('Complications of myocardial infarction', 'Complications of myocardial infarction'),
                  ('Killip classification', 'Killip classification'),
                  ('Inferior and right ventricular infarction', 'Inferior and right ventricular infarction')]))
    done(ihd); os.remove(os.path.join(OUT, 'ihd.json'))

    val = rd('valvular')
    wr('rheumatic-fever', 'Acute rheumatic fever is an <b>immune reaction to a group A streptococcal sore throat</b> that inflames the heart, joints, skin and brain; repeated attacks leave rheumatic heart disease.',
       take(val, [('Clinical features of rheumatic fever', 'Clinical features'), ('Revised Jones criteria', 'Diagnosis: revised Jones criteria'),
                  ('Management of acute rheumatic fever', 'Management'), ('Secondary prophylaxis', 'Secondary prophylaxis')]))
    wr('valvular', val['lead'],
       take(val, [('Principles of the examination', 'Clinical assessment of valve disease'),
                  ('Named murmurs and dynamic manoeuvres', 'Eponymous murmurs and manoeuvres'),
                  ('Mitral stenosis', 'Mitral stenosis'), ('Treatment of mitral stenosis', 'Management of mitral stenosis'),
                  ('Mitral regurgitation and prolapse', 'Mitral regurgitation and mitral valve prolapse'),
                  ('Aortic stenosis', 'Aortic stenosis'), ('Aortic regurgitation', 'Aortic regurgitation'),
                  ('Right-sided valve disease and prosthetic valves', 'Tricuspid, pulmonary and prosthetic valves')]))
    done(val)

    mp = rd('myo-peri')
    wr('cardiomyopathy', 'A cardiomyopathy is a <b>disease of the heart muscle itself</b>, not explained by coronary, hypertensive or valve disease: dilated, hypertrophic or restrictive.',
       take(mp, [('Types of cardiomyopathy', 'Classification'), ('Hypertrophic cardiomyopathy', 'Hypertrophic cardiomyopathy'),
                 ('Dilated cardiomyopathy and its forms', 'Dilated cardiomyopathy'), ('Myocarditis', 'Myocarditis')]))
    wr('pericardial', 'Pericardial disease is <b>inflammation, fluid or a rigid scar</b> in the sac around the heart: acute pericarditis, effusion with tamponade, constrictive pericarditis.',
       take(mp, [('Acute pericarditis', 'Acute pericarditis'), ('Treatment of acute pericarditis', 'Management of acute pericarditis'),
                 ('Pericardial effusion and tamponade', 'Pericardial effusion and cardiac tamponade'),
                 ('Constrictive pericarditis', 'Constrictive pericarditis')]))
    done(mp); os.remove(os.path.join(OUT, 'myo-peri.json'))

    def rename(t, m, order=None):
        c = rd(t)
        for s in c['f']:
            s[0] = m.get(s[0], s[0])
        if order:
            c['f'].sort(key=lambda s: order.index(s[0]))
        wr(t, c['lead'], c['f'])
    rename('heart-failure', {'Classification': 'Definition and classification', 'Chest X-ray in pulmonary oedema (ABCDE)': 'Chest X-ray in pulmonary oedema',
                             'Acute heart failure (pulmonary oedema)': 'Management of acute pulmonary oedema',
                             'Monitoring the response in acute heart failure': 'Monitoring the response to treatment',
                             'Drug treatment of HFrEF': 'Drug treatment of heart failure with reduced ejection fraction',
                             'HFpEF': 'Heart failure with preserved ejection fraction', 'Side effects and digoxin toxicity': 'Adverse effects and digoxin toxicity',
                             'Complications and poor prognosis': 'Complications and prognosis'},
           ['Definition and classification', 'Causes and precipitating factors', 'Clinical features', 'Investigations', 'Chest X-ray in pulmonary oedema',
            'Management of acute pulmonary oedema', 'Monitoring the response to treatment', 'Drug treatment of heart failure with reduced ejection fraction',
            'Heart failure with preserved ejection fraction', 'Adverse effects and digoxin toxicity', 'Complications and prognosis'])
    rename('endocarditis', {'Acute and subacute endocarditis': 'Classification', 'Risk factors': 'Predisposing factors', 'Organisms': 'Microbiology',
                            'Duke criteria': 'Diagnosis: modified Duke criteria', 'Monitoring the response': 'Monitoring the response to treatment',
                            'Prevention': 'Prophylaxis'})
    rename('arrhythmias', {'Reading the rhythm strip and adverse features': 'Approach to the rhythm strip and adverse features',
                           'Atrial fibrillation: causes and types': 'Atrial fibrillation: causes and classification',
                           'Stroke prevention in AF': 'Atrial fibrillation: prevention of stroke', 'Rate and rhythm control': 'Atrial fibrillation: rate and rhythm control',
                           'Ventricular tachycardia and torsades': 'Ventricular tachycardia and torsades de pointes',
                           'Bradycardia and heart block': 'Sinus bradycardia and atrioventricular block'},
           ['Approach to the rhythm strip and adverse features', 'Supraventricular tachycardia', 'Atrial fibrillation: causes and classification',
            'Atrial fibrillation: prevention of stroke', 'Atrial fibrillation: rate and rhythm control', 'Ventricular tachycardia and torsades de pointes',
            'Cardiac arrest rhythms', 'Sinus bradycardia and atrioventricular block', 'Amiodarone'])
    rename('hypertension', {'Measurement and diagnosis': 'Definition and diagnosis', 'Assessment of organ damage and risk': 'Investigations and target-organ damage',
                            'Who to treat and targets': 'Indications for treatment and targets', 'Drug treatment steps (NICE)': 'Drug treatment (NICE)',
                            'Choosing a drug for associated conditions': 'Choice of drug in associated conditions',
                            'Side effects of antihypertensives': 'Adverse effects of antihypertensive drugs', 'Monitoring the response': 'Monitoring the response to treatment'})
    rename('aorta', {'Abdominal and thoracic aneurysms': 'Aortic aneurysm: types and clinical features', 'Management of AAA': 'Management of abdominal aortic aneurysm',
                     'Ruptured aneurysm': 'Ruptured abdominal aortic aneurysm', 'Clinical features': 'Aortic dissection: clinical features',
                     'Investigations and treatment': 'Aortic dissection: investigations and management'})


if __name__ == '__main__':
    run()
