import itertools
import json
from pathlib import Path
from collections import Counter

import numpy as np
import pytest
import torch

from color_swap import make_records, prepare, fit_axes, image_positions, residual_edit, control_gates, read_gates


def test_design_balances_color_query_legend_and_letter(tmp_path):
    design = prepare(tmp_path, 2, 2)
    records = make_records(design['fit'], tmp_path, 'letter')
    assert len(records) == 16
    assert set(x['scene_id'] for x in design['fit']).isdisjoint(x['scene_id'] for x in design['test'])
    assert Counter((r['red_slot'], r['query_color'], r['legend']) for r in records) == Counter(
        {x: 2 for x in itertools.product([0, 1], ['red', 'blue'], ['identity', 'swapped'])})
    for r in records:
        slot = r['red_slot'] if r['query_color'] == 'red' else 1-r['red_slot']
        assert r['target_slot'] == slot
        assert r['target'] == ('AB' if r['legend'] == 'identity' else 'BA')[slot]
        other = next(x for x in records if x['scene_id'] == r['scene_id']
                     and x['query_color'] == r['query_color'] and x['legend'] == r['legend']
                     and x['red_slot'] != r['red_slot'])
        assert other['prompt'] == r['prompt']


def test_counterfactual_renders_change_color_but_preserve_geometry(tmp_path):
    from PIL import Image
    prepare(tmp_path, 1, 1)
    for scene in ['scene-0000', 'scene-0001']:
        for slot in [0, 1]:
            red = np.asarray(Image.open(tmp_path/f'{scene}-{slot}-red.png'))
            blue = np.asarray(Image.open(tmp_path/f'{scene}-{slot}-blue.png'))
            assert np.array_equal((red != 255).any(-1), (blue != 255).any(-1))
            assert not np.array_equal(red, blue)


def test_factorial_fits_separate_visual_letter_and_position(tmp_path):
    records = make_records([{'scene_id': 's'}], tmp_path, 'letter')
    values=[]; images=[]
    for r in records:
        s=1 if r['red_slot']==0 else -1
        a=1 if r['target']=='A' else -1
        p=1 if r['target_slot']==0 else -1
        values.append(torch.tensor([3.*s, 5.*a, 7.*p, 11.]))
        images.append(torch.tensor([[13.*s, 1., 0., 0.],[-13.*s, 2., 0., 0.]]))
    fitted=fit_axes(records, {6: {'prompt': torch.stack(values), 'images': torch.stack(images)}})
    assert torch.equal(fitted['visual'][6], torch.tensor([6.,0.,0.,0.]))
    assert torch.equal(fitted['letter'][6], torch.tensor([0.,10.,0.,0.]))
    assert torch.equal(fitted['position'][6], torch.tensor([0.,0.,14.,0.]))
    assert torch.equal(fitted['confounded'][6], torch.tensor([0.,10.,14.,0.]))
    assert torch.equal(fitted['image_color'][6], torch.tensor([26.,0.,0.,0.]))
    with pytest.raises(ValueError, match='complete'):
        fit_axes(records[:-1], {6: {'prompt': torch.stack(values[:-1]),'images':torch.stack(images[:-1])}})


def test_image_positions_support_left_padding_and_reject_bad_layout():
    ids=torch.tensor([[0,9,9,8,9,9,7],[9,9,8,9,9,7,7]])
    positions=image_positions(ids,9)
    assert positions[0][0].tolist()==[1,2]
    assert positions[1][1].tolist()==[3,4]
    with pytest.raises(ValueError, match='two'):
        image_positions(torch.tensor([[9,9,9,9,0]]),9)


def test_color_swap_uses_equal_opposite_image_updates_and_skips_decode():
    layer=torch.nn.Identity();positions=image_positions(torch.tensor([[9,9,8,9,9,7]]),9)
    with residual_edit(layer, 'image_direction', 6, positions,
                       direction=torch.tensor([2.,4.]), alpha=1., records=[{'red_slot':0}]):
        h=layer(torch.zeros(1,6,2))
        assert torch.equal(h[0,:2],torch.tensor([[-2.,-4.],[-2.,-4.]]))
        assert torch.equal(h[0,3:5],torch.tensor([[2.,4.],[2.,4.]]))
        assert h[0,2].count_nonzero()==h[0,5].count_nonzero()==0
        assert layer(torch.zeros(1,1,2)).count_nonzero()==0
    assert not layer._forward_hooks


