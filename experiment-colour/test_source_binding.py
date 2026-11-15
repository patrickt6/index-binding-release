from collections import Counter
import json

import pytest
import torch

from source_binding import (prepare, records_for, counterfactual, fit_axes, classify,
                            edit, parse_output, exchange_bands)
from source_binding_analysis import select, read_responses


@pytest.fixture
def design(tmp_path):
    manifest = prepare(tmp_path, {'pilot': 1, 'fit': 2, 'validation': 1, 'test': 2})
    return tmp_path, manifest


def test_split_images_disjoint_and_every_object_has_each_source(design):
    directory, manifest = design
    hashes = manifest['image_sha256']
    assert len(hashes) == 36 and len(set(hashes.values())) == 36
    records = records_for(manifest['splits']['test'], directory, tasks=False)
    counts = Counter((r['scene_id'], r['n_images'], r['layout'], r['object'], r['source']) for r in records)
    assert set(counts.values()) == {1}
    for r in records:
        base = r['object']//(4//r['n_images'])
        assert r['images'][r['source']].endswith(f'-n{r["n_images"]}-image{base}.png')


def test_response_labels_are_after_shared_prefix_and_balanced(design):
    directory, manifest = design
    rows = records_for(manifest['splits']['test'], directory, layouts=['plain'])
    for n in [2, 4]:
        code = [r for r in rows if r['n_images'] == n and r['task'] == 'source_code']
        counts = Counter((r['mapping'], r['target']) for r in code)
        assert len(set(counts.values())) == 1
        yesno = [r['target'] for r in rows if r['n_images'] == n and r['task'] == 'source_yesno']
        assert Counter(yesno)['yes'] == Counter(yesno)['no']
    assert all(r['prefix'].startswith('Locate the ') and not any(code in r['prefix'] for code in ['K','M','P','R']) for r in rows)


def test_true_color_source_has_no_effect_on_reflection_inputs(design):
    directory, manifest = design
    rows = records_for(manifest['splits']['test'], directory, ns=[2], layouts=['plain'])
    for r in rows:
        donor = counterfactual(r)
        assert counterfactual(donor) == r
        assert donor['prefix'] == r['prefix'] and donor['suffix'] == r['suffix']
        assert donor['objects'] == r['objects'] and donor['color'] == r['color']
        if r['task'] in ['color', 'relation']:
            assert donor['target'] == r['target']
        else:
            assert donor['target'] != r['target']


def test_centroid_axis_recovers_balanced_source_and_cancels_content():
    records, values = [], []
    for n in [2, 4]:
        for obj in range(4):
            for source in range(n):
                records.append({'n_images': n, 'source': source, 'layout': 'plain', 'form': 'Locate'})
                values.append([10*obj, 2*source, 0.])
    tensor = torch.tensor(values, dtype=torch.float32)
    axes = fit_axes(records, {6: tensor})
    assert torch.equal(axes[2][6]['direction'], torch.tensor([0., -2., 0.]))
    for n in [2, 4]:
        idx = [i for i, r in enumerate(records) if r['n_images'] == n]
        assert classify(tensor[idx], axes[n][6]).tolist() == [records[i]['source'] for i in idx]


@pytest.mark.parametrize('mode', ['reflection', 'one_way', 'random', 'patch'])
def test_edit_support_cache_and_matched_update_norms(mode):
    module = torch.nn.Identity()
    hidden = torch.tensor([[[1., 2., 3.], [4., 5., 6.], [0., 0., 0.]]])
    fitted = {'unit': torch.tensor([1., 0., 0.]), 'center': torch.zeros(3)}
    donor = torch.tensor([[-4., 5., 6.]])
    with edit(module, 3, [1], mode, fitted, 1., torch.tensor([0., 1., 0.]), donor) as norms:
        changed = module(hidden)
        assert torch.equal(module(hidden[:, :1]), hidden[:, :1])
    assert torch.equal(changed[:, [0, 2]], hidden[:, [0, 2]])
    assert norms == [8.]
    if mode in ['reflection', 'one_way', 'patch']:
        assert torch.equal(changed[0, 1], donor[0])
    else:
        assert torch.equal(changed[0, 1], torch.tensor([4., 13., 6.]))
    assert torch.equal(module(hidden), hidden)


def test_reflection_is_involution_and_preserves_orthogonal_content():
    module = torch.nn.Identity()
    x = torch.tensor([[[3., 7., -2.]]])
    fitted = {'unit': torch.tensor([1., 0., 0.]), 'center': torch.tensor([1., 2., 3.])}
    with edit(module, 1, [0], 'reflection', fitted) as first:
        y = module(x)
    with edit(module, 1, [0], 'reflection', fitted) as second:
        z = module(y)
    assert torch.equal(y[..., 1:], x[..., 1:]) and torch.equal(z, x)
    assert first == second == [4.]


