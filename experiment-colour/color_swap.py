import argparse
from collections import Counter, defaultdict
from contextlib import contextmanager, nullcontext
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time

import torch

from color_validation import MODEL, REVISION, encode_batch, language_layers, score_generated_batch


SEED = 20261109
LAYERS = [6, 18, 27, 29]
ALPHAS = [-2., -1., 1., 2.]


def prepare(outdir, n_fit=12, n_test=12, seed=SEED, prefix='scene', distinct_shapes=False):
    from PIL import Image, ImageDraw

    outdir.mkdir(parents=True, exist_ok=True)
    if (outdir/'manifest.json').exists():
        raise FileExistsError(outdir/'manifest.json')
    rng = random.Random(seed)
    scenes = []
    for i in range(n_fit+n_test):
        scene = {'scene_id': f'{prefix}-{i:04}', 'geometry': []}
        for slot in [0, 1]:
            choices = ['circle', 'triangle', 'square', 'pentagon', 'star']
            if distinct_shapes and slot == 1:
                choices.remove(scene['geometry'][0]['shape'])
            shape = rng.choice(choices)
            radius = rng.randint(45, 65)
            cx, cy = [rng.randint(radius+15, 224-radius-15) for _ in range(2)]
            rotation = rng.uniform(0, 2*math.pi)
            scene['geometry'].append(dict(shape=shape, radius=radius, cx=cx, cy=cy, rotation=rotation))
            for color, rgb in [('red',(220,40,40)),('blue',(45,90,220))]:
                image = Image.new('RGB',(224,224),'white')
                draw = ImageDraw.Draw(image)
                if shape == 'circle':
                    draw.ellipse([cx-radius,cy-radius,cx+radius,cy+radius],fill=rgb)
                else:
                    n = {'triangle':3,'square':4,'pentagon':5,'star':10}[shape]
                    points=[]
                    for vertex in range(n):
                        r = radius*.45 if shape=='star' and vertex%2 else radius
                        angle=rotation+2*math.pi*vertex/n
                        points.append((cx+r*math.cos(angle),cy+r*math.sin(angle)))
                    draw.polygon(points,fill=rgb)
                image.save(outdir/f'{scene["scene_id"]}-{slot}-{color}.png')
        scenes.append(scene)
    manifest={'seed':seed,'fit':scenes[:n_fit],'test':scenes[n_fit:]}
    hashes={split:{hashlib.sha256((outdir/f'{s["scene_id"]}-{slot}-{color}.png').read_bytes()).hexdigest()
                   for s in group for slot,color in itertools.product([0,1],['red','blue'])}
            for split,group in [('fit',manifest['fit']),('test',manifest['test'])]}
    if hashes['fit'] & hashes['test']:
        raise ValueError('Fit and test contain identical images')
    manifest['image_hashes']={k:sorted(v) for k,v in hashes.items()}
    (outdir/'manifest.json').write_text(json.dumps(manifest,indent=2))
    return manifest


def make_records(scenes, images, response_form):
    records=[]
    for scene in scenes:
        for red_slot,query,legend in itertools.product([0,1],['red','blue'],['identity','swapped']):
            mapping='AB' if legend=='identity' else 'BA'
            target_slot=red_slot if query=='red' else 1-red_slot
            block=('Options: A. the first picture, B. the second picture'
                   if legend=='identity' else 'Options: A. the second picture, B. the first picture')
            prompt=f'Which picture has the {query} shape? Option A or B.\n{block}'
            if response_form=='letter':
                prompt+='\nAnswer with that letter alone.'
            paths=[str(images/f'{scene["scene_id"]}-{slot}-{"red" if slot==red_slot else "blue"}.png')
                   for slot in [0,1]]
            records.append({'scene_id':scene['scene_id'],'red_slot':red_slot,'query_color':query,
                            'legend':legend,'response_form':response_form,'target_slot':target_slot,
                            'target':mapping[target_slot],'counterfactual_target':mapping[1-target_slot],
                            'images':paths,'prompt':prompt})
    return records


def counterfactual(records):
    result=[]
    for r in records:
        images=[p.replace('-red.png','-COLOR.png').replace('-blue.png','-red.png')
                .replace('-COLOR.png','-blue.png') for p in r['images']]
        target_slot = r['target_slot'] if r.get('task') == 'shape' else 1-r['target_slot']
        result.append({**r,'red_slot':1-r['red_slot'],'target_slot':target_slot,
                       'target':r['counterfactual_target'],'counterfactual_target':r['target'],
                       'images':images})
    return result


