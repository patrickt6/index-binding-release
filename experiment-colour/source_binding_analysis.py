import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

from source_binding import LAYERS, classify, parse_output, counterfactual


def read_states(directory):
    return torch.load(directory/'states.pt', map_location='cpu', weights_only=False)


def same_provenance(config, fit):
    for key in ['model', 'revision', 'source_hashes', 'manifest_sha256', 'protocol_sha256']:
        assert config[key] == fit['config'][key], key


def interval(rows, field):
    by_scene = defaultdict(lambda: [0, 0])
    for r in rows:
        by_scene[r['scene_id']][0] += 1
        by_scene[r['scene_id']][1] += bool(r[field])
    values = np.array([by_scene[k] for k in sorted(by_scene)])
    weights = np.random.default_rng(20261114).multinomial(len(values), np.repeat(1/len(values), len(values)), size=10000)
    draws = weights @ values
    total = values.sum(0)
    return {'n': int(total[0]), 'correct': int(total[1]), 'accuracy': float(total[1]/total[0]),
            'physical_scenes': len(values), 'ci95': np.quantile(draws[:, 1]/draws[:, 0], [.025, .975]).tolist()}


def availability(fit, artifact):
    same_provenance(artifact['config'], fit)
    assert set(fit['config']['scene_ids']).isdisjoint(artifact['config']['scene_ids'])
    results = []
    for mode, bank in artifact['modes'].items():
        for n in [2, 4]:
            indices = [i for i, r in enumerate(artifact['records']) if r['n_images'] == n]
            if not indices:
                continue
            for layer in LAYERS:
                predicted = classify(bank['states'][layer][indices], fit['axes'][n][layer]).tolist()
                groups = defaultdict(list)
                for i, prediction in zip(indices, predicted):
                    r = artifact['records'][i]
                    groups[(r['layout'], r['form'])].append({**r, 'correct': prediction == r['source'],
                                                           'follows_band': prediction == n-1-r['source']})
                for (layout, form), rows in groups.items():
                    results.append({'mode': mode, 'n_images': n, 'layer': layer,
                                    'layout': layout, 'form': form, 'native_source': interval(rows, 'correct'),
                                    'reversed_band_source': interval(rows, 'follows_band')})
    return results