def test_realized_norm_records_fp16_rounding():
    module = torch.nn.Identity()
    x = torch.tensor([[[1000., 0., 0.]]], dtype=torch.float16)
    fitted = {'unit': torch.tensor([1., 0., 0.]), 'center': torch.tensor([999.99, 0., 0.])}
    realized = []
    with edit(module, 1, [0], 'reflection', fitted, realized_norms=realized) as planned:
        changed = module(x)
    assert planned[0] > 0
    assert realized == [0.] and torch.equal(changed, x)


def test_bands_exchange_only_visual_positions():
    ids = torch.arange(3*1*10).reshape(3, 1, 10)
    spans = [[torch.tensor([1, 2, 3]), torch.tensor([6, 7, 8])]]
    swapped = exchange_bands(ids, spans)
    assert torch.equal(swapped[:, 0, 1:4], ids[:, 0, 6:9])
    assert torch.equal(swapped[:, 0, [0, 4, 5, 9]], ids[:, 0, [0, 4, 5, 9]])
    assert torch.equal(exchange_bands(swapped, spans), ids)


def test_parser_rejects_multiple_answers_and_unlisted_words():
    assert parse_output('K.', 'source_code') == 'K'
    assert parse_output('Picture K', 'source_code') is None
    assert parse_output('K or M', 'source_code') is None
    assert parse_output('red blue', 'color') is None
    assert parse_output('Yes!', 'relation') == 'yes'
    assert parse_output('maybe', 'source_yesno') is None


def test_validation_gate_rejects_one_sided_source_prior(design):
    directory, manifest = design
    scenes = manifest['splits']['validation']
    records = records_for(scenes, directory, forms=['Locate', 'Consider'], tasks=False)
    config = {'model': 'test', 'revision': 'test', 'source_hashes': {},
              'manifest_sha256': 'test', 'protocol_sha256': 'test'}
    layers = [6, 12, 18, 24]
    fit = {'config': {**config, 'scene_ids': ['train']},
           'axes': {n: {l: {'centroids': torch.eye(4)[:n]} for l in layers} for n in [2, 4]}}
    states = {'config': {**config, 'scene_ids': [s['scene_id'] for s in scenes]}, 'records': records,
              'modes': {'native': {'states': {l: torch.stack([torch.eye(4)[r['source']] for r in records]) for l in layers}}}}
    baseline = [{**r, 'correct': True, 'parsed': True} for r in records_for(scenes, directory)]
    patch = [{**r, 'layer': l, 'correct': not r['task'].startswith('source_'),
              'exchange': True, 'parsed': True} for l in layers
             for r in records_for(scenes, directory, ns=[2])]
    assert select(fit, states, baseline, patch)['layer'] == 6
    for r in patch:
        if r['task'].startswith('source_'):
            r['exchange'] = r['source'] == 1
    result = select(fit, states, baseline, patch)
    assert not result['eligible'] and all(not r['eligible'] for r in result['candidate_sites'])


def test_response_audit_rejects_missing_rows_and_undefined_exchange(design, tmp_path):
    directory, manifest = design
    scenes = manifest['splits']['validation']
    config = {'model': 'test', 'revision': 'test', 'source_hashes': {},
              'manifest_sha256': 'test', 'protocol_sha256': 'test', 'phase': 'baseline',
              'scene_ids': [s['scene_id'] for s in scenes], 'generation_eos_token_id': 99}
    fit = {'config': {**config, 'scene_ids': ['train']}}
    output = tmp_path/'output'
    output.mkdir()
    (output/'config.json').write_text(json.dumps(config))
    rows = [{**r, 'generated_response': r['target'], 'generated_answer': r['target'],
             'generated_token_ids': [99], 'generation_complete': True,
             'counterfactual_target': counterfactual(r)['target'] if r['n_images'] == 2 else None,
             'mode': 'baseline', 'layer': None, 'strength': 0., 'random_seed': None}
            for r in records_for(scenes, directory)]
    invalid = next(r for r in rows if r['n_images'] == 4)
    invalid.update(generated_response='not one word', generated_answer=None)
    path = output/'responses.jsonl'
    path.write_text(''.join(json.dumps(r)+'\n' for r in rows))
    audited = read_responses(output, fit)[1]
    assert sum(not r['parsed'] for r in audited) == 1
    assert not any(r['exchange'] for r in audited if r['n_images'] == 4)
    path.write_text(''.join(json.dumps(r)+'\n' for r in rows[:-1]))
    with pytest.raises(AssertionError):
        read_responses(output, fit)
