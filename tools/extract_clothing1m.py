"""Extract the Clothing1M subset used by the real-noise study.

Subset = clean test + clean val + the clean-train images that also carry a
noisy label (these give a train pool with both labels, so true client noise
can be measured). About 49.5k images.

Input: a folder holding the image archives as downloaded, either the raw
`N.tar` files or the zip parts Google Drive makes when a folder is downloaded
(the zips may contain the tars). Archives are read as streams; nothing else
is unpacked.

Output (what flcore/datasets/clothing1m.py reads; upload this folder as a PRIVATE Kaggle
dataset, the licence forbids redistribution):
  <out>/{train,val,test}/<NN_class>/<file>.jpg   folders = clean label
  <out>/human_labels.json                        train file name -> noisy label
  <out>/labels.json                              the lists with original keys, for checks

Usage:
  python tools/extract_clothing1m.py --ann clothing1M/ann --src <archives dir> --out <subset dir>
"""
import argparse
import json
import os
import tarfile
import zipfile

# must match flip/flcore/datasets/clothing1m.py (not imported: that pulls in torch)
HUMAN_LABELS = "human_labels.json"
CLASSNAMES = ["t-shirt", "shirt", "knitwear", "chiffon", "sweater", "hoodie", "windbreaker",
              "jacket", "down coat", "suit", "shawl", "dress", "vest", "underwear"]
FOLDERS = [f"{i:02d}_{n.replace(' ', '_')}" for i, n in enumerate(CLASSNAMES)]


def read_kv(path):
    with open(path) as f:
        return dict(line.split() for line in f if line.strip())


def read_keys(path):
    with open(path) as f:
        return [line.strip() for line in f if line.strip()]


def build_lists(ann):
    clean = read_kv(os.path.join(ann, "clean_label_kv.txt"))
    noisy = read_kv(os.path.join(ann, "noisy_label_kv.txt"))
    test = read_keys(os.path.join(ann, "clean_test_key_list.txt"))
    val = read_keys(os.path.join(ann, "clean_val_key_list.txt"))
    ctrain = read_keys(os.path.join(ann, "clean_train_key_list.txt"))
    train = [k for k in ctrain if k in noisy]
    return {
        "train": [[k, int(clean[k]), int(noisy[k])] for k in train],
        "val": [[k, int(clean[k])] for k in val],
        "test": [[k, int(clean[k])] for k in test],
    }


def flat(key):
    return key[len("images/"):].replace("/", "_")


def destinations(lists, out):
    dst = {}
    for split, rows in lists.items():
        for r in rows:
            dst.setdefault(r[0], []).append(os.path.join(out, split, FOLDERS[r[1]], flat(r[0])))
    return dst


def write(data, paths):
    for d in paths:
        os.makedirs(os.path.dirname(d), exist_ok=True)
        with open(d, "wb") as f:
            f.write(data)


def to_key(name):
    """Archive member name -> key as in the label files (images/7/42/x.jpg). The official tars
    hold 7/42/x.jpg without the images/ prefix; other packings may keep it."""
    name = name.replace("\\", "/")
    i = name.find("images/")
    if i >= 0:
        return name[i:]
    while name.startswith("./"):
        name = name[2:]
    return "images/" + name


def save_members(tf, need, done):
    for m in tf:
        if not m.isfile():
            continue
        key = to_key(m.name)
        if key not in need or key in done:
            continue
        with tf.extractfile(m) as fsrc:
            write(fsrc.read(), need[key])
        done.add(key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ann", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    lists = build_lists(a.ann)
    need = destinations(lists, a.out)
    os.makedirs(a.out, exist_ok=True)
    done = {k for k, ds in need.items() if all(os.path.exists(d) for d in ds)}
    print(f"need {len(need)} images, already have {len(done)}")

    for fn in sorted(os.listdir(a.src)):
        p = os.path.join(a.src, fn)
        if fn.endswith(".tar"):
            with tarfile.open(p, "r|*") as tf:
                save_members(tf, need, done)
        elif fn.endswith(".zip"):
            with zipfile.ZipFile(p) as zf:
                for zi in zf.infolist():
                    if zi.filename.endswith(".tar"):
                        with zf.open(zi) as fz, tarfile.open(fileobj=fz, mode="r|*") as tf:
                            save_members(tf, need, done)
                    elif not zi.is_dir():
                        key = to_key(zi.filename)
                        if key in need and key not in done:
                            with zf.open(zi) as fsrc:
                                write(fsrc.read(), need[key])
                            done.add(key)
        else:
            continue
        print(f"{fn}: have {len(done)}/{len(need)}")

    with open(os.path.join(a.out, "labels.json"), "w") as f:
        json.dump(lists, f)
    human = {flat(k): noisy for k, _, noisy in lists["train"]}
    assert len(human) == len(lists["train"]), "train file names collide after flattening"
    with open(os.path.join(a.out, HUMAN_LABELS), "w") as f:
        json.dump(human, f)
    for split in lists:          # ImageFolder needs every class folder, even if empty
        for fo in FOLDERS:
            os.makedirs(os.path.join(a.out, split, fo), exist_ok=True)
    missing = len(need) - len(done)
    print(f"done: {len(done)}/{len(need)} images, missing {missing}")


if __name__ == "__main__":
    main()
