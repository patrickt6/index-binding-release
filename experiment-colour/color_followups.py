import argparse
from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import time

import torch

from color_swap import capture, fit_axes, generate, make_records, prepare
from color_validation import MODEL, REVISION


SEED = 20261110
LAYERS = [6, 18, 27, 29]
IMAGE_LAYERS = [6, 18]
PROMPT_LAYERS = [27, 29]
IMAGE_ALPHAS = [1., 2.]
PROMPT_ALPHAS = [-1., 1.]
MECHANISM_ALPHAS = [-2., -1., 1., 2.]
RANDOM_SEEDS = [20261121, 20261122, 20261123]


def source_hashes():
    return {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
            for name in ['color_followups.py', 'color_swap.py', 'color_validation.py']}


def records_for(scenes, directory, form, task):
    records = make_records(scenes, directory, form)
    if task == 'color':
        return [{**r, 'task': task} for r in records]
    geometry = {s['scene_id']: s['geometry'] for s in scenes}
    result = []
    for r in records:
        slot = 0 if r['query_color'] == 'red' else 1
        shape = geometry[r['scene_id']][slot]['shape']
        if geometry[r['scene_id']][0]['shape'] == geometry[r['scene_id']][1]['shape']:
            raise ValueError('Shape questions require distinct shapes')
        prompt = r['prompt'].replace(f"the {r['query_color']} shape", f'the {shape}')
        target = ('AB' if r['legend'] == 'identity' else 'BA')[slot]
        result.append({**r, 'task': task, 'query_shape': shape, 'query_slot': slot,
                       'prompt': prompt, 'target_slot': slot, 'target': target,
                       'counterfactual_target': target})
    return result


def matched_random(reference, seed):
    value = torch.randn(reference.shape, generator=torch.Generator().manual_seed(seed))
    return value / value.norm() * reference.norm()


def removal_bank(direction, letter, seeds):
    d, u = direction.double(), letter.double()
    norm = d.norm()
    if float(norm) == 0 or float(u.norm()) == 0:
        raise ValueError('Removal requires nonzero fitted directions')
    u = u / u.norm()
    projection = torch.dot(d, u) * u
    remainder = d - projection
    if float(remainder.norm()) < 1e-8 * float(norm):
        raise ValueError('Letter removal leaves no resolvable norm-matched direction')
    result = {'original_raw': direction.float(),
              'letter_removed': (remainder / remainder.norm() * norm).float(),
              'letter_only': (u * norm).float()}
    geometry = {'original_norm': float(norm), 'letter_cosine': float(torch.dot(d, u) / norm),
                'removed_norm': float(projection.norm()), 'remainder_norm': float(remainder.norm()),
                'random_controls': []}
    dhat = d / norm
    cosine = float(projection.norm() / norm)
    for i, seed in enumerate(seeds):
        tangent = torch.randn(d.shape, generator=torch.Generator().manual_seed(seed), dtype=torch.float64)
        tangent -= torch.dot(tangent, dhat) * dhat
        tangent /= tangent.norm()
        axis = cosine * dhat + (1 - cosine**2)**.5 * tangent
        removed = torch.dot(d, axis) * axis
        residual = d - removed
        result[f'random_removed_{i}'] = (residual / residual.norm() * norm).float()
        geometry['random_controls'].append({'seed': seed, 'removed_norm': float(removed.norm()),
            'remainder_norm': float(residual.norm()), 'axis_letter_cosine': float(torch.dot(axis, u))})
    return result, geometry