def test_full_patch_and_image_patch_are_distinct():
    layer=torch.nn.Identity();positions=image_positions(torch.tensor([[9,9,8,9,9,7]]),9)
    donor=torch.ones(1,6,2)
    with residual_edit(layer,'patch_images',6,positions,donor=donor):
        h=layer(torch.zeros_like(donor))
        assert h[0,0].sum()==2 and h[0,-1].sum()==0
    with residual_edit(layer,'patch_all',6,positions,donor=donor):
        assert torch.equal(layer(torch.zeros_like(donor)),donor)
    with residual_edit(layer,'patch_prompt',6,positions,donor=donor):
        h=layer(torch.zeros_like(donor))
        assert h[0,:-1].count_nonzero()==0 and h[0,-1].sum()==2


def control_summaries():
    from color_swap import LAYERS
    rows=[]
    for name,layer in [('baseline',None),('patch_vision',None),
                       *itertools.product(['patch_all','patch_prompt','patch_images'],LAYERS)]:
        row={'condition':name,'layer':layer,'response_form':'letter','n':80,'parsed':80,
             'accuracy':1.,'counterfactual_accuracy':1.,
             'strata':{str(i):{'n':10,'parsed':10,'accuracy':1.,'counterfactual_accuracy':1.}
                       for i in range(8)}}
        rows.append(row)
    return rows


def test_whole_layer_patch_does_not_validate_final_prompt_site():
    rows=control_summaries()
    for row in rows:
        if row['condition']=='patch_prompt':row['counterfactual_accuracy']=0.
    gates=control_gates(rows)['letter']
    assert gates['prompt_L6'] is False and gates['images_L6'] is True


def test_pooled_success_does_not_hide_failed_mapping_cell():
    rows=control_summaries()
    rows[0]['strata']['0']['accuracy']=.8
    assert control_gates(rows)['letter']['baseline'] is False


def test_fit_pilot_gates_cannot_validate_heldout_run(tmp_path):
    controls={'phase':'controls','manifest_sha256':'same','model':'same','revision':'same',
              'pilot':True,'scene_ids':['fit'],'layers':[6],'source_sha256':'same'}
    (tmp_path/'config.json').write_text(json.dumps(controls))
    with pytest.raises(ValueError,match='population'):
        read_gates(tmp_path,{**controls,'pilot':False,'scene_ids':['test']})


def test_norm_metadata_distinguishes_token_total_and_patch(monkeypatch):
    from types import SimpleNamespace
    import color_swap as cs
    layer=torch.nn.Identity();inputs={'input_ids':torch.tensor([[9,9,8,9,9,7]])}
    model=SimpleNamespace(model=SimpleNamespace(language_model=SimpleNamespace(layers=[layer])))
    processor=SimpleNamespace(tokenizer=SimpleNamespace(convert_tokens_to_ids=lambda _:9))
    monkeypatch.setattr(cs,'encode_batch',lambda *args:inputs)
    monkeypatch.setattr(cs,'score_generated_batch',lambda *args:[{'legend':'identity','generated_answer':None}])
    records=make_records([{'scene_id':'s'}],Path('.'),'letter')[:1]
    r=cs.generate(model,processor,records,'image_direction',0,torch.tensor([3.,4.]),2.)[0]
    assert r['chosen_slot'] is None
    assert r['planned_per_token_direction_norm']==10.
    assert r['planned_total_direction_norm']==20.
    monkeypatch.setattr(cs,'capture',lambda *args,**kw:({0:torch.zeros(1,6,2)},inputs,None))
    r=cs.generate(model,processor,records,'patch_prompt',0)[0]
    assert r['planned_total_direction_norm'] is None