def image_positions(ids, image_id):
    positions=[]
    for row in ids:
        indices=(row==image_id).nonzero().flatten()
        cuts=(indices[1:]-indices[:-1]!=1).nonzero().flatten().tolist()
        if len(cuts)!=1:
            raise ValueError('Expected exactly two image token spans')
        left,right=indices[:cuts[0]+1],indices[cuts[0]+1:]
        if len(left)!=len(right):
            raise ValueError('Image token spans have different lengths')
        positions.append((left,right))
    return positions


def fit_axes(records, states):
    expected=set(itertools.product([0,1],['red','blue'],['identity','swapped']))
    groups=defaultdict(list)
    for r in records:
        groups[r['scene_id']].append((r['red_slot'],r['query_color'],r['legend']))
    if any(set(g)!=expected or len(g)!=8 for g in groups.values()):
        raise ValueError('Fitting requires complete eight-cell scenes')
    selectors={
        'visual':([i for i,r in enumerate(records) if r['red_slot']==0],
                  [i for i,r in enumerate(records) if r['red_slot']==1]),
        'letter':([i for i,r in enumerate(records) if r['target']=='A'],
                  [i for i,r in enumerate(records) if r['target']=='B']),
        'position':([i for i,r in enumerate(records) if r['target_slot']==0],
                    [i for i,r in enumerate(records) if r['target_slot']==1]),
        'confounded':([i for i,r in enumerate(records) if r['legend']=='identity' and r['target']=='A'],
                      [i for i,r in enumerate(records) if r['legend']=='identity' and r['target']=='B'])}
    result={name:{} for name in [*selectors,'image_color']}
    for layer,bank in states.items():
        for name,(pos,neg) in selectors.items():
            result[name][layer]=bank['prompt'][pos].mean(0)-bank['prompt'][neg].mean(0)
        red=torch.stack([bank['images'][i,r['red_slot']] for i,r in enumerate(records)])
        blue=torch.stack([bank['images'][i,1-r['red_slot']] for i,r in enumerate(records)])
        result['image_color'][layer]=red.mean(0)-blue.mean(0)
    return result


@contextmanager
def residual_edit(layer, mode, length, positions, direction=None, alpha=1., records=None, donor=None):
    def hook(module, args, output):
        hidden=output[0] if isinstance(output,tuple) else output
        if hidden.shape[1]!=length:
            return output
        if mode=='patch_all':
            if donor.shape!=hidden.shape:
                raise ValueError('Counterfactual residual shape differs')
            edited=donor.to(hidden).clone()
        else:
            edited=hidden.clone()
            for i,spans in enumerate(positions):
                if mode=='prompt_direction':
                    edited[i,-1]+=alpha*direction.to(hidden)
                elif mode=='image_direction':
                    for slot,indices in enumerate(spans):
                        sign=-1 if slot==records[i]['red_slot'] else 1
                        edited[i,indices]+=sign*alpha*direction.to(hidden)
                elif mode=='patch_images':
                    for indices in spans:
                        edited[i,indices]=donor[i,indices].to(hidden)
                elif mode=='patch_prompt':
                    edited[i,-1]=donor[i,-1].to(hidden)
                else:
                    raise ValueError(mode)
        return (edited,*output[1:]) if isinstance(output,tuple) else edited
    handle=layer.register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


def capture(model, processor, records, layers, full=False):
    inputs=encode_batch(model,processor,records)
    pad_id=processor.tokenizer.convert_tokens_to_ids('<|image_pad|>')
    positions=image_positions(inputs['input_ids'],pad_id)
    saved={};handles=[]
    for layer in layers:
        def hook(module,args,output,index=layer):
            hidden=output[0] if isinstance(output,tuple) else output
            if full:
                saved[index]=hidden.detach().clone()
            else:
                saved[index]={'prompt':hidden[:,-1].detach().float().cpu(),
                              'images':torch.stack([torch.stack([hidden[i,s].mean(0) for s in spans])
                                                    for i,spans in enumerate(positions)]).detach().float().cpu()}
        handles.append(language_layers(model)[layer].register_forward_hook(hook))
    try:
        with torch.inference_mode():
            model(**inputs,use_cache=False)
    finally:
        for h in handles:h.remove()
    return saved,inputs,positions