def fit_banks(model, processor, manifest, directory, anchor, batch_size):
    old = torch.load(anchor, map_location='cpu', weights_only=False)
    if old['model'] != MODEL or old['revision'] != REVISION:
        raise ValueError('Anchor model differs')
    old_ids = {r['scene_id'] for f in old['forms'].values() for r in f['records']}
    new_ids = {s['scene_id'] for split in ['fit', 'test'] for s in manifest[split]}
    if not old_ids.isdisjoint(new_ids):
        raise ValueError('Anchor and new scene IDs overlap')
    old_hashes = {h for split in ['fit', 'test'] for h in old['manifest']['image_hashes'][split]}
    if old_hashes.intersection(h for split in ['fit', 'test'] for h in manifest['image_hashes'][split]):
        raise ValueError('Anchor and new images overlap')
    banks = {'anchor': {form: data['axes'] for form, data in old['forms'].items()}}
    states = {}
    for form in ['natural', 'letter']:
        records = records_for(manifest['fit'], directory, form, 'color')
        batches = defaultdict(lambda: defaultdict(list))
        for start in range(0, len(records), batch_size):
            captured, _, _ = capture(model, processor, records[start:start+batch_size], LAYERS)
            for layer, sites in captured.items():
                for site, value in sites.items():
                    batches[layer][site].append(value)
        full = {l: {site: torch.cat(v) for site, v in b.items()} for l, b in batches.items()}
        states[form] = {'records': records, 'states': full}
        for bank in range(4):
            ids = {s['scene_id'] for s in manifest['fit'][12*bank:12*(bank+1)]}
            indices = [i for i, r in enumerate(records) if r['scene_id'] in ids]
            selected = {l: {site: v[indices] for site, v in b.items()} for l, b in full.items()}
            banks.setdefault(f'fit_{bank}', {})[form] = fit_axes([records[i] for i in indices], selected)
    pooled = {form: fit_axes(v['records'], v['states']) for form, v in states.items()}
    return {'banks': banks, 'pooled': pooled, 'states': states,
            'anchor_sha256': hashlib.sha256(anchor.read_bytes()).hexdigest(),
            'manifest': manifest, 'source_hashes': source_hashes(), 'model': MODEL, 'revision': REVISION}


def summarize(rows):
    n = len(rows)
    return {'n': n, 'parsed': sum(r['generated_answer'] is not None for r in rows),
            'correct': sum(r['generated_answer'] == r['target'] for r in rows),
            'counterfactual_correct': sum(r['generated_answer'] == r['counterfactual_target'] for r in rows),
            'A': sum(r['generated_answer'] == 'A' for r in rows),
            'B': sum(r['generated_answer'] == 'B' for r in rows)}


def record(model, processor, records, handle, summaries, bank, condition, batch_size, **kwargs):
    rows = []
    for start in range(0, len(records), batch_size):
        batch = generate(model, processor, records[start:start+batch_size], **kwargs)
        for r in batch:
            r.update(bank=bank, condition=condition)
            handle.write(json.dumps(r) + '\n')
        handle.flush()
        rows.extend(batch)
    groups = defaultdict(list)
    for r in rows:
        groups[f"{r['legend']}|query{r.get('query_shape', r['query_color'])}|red{r['red_slot']}"].append(r)
    summary = {'bank': bank, 'condition': condition, 'task': records[0]['task'],
               'response_form': records[0]['response_form'], 'layer': kwargs.get('layer'),
               'alpha': kwargs.get('alpha', 0.), **summarize(rows),
               'strata': {k: summarize(v) for k, v in groups.items()}}
    summaries.append(summary)
    print(json.dumps({k: v for k, v in summary.items() if k != 'strata'}), flush=True)


