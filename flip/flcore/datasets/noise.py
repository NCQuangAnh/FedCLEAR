"""Client-side label noise injection.

Noise is applied after the Dirichlet split, on each client's own subset, so the split
itself stays identical to a clean run with the same seed. That is what makes noisy and
clean runs comparable run by run.

Three noise models:

  sym       flip to any other class, uniformly (symmetric flip)
  pair      flip to the next class index, i.e. a fixed similar-class pairing (pair flip)
  instance  instance-dependent noise following Xia et al. 2020: a per-sample flip rate and
            a flip distribution that depends on the image itself

The instance-dependent features are downscaled raw pixels, never CLIP features. The
detection signals we study are CLIP-based, so generating the noise with CLIP would leak
the answer into the data.

Real noise:

  human     every image of a noisy client takes the label a human annotator gave it
            (CIFAR-100N). The dataset folder holds human_labels.json (file name -> class
            index); --noise_rate is not used, the rate is whatever the annotators got wrong
  human_rate  real noise at a set rate (2026-12-14): a noisy client keeps its class make-up,
            but round(rate * n) of its images (its real-wrong images first, then at random) become images of the same
            clean class whose real label is wrong, and the rest become images whose real label
            is right. Swapped-in images come from the same split folder and are used by no
            other client; every image then takes its real label. Which wrong class appears is
            the annotators' own, only the rate is set. A class with too few images of the
            needed kind is an error, never a silent fallback.
"""

import json
import os

import numpy as np
from PIL import Image

from ..pretty.logger import log

NOISE_TYPES = ('none', 'sym', 'pair', 'instance', 'human', 'human_rate')
NOISE_MODES = ('uniform', 'hetero')
ORACLES = ('none', 'clean', 'drop_noisy')

# side length the images are downscaled to for instance-dependent noise
IDN_SIZE = 16
# spread of the per-sample flip rate around the client's target rate (Xia et al. 2020)
IDN_RATE_STD = 0.1


def _samples_as_tuples(subset):
    """Normalize `samples` to a list of (path, int) tuples.

    After the few-shot split, `samples` is a numpy array of strings (np.delete coerces the
    list of tuples), so labels come back as np.str_. Writing plain tuples back keeps
    `__getitem__`, `get_stats` and our own bookkeeping on integers.
    """
    return [(str(p), int(t)) for p, t in subset.samples]


def assign_client_rates(num_clients, rate, mode, frac, rng):
    """Pick which clients are noisy and at what rate.

    uniform: every noisy client gets exactly `rate`.
    hetero:  noisy clients get rates spread evenly over (0, rate], so with rate=0.5 and
             all ten clients noisy the rates are 0.05, 0.10, ..., 0.50. This is the
             heterogeneous-noise setting used by FedCorr and later noisy-FL work.
    """
    num_noisy = int(round(frac * num_clients))
    num_noisy = max(0, min(num_clients, num_noisy))
    noisy_ids = sorted(rng.permutation(num_clients)[:num_noisy].tolist())
    rates = [0.0] * num_clients
    for k, cid in enumerate(noisy_ids):
        if mode == 'hetero':
            rates[cid] = rate * (k + 1) / num_noisy
        else:
            rates[cid] = rate
    return rates


def _flip_sym(targets, num_classes, flip_idx, rng):
    new = list(targets)
    for i in flip_idx:
        choices = [c for c in range(num_classes) if c != targets[i]]
        new[i] = int(rng.choice(choices))
    return new


def _flip_pair(targets, num_classes, flip_idx, rng):
    new = list(targets)
    for i in flip_idx:
        new[i] = int((targets[i] + 1) % num_classes)
    return new


def _pixel_features(paths):
    """Downscaled grayscale pixels, flattened and standardized. No trained model involved."""
    feats = []
    for p in paths:
        with Image.open(p) as im:
            im = im.convert('L').resize((IDN_SIZE, IDN_SIZE), Image.BILINEAR)
            feats.append(np.asarray(im, dtype=np.float32).reshape(-1) / 255.0)
    x = np.stack(feats)
    x = x - x.mean(axis=0, keepdims=True)
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.maximum(norm, 1e-8)


