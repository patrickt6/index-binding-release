import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import numpy as np


parser = argparse.ArgumentParser()
parser.add_argument('--results', type=Path, required=True)
parser.add_argument('--outdir', type=Path, required=True)
args = parser.parse_args()
root, out = args.results, args.outdir
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(root))
from color_identification import answer_for, parse_output

manifest = json.loads((root/'design/manifest.json').read_text())
scenes = {s['scene_id']: s for s in manifest['test']}
ids = sorted(scenes)
assert len(ids) == 24
index = {scene: i for i, scene in enumerate(ids)}
for name, checksum in manifest['all_image_sha256'].items():
    assert hashlib.sha256((root/'design'/name).read_bytes()).hexdigest() == checksum
pilot_names = {s['scene_id'] for s in manifest['fit']}
assert set(ids).isdisjoint(pilot_names)
generation = json.loads((root/'generation-config.json').read_text())
eos = generation['eos_token_id']
eos = [eos] if isinstance(eos, int) else eos


def trial_id(r):
    return (r['scene_id'], r['case'], r['palette'], tuple(r['object_indices']), tuple(r['colors']),
            r['task'], r['query_slot'], r['query_polarity'], r['claimed_shape'])


def condition_id(r):
    return (r['case'], r['condition'], r['site'], r['edited_slot'], r['forced_color'], float(r['alpha']))


def core_cell(r):
    return f'{r["task"]}|{r["palette"]}|query{r["query_slot"]}|{r["query_polarity"]}'


def labels_for(r):
    labels = [f'all_{r["task"]}']
    if r['edited_slot'] is not None:
        if r['task'] == 'relation':
            state = 'active' if r['active_color_change'] else 'retain'
            labels += [f'relation_{state}', f'relation_{state}_{r["query_polarity"]}']
            other = r['colors'][1-r['edited_slot']]
            labels.append(f'relation_{state}_{r["query_polarity"]}_other_{other}')
        elif r['task'] == 'color':
            if r['query_is_edited']:
                labels.append('foreground_active' if r['active_color_change'] else 'foreground_retain')
            else:
                labels.append('foreground_other')
        else:
            labels.append(f'{r["task"]}_'+('edited' if r['query_is_edited'] else 'other'))
    return labels+[f'{label}|{r["palette"]}' for label in labels]


# Columns: n, parsed, original-correct, expected-correct, baseline-original,
# baseline-expected, baseline-parsed. Scene is always the resampling unit.
groups = {}
baseline = {}
configs = {}
nonwords = []
counts = {}
expected_counts = {'controls': 24000, 'steer': 116736}
checks = 0
for phase, expected_count in expected_counts.items():
    directory = root/f'full-{phase}'
    config = json.loads((directory/'config.json').read_text())
    configs[phase] = config
    assert config['phase'] == phase and not config['pilot'] and set(config['scene_ids']) == set(ids)
    assert config['manifest_sha256'] == hashlib.sha256((root/'design/manifest.json').read_bytes()).hexdigest()
    assert config['fit_sha256'] == hashlib.sha256((root/'fit/fit.pt').read_bytes()).hexdigest()
    for name, checksum in config['source_hashes'].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == checksum
    if phase == 'steer':
        for key in ['scene_ids', 'source_hashes', 'model', 'revision', 'fit_sha256', 'manifest_sha256']:
            assert config[key] == configs['controls'][key]
    seen = set()
    for line in (directory/'responses.jsonl').open():
        r = json.loads(line)
        identity = trial_id(r)
        key = condition_id(r)
        assert (key, identity) not in seen
        seen.add((key, identity))
        scene = scenes[r['scene_id']]
        assert r['shapes'] == [scene['geometry'][obj]['shape'] for obj in r['object_indices']]
        assert r['original_target'] == answer_for(r, r['colors'])
        after = list(r['colors'])
        if r['forced_color']:
            after[r['edited_slot']] = r['forced_color']
        assert r['post_colors'] == after and r['expected_target'] == answer_for(r, after)
        assert r['active_color_change'] == bool(r['forced_color'] and r['colors'][r['edited_slot']] != r['forced_color'])
        assert r['query_is_edited'] == (r['query_slot'] == r['edited_slot'] if r['edited_slot'] is not None else False)
        complete = any(token in eos for token in r['generated_token_ids'])
        assert complete == r['generation_complete']
        answer = parse_output(r['generated_response'], r['task']) if complete else None
        assert answer == r['generated_answer']
        for slot, image in enumerate(r['images']):
            assert Path(image).name == f'{r["scene_id"]}-{r["object_indices"][slot]}-{r["palette"]}-{r["colors"][slot]}.png'
            supplied_color = after[slot] if r['mode'] == 'pixel' else r['colors'][slot]
            assert Path(r['model_images'][slot]).name == f'{r["scene_id"]}-{r["object_indices"][slot]}-{r["palette"]}-{supplied_color}.png'
        if r['mode'] == 'direction':
            assert r['forced_color'] == ('red' if r['alpha'] > 0 else 'blue')
            assert r['images'] == r['model_images']
        if r['mode'] in ['pixel', 'patch']:
            assert r['planned_per_token_norm'] is None and r['planned_total_norm'] is None
        if phase == 'controls' and r['condition'] == 'baseline':
            assert identity not in baseline
            baseline[identity] = answer
        base = baseline[identity]
        values = np.array([1, answer is not None, answer == r['original_target'],
                           answer == r['expected_target'], base == r['original_target'],
                           base == r['expected_target'], base is not None], dtype=float)
        if (phase, key) not in groups:
            groups[(phase, key)] = {'labels': defaultdict(lambda: np.zeros((24, 7))),
                                   'core': defaultdict(lambda: np.zeros((24, 7)))}
        group = groups[(phase, key)]
        i = index[r['scene_id']]
        for label in labels_for(r):
            group['labels'][label][i] += values
        group['core'][core_cell(r)][i] += values
        if answer is None:
            nonwords.append({k: r[k] for k in ['scene_id', 'case', 'task', 'palette', 'site', 'condition', 'edited_slot', 'alpha', 'generated_response', 'generation_complete']})
        checks += 15
    counts[phase] = len(seen)
    assert len(seen) == expected_count
    summaries = json.loads((directory/'summary.json').read_text())
    assert len(summaries) == (20 if phase == 'controls' else 96)
    seen_conditions = set()
    for summary in summaries:
        key = condition_id(summary)
        assert key not in seen_conditions
        seen_conditions.add(key)
        group = groups[(phase, key)]
        strata = {k: dict(zip(['n', 'parsed', 'correct_original', 'correct_expected'], v.sum(0)[:4].astype(int).tolist()))
                  for k, v in group['core'].items()}
        assert summary['strata'] == strata
        total = np.array([list(v.values()) for v in strata.values()]).sum(0)
        assert [summary[k] for k in ['n', 'parsed', 'correct_original', 'correct_expected']] == total.tolist()
        assert summary['n'] == (1536 if summary['case'] == 'pair' else 576)
        checks += 3

