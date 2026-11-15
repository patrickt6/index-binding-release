import itertools
import json

import pytest
import torch

from color_followups import check_controls, matched_random, records_for, removal_bank, source_hashes, summarize
from color_swap import counterfactual, prepare


def test_fresh_scene_seed_and_distinct_shapes(tmp_path):
    design = prepare(tmp_path, 3, 2, seed=20261110, prefix='followup', distinct_shapes=True)
    assert design['seed'] == 20261110
    assert all(s['geometry'][0]['shape'] != s['geometry'][1]['shape']
               for split in ['fit', 'test'] for s in design[split])
    assert {s['scene_id'] for s in design['fit']}.isdisjoint(s['scene_id'] for s in design['test'])
    assert all(s['scene_id'].startswith('followup-') for s in design['fit'])


def test_shape_questions_keep_target_under_recolor_and_follow_legend(tmp_path):
    scene = {'scene_id': 's', 'geometry': [{'shape': 'circle'}, {'shape': 'square'}]}
    for form in ['natural', 'letter']:
        records = records_for([scene], tmp_path, form, 'shape')
        assert len(records) == 8
        assert {(r['red_slot'], r['query_slot'], r['legend']) for r in records} == set(
            itertools.product([0, 1], [0, 1], ['identity', 'swapped']))
        for r, swapped in zip(records, counterfactual(records)):
            assert r['target'] == ('AB' if r['legend'] == 'identity' else 'BA')[r['query_slot']]
            assert r['query_shape'] in r['prompt']
            assert r['target'] == r['counterfactual_target'] == swapped['target']
            assert r['target_slot'] == swapped['target_slot']
            assert swapped['red_slot'] == 1-r['red_slot']
            assert swapped['prompt'] == r['prompt']
            assert swapped['images'] != r['images']


def test_color_questions_reverse_target_under_recolor(tmp_path):
    records = records_for([{'scene_id': 's'}], tmp_path, 'natural', 'color')
    for r, swapped in zip(records, counterfactual(records)):
        assert swapped['target'] != r['target']
        assert swapped['target_slot'] != r['target_slot']


def test_equal_shape_questions_are_rejected(tmp_path):
    with pytest.raises(ValueError, match='distinct shapes'):
        records_for([{'scene_id': 's', 'geometry': [{'shape': 'circle'}]*2}], tmp_path, 'natural', 'shape')


def test_removal_controls_match_removed_length_and_restore_final_norm():
    direction = torch.tensor([3., 4., 2., 1., 5.])
    letter = torch.tensor([1., 0., 0., 0., 0.])
    bank, geometry = removal_bank(direction, letter, [1, 2, 3])
    assert torch.equal(bank['original_raw'], direction)
    assert bank['letter_removed'][0] == 0
    assert torch.allclose(bank['letter_only'], letter*direction.norm())
    for value in bank.values():
        assert torch.allclose(value.norm(), direction.norm(), atol=1e-5)
    for item in geometry['random_controls']:
        assert item['removed_norm'] == pytest.approx(geometry['removed_norm'])
        assert item['remainder_norm'] == pytest.approx(geometry['remainder_norm'])
    assert len({tuple(v.tolist()) for k, v in bank.items() if k.startswith('random_')}) == 3


def test_unresolvable_removal_does_not_invent_a_direction():
    with pytest.raises(ValueError, match='no resolvable'):
        removal_bank(torch.tensor([1., 0.]), torch.tensor([1., 0.]), [1])
    with pytest.raises(ValueError, match='nonzero'):
        removal_bank(torch.zeros(2), torch.ones(2), [1])


def test_random_reproducible_and_norm_matched():
    ref = torch.arange(10).float()
    a = matched_random(ref, 10)
    assert torch.equal(a, matched_random(ref, 10))
    assert not torch.equal(a, matched_random(ref, 11))
    assert torch.allclose(a.norm(), ref.norm())


def test_non_letter_response_stays_in_denominator():
    result = summarize([{'generated_answer': 'A', 'target': 'A', 'counterfactual_target': 'B'},
                        {'generated_answer': None, 'target': 'B', 'counterfactual_target': 'A'}])
    assert result == {'n': 2, 'parsed': 1, 'correct': 1, 'counterfactual_correct': 0, 'A': 1, 'B': 0}


def test_control_provenance_binds_fit_data_source_and_population(tmp_path):
    config = {'phase': 'controls', 'pilot': False, 'scene_ids': ['test'], 'manifest_sha256': 'a',
              'model': 'm', 'revision': 'r', 'source_hashes': {'code': 'abc'}, 'fit_sha256': 'f'}
    (tmp_path/'config.json').write_text(json.dumps(config))
    (tmp_path/'summary.json').write_text('[]')
    assert check_controls(tmp_path, {**config, 'phase': 'image'}) == []
    for key, value in [('pilot', True), ('fit_sha256', 'g'), ('source_hashes', {'code': 'def'}),
                       ('scene_ids', ['fit'])]:
        with pytest.raises(ValueError, match=key):
            check_controls(tmp_path, {**config, key: value})
    assert set(source_hashes()) == {'color_followups.py', 'color_swap.py', 'color_validation.py'}
