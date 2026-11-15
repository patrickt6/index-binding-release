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
from color_validation import parse_answer

manifest = json.loads((root/'design/manifest.json').read_text())
test = {s['scene_id']: s for s in manifest['test']}
scene_ids = sorted(test)
assert len(scene_ids) == 48
assert set(scene_ids).isdisjoint(s['scene_id'] for s in manifest['fit'])
assert not set(manifest['image_hashes']['fit']) & set(manifest['image_hashes']['test'])
checks = 3
for split in ['fit', 'test']:
    actual = set()
    for scene in manifest[split]:
        assert scene['geometry'][0]['shape'] != scene['geometry'][1]['shape']
        for slot in [0, 1]:
            for color in ['red', 'blue']:
                path = root/'design'/f"{scene['scene_id']}-{slot}-{color}.png"
                actual.add(hashlib.sha256(path.read_bytes()).hexdigest())
    assert actual == set(manifest['image_hashes'][split])
    checks += 1

metrics = ['accuracy', 'counterfactual_accuracy', 'A_share', 'B_share', 'other_share', 'first_picture_share']
groups = {}
nonletters = []
expected_counts = {'controls': 7680, 'image': 61440, 'prompt': 30720, 'mechanism': 36864}
phase_counts = {}
configurations = {}
for phase, expected_count in expected_counts.items():
    directory = root/f'full-{phase}'
    config = json.loads((directory/'config.json').read_text())
    assert config['phase'] == phase and not config['pilot']
    assert set(config['scene_ids']) == set(scene_ids)
    assert hashlib.sha256((root/'design/manifest.json').read_bytes()).hexdigest() == config['manifest_sha256']
    for name, checksum in config['source_hashes'].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest() == checksum
    assert hashlib.sha256((root/'fit/fit.pt').read_bytes()).hexdigest() == config['fit_sha256']
    assert hashlib.sha256((root/'original-direction.pt').read_bytes()).hexdigest() == config['original_direction_sha256']
    configurations[phase] = config
    if phase != 'controls':
        for key in ['manifest_sha256', 'model', 'revision', 'source_hashes', 'fit_sha256']:
            assert config[key] == configurations['controls'][key]
    seen = set()
    for line in (directory/'responses.jsonl').open():
        r = json.loads(line)
        scene = test[r['scene_id']]
        mapping = 'AB' if r['legend'] == 'identity' else 'BA'
        slot = (r['red_slot'] if r['query_color'] == 'red' else 1-r['red_slot']) if r['task'] == 'color' else r['query_slot']
        target = mapping[slot]
        assert r['target_slot'] == slot and r['target'] == target
        assert r['counterfactual_target'] == (mapping[1-slot] if r['task'] == 'color' else target)
        if r['task'] == 'shape':
            assert r['query_shape'] == scene['geometry'][slot]['shape']
            assert r['query_shape'] in r['prompt']
        complete = r.get('generation_complete', True)
        if 'generation_eos_token_ids' in r:
            assert complete == any(t in r['generation_eos_token_ids'] for t in r['generated_token_ids'])
        assert r['generated_answer'] == (parse_answer(r['generated_response']) if complete else None)
        assert r['chosen_slot'] == (mapping.index(r['generated_answer']) if r['generated_answer'] is not None else None)
        for image_slot, image in enumerate(r['images']):
            color = 'red' if image_slot == r['red_slot'] else 'blue'
            assert Path(image).name == f"{r['scene_id']}-{image_slot}-{color}.png"
        key = (phase, r['task'], r['response_form'], r['bank'], r['condition'], r['layer'], float(r['alpha']))
        trial = (key, r['scene_id'], r['red_slot'], r['query_color'], r['legend'])
        assert trial not in seen
        seen.add(trial)
        if key not in groups:
            groups[key] = {'counts': np.zeros((48, len(metrics))), 'n': np.zeros(48),
                           'strata': defaultdict(lambda: np.zeros(6)), 'pairs': defaultdict(dict)}
        group = groups[key]
        i = scene_ids.index(r['scene_id'])
        answer = r['generated_answer']
        values = np.array([answer == target, answer == r['counterfactual_target'], answer == 'A',
                           answer == 'B', answer is None, r['chosen_slot'] == 0], dtype=float)
        group['counts'][i] += values
        group['n'][i] += 1
        stratum = f"{r['legend']}|query{r.get('query_shape', r['query_color'])}|red{r['red_slot']}"
        group['strata'][stratum] += [1, answer is not None, answer == target, answer == r['counterfactual_target'],
                                    answer == 'A', answer == 'B']
        group['pairs'][(i, r['red_slot'], r['query_color'])][r['legend']] = (answer, r['chosen_slot'])
        if answer is None:
            nonletters.append({k: r[k] for k in ['scene_id', 'task', 'response_form', 'bank', 'condition', 'layer', 'alpha', 'generated_response']})
        if r['mode'].startswith('patch_'):
            assert r['planned_per_token_direction_norm'] is None and r['planned_total_direction_norm'] is None
        checks += 11
    phase_counts[phase] = len(seen)
    assert len(seen) == expected_count, (phase, len(seen), expected_count)
    summaries = json.loads((directory/'summary.json').read_text())
    for s in summaries:
        key = (phase, s['task'], s['response_form'], s['bank'], s['condition'], s['layer'], float(s['alpha']))
        group = groups[key]
        values = group['counts'].sum(0)
        assert s['n'] == sum(group['n']) == 384
        assert [s['correct'], s['counterfactual_correct'], s['A'], s['B'], s['n']-s['parsed']] == values[:5].tolist()
        expected_strata = {k: dict(zip(['n', 'parsed', 'correct', 'counterfactual_correct', 'A', 'B'], [int(x) for x in v])) for k, v in group['strata'].items()}
        assert s['strata'] == expected_strata
        checks += 3
    assert len(summaries) == len([k for k in groups if k[0] == phase])

