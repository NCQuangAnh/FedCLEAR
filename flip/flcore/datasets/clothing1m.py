import os

from .base import DataPreProcess
from .utils import check_dirs_exist

HUMAN_LABELS = 'human_labels.json'

# Clothing1M class ids 0..13 (category_names_eng.txt) and the names given to CLIP
CLASSNAMES = ['t-shirt', 'shirt', 'knitwear', 'chiffon', 'sweater', 'hoodie', 'windbreaker',
              'jacket', 'down coat', 'suit', 'shawl', 'dress', 'vest', 'underwear']
# folder names sort in class-id order, so ImageFolder index = Clothing1M label id
FOLDERS = [f'{i:02d}_{n.replace(" ", "_")}' for i, n in enumerate(CLASSNAMES)]


class Clothing1M(DataPreProcess):
    """Clothing1M subset with both a clean and a noisy label (Xiao et al., CVPR 2015).

    Built offline by tools/extract_clothing1m.py from the official archives:
      train = the clean-train images that also carry a noisy label (24,637; 38.3% noisy wrong),
      val   = the official clean val set (14,313), test = the official clean test set (10,526).
    Folders hold the CLEAN labels, so few-shot and Dirichlet splits match the clean run of the
    same seed. human_labels.json (file name -> noisy label) is used by --noise_type human, as on
    CIFAR-100N. The dataset licence forbids redistribution: keep any upload private.
    """

    dataset_dir = "clothing1m"

    def __init__(self, dataset_path, seed):
        self.dataset_dir = dataset_path
        self.seed = seed

    def preprocess(self,):
        if (check_dirs_exist(self.dataset_dir, ['train', 'val', 'test'])
                and os.path.isfile(os.path.join(self.dataset_dir, HUMAN_LABELS))):
            print('Dataset has already been preprocessed!')
            return
        raise FileNotFoundError(
            f'{self.dataset_dir} has no train/val/test folders or {HUMAN_LABELS}; build them with '
            'tools/extract_clothing1m.py (the images cannot be downloaded automatically)')

    @property
    def class_names(self,):
        return list(FOLDERS)

    @property
    def real_class_names(self,):
        return dict(zip(FOLDERS, CLASSNAMES))