weights = np.random.default_rng(20261112).multinomial(24, np.repeat(1/24, 24), size=10000)


def ratio(data, numerator, draws):
    total = data[:, 0].sum()
    valid = draws[:, 0] > 0
    samples = draws[valid, numerator]/draws[valid, 0]
    return {'n': int(total), 'correct': int(data[:, numerator].sum()),
            'mean': float(data[:, numerator].sum()/total),
            'ci95': np.quantile(samples, [.025, .975]).tolist(),
            'nonempty_bootstrap_draws': int(valid.sum())}


def describe(data):
    draws = weights @ data
    scores = {name: ratio(data, col, draws) for name, col in [('expected_accuracy', 3), ('original_accuracy', 2),
              ('parsing', 1), ('baseline_original_accuracy', 4), ('baseline_expected_accuracy', 5)]}
    valid = draws[:, 0] > 0
    samples = (draws[valid, 3]-draws[valid, 4])/draws[valid, 0]
    scores['difference_from_native_baseline'] = {
        'mean': float((data[:, 3].sum()-data[:, 4].sum())/data[:, 0].sum()),
        'ci95': np.quantile(samples, [.025, .975]).tolist()}
    gains = (draws[valid, 3]-draws[valid, 5])/draws[valid, 0]
    scores['expected_target_gain_over_baseline'] = {
        'mean': float((data[:, 3].sum()-data[:, 5].sum())/data[:, 0].sum()),
        'ci95': np.quantile(gains, [.025, .975]).tolist()}
    return scores


def passes(data, column=3):
    v = data.sum(0)
    return bool(v[column]/v[0] >= .90 and v[1]/v[0] >= .95 and v[4]/v[0] >= .90 and v[6]/v[0] >= .95)


def required_labels(case):
    labels = ['foreground_active', 'foreground_retain', 'background_edited', 'shape_edited']
    if case == 'pair':
        labels += ['foreground_other', 'background_other', 'shape_other', 'relation_active_same',
                   'relation_active_different', 'relation_retain']
        labels += [f'relation_active_{polarity}_other_{color}'
                   for polarity in ['same', 'different'] for color in ['red', 'blue']]
    return [f'{label}|{palette}' for label in labels for palette in ['base', 'new']]


