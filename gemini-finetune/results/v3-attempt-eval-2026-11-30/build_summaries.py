import json, os

d = os.path.expanduser('~/workspace/cs663-project-2-vision/gemini-finetune/results/v3-attempt-eval-2026-11-30')

# attempt_id, labeled, v3 predicted, base predicted.
# Transcribed from the eval run report (Nov 30, 2026, 1:47 PM PT).
rows = [
    ('down06_attempt01', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('down06_attempt02', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('down06_attempt03', 'EARLY_BREAK', 'EARLY_BREAK', 'SUCCESS'),
    ('down06_attempt04', 'EARLY_BREAK', 'EARLY_BREAK', 'EARLY_BREAK'),
    ('down06_attempt05', 'EARLY_BREAK', 'SUCCESS', 'EARLY_BREAK'),
    ('down06_attempt06', 'EARLY_BREAK', 'SUCCESS', 'SUCCESS'),
    ('down06_attempt07', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('sit07_attempt01', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('sit07_attempt02', 'EARLY_BREAK', 'EARLY_BREAK', 'EARLY_BREAK'),
    ('stay08_attempt01', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('stay08_attempt02', 'EARLY_BREAK', 'EARLY_BREAK', 'EARLY_BREAK'),
    ('stay08_attempt03', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('stay08_attempt04', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('stay12_attempt01', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
    ('stay12_attempt02', 'SUCCESS', 'SUCCESS', 'SUCCESS'),
]
LABELS = ['SUCCESS', 'EARLY_BREAK', 'UNCERTAIN']


def build(which, model, tuning_job, full_file):
    pred_idx = 2 if which == 'v3' else 3
    per = []
    for row in rows:
        pred = row[pred_idx]
        per.append({'attempt_id': row[0], 'labeled': row[1],
                    'predicted': pred, 'correct': row[1] == pred})
    correct = sum(p['correct'] for p in per)
    cm = {lab: {p: 0 for p in LABELS} for lab in LABELS}
    for row in rows:
        cm[row[1]][row[pred_idx]] += 1
    pc = {}
    for lab in LABELS:
        sup = sum(1 for row in rows if row[1] == lab)
        cor = sum(1 for row in rows if row[1] == lab and row[pred_idx] == lab)
        pc[lab] = {'accuracy': (cor / sup if sup else None),
                   'correct': cor, 'support': sup}
    return {
        'confusion_matrix': cm,
        'correct': correct,
        'error_count': 0,
        'errors': [],
        'evaluated': '2026-11-30',
        'full_file': full_file,
        'invalid_count': 0,
        'location': 'us',
        'model': model,
        'note': ('Summary transcribed from the eval run report (Nov 30, 2026, 1:47 PM PT). '
                 'Full per-attempt JSON, eval script and logs live in Cloud Storage at '
                 'gs://cs663-dog-training-dog-data/results/v3-attempt-eval-2026-11-30/.'),
        'overall_accuracy': correct / len(rows),
        'per_attempt': per,
        'per_class': pc,
        'project': 'cs663-dog-training',
        'total': len(rows),
        'tuning_job': tuning_job,
    }


v3 = build('v3', 'projects/917815040923/locations/us/endpoints/4234122521542131712',
           '4661016509550690304',
           'gs://cs663-dog-training-dog-data/results/v3-attempt-eval-2026-11-30/v3_attempt_eval.json')
base = build('base', 'gemini-3.5-flash', 'none (base model, not tuned)',
             'gs://cs663-dog-training-dog-data/results/v3-attempt-eval-2026-11-30/base_attempt_eval.json')

for name, obj in [('v3_attempt_eval_summary.json', v3),
                  ('base_attempt_eval_summary.json', base)]:
    path = os.path.join(d, name)
    json.dump(obj, open(path, 'w'), indent=1)
    loaded = json.load(open(path))
    assert loaded['correct'] == 13 and loaded['total'] == 15
    print(name, 'valid JSON, correct =', loaded['correct'], '/ 15')