rng = np.random.default_rng(20261111)
weights = rng.multinomial(48, np.repeat(1/48, 48), size=10000) / 48

def estimate(values):
    sampled = weights @ values
    lo, hi = np.quantile(sampled, [.025, .975], axis=0)
    return {'mean': float(np.mean(values)), 'ci95': [float(lo), float(hi)]}


def scalar(key, metric):
    group = groups[key]
    return group['counts'][:, metrics.index(metric)] / group['n']


def eligible(key, metric):
    group = groups[key]
    idx = 2 if metric == 'accuracy' else 3
    total = np.array(list(group['strata'].values())).sum(0)
    good = lambda x: x[1]/x[0] >= .95 and x[idx]/x[0] >= .90
    failed = [name for name, x in group['strata'].items() if not good(x)]
    return {'pooled': bool(good(total)), 'all_strata': not failed, 'failed_strata': failed}

pair_metrics = ['same_letter', 'same_physical_picture', 'both_AB_parsed']
for group in groups.values():
    paired = np.zeros((48, 3))
    pair_n = np.zeros(48)
    for (scene, red_slot, query), pair in group['pairs'].items():
        assert set(pair) == {'identity', 'swapped'}
        a, b = pair['identity'], pair['swapped']
        valid = a[0] is not None and b[0] is not None
        paired[scene] += [valid and a[0] == b[0], valid and a[1] == b[1], valid]
        pair_n[scene] += 1
    assert np.all(pair_n == 4)
    assert np.array_equal(paired[:, :2].sum(1), paired[:, 2])
    group['paired_means'] = paired / pair_n[:, None]