def read_responses(directory, fit):
    config = json.loads((directory/'config.json').read_text())
    same_provenance(config, fit)
    assert set(fit['config']['scene_ids']).isdisjoint(config['scene_ids'])
    eos = config['generation_eos_token_id']
    eos = [eos] if isinstance(eos, int) else eos
    rows, identities = [], set()
    for line in (directory/'responses.jsonl').open():
        r = json.loads(line)
        assert r['scene_id'] in config['scene_ids']
        complete = any(t in eos for t in r['generated_token_ids'])
        assert complete == r['generation_complete']
        assert (parse_output(r['generated_response'], r['task']) if complete else None) == r['generated_answer']
        source = (r['object']//(4//r['n_images'])+r['order']) % r['n_images']
        assert r['source'] == source and r['color'] == r['objects'][r['object']]['color']
        assert r['shape'] == r['objects'][r['object']]['shape']
        assert Path(r['images'][source]).name == f'{r["scene_id"]}-n{r["n_images"]}-image{r["object"]//(4//r["n_images"])}.png'
        expected = r['color'] if r['task'] == 'color' else r['codes'][source] if r['task'] == 'source_code' else (
            'yes' if source == r['queried_source'] else 'no') if r['task'] == 'source_yesno' else (
            'yes' if (r['color'] == r['objects'][r['other_object']]['color']) == (r['polarity'] == 'same') else 'no')
        assert expected == r['target']
        if r['n_images'] == 2:
            assert r['counterfactual_target'] == counterfactual(r)['target']
        key = tuple(r.get(k) for k in ['scene_id', 'n_images', 'order', 'layout', 'form', 'object', 'task',
                                      'mapping', 'polarity', 'queried_source', 'mode', 'layer', 'strength', 'random_seed'])
        assert key not in identities
        identities.add(key)
        r.update(parsed=r['generated_answer'] is not None, correct=r['generated_answer'] == r['target'],
                 exchange=r['counterfactual_target'] is not None and r['generated_answer'] == r['counterfactual_target'])
        rows.append(r)
    expected = {'baseline': 504, 'patch': 672, 'causal': 2856}[config['phase']]*len(config['scene_ids'])
    assert len(rows) == expected, (len(rows), expected)
    return config, rows


def select(fit, states, baseline_rows, patch_rows):
    source = availability(fit, states)
    reports = []
    for layer in LAYERS:
        features = [r for r in source if r['n_images'] == 2 and r['mode'] == 'native'
                    and r['layer'] == layer and r['form'] == 'Locate']
        failed = [f'probe|{r["layout"]}|{r["form"]}' for r in features if r['native_source']['accuracy'] < .75]
        assert len(features) == 3
        scores = []
        for arm, rows in [('baseline', baseline_rows), ('patch', [r for r in patch_rows if r['layer'] == layer])]:
            groups = defaultdict(list)
            for r in rows:
                if r['n_images'] == 2:
                    groups[(r['layout'], r['task'], r.get('mapping'), r.get('polarity'), r['source'])].append(r)
            assert len(groups) == 36
            for key, group in groups.items():
                source_task = key[1].startswith('source_')
                field = 'exchange' if arm == 'patch' and source_task else 'correct'
                accuracy = sum(r[field] for r in group)/len(group)
                parsed = sum(r['parsed'] for r in group)/len(group)
                threshold = .7 if arm == 'patch' and source_task else .9
                if accuracy < threshold or parsed < .95:
                    failed.append(f'{arm}|{key}|accuracy{accuracy:.6f}|parsed{parsed:.6f}')
                if arm == 'patch' and source_task:
                    scores.append(accuracy)
        reports.append({'layer': layer, 'eligible': not failed, 'failed_cells': failed,
                        'minimum_source_patch_accuracy': min(scores)})
    eligible = [r for r in reports if r['eligible']]
    chosen = max(eligible, key=lambda r: (r['minimum_source_patch_accuracy'], -r['layer'])) if eligible else None
    return {'eligible': bool(chosen), 'layer': chosen['layer'] if chosen else None,
            'selection_population': states['config']['scene_ids'], 'candidate_sites': reports,
            'rule': 'Predeclared validation availability/native/patch gates; maximize worst source patch cell; earlier layer wins ties'}


def report(rows):
    groups = defaultdict(list)
    for r in rows:
        key = tuple(r.get(k) for k in ['mode', 'layer', 'strength', 'random_seed', 'n_images', 'layout', 'task', 'mapping', 'polarity', 'source'])
        groups[key].append(r)
    cells = []
    fields = ['mode', 'layer', 'strength', 'random_seed', 'n_images', 'layout', 'task', 'mapping', 'polarity', 'source']
    for key, group in groups.items():
        cells.append({**dict(zip(fields, key)), 'original': interval(group, 'correct'),
                      'exchange': interval(group, 'exchange') if key[4] == 2 else None,
                      'parsing': interval(group, 'parsed')})
    linked = defaultdict(dict)
    for r in rows:
        key = tuple(r.get(k) for k in ['scene_id', 'n_images', 'order', 'layout', 'object', 'mode', 'layer', 'strength', 'random_seed'])
        linked[key][(r['task'], r.get('mapping'), r.get('polarity'), r.get('queried_source'))] = r
    errors = defaultdict(lambda: {'objects': 0, 'color_correct_source_failure': 0,
                                 'content_correct_source_failure': 0,
                                 'content_correct_parsed_source_error': 0,
                                 'content_correct_invalid_source_response': 0})
    for key, group in linked.items():
        color = [r for r in group.values() if r['task'] == 'color']
        sources = [r for r in group.values() if r['task'].startswith('source_')]
        content = [r for r in group.values() if r['task'] in ['color', 'relation']]
        assert len(color) == 1 and len(sources) == 4
        condition = str(key[1:2]+key[3:4]+key[5:])
        errors[condition]['objects'] += 1
        content_correct = all(r['correct'] for r in content)
        source_failure = any(not r['correct'] for r in sources)
        errors[condition]['color_correct_source_failure'] += color[0]['correct'] and source_failure
        errors[condition]['content_correct_source_failure'] += content_correct and source_failure
        errors[condition]['content_correct_parsed_source_error'] += content_correct and any(r['parsed'] and not r['correct'] for r in sources)
        errors[condition]['content_correct_invalid_source_response'] += content_correct and any(not r['parsed'] for r in sources)
    result = {'n_responses': len(rows), 'invalid': sum(not r['parsed'] for r in rows),
            'cells': cells, 'linked_recognition_attribution_errors': dict(errors),
            'linked_parsed_and_invalid_error_counts_can_overlap': True,
            'interpretation': 'Conditional on fixed extraction; source decoding alone is not causal binding. Complete source exchange and retained visual readouts must be assessed together. Input count also changes packing/token count.'}
    if any(r['mode'] == 'reflection' for r in rows):
        result['causal_checks'] = causal_checks(rows)
    return result


def trial_key(r):
    return tuple(r.get(k) for k in ['scene_id', 'n_images', 'order', 'layout', 'form', 'object',
                                   'task', 'mapping', 'polarity', 'queried_source'])


def causal_checks(rows):
    baseline = {trial_key(r): r for r in rows if r['mode'] == 'baseline'}
    patch = {trial_key(r): r for r in rows if r['mode'] == 'patch'}
    reflections = {(r['strength'], trial_key(r)): r for r in rows if r['mode'] == 'reflection'}
    candidates = [r for r in rows if r['mode'] == 'reflection' and r['strength'] == 1.]
    groups = defaultdict(list)
    for r in candidates:
        groups[(r['layout'], r['task'], r.get('mapping'), r.get('polarity'), r['source'])].append(r)
    assert len(groups) == 36
    failed_controls, failed_pattern = [], []
    for key, group in groups.items():
        source = key[1].startswith('source_')
        base = [baseline[trial_key(r)] for r in group]
        donor = [patch[trial_key(r)] for r in group]
        for arm, values in [('baseline', base), ('patch', donor)]:
            field = 'exchange' if source and arm == 'patch' else 'correct'
            threshold = .7 if source and arm == 'patch' else .9
            if sum(r[field] for r in values)/len(values) < threshold or sum(r['parsed'] for r in values)/len(values) < .95:
                failed_controls.append(f'{arm}|{key}')
        field = 'exchange' if source else 'correct'
        accuracy = sum(r[field] for r in group)/len(group)
        if accuracy < .9 or sum(r['parsed'] for r in group)/len(group) < .95:
            failed_pattern.append(str(key))
        if not source and accuracy-sum(r['correct'] for r in base)/len(base) < -.05:
            failed_pattern.append(str(key)+'|content_drop_over5pp')
    differences, planned_differences = [], []
    for r in rows:
        if r['mode'] not in ['random', 'one_way']:
            continue
        reference = reflections[(r['strength'], trial_key(r))]
        expected = reference['planned_update_norm']
        planned_differences.append(abs(r['planned_update_norm']-expected))
        differences.append({'absolute': abs(r['actual_update_norm']-reference['actual_update_norm']),
                            'relative': abs(r['actual_update_norm']-reference['actual_update_norm'])/max(reference['actual_update_norm'], 1e-12)})
    norm_audit = {'planned_max_abs_difference': max(planned_differences),
                  'realized_max_abs_difference': max(d['absolute'] for d in differences),
                  'realized_relative_difference_quantiles': np.quantile([d['relative'] for d in differences], [0, .5, .95, 1]).tolist(),
                  'realized_outside_5pct_and_1e3_abs': sum(d['relative'] > .05 and d['absolute'] > .001 for d in differences),
                  'comparisons': len(differences),
                  'interpretation': 'Controls match planned FP32 token norms; FP16 realized matching is approximate. Large deviations limit the matched-length comparison.'}
    assert norm_audit['planned_max_abs_difference'] < 1e-4
    return {'strong_support': not failed_controls and not failed_pattern,
            'failed_test_positive_control_cells': failed_controls,
            'failed_strength1_exchange_or_content_cells': failed_pattern,
            'norm_audit': norm_audit,
            'scope': 'Predeclared strength1 reflection on held-out two-image Locate-prefix cases. Other strengths and every control remain reported. No unique/pure/non-positional mechanism is implied.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['availability', 'select', 'report'])
    parser.add_argument('--fit-dir', type=Path, required=True)
    parser.add_argument('--states-dir', type=Path)
    parser.add_argument('--baseline-dir', type=Path)
    parser.add_argument('--patch-dir', type=Path)
    parser.add_argument('--responses-dir', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    fit = read_states(args.fit_dir)
    if args.phase == 'availability':
        artifact = read_states(args.states_dir)
        result = {'cells': availability(fit, artifact), 'position_gate': artifact.get('position_gate')}
    elif args.phase == 'select':
        states = read_states(args.states_dir)
        assert states['config']['split'] == 'validation'
        base_config, baseline = read_responses(args.baseline_dir, fit)
        patch_config, patch = read_responses(args.patch_dir, fit)
        assert base_config['split'] == patch_config['split'] == 'validation'
        assert base_config['scene_ids'] == patch_config['scene_ids'] == states['config']['scene_ids']
        result = select(fit, states, baseline, patch)
        result['fit_sha256'] = hashlib.sha256((args.fit_dir/'states.pt').read_bytes()).hexdigest()
        result['source_hashes'] = fit['config']['source_hashes']
        result['protocol_sha256'] = fit['config']['protocol_sha256']
        result['manifest_sha256'] = fit['config']['manifest_sha256']
    else:
        config, rows = read_responses(args.responses_dir, fit)
        result = {'config': config, **report(rows)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'output': str(args.out), 'eligible': result.get('eligible'), 'layer': result.get('layer'),
                      'responses': result.get('n_responses')}))


if __name__ == '__main__':
    main()