def control_resolution(key):
    case, condition, site, slot, color, alpha = key
    pixel = groups[('controls', (case, 'pixel', None, slot, color, 0.))]
    patch = groups[('controls', (case, 'patch', site, slot, color, 0.))]
    failed = []
    for kind, group in [('pixel', pixel), ('patch', patch)]:
        for label, data in group['core'].items():
            if not passes(data):
                failed.append(f'{kind}|core|{label}')
        for label in required_labels(case):
            if not passes(group['labels'][label]):
                failed.append(f'{kind}|metric|{label}')
    return {'eligible': not failed, 'failed_cells': failed}


condition_results = []
for (phase, key), group in groups.items():
    result = dict(zip(['case', 'condition', 'site', 'edited_slot', 'forced_color', 'alpha'], key))
    result['phase'] = phase
    result['metrics'] = {label: describe(values) for label, values in group['labels'].items()}
    result['core_cells'] = {label: {'n': int(data[:, 0].sum()), 'parsed': int(data[:, 1].sum()),
                                  'expected_correct': int(data[:, 3].sum())} for label, data in group['core'].items()}
    if phase == 'steer':
        resolution = control_resolution(key)
        failed = []
        for label in required_labels(key[0]):
            v = group['labels'][label].sum(0)
            if v[3]/v[0] < .90 or v[1]/v[0] < .95:
                failed.append(label)
            if not label.startswith(('foreground_active', 'relation_active')) and (v[3]-v[4])/v[0] < -.05:
                failed.append(label+'|baseline_drop_over5pp')
        result.update(control_resolution=resolution, descriptive_color_pattern=resolution['eligible'] and not failed,
                      failed_pattern_metrics=failed)
    condition_results.append(result)

comparisons = []
for (phase, key), group in groups.items():
    if phase != 'steer' or key[1] != 'color':
        continue
    case, condition, site, slot, color, alpha = key
    for label in required_labels(case):
        fitted = group['labels'][label]
        controls = [groups[('steer', (case, f'random_{i}', site, slot, color, alpha))]['labels'][label] for i in range(3)]
        assert all(np.array_equal(fitted[:, 0], v[:, 0]) for v in controls)
        difference = fitted[:, 3]-np.mean([v[:, 3] for v in controls], axis=0)
        draws = weights @ fitted[:, 0]
        samples = (weights @ difference)/draws
        comparisons.append({'case': case, 'site': site, 'edited_slot': slot, 'forced_color': color,
                            'alpha': alpha, 'metric': label,
                            'fitted_minus_random_mean': float(difference.sum()/fitted[:, 0].sum()),
                            'ci95': np.quantile(samples, [.025, .975]).tolist()})

profiles = []
for case in ['pair', 'single']:
    for site in ['vision', 'decoder6']:
        for strength in [1., 2.]:
            for arm in ['color', 'random_mean']:
                names = ['color'] if arm == 'color' else [f'random_{i}' for i in range(3)]
                selected = [g for (phase, key), g in groups.items() if phase == 'steer' and key[0] == case
                            and key[1] in names and key[2] == site and abs(key[5]) == strength]
                metrics = {}
                for label in ['foreground_active', 'foreground_retain', 'foreground_other',
                              'background_edited', 'background_other', 'shape_edited', 'shape_other',
                              'relation_active', 'relation_retain']:
                    values = [g['labels'][label] for g in selected if label in g['labels']]
                    if values:
                        metrics[label] = describe(np.sum(values, axis=0))
                profiles.append({'case': case, 'site': site, 'strength': strength,
                                 'arm': arm, 'metrics': metrics})

result = {'status': 'complete', 'independent_test_scenes': 24, 'fit_scenes': 48,
          'counts': counts, 'nonword_or_incomplete_count': len(nonwords),
          'primary_readout': 'Completed strict single-word answer; invalid or truncated answers remain failures',
          'uncertainty': '10,000 physical-scene bootstrap resamples, conditional on frozen vectors. Pointwise intervals; no independent replication across readouts or shades. Empty rare-subset resamples excluded and counted.',
          'condition_results': condition_results, 'paired_random_comparisons': comparisons,
          'profiles': profiles,
          'invalid_responses': nonwords,
          'interpretation': 'Descriptive support criteria are per fixed signed dose and edited position, with separate active foreground/relation and retention scores. No-change cases do not count as successful active steering. Failure of same-site patch is unresolved assay resolution. Passing is not proof of a unique or pure semantic feature.'}
(out/'analysis.json').write_text(json.dumps(result, indent=2)+'\n')
(out/'verification.json').write_text(json.dumps({'checks_passed': checks, 'counts': counts,
    'unique_conditions': len(groups), 'baseline_trials': len(baseline), 'invalid_responses': len(nonwords)}, indent=2)+'\n')
print(json.dumps({'counts': counts, 'conditions': len(groups), 'invalid': len(nonwords),
                  'candidate_patterns_passing': sum(r.get('descriptive_color_pattern', False) for r in condition_results if r['condition']=='color')}))
