import argparse
from collections import defaultdict
from contextlib import contextmanager, nullcontext
import hashlib
import itertools
import json
from pathlib import Path
import time

import torch

from color_swap import prepare
from color_validation import MODEL, REVISION


SEED = 20261111
LAYER = 6
ALPHAS = [-2., -1., 1., 2.]
RANDOM_SEEDS = [20261131, 20261132, 20261133]
PALETTES = {'base': {'red': [220, 40, 40], 'blue': [45, 90, 220]},
            'new': {'red': [200, 60, 60], 'blue': [60, 110, 200]}}
COLORS = ['red', 'blue', 'green', 'yellow', 'orange', 'purple', 'pink', 'brown',
          'black', 'white', 'gray', 'grey', 'cyan', 'magenta', 'maroon', 'navy']


def hashes():
    return {n: hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()
            for n in ['color_identification.py', 'color_swap.py', 'color_validation.py']}


def prepare_dataset(directory):
    import numpy as np
    from PIL import Image
    manifest = prepare(directory, 2, 24, seed=SEED, prefix='color-id', distinct_shapes=True)
    for split in ['fit', 'test']:
        for scene in manifest[split]:
            for slot in [0, 1]:
                path = directory/f'{scene["scene_id"]}-{slot}-red.png'
                mask = (np.array(Image.open(path)) != 255).any(-1)
                for palette, colors in PALETTES.items():
                    for color, rgb in colors.items():
                        pixels = np.full((224, 224, 3), 255, dtype=np.uint8)
                        pixels[mask] = rgb
                        Image.fromarray(pixels).save(directory/f'{scene["scene_id"]}-{slot}-{palette}-{color}.png')
    manifest['palettes'] = PALETTES
    manifest['all_image_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in sorted(directory.glob('*.png'))}
    (directory/'manifest.json').write_text(json.dumps(manifest, indent=2))
    return manifest


def records_for(scenes, directory, case):
    result = []
    for scene in scenes:
        number = int(scene['scene_id'].split('-')[-1])
        shapes = [g['shape'] for g in scene['geometry']]
        variants = (itertools.product(['red', 'blue'], repeat=2) if case == 'pair'
                    else itertools.product([0, 1], ['red', 'blue']))
        for variant in variants:
            objects, colors = ([0, 1], list(variant)) if case == 'pair' else ([variant[0]], [variant[1]])
            for palette in PALETTES:
                images = [str(directory/f'{scene["scene_id"]}-{obj}-{palette}-{color}.png')
                          for obj, color in zip(objects, colors)]
                common = {'scene_id': scene['scene_id'], 'case': case, 'palette': palette,
                          'object_indices': objects, 'colors': colors, 'shapes': [shapes[o] for o in objects],
                          'images': images}
                for slot, obj in enumerate(objects):
                    location = ('the first picture' if slot == 0 else 'the second picture') if case == 'pair' else 'the picture'
                    truth = (number+obj) % 2 == 0
                    claimed = shapes[obj] if truth else shapes[1-obj]
                    focus = f'Consider only {location}.'
                    questions = [('color', f'{focus} What color is the shape? Answer with one color word.', None),
                                 ('background', f'{focus} What color is the empty area outside the shape? Answer with one color word.', None),
                                 ('shape', f'{focus} Is there a {claimed} in that picture? Answer yes or no.', claimed)]
                    for task, prompt, claim in questions:
                        r = {**common, 'task': task, 'query_slot': slot, 'query_polarity': None,
                             'claimed_shape': claim, 'prompt': prompt}
                        result.append({**r, 'original_target': answer_for(r, colors)})
                if case == 'pair':
                    for polarity in ['same', 'different']:
                        r = {**common, 'task': 'relation', 'query_slot': None, 'claimed_shape': None,
                             'query_polarity': polarity,
                             'prompt': f'Are the shapes in the two pictures {"the same color" if polarity=="same" else "different colors"}? Answer yes or no.'}
                        result.append({**r, 'original_target': answer_for(r, colors)})
    return result


def answer_for(record, colors):
    if record['task'] == 'color':
        return colors[record['query_slot']]
    if record['task'] == 'background':
        return 'white'
    if record['task'] == 'shape':
        return 'yes' if record['shapes'][record['query_slot']] == record['claimed_shape'] else 'no'
    equal = colors[0] == colors[1]
    return 'yes' if equal == (record['query_polarity'] == 'same') else 'no'


def forced_records(records, edited_slot, color):
    result = []
    for r in records:
        colors = list(r['colors'])
        colors[edited_slot] = color
        paths = list(r['images'])
        paths[edited_slot] = str(Path(paths[edited_slot]).with_name(
            f'{r["scene_id"]}-{r["object_indices"][edited_slot]}-{r["palette"]}-{color}.png'))
        result.append({**r, 'images': paths, 'colors': colors})
    return result


def parse_output(text, task):
    vocabulary = COLORS if task in ['color', 'background'] else ['yes', 'no']
    answer = text.strip().lower().rstrip('.!').strip()
    return ('gray' if answer == 'grey' else answer) if answer in vocabulary else None


def encode(model, processor, records):
    from PIL import Image
    texts, images = [], []
    for record in records:
        group = [Image.open(p).convert('RGB') for p in record['images']]
        content = [{'type': 'image', 'image': im} for im in group]+[{'type': 'text', 'text': record['prompt']}]
        texts.append(processor.apply_chat_template([{'role': 'user', 'content': content}],
                                                   tokenize=False, add_generation_prompt=True))
        images.extend(group)
    return processor(text=texts, images=images, padding=True, return_tensors='pt').to(model.device)


def spans_for(inputs, processor, records):
    image_id = processor.tokenizer.convert_tokens_to_ids('<|image_pad|>')
    spans = []
    for ids, r in zip(inputs['input_ids'], records):
        indices = (ids == image_id).nonzero().flatten()
        cuts = ((indices[1:]-indices[:-1]) != 1).nonzero().flatten()+1
        group = list(torch.tensor_split(indices, cuts.cpu()))
        if len(group) != len(r['images']) or any(len(v) != 64 for v in group):
            raise ValueError('Unexpected image-token layout')
        spans.append(group)
    return spans


def vision_ranges(spans):
    offset = 0
    result = []
    for group in spans:
        ranges = []
        for span in group:
            ranges.append((offset, offset+len(span)))
            offset += len(span)
        result.append(ranges)
    return result


def site_module(model, site):
    return model.model.visual if site == 'vision' else model.model.language_model.layers[LAYER]


def capture(model, processor, records, site):
    inputs = encode(model, processor, records)
    saved = []
    def save(module, args, output):
        value = output[0] if isinstance(output, tuple) else output
        saved.append(value.detach().clone())
    handle = site_module(model, site).register_forward_hook(save)
    try:
        with torch.inference_mode():
            model(**inputs, use_cache=False)
    finally:
        handle.remove()
    if len(saved) != 1:
        raise ValueError('Expected one prefill capture')
    return saved[0], inputs


@contextmanager
def edit_site(model, site, length, spans, edited_slot, vector=None, alpha=0., donor=None):
    ranges = vision_ranges(spans)
    calls = []
    def hook(module, args, output):
        hidden = output[0] if isinstance(output, tuple) else output
        if site != 'vision' and hidden.shape[1] != length:
            return output
        calls.append(1)
        if donor is not None and donor.shape != hidden.shape:
            raise ValueError('Donor state layout differs')
        edited = hidden.clone()
        for i, group in enumerate(spans):
            if site == 'vision':
                start, end = ranges[i][edited_slot]
                if donor is None:
                    edited[start:end] += alpha*vector.to(hidden)
                else:
                    edited[start:end] = donor[start:end].to(hidden)
            elif donor is None:
                edited[i, group[edited_slot]] += alpha*vector.to(hidden)
            else:
                edited[i, group[edited_slot]] = donor[i, group[edited_slot]].to(hidden)
        return (edited, *output[1:]) if isinstance(output, tuple) else edited
    handle = site_module(model, site).register_forward_hook(hook)
    try:
        yield
        if len(calls) != 1:
            raise ValueError('Expected exactly one prefill intervention')
    finally:
        handle.remove()


def generate(model, processor, records, mode='baseline', site=None, edited_slot=None,
             forced_color=None, direction=None, alpha=0.):
    forced = forced_records(records, edited_slot, forced_color) if forced_color else records
    supplied = forced if mode == 'pixel' else records
    inputs = encode(model, processor, supplied)
    spans = spans_for(inputs, processor, supplied)
    context = nullcontext()
    if mode == 'patch':
        donor, donor_inputs = capture(model, processor, forced, site)
        if not torch.equal(inputs['input_ids'], donor_inputs['input_ids']):
            raise ValueError('Counterfactual changed token layout')
        context = edit_site(model, site, inputs['input_ids'].shape[1], spans, edited_slot, donor=donor)
    elif mode == 'direction':
        context = edit_site(model, site, inputs['input_ids'].shape[1], spans, edited_slot,
                            vector=direction, alpha=alpha)
    with context, torch.inference_mode():
        generated = model.generate(**inputs, do_sample=False, use_cache=True, max_new_tokens=32,
                                   return_dict_in_generate=True)
    tokens = generated.sequences[:, inputs['input_ids'].shape[1]:].cpu()
    eos = model.generation_config.eos_token_id
    eos = [eos] if isinstance(eos, int) else eos
    rows = []
    for i, r in enumerate(records):
        response = processor.tokenizer.decode(tokens[i], skip_special_tokens=True).strip()
        complete = any(t in eos for t in tokens[i].tolist())
        parsed = parse_output(response, r['task']) if complete else None
        after = list(r['colors'])
        if forced_color:
            after[edited_slot] = forced_color
        per_token = None if mode in ['patch', 'pixel'] else (abs(alpha)*float(direction.norm()) if direction is not None else 0.)
        rows.append({**r, 'mode': mode, 'site': site, 'edited_slot': edited_slot,
                     'forced_color': forced_color, 'alpha': alpha, 'model_images': supplied[i]['images'],
                     'post_colors': after, 'expected_target': answer_for(r, after),
                     'active_color_change': bool(forced_color and r['colors'][edited_slot] != forced_color),
                     'query_is_edited': r['query_slot'] == edited_slot if edited_slot is not None else False,
                     'generated_response': response, 'generated_answer': parsed,
                     'generated_token_ids': tokens[i].tolist(), 'generation_complete': complete,
                     'planned_per_token_norm': per_token,
                     'planned_total_norm': None if per_token is None else per_token*8})
    return rows


def summarize(rows):
    n = len(rows)
    return {'n': n, 'parsed': sum(r['generated_answer'] is not None for r in rows),
            'correct_original': sum(r['generated_answer'] == r['original_target'] for r in rows),
            'correct_expected': sum(r['generated_answer'] == r['expected_target'] for r in rows)}


def record_condition(model, processor, records, handle, summaries, name, batch_size, **kwargs):
    rows = []
    for start in range(0, len(records), batch_size):
        batch = generate(model, processor, records[start:start+batch_size], **kwargs)
        for r in batch:
            r['condition'] = name
            handle.write(json.dumps(r)+'\n')
        handle.flush()
        rows.extend(batch)
    strata = defaultdict(list)
    for r in rows:
        strata[f'{r["task"]}|{r["palette"]}|query{r["query_slot"]}|{r["query_polarity"]}'].append(r)
    summary = {'condition': name, 'case': records[0]['case'], 'site': kwargs.get('site'),
               'edited_slot': kwargs.get('edited_slot'), 'forced_color': kwargs.get('forced_color'),
               'alpha': kwargs.get('alpha', 0.), **summarize(rows),
               'strata': {k: summarize(v) for k, v in strata.items()}}
    summaries.append(summary)
    print(json.dumps({k: v for k, v in summary.items() if k != 'strata'}), flush=True)


def fit(model, processor, training_directory, exported, batch_size):
    source = torch.load(exported, map_location='cpu', weights_only=False)
    manifest = json.loads((training_directory/'manifest.json').read_text())
    if source['metadata']['model'] != MODEL or source['metadata']['revision'] != REVISION:
        raise ValueError('Exported decoder vector model differs')
    expected = source['metadata']['training_manifest']
    if expected != manifest:
        raise ValueError('Export and vision fitting use different training manifests')
    records = []
    for scene in manifest['fit']:
        for color in ['red', 'blue']:
            records.append({'scene_id': scene['scene_id'], 'color': color,
                'images': [str(training_directory/f'{scene["scene_id"]}-0-{color}.png')],
                'prompt': 'Describe this picture.'})
    states = []
    for start in range(0, len(records), batch_size):
        batch = records[start:start+batch_size]
        values, inputs = capture(model, processor, batch, 'vision')
        spans = spans_for(inputs, processor, batch)
        ranges = vision_ranges(spans)
        if values.shape[0] != sum(len(s) for group in spans for s in group):
            raise ValueError('Vision output does not match image token layout')
        states.extend(values[left:right].mean(0).detach().float().cpu() for group in ranges for left, right in group)
    states = torch.stack(states)
    red = states[[i for i, r in enumerate(records) if r['color'] == 'red']].mean(0)
    blue = states[[i for i, r in enumerate(records) if r['color'] == 'blue']].mean(0)
    vectors = {'vision': red-blue, 'decoder6': source['layers'][LAYER]['first_image_red_minus_blue']}
    if any(not torch.isfinite(v).all() or float(v.norm()) == 0 for v in vectors.values()):
        raise ValueError('Candidate extraction did not produce finite nonzero directions')
    return {'model': MODEL, 'revision': REVISION, 'source_hashes': hashes(),
            'training_manifest': manifest, 'vision_records': records, 'vision_states': states,
            'vectors': vectors,
            'vision_centroids': {'red': red, 'blue': blue},
            'exported_cpu_sha256': hashlib.sha256(exported.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['prepare', 'fit', 'controls', 'steer'])
    parser.add_argument('--setdir', type=Path, required=True)
    parser.add_argument('--outdir', type=Path, required=True)
    parser.add_argument('--training-setdir', type=Path)
    parser.add_argument('--exported-vectors', type=Path)
    parser.add_argument('--fit-dir', type=Path)
    parser.add_argument('--controls-dir', type=Path)
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    if args.phase == 'prepare':
        prepare_dataset(args.setdir)
        return
    args.outdir.mkdir(parents=True, exist_ok=True)
    destination = args.outdir/('fit.pt' if args.phase == 'fit' else 'responses.jsonl')
    if destination.exists():
        raise FileExistsError(destination)
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    processor = AutoProcessor.from_pretrained(MODEL, revision=REVISION)
    processor.tokenizer.padding_side = 'left'
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        MODEL, revision=REVISION, torch_dtype=torch.float16, device_map={'': 0}).eval()
    started = time.monotonic()
    if args.phase == 'fit':
        torch.save(fit(model, processor, args.training_setdir, args.exported_vectors, args.batch_size), destination)
    else:
        fitted = torch.load(args.fit_dir/'fit.pt', map_location='cpu', weights_only=False)
        if fitted['source_hashes'] != hashes() or fitted['model'] != MODEL or fitted['revision'] != REVISION:
            raise ValueError('Fitted vectors use different source/model')
        manifest = json.loads((args.setdir/'manifest.json').read_text())
        old_hashes = {h for split in ['fit', 'test'] for h in fitted['training_manifest']['image_hashes'][split]}
        if old_hashes & set(manifest['all_image_sha256'].values()):
            raise ValueError('Training and new test/pilot contain duplicate images')
        scenes = manifest['fit'] if args.pilot else manifest['test']
        config = {'phase': args.phase, 'pilot': args.pilot, 'scene_ids': [s['scene_id'] for s in scenes],
                  'source_hashes': hashes(), 'model': MODEL, 'revision': REVISION,
                  'fit_sha256': hashlib.sha256((args.fit_dir/'fit.pt').read_bytes()).hexdigest(),
                  'manifest_sha256': hashlib.sha256((args.setdir/'manifest.json').read_bytes()).hexdigest(),
                  'alphas': [1.] if args.pilot else ALPHAS, 'random_seeds': RANDOM_SEEDS,
                  'batch_size': args.batch_size, 'operator': 'fixed sign and selected image; never conditioned on true color'}
        (args.outdir/'config.json').write_text(json.dumps(config, indent=2))
        if args.phase == 'steer':
            if not (args.controls_dir/'runtime.json').exists() or not (args.controls_dir/'summary.json').exists():
                raise ValueError('Controls have not completed')
            controls = json.loads((args.controls_dir/'config.json').read_text())
            for key in ['pilot', 'scene_ids', 'source_hashes', 'model', 'revision', 'fit_sha256', 'manifest_sha256']:
                if controls[key] != config[key]:
                    raise ValueError(f'Control provenance differs: {key}')
            if controls['phase'] != 'controls':
                raise ValueError('Not a control run')
        summaries = []
        with destination.open('w') as handle:
            for case in ['pair', 'single']:
                records = records_for(scenes, args.setdir, case)
                if args.phase == 'controls':
                    record_condition(model, processor, records, handle, summaries, 'baseline', args.batch_size)
                    for slot in range(2 if case == 'pair' else 1):
                        for color in ['red', 'blue']:
                            record_condition(model, processor, records, handle, summaries, 'pixel', args.batch_size,
                                             mode='pixel', edited_slot=slot, forced_color=color)
                            for site in ['vision', 'decoder6']:
                                record_condition(model, processor, records, handle, summaries, 'patch', args.batch_size,
                                                 mode='patch', site=site, edited_slot=slot, forced_color=color)
                else:
                    for s, site in enumerate(['vision', 'decoder6']):
                        vector = fitted['vectors'][site]
                        bank = {'color': vector}
                        for i, seed in enumerate(RANDOM_SEEDS[:1] if args.pilot else RANDOM_SEEDS):
                            random = torch.randn(vector.shape, generator=torch.Generator().manual_seed(seed+s*100))
                            bank[f'random_{i}'] = random/random.norm()*vector.norm()
                        for name, direction in bank.items():
                            for slot in range(2 if case == 'pair' else 1):
                                for alpha in config['alphas']:
                                    record_condition(model, processor, records, handle, summaries, name, args.batch_size,
                                        mode='direction', site=site, edited_slot=slot,
                                        forced_color='red' if alpha > 0 else 'blue', direction=direction, alpha=alpha)
                (args.outdir/'summary.json').write_text(json.dumps(summaries, indent=2))
    (args.outdir/'runtime.json').write_text(json.dumps({'elapsed_s': time.monotonic()-started,
        'peak_memory_bytes': torch.cuda.max_memory_allocated(), 'gpu': torch.cuda.get_device_name(0)}))


if __name__ == '__main__':
    main()