def generate(model,processor,records,mode='baseline',layer=None,direction=None,alpha=0.):
    inputs=encode_batch(model,processor,records)
    image_id=processor.tokenizer.convert_tokens_to_ids('<|image_pad|>')
    positions=image_positions(inputs['input_ids'],image_id)
    context=nullcontext()
    if mode in ['patch_all','patch_images','patch_prompt']:
        donor,donor_inputs,_=capture(model,processor,counterfactual(records),[layer],full=True)
        if not torch.equal(donor_inputs['input_ids'],inputs['input_ids']):
            raise ValueError('Counterfactual patch changed the prompt token layout')
        context=residual_edit(language_layers(model)[layer],mode,inputs['input_ids'].shape[1],
                              positions,donor=donor[layer])
    elif mode=='patch_vision':
        saved=[]
        visual=model.model.visual
        h=visual.register_forward_hook(lambda module,args,output:saved.append(output.detach().clone()))
        try:
            with torch.inference_mode():
                model(**encode_batch(model,processor,counterfactual(records)),use_cache=False)
        finally:h.remove()
        @contextmanager
        def patch():
            calls=[]
            def replace(module,args,output):
                if output.shape!=saved[0].shape:
                    raise ValueError('Counterfactual vision token shapes differ')
                calls.append(1)
                return saved[0].to(output)
            handle=visual.register_forward_hook(replace)
            try:
                yield
                if len(calls)!=1:raise ValueError('Expected one vision encoder invocation')
            finally:handle.remove()
        context=patch()
    elif mode!='baseline':
        context=residual_edit(language_layers(model)[layer],mode,inputs['input_ids'].shape[1],positions,
                              direction=direction,alpha=alpha,records=records)
    with context:
        rows=score_generated_batch(model,processor,records)
    for i,r in enumerate(rows):
        answer=r['generated_answer']
        mapping='AB' if r['legend']=='identity' else 'BA'
        per_token=None if mode.startswith('patch_') else (0. if direction is None else float(direction.norm())*abs(alpha))
        edited_tokens=sum(len(s) for s in positions[i]) if mode=='image_direction' else 1
        r.update(chosen_slot=mapping.index(answer) if answer is not None and answer in mapping else None,
                 mode=mode,layer=layer,alpha=alpha,
                 planned_per_token_direction_norm=per_token,
                 planned_total_direction_norm=None if per_token is None else per_token*math.sqrt(edited_tokens))
    return rows


def summarize(rows):
    n=len(rows)
    return {'n':n,'parsed':sum(r['generated_answer'] is not None for r in rows),
            'accuracy':sum(r['generated_answer']==r['target'] for r in rows)/n,
            'counterfactual_accuracy':sum(r['generated_answer']==r['counterfactual_target'] for r in rows)/n,
            'A_share':sum(r['generated_answer']=='A' for r in rows)/n,
            'first_picture_share':sum(r['chosen_slot']==0 for r in rows)/n,
            'red_first_report_share':sum((r['chosen_slot']==0 if r['query_color']=='red'
                                         else r['chosen_slot']==1) for r in rows if r['chosen_slot'] is not None)/n,
            'first_token_AB_share':sum(r['actual_first_token'].strip() in ['A','B'] for r in rows)/n,
            'Option_first_token_share':sum(r['actual_first_token'].strip()=='Option' for r in rows)/n}