def check_controls(directory, config):
    controls = json.loads((directory/'config.json').read_text())
    for key in ['pilot', 'scene_ids', 'manifest_sha256', 'model', 'revision', 'source_hashes', 'fit_sha256']:
        if controls[key] != config[key]:
            raise ValueError(f'Control provenance differs: {key}')
    if controls['phase'] != 'controls':
        raise ValueError('Not a control run')
    return json.loads((directory/'summary.json').read_text())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['prepare', 'fit', 'controls', 'image', 'prompt', 'mechanism'])
    parser.add_argument('--setdir', type=Path, required=True)
    parser.add_argument('--outdir', type=Path, required=True)
    parser.add_argument('--anchor-fit', type=Path)
    parser.add_argument('--fit-dir', type=Path)
    parser.add_argument('--controls-dir', type=Path)
    parser.add_argument('--original-direction', type=Path)
    parser.add_argument('--batch-size', type=int, default=8)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    if args.phase == 'prepare':
        prepare(args.setdir, 48, 48, seed=SEED, prefix='followup', distinct_shapes=True)
        return
    args.outdir.mkdir(parents=True, exist_ok=True)
    destination = args.outdir/('fit.pt' if args.phase == 'fit' else 'responses.jsonl')
    if destination.exists():
        raise FileExistsError(destination)
    manifest = json.loads((args.setdir/'manifest.json').read_text())
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    processor = AutoProcessor.from_pretrained(MODEL, revision=REVISION)
    processor.tokenizer.padding_side = 'left'
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        MODEL, revision=REVISION, torch_dtype=torch.float16, device_map={'': 0}).eval()
    started = time.monotonic()
    if args.phase == 'fit':
        torch.save(fit_banks(model, processor, manifest, args.setdir, args.anchor_fit, args.batch_size), destination)
    else:
        fitted = torch.load(args.fit_dir/'fit.pt', map_location='cpu', weights_only=False)
        if fitted['manifest'] != manifest or fitted['source_hashes'] != source_hashes():
            raise ValueError('Fit data or source differs')
        scenes = manifest['fit'][:2] if args.pilot else manifest['test']
        config = {'phase': args.phase, 'pilot': args.pilot, 'scene_ids': [s['scene_id'] for s in scenes],
                  'manifest_sha256': hashlib.sha256((args.setdir/'manifest.json').read_bytes()).hexdigest(),
                  'model': MODEL, 'revision': REVISION, 'source_hashes': source_hashes(),
                  'fit_sha256': hashlib.sha256((args.fit_dir/'fit.pt').read_bytes()).hexdigest(),
                  'original_direction_sha256': (hashlib.sha256(args.original_direction.read_bytes()).hexdigest()
                                                if args.original_direction else None),
                  'image_alphas': IMAGE_ALPHAS, 'prompt_alphas': PROMPT_ALPHAS,
                  'mechanism_alphas': MECHANISM_ALPHAS, 'random_seeds': RANDOM_SEEDS,
                  'batch_size': args.batch_size, 'primary_readout': 'completed A/B answer, non-A/B is failure'}
        (args.outdir/'config.json').write_text(json.dumps(config, indent=2))
        if args.phase != 'controls':
            check_controls(args.controls_dir, config)
        summaries = []
        with destination.open('w') as handle:
            if args.phase == 'controls':
                for form, task in itertools.product(['natural', 'letter'], ['color', 'shape']):
                    records = records_for(scenes, args.setdir, form, task)
                    for name, mode in [('baseline', 'baseline'), ('patch_vision', 'patch_vision')]:
                        record(model, processor, records, handle, summaries, 'control', name,
                               args.batch_size, mode=mode)
                    for layer in IMAGE_LAYERS:
                        record(model, processor, records, handle, summaries, 'control', 'patch_images',
                               args.batch_size, mode='patch_images', layer=layer)
                    if task == 'color':
                        for layer in PROMPT_LAYERS:
                            record(model, processor, records, handle, summaries, 'control', 'patch_prompt',
                                   args.batch_size, mode='patch_prompt', layer=layer)
            elif args.phase in ['image', 'prompt']:
                banks = {'anchor': fitted['banks']['anchor']} if args.pilot else fitted['banks']
                for b, (bank, forms) in enumerate(banks.items()):
                    for task in (['color', 'shape'] if args.phase == 'image' else ['color']):
                        records = records_for(scenes, args.setdir, 'natural', task)
                        layers = IMAGE_LAYERS if args.phase == 'image' else PROMPT_LAYERS
                        for layer in layers:
                            axis = 'image_color' if args.phase == 'image' else 'confounded'
                            reference = forms['natural'][axis][layer]
                            vectors = {axis: reference}
                            vectors.update({f'random_{i}': matched_random(reference, seed+b*100+layer)
                                            for i, seed in enumerate(RANDOM_SEEDS)})
                            for name, vector in vectors.items():
                                alphas = [1.] if args.pilot else (IMAGE_ALPHAS if args.phase == 'image' else PROMPT_ALPHAS)
                                for alpha in alphas:
                                    record(model, processor, records, handle, summaries, bank, name, args.batch_size,
                                           mode='image_direction' if args.phase == 'image' else 'prompt_direction',
                                           layer=layer, direction=vector, alpha=alpha)
            else:
                original = torch.load(args.original_direction, map_location='cpu', weights_only=False)['d_color']
                geometry = {}
                for form in ['natural', 'letter']:
                    records = records_for(scenes, args.setdir, form, 'color')
                    for layer in PROMPT_LAYERS:
                        letter = fitted['pooled'][form]['letter'][layer]
                        bank, geometry[f'{form}_L{layer}'] = removal_bank(original[layer], letter,
                                                                         [s+layer for s in RANDOM_SEEDS])
                        for name, vector in bank.items():
                            for alpha in ([1.] if args.pilot else MECHANISM_ALPHAS):
                                record(model, processor, records, handle, summaries, 'original_transfer', name,
                                       args.batch_size, mode='prompt_direction', layer=layer,
                                       direction=vector, alpha=alpha)
                (args.outdir/'removal-geometry.json').write_text(json.dumps(geometry, indent=2))
            (args.outdir/'summary.json').write_text(json.dumps(summaries, indent=2))
    (args.outdir/'runtime.json').write_text(json.dumps({'elapsed_s': time.monotonic()-started,
        'peak_memory_bytes': torch.cuda.max_memory_allocated(), 'gpu': torch.cuda.get_device_name(0)}))


if __name__ == '__main__':
    main()