def _flip_instance(targets, num_classes, paths, rate, rng):
    """Instance-dependent noise (Xia et al. 2020, 'Part-dependent label noise').

    Each sample gets its own flip rate q ~ N(rate, 0.1) clipped to [0, 1], and the mass q is
    spread over the wrong classes by softmax(x @ W[y]). The number of flips is therefore
    only approximately `rate * n`, which is the point: real mislabelling concentrates on
    ambiguous images instead of hitting a fixed quota.
    """
    n = len(targets)
    x = _pixel_features(paths)
    dim = x.shape[1]
    W = rng.normal(size=(num_classes, dim, num_classes)).astype(np.float32)
    q = np.clip(rng.normal(rate, IDN_RATE_STD, size=n), 0.0, 1.0)
    new = list(targets)
    flipped = []
    for i in range(n):
        y = int(targets[i])
        p = x[i] @ W[y]
        p[y] = -np.inf
        p = np.exp(p - p.max())
        p = p / p.sum() * q[i]
        p[y] = 1.0 - q[i]
        drawn = int(rng.choice(num_classes, p=p / p.sum()))
        if drawn != y:
            new[i] = drawn
            flipped.append(i)
    return new, flipped


_HUMAN_TABLES = {}


def _human_labels(paths):
    """The annotator's label of each image, from human_labels.json in the dataset folder.

    Images sit at <dataset>/<split>/<class>/<file>; a file missing from the table is an error,
    never a silent fallback to the clean label.
    """
    out = []
    for p in paths:
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(p))))
        if root not in _HUMAN_TABLES:
            with open(os.path.join(root, 'human_labels.json')) as f:
                _HUMAN_TABLES[root] = json.load(f)
        out.append(int(_HUMAN_TABLES[root][os.path.basename(p)]))
    return out


def _human_pool(path):
    """(right, wrong) image paths per clean class, from the split folder that holds `path`."""
    split_dir = os.path.dirname(os.path.dirname(os.path.abspath(path)))
    root = os.path.dirname(split_dir)
    if split_dir not in _HUMAN_POOLS:
        _human_labels([path])                       # loads the table of this root
        table = _HUMAN_TABLES[root]
        pools = {}
        for d in sorted(os.listdir(split_dir)):
            files = sorted(os.listdir(os.path.join(split_dir, d)))
            pools[d] = ([os.path.join(split_dir, d, f) for f in files], files)
        _HUMAN_POOLS[split_dir] = (table, pools)
    return _HUMAN_POOLS[split_dir]


_HUMAN_POOLS = {}


def _human_rate_swap(splits, rates, seed):
    """Swap images so each noisy client has exactly round(rate * n) real wrong labels (see module doc).
    Returns the new labels per client; subset.samples gets the swapped paths with their clean labels."""
    used = {os.path.abspath(p) for subset in splits for p, _ in subset.samples}
    rng = np.random.default_rng(seed * 7919 + 77)
    out = []
    for cid, subset in enumerate(splits):
        rate = rates[cid]
        if rate <= 0 or not subset.samples:
            out.append(None)
            continue
        n = len(subset.samples)
        k = int(round(rate * n))
        # the wrong slots go first to images whose real label is already wrong, so as few images
        # as possible change and the client stays close to the clean run's images
        is_wrong = [int(_human_pool(p)[0][os.path.basename(p)]) != y for p, y in subset.samples]
        order = rng.permutation(n).tolist()
        ranked = [i for i in order if is_wrong[i]] + [i for i in order if not is_wrong[i]]
        want_wrong = set(ranked[:k])
        samples, labels = [], []
        for i, (p, y) in enumerate(subset.samples):
            table, pools = _human_pool(p)
            cls_dir = os.path.basename(os.path.dirname(os.path.abspath(p)))
            h = int(table[os.path.basename(p)])
            wrong = h != y
            if wrong != (i in want_wrong):
                paths, files = pools[cls_dir]
                cand = [q for q, f in zip(paths, files)
                        if os.path.abspath(q) not in used and (int(table[f]) != y) == (i in want_wrong)]
                if not cand:
                    raise RuntimeError(f'human_rate: class {cls_dir} has no unused image of the needed kind')
                q = cand[int(rng.integers(len(cand)))]
                used.add(os.path.abspath(q))
                p, h = q, int(table[os.path.basename(q)])
            samples.append((p, y))
            labels.append(h)
        subset.samples = samples
        out.append(labels)
    return out