def record_condition(model,processor,records,handle,summaries,condition,batch_size,**kwargs):
    rows=[]
    for start in range(0,len(records),batch_size):
        batch=generate(model,processor,records[start:start+batch_size],**kwargs)
        for r in batch:
            r['condition']=condition
            handle.write(json.dumps(r)+'\n')
        handle.flush();rows.extend(batch)
    summary={'condition':condition,'response_form':records[0]['response_form'],
             'layer':kwargs.get('layer'),'alpha':kwargs.get('alpha',0.),**summarize(rows)}
    strata=defaultdict(list)
    for r in rows:strata[f"{r['legend']}|{r['query_color']}|red{r['red_slot']}"].append(r)
    summary['strata']={key:summarize(group) for key,group in strata.items()}
    summaries.append(summary);print(json.dumps(summary),flush=True)
    return rows


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=['prepare','fit','controls','steer'])
    parser.add_argument('--setdir',type=Path,required=True)
    parser.add_argument('--outdir',type=Path,required=True)
    parser.add_argument('--fit-dir',type=Path)
    parser.add_argument('--controls-dir',type=Path)
    parser.add_argument('--original-direction',type=Path)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--batch-size',type=int,default=4)
    args=parser.parse_args()
    if args.phase=='prepare':
        prepare(args.setdir)
        return
    from transformers import AutoProcessor,Qwen2_5_VLForConditionalGeneration

    args.outdir.mkdir(parents=True,exist_ok=True)
    destination=args.outdir/('fit.pt' if args.phase=='fit' else 'responses.jsonl')
    if destination.exists():raise FileExistsError(destination)
    manifest=json.loads((args.setdir/'manifest.json').read_text())
    processor=AutoProcessor.from_pretrained(MODEL,revision=REVISION)
    processor.tokenizer.padding_side='left'
    model=Qwen2_5_VLForConditionalGeneration.from_pretrained(MODEL,revision=REVISION,
               torch_dtype=torch.float16,device_map={'':0}).eval()
    started=time.monotonic();summaries=[]
    if args.phase=='fit':
        result={}
        for form in ['natural','letter']:
            records=make_records(manifest['fit'],args.setdir,form)
            batches=defaultdict(lambda:defaultdict(list))
            for start in range(0,len(records),args.batch_size):
                states,_,_=capture(model,processor,records[start:start+args.batch_size],LAYERS)
                for layer,bank in states.items():
                    for site,value in bank.items():batches[layer][site].append(value)
            states={l:{site:torch.cat(v) for site,v in b.items()} for l,b in batches.items()}
            axes=fit_axes(records,states)
            invariance={}
            for l in LAYERS:
                groups=defaultdict(list)
                for i,r in enumerate(records):groups[(r['scene_id'],r['red_slot'])].append(states[l]['images'][i])
                invariance[l]=max(float((torch.stack(v)-v[0]).abs().max()) for v in groups.values())
            result[form]={'records':records,'states':states,'axes':axes,
                          'max_image_prefix_change_across_query_and_legend':invariance}
        torch.save({'manifest':manifest,'forms':result,'model':MODEL,'revision':REVISION,
                    'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},destination)
        print(json.dumps({form:{axis:{l:float(v.norm()) for l,v in bank.items()}
                               for axis,bank in x['axes'].items()} for form,x in result.items()}),flush=True)
    else:
        scenes=manifest['fit'][:2] if args.pilot else manifest['test']
        config={'phase':args.phase,'pilot':args.pilot,'population':'fit-only technical pilot' if args.pilot else 'held-out test',
                'scene_ids':[s['scene_id'] for s in scenes],'layers':LAYERS,'alphas':[1.] if args.pilot else ALPHAS,
                'model':MODEL,'revision':REVISION,'primary_readout':'completed generated answer',
                'manifest_sha256':hashlib.sha256((args.setdir/'manifest.json').read_bytes()).hexdigest(),
                'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        (args.outdir/'config.json').write_text(json.dumps(config,indent=2))
        with destination.open('w') as handle:
            for form in ['natural','letter']:
                records=make_records(scenes,args.setdir,form)
                if args.phase=='controls':
                    record_condition(model,processor,records,handle,summaries,'baseline',args.batch_size)
                    record_condition(model,processor,records,handle,summaries,'patch_vision',args.batch_size,mode='patch_vision')
                    for layer in LAYERS:
                        for patch in ['patch_all','patch_prompt','patch_images']:
                            record_condition(model,processor,records,handle,summaries,patch,args.batch_size,mode=patch,layer=layer)
                else:
                    fitted=torch.load(args.fit_dir/'fit.pt',map_location='cpu',weights_only=False)
                    if fitted['manifest']!=manifest:raise ValueError('Fit/evaluation manifests differ')
                    gates=read_gates(args.controls_dir,config)
                    axes=fitted['forms'][form]['axes']
                    old=torch.load(args.original_direction,map_location='cpu',weights_only=False)['d_color']
                    skipped=[]
                    for layer in LAYERS:
                        reference=axes['confounded'][layer]
                        bank={name:axes[name][layer] for name in ['visual','letter','position','confounded']}
                        bank['random']=torch.randn(reference.shape,generator=torch.Generator().manual_seed(SEED+layer))
                        for name,vector in bank.items():
                            if not gates[form][f'prompt_L{layer}']:
                                skipped.append({'site':f'prompt_L{layer}','axis':name,'reason':'positive-control gate failed'});continue
                            if float(vector.norm())==0 or float(reference.norm())==0:
                                skipped.append({'site':f'prompt_L{layer}','axis':name,'reason':'zero vector'});continue
                            vector=vector/vector.norm()*reference.norm()
                            for alpha in config['alphas']:
                                record_condition(model,processor,records,handle,summaries,name,args.batch_size,
                                    mode='prompt_direction',layer=layer,direction=vector,alpha=alpha)
                        if gates[form]['baseline']:
                            for alpha in config['alphas']:
                                record_condition(model,processor,records,handle,summaries,'original_raw',args.batch_size,
                                    mode='prompt_direction',layer=layer,direction=old[layer],alpha=alpha)
                        else:
                            skipped.append({'site':f'prompt_L{layer}','axis':'original_raw','reason':'baseline gate failed'})
                        if gates[form][f'prompt_L{layer}']:
                            for alpha in ([1.] if args.pilot else [-1.,1.]):
                                record_condition(model,processor,records,handle,summaries,'visual_raw',args.batch_size,
                                    mode='prompt_direction',layer=layer,direction=axes['visual'][layer],alpha=alpha)
                        for name in ['image_color','image_random']:
                            if not gates[form][f'images_L{layer}']:
                                skipped.append({'site':f'images_L{layer}','axis':name,'reason':'positive-control gate failed'});continue
                            vector=axes['image_color'][layer]
                            if float(vector.norm())==0:
                                skipped.append({'site':f'images_L{layer}','axis':name,'reason':'zero color vector'});continue
                            if name=='image_random':
                                random_vector=torch.randn(vector.shape,generator=torch.Generator().manual_seed(SEED+100+layer))
                                vector=random_vector/random_vector.norm()*vector.norm()
                            for alpha in config['alphas']:
                                record_condition(model,processor,records,handle,summaries,name,args.batch_size,
                                    mode='image_direction',layer=layer,direction=vector,alpha=alpha)
                    (args.outdir/f'skipped-{form}.json').write_text(json.dumps(skipped,indent=2))
                (args.outdir/'summary.json').write_text(json.dumps(summaries,indent=2))
                if args.phase=='controls':
                    (args.outdir/'gates.json').write_text(json.dumps(control_gates(summaries),indent=2))
    (args.outdir/'runtime.json').write_text(json.dumps({'elapsed_s':time.monotonic()-started,
        'peak_memory_bytes':torch.cuda.max_memory_allocated(),'gpu':torch.cuda.get_device_name(0)}))


def control_gates(summaries):
    gates={}
    for form in {s['response_form'] for s in summaries}:
        rows=[s for s in summaries if s['response_form']==form]
        baseline=next(s for s in rows if s['condition']=='baseline')
        vision=next(s for s in rows if s['condition']=='patch_vision')
        def good(row,metric):
            strata=row['strata'].values()
            return row[metric]>=.90 and row['parsed']/row['n']>=.95 and all(
                s[metric]>=.90 and s['parsed']/s['n']>=.95 for s in strata)
        base=good(baseline,'accuracy')
        good_vision=good(vision,'counterfactual_accuracy')
        result={'baseline':base,'vision_patch':good_vision}
        for layer in LAYERS:
            for site,patch in [('prompt','patch_prompt'),('images','patch_images')]:
                row=next(s for s in rows if s['condition']==patch and s['layer']==layer)
                result[f'{site}_L{layer}']=base and good_vision and good(row,'counterfactual_accuracy')
        gates[form]=result
    return gates


def read_gates(directory,config):
    controls=json.loads((directory/'config.json').read_text())
    keys=['manifest_sha256','model','revision','pilot','scene_ids','layers','source_sha256']
    if controls['phase']!='controls' or any(controls[k]!=config[k] for k in keys):
        raise ValueError('Controls do not match the evaluation population/model/source')
    stored=json.loads((directory/'gates.json').read_text())
    recomputed=control_gates(json.loads((directory/'summary.json').read_text()))
    if stored!=recomputed:raise ValueError('Stored gates disagree with control summaries')
    return stored


if __name__=='__main__':main()
