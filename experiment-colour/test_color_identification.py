from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
import pytest
import torch

from color_identification import (answer_for, edit_site, forced_records, parse_output, prepare_dataset,
                                  records_for, spans_for, vision_ranges)


def scene(number=0):
    return {'scene_id': f'color-id-{number:04}', 'geometry': [{'shape': 'circle'}, {'shape': 'triangle'}]}


def test_records_cover_four_color_assignments_and_no_answer_letters(tmp_path):
    rows = records_for([scene()], tmp_path, 'pair')
    assert len(rows) == 64
    assert {tuple(r['colors']) for r in rows} == {('red','red'),('red','blue'),('blue','red'),('blue','blue')}
    assert {r['task'] for r in rows} == {'color','background','shape','relation'}
    assert all('red' not in r['prompt'] and 'blue' not in r['prompt'] and 'Option' not in r['prompt'] for r in rows)
    assert sum(r['original_target']=='yes' for r in rows if r['task']=='relation') == 8
    assert sum(r['original_target']=='no' for r in rows if r['task']=='relation') == 8
    assert all(r['original_target']=='white' for r in rows if r['task']=='background')


def test_single_records_and_shape_yes_no_are_balanced(tmp_path):
    rows = records_for([scene(0),scene(1)],tmp_path,'single')
    assert len(rows)==48
    shape=[r for r in rows if r['task']=='shape']
    assert sum(r['original_target']=='yes' for r in shape)==sum(r['original_target']=='no' for r in shape)==8
    assert all(len(r['images'])==1 and r['query_slot']==0 for r in rows)


def test_fixed_forcing_has_opposite_relation_effects_in_different_contexts(tmp_path):
    rows=records_for([scene()],tmp_path,'pair')
    pick=lambda colors:next(r for r in rows if r['colors']==colors and r['task']=='relation' and r['query_polarity']=='same')
    blue_red=pick(['blue','red']);blue_blue=pick(['blue','blue'])
    after=forced_records([blue_red,blue_blue],0,'red')
    assert answer_for(blue_red,blue_red['colors'])=='no' and answer_for(after[0],after[0]['colors'])=='yes'
    assert answer_for(blue_blue,blue_blue['colors'])=='yes' and answer_for(after[1],after[1]['colors'])=='no'
    assert after[0]['images'][0].endswith('-base-red.png')
    assert blue_red['colors']==['blue','red']


def test_forcing_changes_only_selected_foreground_target(tmp_path):
    for r in records_for([scene()],tmp_path,'pair'):
        colors=['red',r['colors'][1]]
        if r['task'] in ['shape','background'] or r['task']=='color' and r['query_slot']==1:
            assert answer_for(r,colors)==r['original_target']
        if r['task']=='color' and r['query_slot']==0:
            assert answer_for(r,colors)=='red'


def test_parser_requires_complete_single_word_answer():
    assert parse_output('Red.','color')=='red'
    assert parse_output(' GREY! ','background')=='gray'
    assert parse_output('Yes.','relation')=='yes'
    for text in ['not red','red or blue','the shape is red','yes, but no','']:
        assert parse_output(text,'color' if 'red' in text else 'relation') is None
    assert parse_output('green','color')=='green'


def test_span_layout_handles_single_and_paired_images():
    processor=SimpleNamespace(tokenizer=SimpleNamespace(convert_tokens_to_ids=lambda _:9))
    single=torch.tensor([[0]+[9]*64+[8]*67])
    paired=torch.tensor([[9]*64+[8]+[9]*64+[8]*3])
    spans=spans_for({'input_ids':torch.cat([single,paired])},processor,[{'images':['one']},{'images':['one','two']}])
    assert [len(g) for g in spans]==[1,2]
    assert vision_ranges(spans)==[[(0,64)],[(64,128),(128,192)]]
    with pytest.raises(ValueError,match='layout'):
        spans_for({'input_ids':torch.tensor([[9]*63])},processor,[{'images':['one']}])


def model_with(layer):
    return SimpleNamespace(model=SimpleNamespace(visual=layer,language_model=SimpleNamespace(layers=[layer]*7)))


@pytest.mark.parametrize('site',['vision','decoder6'])
@pytest.mark.parametrize('alpha',[-2.,2.])
def test_fixed_sign_only_edits_selected_image_and_skips_decoder_cache(site,alpha):
    layer=torch.nn.Identity();model=model_with(layer)
    spans=[[torch.arange(0,2),torch.arange(3,5)],[torch.arange(0,2),torch.arange(3,5)]]
    x=torch.zeros(8,2) if site=='vision' else torch.zeros(2,6,2)
    with edit_site(model,site,6,spans,1,torch.tensor([1.,3.]),alpha):
        changed=layer(x)
        if site=='vision':
            assert changed[:2].count_nonzero()==0 and changed[4:6].count_nonzero()==0
            assert torch.equal(changed[2:4],torch.tensor([[alpha,3*alpha]]*2))
        else:
            assert changed[:,:2].count_nonzero()==0 and changed[:,-1].count_nonzero()==0
            assert torch.equal(changed[:,3:5],torch.tensor([[[alpha,3*alpha]]*2]*2))
            assert layer(torch.zeros(2,1,2)).count_nonzero()==0
    assert not layer._forward_hooks


@pytest.mark.parametrize('site',['vision','decoder6'])
def test_patch_changes_selected_image_only(site):
    layer=torch.nn.Identity();model=model_with(layer)
    spans=[[torch.arange(0,2),torch.arange(3,5)]]
    x=torch.zeros(4,2) if site=='vision' else torch.zeros(1,6,2)
    with edit_site(model,site,6,spans,0,donor=torch.ones_like(x)):
        result=layer(x)
    if site=='vision':assert result[:2].sum()==4 and result[2:].sum()==0
    else:assert result[0,:2].sum()==4 and result[0,2:].sum()==0


def test_new_palettes_preserve_every_shape_mask(tmp_path):
    m=prepare_dataset(tmp_path)
    assert len(m['fit'])==2 and len(m['test'])==24
    for s in m['test']:
        for slot in [0,1]:
            arrays=[np.array(Image.open(tmp_path/f'{s["scene_id"]}-{slot}-{p}-{c}.png'))
                    for p in ['base','new'] for c in ['red','blue']]
            masks=[(x!=255).any(-1) for x in arrays]
            assert all(np.array_equal(masks[0],mask) for mask in masks)
