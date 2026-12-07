import json
import os
import random
import shutil

from .base import DataPreProcess
from .utils import check_dirs_exist

# CIFAR-100N human labels (Wei et al., ICLR 2022), converted to plain JSON so no pickle is loaded:
# splits/cifar100n_labels.json, index i = image i of the official CIFAR-100 training set
LABELS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'splits',
                           'cifar100n_labels.json')
HUMAN_LABELS = 'human_labels.json'


class CIFAR100N(DataPreProcess):
    """CIFAR-100 as image folders, plus the CIFAR-100N human label of every training image.

    Same layout as MNIST: test = the official 10k test set, val = 10% of the official training set
    (fixed seed 0), train = the rest. Folders hold the CLEAN labels, so the few-shot split and the
    Dirichlet split are exactly those of a clean run with the same seed. `--noise_type human` then
    swaps in the annotator's label of the same image (flcore/datasets/noise.py), read from
    human_labels.json (file name -> class index), so noisy and clean runs stay paired run by run.
    Folder names are the CIFAR-100 class names with '_' replaced by ' '; they sort in the same
    order as the CIFAR label ids, which is asserted, so ImageFolder index = CIFAR label id.
    """

    dataset_dir = "cifar100n"

    def __init__(self, dataset_path, seed):
        self.dataset_dir = dataset_path
        self.seed = seed

    def preprocess(self,):
        if (check_dirs_exist(self.dataset_dir, ['train', 'val', 'test'])
                and os.path.isfile(os.path.join(self.dataset_dir, HUMAN_LABELS))):
            print('Dataset has already been preprocessed!')
            return
        from torchvision.datasets import CIFAR100
        with open(LABELS_FILE) as f:
            labels = json.load(f)
        os.makedirs(self.dataset_dir, exist_ok=True)
        raw = os.path.join(self.dataset_dir, 'raw')
        train_set = CIFAR100(raw, train=True, download=True)
        test_set = CIFAR100(raw, train=False, download=True)
        # the human labels are indexed by training-set position: the order must be torchvision's
        assert list(map(int, train_set.targets)) == labels['clean_label'], \
            'CIFAR-100N clean labels do not match the torchvision training order'
        names = [c.replace('_', ' ') for c in train_set.classes]
        assert names == sorted(names), 'class folders would not sort in CIFAR label order'

        idx = list(range(len(train_set)))
        random.Random(0).shuffle(idx)
        n_val = len(idx) // 10
        parts = {'val': [(train_set, 'train', i) for i in idx[:n_val]],
                 'train': [(train_set, 'train', i) for i in idx[n_val:]],
                 'test': [(test_set, 'test', i) for i in range(len(test_set))]}

        # build in a private folder and move into place at the end (see mnist.py)
        tmp = os.path.join(self.dataset_dir, f'.build_{os.getpid()}')
        for split, items in parts.items():
            for n in names:
                os.makedirs(os.path.join(tmp, split, n), exist_ok=True)
            for ds, src, i in items:
                img, label = ds[i]
                img.save(os.path.join(tmp, split, names[int(label)], f'{src}_{i:05d}.png'))
            print(f'CIFAR-100N {split}: {len(items)} images')
        human = {f'train_{i:05d}.png': int(y) for i, y in enumerate(labels['noisy_label'])}
        with open(os.path.join(tmp, HUMAN_LABELS), 'w') as f:
            json.dump(human, f)
        for split in parts:
            target = os.path.join(self.dataset_dir, split)
            if not os.path.exists(target):
                os.rename(os.path.join(tmp, split), target)
        target = os.path.join(self.dataset_dir, HUMAN_LABELS)
        if not os.path.exists(target):
            os.replace(os.path.join(tmp, HUMAN_LABELS), target)
        shutil.rmtree(tmp, ignore_errors=True)
        wrong = sum(a != b for a, b in zip(labels['clean_label'], labels['noisy_label']))
        print(f'CIFAR-100N folders done; human labels wrong on {wrong}/{len(human)} training images')