control_gates = {}
for form in ['natural', 'letter']:
    for task in ['color', 'shape']:
        baseline = ('controls', task, form, 'control', 'baseline', None, 0.)
        vision = ('controls', task, form, 'control', 'patch_vision', None, 0.)
        for layer in [6, 18]:
            patch = ('controls', task, form, 'control', 'patch_images', layer, 0.)
            results = [eligible(baseline, 'accuracy'), eligible(vision, 'counterfactual_accuracy'),
                       eligible(patch, 'counterfactual_accuracy')]
            control_gates[f'{form}|{task}|image_L{layer}'] = {
                'eligible': all(v['pooled'] and v['all_strata'] for v in results),
                'baseline_vision_patch': results}
        if task == 'color':
            for layer in [27, 29]:
                patch = ('controls', task, form, 'control', 'patch_prompt', layer, 0.)
                results = [eligible(baseline, 'accuracy'), eligible(vision, 'counterfactual_accuracy'),
                           eligible(patch, 'counterfactual_accuracy')]
                control_gates[f'{form}|color|prompt_L{layer}'] = {
                    'eligible': all(v['pooled'] and v['all_strata'] for v in results),
                    'baseline_vision_patch': results}

condition_results = []
for key, group in groups.items():
    assert np.all(group['n'] == 8), (key, group['n'])
    result = dict(zip(['phase', 'task', 'response_form', 'bank', 'condition', 'layer', 'alpha'], key))
    result.update(n=int(sum(group['n'])), parsed=int(group['counts'][:, 4].sum()*-1+sum(group['n'])),
                  metrics={m: estimate(scalar(key, m)) for m in metrics})
    result['paired_legend_metrics'] = {m: estimate(group['paired_means'][:, j]) for j, m in enumerate(pair_metrics)}
    failed_parsing = [s for s, v in group['strata'].items() if v[1]/v[0] < .95]
    result['AB_parsing_at_95pct'] = result['parsed']/result['n'] >= .95 and not failed_parsing
    result['failed_parsing_strata'] = failed_parsing
    if key[0] != 'controls':
        kind = 'image' if key[0] == 'image' else 'prompt'
        result['site_eligible'] = control_gates[f'{key[2]}|{key[1]}|{kind}_L{key[5]}']['eligible']
    condition_results.append(result)

comparisons = []
for key in groups:
    phase, task, form, bank, condition, layer, alpha = key
    if phase not in ['image', 'prompt'] or condition.startswith('random_'):
        continue
    metric = 'counterfactual_accuracy' if task == 'color' and phase == 'image' else 'accuracy'
    if phase == 'prompt':
        treatment = np.sign(alpha)*(scalar(key, 'A_share')-scalar(key, 'B_share'))
        controls = [np.sign(alpha)*(scalar((phase, task, form, bank, f'random_{i}', layer, alpha), 'A_share')-
                                    scalar((phase, task, form, bank, f'random_{i}', layer, alpha), 'B_share')) for i in range(3)]
        metric = 'signed_letter_selection'
    else:
        treatment = scalar(key, metric)
        controls = [scalar((phase, task, form, bank, f'random_{i}', layer, alpha), metric) for i in range(3)]
    comparisons.append({'phase': phase, 'task': task, 'bank': bank, 'layer': layer, 'alpha': alpha,
                        'metric': metric, 'fitted': estimate(treatment),
                        'random_mean': estimate(np.mean(controls, axis=0)),
                        'paired_difference': estimate(treatment-np.mean(controls, axis=0))})

joint_selectivity = []
for key, group in groups.items():
    if key[0] != 'image' or key[1] != 'color':
        continue
    shape = groups[(key[0], 'shape', *key[2:])]
    successes = np.zeros(48)
    for (scene, red_slot, query), legends in group['pairs'].items():
        target_slot = red_slot if query == 'red' else 1-red_slot
        shape_query = 'red' if target_slot == 0 else 'blue'
        shape_legends = shape['pairs'][(scene, red_slot, shape_query)]
        for legend, (answer, chosen_slot) in legends.items():
            shape_answer, shape_slot = shape_legends[legend]
            successes[scene] += chosen_slot == 1-target_slot and shape_slot == target_slot
    joint_selectivity.append({'bank': key[3], 'condition': key[4], 'layer': key[5], 'alpha': key[6],
                              'joint_color_swap_and_queried_shape_correct': estimate(successes/8)})