def inject_client_label_noise(splits, num_classes, cfg, seed, roles=None):
    """Corrupt the labels of `splits` in place and return a report.

    `cfg` keys: type, rate, mode, frac, oracle. Every client keeps `clean_targets`, so an
    oracle run or an analysis of which samples were flipped needs no second pass.

    `roles` (phase 3) marks which clients are malicious; those are left untouched here, since
    their labels are the attacker's business and are set in flcore/attack.py.
    """
    ntype = cfg.get('type', 'none')
    oracle = cfg.get('oracle', 'none')
    # human noise has no rate of its own: a noisy client simply takes the annotators' labels
    base_rate = 1.0 if ntype == 'human' else cfg.get('rate', 0.0)
    report = {'type': ntype, 'rate': cfg.get('rate', 0.0), 'mode': cfg.get('mode', 'uniform'),
              'frac': cfg.get('frac', 1.0), 'oracle': oracle, 'seed': int(seed), 'clients': []}
    if ntype == 'none' or base_rate <= 0:
        for cid, subset in enumerate(splits):
            subset.samples = _samples_as_tuples(subset)
            subset.targets = [t for _, t in subset.samples]
            subset.clean_targets = list(subset.targets)
            report['clients'].append({'id': cid, 'role': 'honest', 'target_rate': 0.0,
                                      'realized_rate': 0.0, 'n': len(subset.targets),
                                      'flipped': 0})
        report['num_flipped'] = 0
        report['num_samples'] = sum(c['n'] for c in report['clients'])
        report['excluded'] = []
        return report

    # one RNG for the role assignment, one per client for the flips: adding a client or
    # changing its size must not shift another client's noise
    rates = assign_client_rates(len(splits), base_rate, cfg.get('mode', 'uniform'),
                                cfg.get('frac', 1.0), np.random.default_rng(seed * 7919 + 1))
    if roles is not None:
        # roles were decided up front (malicious first), so honour them instead of the draw
        noisy_ids = [c for c, r in enumerate(roles) if r == 'noisy']
        chosen = [r for r in rates if r > 0] or [base_rate]
        rates = [0.0] * len(splits)
        for k, cid in enumerate(noisy_ids):
            rates[cid] = chosen[k % len(chosen)] if cfg.get('mode') == 'hetero' else base_rate
    excluded = []
    swapped = None
    if ntype == 'human_rate':
        for subset in splits:
            subset.samples = _samples_as_tuples(subset)
        swapped = _human_rate_swap(splits, rates, seed)
    for cid, subset in enumerate(splits):
        subset.samples = _samples_as_tuples(subset)
        clean = [t for _, t in subset.samples]
        subset.clean_targets = list(clean)
        rate = rates[cid]
        rng = np.random.default_rng(seed * 7919 + 13 + cid)
        n = len(clean)
        flip_idx = []
        if rate > 0 and n > 0:
            if ntype == 'human_rate':
                new = swapped[cid]
                flip_idx = [i for i, (a, b) in enumerate(zip(new, clean)) if a != b]
            elif ntype == 'human':
                new = _human_labels([p for p, _ in subset.samples])
                flip_idx = [i for i, (a, b) in enumerate(zip(new, clean)) if a != b]
            elif ntype == 'instance':
                paths = [p for p, _ in subset.samples]
                new, flip_idx = _flip_instance(clean, num_classes, paths, rate, rng)
            else:
                # a fixed quota of round(rate * n) samples, chosen without replacement
                k = int(round(rate * n))
                flip_idx = sorted(rng.permutation(n)[:k].tolist())
                flip = _flip_sym if ntype == 'sym' else _flip_pair
                new = flip(clean, num_classes, flip_idx, rng)
            if oracle != 'clean':
                subset.samples = [(p, int(t)) for (p, _), t in zip(subset.samples, new)]
        subset.targets = [t for _, t in subset.samples]
        realized = sum(1 for a, b in zip(subset.targets, clean) if a != b)
        role = 'noisy' if rate > 0 else 'honest'
        if role == 'noisy' and oracle == 'drop_noisy':
            excluded.append(cid)
        report['clients'].append({'id': cid, 'role': role, 'target_rate': round(rate, 4),
                                  'realized_rate': round(realized / n, 4) if n else 0.0,
                                  'n': n, 'flipped': realized})
    report['num_flipped'] = sum(c['flipped'] for c in report['clients'])
    report['num_samples'] = sum(c['n'] for c in report['clients'])
    report['excluded'] = excluded
    return report


def log_noise_report(report):
    import json
    noisy = [c for c in report['clients'] if c['role'] == 'noisy']
    log.info(f"- label noise: type={report['type']} rate={report['rate']} "
             f"mode={report['mode']} oracle={report['oracle']}, "
             f"{len(noisy)}/{len(report['clients'])} noisy clients, "
             f"{report['num_flipped']}/{report['num_samples']} labels flipped "
             f"({report['num_flipped'] / max(report['num_samples'], 1):.1%})")
    for c in report['clients']:
        log.debug(f"  client {c['id']}: role={c['role']} target={c['target_rate']} "
                  f"realized={c['realized_rate']} n={c['n']} flipped={c['flipped']}")
    if report['excluded']:
        log.info(f"- ORACLE drop_noisy: excluding clients {report['excluded']} from training")
    # one machine-readable line, so tools/parse_flip_log.py can recover the ground truth
    log.info('NOISE_REPORT ' + json.dumps(report, sort_keys=True))
