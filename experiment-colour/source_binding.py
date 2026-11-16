import argparse
from collections import defaultdict
from contextlib import contextmanager, nullcontext
import hashlib
import json
import math
from pathlib import Path
import random
import time

import torch

from color_validation import MODEL, REVISION, language_layers


SEED = 20261113
LAYERS = [6, 12, 18, 24]
LAYOUTS = ['plain', 'prelude', 'gap']
FORMS = ['Locate', 'Consider']
RGB = {'red': (220, 40, 40), 'blue': (45, 90, 220), 'green': (35, 155, 65)}
SHAPES = ['circle', 'triangle', 'square', 'star']
CODES = ['K', 'M', 'P', 'R']


def hashes():
    return {n: hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()
            for n in ['source_binding.py', 'color_validation.py']}


def prepare(directory, sizes=None):
    from PIL import Image, ImageDraw

    sizes = sizes or {'pilot': 2, 'fit': 32, 'validation': 8, 'test': 32}
    directory.mkdir(parents=True, exist_ok=True)
    if (directory/'manifest.json').exists():
        raise FileExistsError(directory/'manifest.json')
    rng = random.Random(SEED)
    manifest = {'seed': SEED, 'sizes': sizes, 'splits': {}}
    number = 0
    for split, count in sizes.items():
        scenes = []
        for _ in range(count):
            shapes = rng.sample(SHAPES, 4)
            colors = rng.sample(list(RGB), 3)+[rng.choice(list(RGB))]
            rng.shuffle(colors)
            objects = [{'shape': s, 'color': c, 'radius': rng.randint(30, 38),
                        'rotation': rng.uniform(-.18, .18), 'dx': rng.randint(-5, 5),
                        'dy': rng.randint(-18, 18)} for s, c in zip(shapes, colors)]
            scene = {'scene_id': f'source-{number:04}', 'objects': objects}
            number += 1
            for n in [2, 4]:
                for slot in range(n):
                    image = Image.new('RGB', (224, 224), 'white')
                    draw = ImageDraw.Draw(image)
                    members = list(range(slot*(4//n), (slot+1)*(4//n)))
                    for local, obj in enumerate(members):
                        item = objects[obj]
                        cx = (64+96*local if n == 2 else 112)+item['dx']
                        cy = 112+item['dy']
                        radius = item['radius']
                        fill = RGB[item['color']]
                        if item['shape'] == 'circle':
                            draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=fill)
                        else:
                            sides = {'triangle': 3, 'square': 4, 'star': 10}[item['shape']]
                            points = []
                            for vertex in range(sides):
                                r = radius*(.45 if item['shape'] == 'star' and vertex % 2 else 1)
                                angle = -math.pi/2+item['rotation']+2*math.pi*vertex/sides
                                points.append((cx+r*math.cos(angle), cy+r*math.sin(angle)))
                            draw.polygon(points, fill=fill)
                    image.save(directory/f'{scene["scene_id"]}-n{n}-image{slot}.png')
            scenes.append(scene)
        manifest['splits'][split] = scenes
    manifest['image_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted(directory.glob('*.png'))}
    split_hashes = [{sha for name, sha in manifest['image_sha256'].items()
                    if any(name.startswith(s['scene_id']+'-') for s in scenes)}
                   for scenes in manifest['splits'].values()]
    assert all(not a.intersection(b) for i, a in enumerate(split_hashes) for b in split_hashes[i+1:])
    (directory/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def records_for(scenes, directory, ns=(2, 4), layouts=LAYOUTS, forms=('Locate',), tasks=True):
    rows = []
    for scene in scenes:
        for n in ns:
            for order in range(n):
                for layout in layouts:
                    for form in forms:
                        for obj, item in enumerate(scene['objects']):
                            source = (obj//(4//n)+order) % n
                            base = {'scene_id': scene['scene_id'], 'n_images': n, 'order': order,
                                    'layout': layout, 'form': form, 'object': obj,
                                    'shape': item['shape'], 'color': item['color'], 'source': source,
                                    'objects': scene['objects'],
                                    'images': [str(directory/f'{scene["scene_id"]}-n{n}-image{(slot-order)%n}.png')
                                               for slot in range(n)],
                                    'prefix': f'{form} the {item["shape"]}.', 'suffix': ''}
                            if not tasks:
                                rows.append({**base, 'task': 'state', 'target': None})
                                continue
                            rows.append({**base, 'task': 'color', 'target': item['color'],
                                         'suffix': 'What color is it? Answer with one color word.'})
                            other = (obj+1) % 4
                            same = item['color'] == scene['objects'][other]['color']
                            for polarity in ['same', 'different']:
                                rows.append({**base, 'task': 'relation', 'polarity': polarity,
                                             'other_object': other, 'target': 'yes' if same == (polarity == 'same') else 'no',
                                             'suffix': f'Is it {"the same color as" if polarity=="same" else "a different color from"} the {scene["objects"][other]["shape"]}? Answer yes or no.'})
                            for mapping in ['identity', 'reverse']:
                                codes = CODES[:n] if mapping == 'identity' else list(reversed(CODES[:n]))
                                names = ['first', 'second', 'third', 'fourth']
                                legend = '; '.join(f'{code}. the {names[slot]} picture' for slot, code in enumerate(codes))
                                rows.append({**base, 'task': 'source_code', 'mapping': mapping,
                                             'codes': codes, 'target': codes[source],
                                             'suffix': f'Select the answer option for the picture containing this object.\nOptions: {legend}.\nReply with one option letter only: {" or ".join(codes)}.'})
                            for truth in [True, False]:
                                queried = source if truth else (source+1) % n
                                rows.append({**base, 'task': 'source_yesno', 'queried_source': queried,
                                             'target': 'yes' if truth else 'no',
                                             'suffix': f'Is it in picture {queried+1}? Answer yes or no.'})
    return rows


def counterfactual(record):
    if record['n_images'] != 2:
        raise ValueError('The causal exchange is defined for two images')
    source = 1-record['source']
    target = record['target']
    if record['task'] == 'source_code':
        target = record['codes'][source]
    if record['task'] == 'source_yesno':
        target = 'yes' if source == record['queried_source'] else 'no'
    return {**record, 'images': list(reversed(record['images'])), 'order': 1-record['order'],
            'source': source, 'target': target}


def encode(model, processor, records):
    from PIL import Image

    texts, images = [], []
    note = 'Reference note: these are simple drawings on plain backgrounds. '*8
    for r in records:
        content = []
        if r['layout'] == 'prelude':
            content.append({'type': 'text', 'text': note})
        for slot, path in enumerate(r['images']):
            if slot and r['layout'] == 'gap':
                content.append({'type': 'text', 'text': note})
            im = Image.open(path).convert('RGB')
            content.append({'type': 'image', 'image': im})
            images.append(im)
        content.append({'type': 'text', 'text': r['prefix']+'\n'+r['suffix']})
        texts.append(processor.apply_chat_template([{'role': 'user', 'content': content}],
                                                   tokenize=False, add_generation_prompt=True))
    return processor(text=texts, images=images, padding=True, return_tensors='pt').to(model.device)


def locations(inputs, processor, records):
    positions, spans = [], []
    image_id = processor.tokenizer.convert_tokens_to_ids('<|image_pad|>')
    for ids, r in zip(inputs['input_ids'], records):
        needle = processor.tokenizer.encode(' '+r['shape'], add_special_tokens=False)
        sequence = ids.tolist()
        matches = [i+len(needle)-1 for i in range(len(sequence)-len(needle)+1)
                   if sequence[i:i+len(needle)] == needle]
        if not matches:
            raise ValueError('Object noun not found')
        prefix = processor.tokenizer.encode(r['prefix'].split(' the ')[0]+' the', add_special_tokens=False)
        starts = [i for i in range(len(sequence)-len(prefix)+1) if sequence[i:i+len(prefix)] == prefix]
        if len(starts) != 1 or matches[0] < starts[0]+len(prefix):
            raise ValueError('Ambiguous object-prefix location')
        positions.append(matches[0])
        indices = (ids == image_id).nonzero().flatten()
        cuts = ((indices[1:]-indices[:-1]) != 1).nonzero().flatten()+1
        groups = list(torch.tensor_split(indices, cuts.cpu()))
        if len(groups) != r['n_images'] or any(len(g) != 64 for g in groups):
            raise ValueError('Unexpected image-token layout')
        spans.append(groups)
    return positions, spans


def rope_ids(model, inputs):
    return model.model.get_rope_index(input_ids=inputs['input_ids'], image_grid_thw=inputs['image_grid_thw'],
                                      attention_mask=inputs['attention_mask'])[0]


def exchange_bands(ids, spans):
    out = ids.clone()
    for i, group in enumerate(spans):
        for j, span in enumerate(group):
            out[:, i, span] = ids[:, i, group[len(group)-1-j]]
    return out


def capture(model, processor, records, layers=LAYERS, position_mode='native'):
    inputs = encode(model, processor, records)
    positions, spans = locations(inputs, processor, records)
    ids = rope_ids(model, inputs)
    supplied = ids if position_mode == 'identity' else exchange_bands(ids, spans) if position_mode == 'bands' else torch.zeros_like(ids) if position_mode == 'zeros' else None
    bank, handles = {}, []
    for layer in layers:
        def save(module, args, output, index=layer):
            h = output[0] if isinstance(output, tuple) else output
            bank[index] = torch.stack([h[i, p] for i, p in enumerate(positions)]).detach().float().cpu()
        handles.append(language_layers(model)[layer].register_forward_hook(save))
    try:
        with torch.inference_mode():
            out = model(**inputs, use_cache=False, logits_to_keep=1,
                        **({'position_ids': supplied} if supplied is not None else {}))
    finally:
        for h in handles:
            h.remove()
    effective = supplied if supplied is not None else ids
    metadata = [{'noun_position': p, 'source_visual_position_mean': effective[:, i, spans[i][r['source']]].float().mean(1).cpu().tolist(),
                 'image_position_means': [effective[:, i, span].float().mean(1).cpu().tolist() for span in spans[i]],
                 'image_token_starts': [int(span[0]) for span in spans[i]], 'position_mode': position_mode}
                for i, (p, r) in enumerate(zip(positions, records))]
    return bank, metadata, out.logits[:, -1].detach().float().cpu()


def fit_axes(records, states):
    axes = {}
    for n in [2, 4]:
        rows = [i for i, r in enumerate(records) if r['n_images'] == n and r['layout'] == 'plain' and r['form'] == 'Locate']
        counts = [sum(records[i]['source'] == source for i in rows) for source in range(n)]
        if not rows or len(set(counts)) != 1:
            raise ValueError('Source classes are not balanced')
        axes[n] = {}
        for layer, values in states.items():
            means = torch.stack([values[[i for i in rows if records[i]['source'] == source]].mean(0) for source in range(n)])
            axes[n][layer] = {'centroids': means, 'center': means.mean(0)}
            if n == 2:
                d = means[0]-means[1]
                axes[n][layer]['direction'] = d
                axes[n][layer]['unit'] = d/d.norm()
    return axes


def classify(values, fitted):
    means = fitted['centroids']
    return ((values[:, None]-means[None])**2).sum(-1).argmin(-1)


@contextmanager
def edit(layer, length, positions, mode, fitted=None, strength=1., random_unit=None, donor=None,
         realized_norms=None):
    norms, calls = [], []
    def hook(module, args, output):
        hidden = output[0] if isinstance(output, tuple) else output
        if hidden.shape[1] != length:
            return output
        calls.append(1)
        edited = hidden.clone()
        for i, position in enumerate(positions):
            h = hidden[i, position].float()
            if mode == 'patch':
                delta = donor[i].to(h)-h
            else:
                u, center = fitted['unit'].to(h), fitted['center'].to(h)
                scalar = -2*strength*torch.dot(h-center, u)
                delta = scalar*u if mode == 'reflection' else -scalar.abs()*u if mode == 'one_way' else scalar.abs()*random_unit.to(h)
            edited[i, position] = (h+delta).to(hidden)
            norms.append(float(delta.norm()))
            if realized_norms is not None:
                realized_norms.append(float((edited[i, position].float()-h).norm()))
        return (edited, *output[1:]) if isinstance(output, tuple) else edited
    handle = layer.register_forward_hook(hook)
    try:
        yield norms
        if len(calls) != 1:
            raise ValueError('Expected exactly one prefill edit')
    finally:
        handle.remove()


def parse_output(text, task):
    answer = text.strip().rstrip('.!').strip()
    vocabulary = CODES if task == 'source_code' else list(RGB) if task == 'color' else ['yes', 'no']
    if task != 'source_code':
        answer = answer.lower()
    return answer if answer in vocabulary else None


def generate(model, processor, records, layer=None, mode='baseline', fitted=None, strength=0., random_unit=None):
    inputs = encode(model, processor, records)
    positions, _ = locations(inputs, processor, records)
    donor = None
    if mode == 'patch':
        donor_records = [counterfactual(r) for r in records]
        donor_inputs = encode(model, processor, donor_records)
        if not torch.equal(inputs['input_ids'], donor_inputs['input_ids']):
            raise ValueError('Donor changed text/token layout')
        donor = capture(model, processor, donor_records, [layer])[0][layer]
    realized_norms = []
    context = edit(language_layers(model)[layer], inputs['input_ids'].shape[1], positions, mode, fitted,
                   strength, random_unit, donor, realized_norms) if layer is not None else nullcontext([])
    with context as norms, torch.inference_mode():
        out = model.generate(**inputs, do_sample=False, use_cache=True, max_new_tokens=24,
                             return_dict_in_generate=True)
    tokens = out.sequences[:, inputs['input_ids'].shape[1]:].cpu()
    eos = model.generation_config.eos_token_id
    eos = [eos] if isinstance(eos, int) else eos
    rows = []
    for i, r in enumerate(records):
        text = processor.tokenizer.decode(tokens[i], skip_special_tokens=True).strip()
        complete = any(t in eos for t in tokens[i].tolist())
        rows.append({**r, 'generated_response': text, 'generated_answer': parse_output(text, r['task']) if complete else None,
                     'generation_complete': complete, 'generated_token_ids': tokens[i].tolist(),
                     'counterfactual_target': counterfactual(r)['target'] if r['n_images'] == 2 else None,
                     'layer': layer, 'mode': mode, 'strength': strength,
                     'planned_update_norm': norms[i] if norms else 0.,
                     'actual_update_norm': realized_norms[i] if realized_norms else 0.})
    return rows


def summarize(rows):
    result = []
    groups = defaultdict(list)
    for r in rows:
        key = (r['n_images'], r['layout'], r['form'], r['task'], r.get('mapping'), r.get('polarity'))
        groups[key].append(r)
    for key, group in groups.items():
        result.append({'cell': list(key), 'n': len(group),
                       'parsed': sum(r['generated_answer'] is not None for r in group),
                       'correct_original': sum(r['generated_answer'] == r['target'] for r in group),
                       'correct_exchange': (sum(r['generated_answer'] == r['counterfactual_target'] for r in group)
                                            if key[0] == 2 else None)})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['prepare', 'baseline', 'states', 'position', 'patch', 'causal'])
    parser.add_argument('--setdir', type=Path, required=True)
    parser.add_argument('--outdir', type=Path)
    parser.add_argument('--split', default='test', choices=['pilot', 'fit', 'validation', 'test'])
    parser.add_argument('--fit-dir', type=Path)
    parser.add_argument('--selection', type=Path)
    parser.add_argument('--protocol', type=Path)
    parser.add_argument('--batch-size', type=int, default=16)
    args = parser.parse_args()
    if args.phase == 'prepare':
        prepare(args.setdir)
        return
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    args.outdir.mkdir(parents=True, exist_ok=True)
    destination = args.outdir/('states.pt' if args.phase in ['states', 'position'] else 'responses.jsonl')
    if destination.exists():
        raise FileExistsError(destination)
    processor = AutoProcessor.from_pretrained(MODEL, revision=REVISION)
    processor.tokenizer.padding_side = 'left'
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(MODEL, revision=REVISION,
            torch_dtype=torch.float16, device_map={'': 0}).eval()
    started = time.monotonic()
    manifest = json.loads((args.setdir/'manifest.json').read_text())
    scenes = manifest['splits'][args.split]
    config = {'phase': args.phase, 'split': args.split, 'scene_ids': [s['scene_id'] for s in scenes],
              'source_hashes': hashes(), 'model': MODEL, 'revision': REVISION, 'batch_size': args.batch_size,
              'manifest_sha256': hashlib.sha256((args.setdir/'manifest.json').read_bytes()).hexdigest()}
    protocol = args.protocol or args.setdir.parent/'protocol.json'
    config['protocol_sha256'] = hashlib.sha256(protocol.read_bytes()).hexdigest()
    config['generation_eos_token_id'] = model.generation_config.eos_token_id
    config['max_new_tokens'] = 24
    (args.outdir/'config.json').write_text(json.dumps(config, indent=2)+'\n')
    if args.phase in ['states', 'position']:
        records = records_for(scenes, args.setdir, forms=FORMS if args.split != 'fit' else ('Locate',),
                              layouts=LAYOUTS if args.split != 'fit' else ('plain',), tasks=False)
        if args.phase == 'position':
            records = [r for r in records if r['n_images'] == 2 and r['layout'] == 'plain' and r['form'] == 'Locate']
        modes = ['native'] if args.phase == 'states' else ['native', 'identity', 'zeros', 'bands']
        saved, position_gate, reference_logits = {}, {}, None
        for mode in modes:
            bank = {l: [] for l in LAYERS}
            metadata = []
            for start in range(0, len(records), args.batch_size):
                values, meta, scores = capture(model, processor, records[start:start+args.batch_size], position_mode=mode)
                for l in LAYERS:
                    bank[l].append(values[l])
                metadata.extend(meta)
                if args.phase == 'position' and start == 0:
                    if mode == 'native':
                        reference_logits = scores
                    else:
                        position_gate[mode+'_max_abs_logit_delta'] = float((scores-reference_logits).abs().max())
            saved[mode] = {'states': {l: torch.cat(v) for l, v in bank.items()}, 'metadata': metadata}
        if position_gate:
            position_gate.update(identity_tolerance=.001, corruption_floor=.01,
                                 gate_records=min(args.batch_size, len(records)))
            position_gate['honored'] = (position_gate['identity_max_abs_logit_delta'] < .001
                                       and position_gate['zeros_max_abs_logit_delta'] > .01)
        artifact = {'config': config, 'records': records, 'modes': saved, 'position_gate': position_gate}
        if args.phase == 'states' and args.split == 'fit':
            artifact['axes'] = fit_axes(records, saved['native']['states'])
        torch.save(artifact, destination)
    else:
        records = records_for(scenes, args.setdir)
        conditions = [('baseline', None, 0., None)]
        fit = None
        if args.phase in ['patch', 'causal']:
            records = [r for r in records if r['n_images'] == 2]
            fit = torch.load(args.fit_dir/'states.pt', map_location='cpu', weights_only=False)
            if fit['config']['source_hashes'] != hashes() or fit['config']['manifest_sha256'] != config['manifest_sha256']:
                raise ValueError('Fit provenance differs')
            if set(fit['config']['scene_ids']).intersection(config['scene_ids']):
                raise ValueError('Fit/evaluation scenes overlap')
            config['fit_sha256'] = hashlib.sha256((args.fit_dir/'states.pt').read_bytes()).hexdigest()
            conditions = [('patch', l, 0., None) for l in LAYERS]
            if args.phase == 'causal':
                selection = json.loads(args.selection.read_text())
                if not selection['eligible']:
                    raise ValueError('Source/patch selection gate did not pass')
                for key in ['source_hashes', 'protocol_sha256', 'manifest_sha256', 'fit_sha256']:
                    if selection[key] != config[key]:
                        raise ValueError(f'Selection provenance differs: {key}')
                if set(selection['selection_population']).intersection(config['scene_ids']):
                    raise ValueError('Validation and test scenes overlap')
                layer = selection['layer']
                config['selection_sha256'] = hashlib.sha256(args.selection.read_bytes()).hexdigest()
                conditions = [('baseline', None, 0., None), ('patch', layer, 0., None)]
                reference = fit['axes'][2][layer]['unit']
                for strength in [.25, .5, 1.]:
                    conditions += [('reflection', layer, strength, None), ('one_way', layer, strength, None)]
                    for seed in [SEED+101, SEED+102, SEED+103]:
                        vector = torch.randn(reference.shape, generator=torch.Generator().manual_seed(seed))
                        conditions.append(('random', layer, strength, (seed, vector/vector.norm())))
        (args.outdir/'config.json').write_text(json.dumps(config, indent=2)+'\n')
        summaries = []
        with destination.open('w') as handle:
            for mode, layer, strength, random_info in conditions:
                rows = []
                for start in range(0, len(records), args.batch_size):
                    batch = generate(model, processor, records[start:start+args.batch_size], layer, mode,
                                     fit['axes'][2][layer] if layer is not None and fit is not None else None,
                                     strength, random_info[1] if random_info else None)
                    for r in batch:
                        r['random_seed'] = random_info[0] if random_info else None
                        handle.write(json.dumps(r)+'\n')
                    handle.flush()
                    rows.extend(batch)
                summary = {'mode': mode, 'layer': layer, 'strength': strength,
                           'random_seed': random_info[0] if random_info else None,
                           'n': len(rows), 'cells': summarize(rows)}
                summaries.append(summary)
                (args.outdir/'summary.json').write_text(json.dumps(summaries, indent=2)+'\n')
                print(json.dumps({k: v for k, v in summary.items() if k != 'cells'}), flush=True)
    (args.outdir/'runtime.json').write_text(json.dumps({'elapsed_s': time.monotonic()-started,
        'peak_memory_bytes': torch.cuda.max_memory_allocated(), 'gpu': torch.cuda.get_device_name(0)}))


if __name__ == '__main__':
    main()