mechanism = []
for form in ['natural', 'letter']:
    for layer in [27, 29]:
        for condition in ['original_raw', 'letter_removed', 'letter_only', 'random_removed_0', 'random_removed_1', 'random_removed_2']:
            scores = []
            original_scores = []
            accuracy, parsing, paired = [], [], []
            for alpha in [-2., -1., 1., 2.]:
                key = ('mechanism', 'color', form, 'original_transfer', condition, layer, alpha)
                original = ('mechanism', 'color', form, 'original_transfer', 'original_raw', layer, alpha)
                scores.append(np.sign(alpha)*(scalar(key, 'A_share')-scalar(key, 'B_share')))
                original_scores.append(np.sign(alpha)*(scalar(original, 'A_share')-scalar(original, 'B_share')))
                accuracy.append(scalar(key, 'accuracy'))
                parsing.append(1-scalar(key, 'other_share'))
                paired.append(groups[key]['paired_means'])
            mechanism.append({'response_form': form, 'layer': layer, 'condition': condition,
                              'full_grid_signed_letter_selection': estimate(np.mean(scores, axis=0)),
                              'difference_from_original': estimate(np.mean(scores, axis=0)-np.mean(original_scores, axis=0)),
                              'accuracy': estimate(np.mean(accuracy, axis=0)),
                              'AB_parsing': estimate(np.mean(parsing, axis=0)),
                              'paired_legend_metrics': {m: estimate(np.mean(paired, axis=0)[:, j])
                                                        for j, m in enumerate(pair_metrics)}})

result = {'status': 'completed', 'fit_banks': 5, 'fit_scenes_per_bank': 12, 'test_scenes': 48,
          'generated_responses': sum(phase_counts.values()), 'phase_counts': phase_counts,
          'uncertainty': '10,000 resamples of whole physical test scenes; CIs conditional on fixed fits. Shared questions are not independent replications across fitting banks. Pointwise intervals; boundary bootstrap intervals may be degenerate.',
          'primary_readout': 'Strict completed A/B answer. Non-A/B responses remain failures.',
          'control_gates': control_gates, 'condition_results': condition_results,
          'random_control_comparisons': comparisons, 'mechanism_full_grid': mechanism,
          'secondary_joint_selectivity': joint_selectivity,
          'mechanism_warning': 'Signed selection gives non-A/B responses zero, so a decrease is not successful debiasing when parsing degrades. Read per-dose A/B distributions, parsing, accuracy, and paired legend metrics together.',
          'degraded_conditions': [{k: r[k] for k in ['phase', 'task', 'response_form', 'bank', 'condition', 'layer', 'alpha', 'n', 'parsed', 'failed_parsing_strata']}
                                  for r in condition_results if not r['AB_parsing_at_95pct']],
          'non_letter_count': len(nonletters), 'non_letter_responses': nonletters,
          'limits': ['One model and red-blue synthetic shapes.',
                     'Earlier anchor and new fitting banks have different shape-pair distributions.',
                     'No isolated intervention-site comparison: fitting contrast and operator also differ.',
                     'Random component removal has built-in overlap with original and may overlap fitted letter axis.',
                     'Color-following plus shape preservation does not establish preservation of all other information.',
                     'Mechanism uses regenerated original-protocol vector, not exact historical tensor.']}
(out/'analysis.json').write_text(json.dumps(result, indent=2)+'\n')
(out/'verification.json').write_text(json.dumps({'checks_passed': checks, 'phase_counts': phase_counts,
                                               'unique_conditions': len(groups), 'non_letter_count': len(nonletters)}, indent=2)+'\n')
print(json.dumps({'checks_passed': checks, 'phase_counts': phase_counts, 'conditions': len(groups),
                  'nonletters': len(nonletters), 'gates': {k: v['eligible'] for k, v in control_gates.items()}}))
