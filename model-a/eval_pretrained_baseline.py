#!/usr/bin/env python3
"""Pre-trained baseline for Model A (CS663 Project 2, Dog Training Assistant).

The course spec asks for test results on the pre-trained model so they can
be compared with the fine-tuned one. For Model A the pre-trained model is
the ImageNet MobileNetV3Small backbone used as-is (frozen), with only a new
4-class head trained on top. That is exactly phase 1 of train_model_a.py.

What this script does:
  1. Imports train_model_a.py (its main() is behind a __main__ guard, so
     importing it does not start training) and reuses its data loading,
     model building and compile/fit code unchanged: same provenance-based
     v4 split (626 / 139 / 235), seed 42, same augmentation, Adam 1e-3,
     up to 20 epochs, early stopping on val_accuracy (patience 4, restore
     best weights).
  2. Trains phase 1 only. Phase 2 (unfreezing the top backbone layers) is
     skipped, so the backbone weights stay the ImageNet ones.
  3. Evaluates the 235 held-out test images once: accuracy, macro-F1,
     per-class precision / recall / F1, confusion matrix.
  4. Computes the majority-class floor on the test set.
  5. Recomputes the fine-tuned model's metrics from test_predictions.json
     (the saved per-image predictions of model_a.keras) in the same format.
  6. Writes pretrained_baseline.json and pretrained_baseline.md here.

It does not touch model_a.keras, model_a.tflite, metrics.json or any other
existing output. The phase-1 checkpoint goes to a temporary folder.

Run:  <venv with tensorflow>/bin/python eval_pretrained_baseline.py
"""
import json
import os
import platform
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import train_model_a as tma  # noqa: E402  (sets the seeds on import)
import tensorflow as tf  # noqa: E402
import keras  # noqa: E402

CLASS_NAMES = tma.CLASS_NAMES
N = len(CLASS_NAMES)


def metrics_from_labels(y_true, y_pred):
    cm = np.zeros((N, N), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1
    per_class = {}
    f1s = []
    for i, name in enumerate(CLASS_NAMES):
        tp = int(cm[i, i])
        col = int(cm[:, i].sum())
        row = int(cm[i, :].sum())
        prec = tp / col if col else 0.0
        rec = tp / row if row else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        f1s.append(f1)
        per_class[name] = {"precision": round(prec, 4),
                           "recall": round(rec, 4),
                           "f1": round(f1, 4),
                           "correct": tp, "support": row}
    correct = int(np.trace(cm))
    total = int(cm.sum())
    return {"accuracy": round(correct / total, 4),
            "correct": correct, "total": total,
            "macro_f1": round(float(np.mean(f1s)), 4),
            "per_class": per_class,
            "confusion_matrix": {"labels": CLASS_NAMES,
                                 "rows_true_cols_pred": cm.tolist()}}


def main():
    t_start = time.time()
    # Same call order as train_model_a.main() so the seeded RNG streams
    # line up as closely as possible with the original run.
    splits = {s: tma.load_split(s) for s in ("train", "validation", "test")}
    for s, (p, l, _) in splits.items():
        counts = {CLASS_NAMES[c]: int((l == c).sum()) for c in range(N)}
        print(f"{s}: {len(p)} images {counts}")
    train_ds = tma.make_ds(*splits["train"][:2], training=True)
    val_ds = tma.make_ds(*splits["validation"][:2], training=False)
    test_ds = tma.make_ds(*splits["test"][:2], training=False)

    backbone, core, model = tma.build_models()
    assert backbone.trainable is False
    trainable = sum(int(np.prod(v.shape)) for v in model.trainable_variables)
    print(f"phase 1 only: backbone frozen, trainable params {trainable}")

    ckpt_dir = tempfile.mkdtemp(prefix="model_a_phase1_")
    ckpt = os.path.join(ckpt_dir, "best.keras")
    hist = tma.compile_and_fit(model, train_ds, val_ds, tma.PHASE1_EPOCHS,
                               1e-3, "phase1", ckpt)
    val_hist = [float(v) for v in hist["val_accuracy"]]
    best_epoch = int(np.argmax(val_hist)) + 1  # first max, as EarlyStopping

    # ---- evaluate (weights restored to the best phase-1 epoch) --------
    test_paths, test_labels, _ = splits["test"]
    test_pred = core.predict(test_ds, verbose=0).argmax(axis=1)
    val_pred = core.predict(val_ds, verbose=0).argmax(axis=1)
    val_labels = splits["validation"][1]
    val_acc = float((val_pred == val_labels).mean())
    pre = metrics_from_labels(test_labels, test_pred)
    print(f"PRETRAINED (phase 1 only)  val_acc={val_acc:.4f}  "
          f"test_acc={pre['accuracy']:.4f}  macro_f1={pre['macro_f1']:.4f}")

    # ---- majority-class floor on test ----------------------------------
    test_counts = [int((test_labels == c).sum()) for c in range(N)]
    train_labels = splits["train"][1]
    train_counts = [int((train_labels == c).sum()) for c in range(N)]
    largest_test = int(np.argmax(test_counts))
    train_major = int(np.argmax(train_counts))
    floor = {
        "test_class_counts": dict(zip(CLASS_NAMES, test_counts)),
        "largest_test_class": CLASS_NAMES[largest_test],
        "largest_test_class_note": ("sitting, lying_down and walking tie at "
                                    "62; any of them gives the same floor"),
        "accuracy_always_largest_test_class":
            round(test_counts[largest_test] / len(test_labels), 4),
        "correct": test_counts[largest_test], "total": int(len(test_labels)),
        "train_majority_class": CLASS_NAMES[train_major],
        "accuracy_always_train_majority_class":
            round(test_counts[train_major] / len(test_labels), 4),
    }

    # ---- fine-tuned model from its saved test predictions ---------------
    ft_rows = json.load(open(HERE / "test_predictions.json"))
    test_rows = splits["test"][2]
    assert [r["dest"] for r in ft_rows] == [r["dest"] for r in test_rows], \
        "test_predictions.json order differs from the provenance test split"
    ft_true = [tma.CLASS_IDX[r["true"]] for r in ft_rows]
    ft_pred = [tma.CLASS_IDX[r["pred"]] for r in ft_rows]
    assert ft_true == [int(x) for x in test_labels]
    ft = metrics_from_labels(ft_true, ft_pred)
    orig = json.load(open(HERE / "metrics.json"))
    assert abs(ft["accuracy"] - orig["test_accuracy"]) < 1e-4, \
        (ft["accuracy"], orig["test_accuracy"])
    assert (ft["confusion_matrix"]["rows_true_cols_pred"]
            == orig["confusion_matrix"]["rows_true_cols_pred"])
    ft["val_accuracy"] = orig["val_accuracy"]
    ft["source"] = "test_predictions.json (matches metrics.json)"

    # ---- original run's phase 1, from history.json / train.log ---------
    oh = json.load(open(HERE / "history.json"))
    o_val = oh["phases"]["phase1"]["val_accuracy"]
    o_best = int(np.argmax(o_val)) + 1
    # Does the re-run reproduce the original phase-1 log? Compare every
    # logged series epoch by epoch at 4 decimals (the precision of train.log).
    series = ("accuracy", "loss", "val_accuracy", "val_loss")
    same_len = len(hist["loss"]) == len(oh["phases"]["phase1"]["loss"])
    max_diff = {k: (round(float(np.max(np.abs(
                    np.array(hist[k], dtype=float)
                    - np.array(oh["phases"]["phase1"][k], dtype=float)))), 6)
                    if same_len else None) for k in series}
    matches_4dp = same_len and all(
        [round(float(a), 4) for a in hist[k]]
        == [round(float(b), 4) for b in oh["phases"]["phase1"][k]]
        for k in series)
    original_phase1 = {
        "epochs_run": len(o_val),
        "val_accuracy_last_epoch": round(o_val[-1], 4),
        "best_epoch": o_best,
        "val_accuracy_best_epoch": round(o_val[o_best - 1], 4),
        "test_accuracy": None,
        "note": ("The original run did not evaluate the test set after "
                 "phase 1. Early stopping restored the best epoch's "
                 "weights before phase 2 started."),
    }

    out = {
        "what": ("Model A pre-trained baseline: ImageNet MobileNetV3Small "
                 "backbone frozen, only the new 4-class head trained "
                 "(phase 1 of train_model_a.py, re-run on its own)"),
        "recipe": {"seed": tma.SEED, "img_size": tma.IMG_SIZE,
                   "batch": tma.BATCH, "dropout": tma.DROPOUT,
                   "lr": 1e-3, "max_epochs": tma.PHASE1_EPOCHS,
                   "early_stopping": "val_accuracy, patience 4, "
                                     "restore best weights",
                   "augmentation": "flip, rotation 0.08, zoom 0.10, "
                                   "brightness 0.15",
                   "trainable_params": trainable,
                   "split": "real-data-v4/provenance.json "
                            "(train 626 / validation 139 / test 235)"},
        "environment": {"python": platform.python_version(),
                        "tensorflow": tf.__version__,
                        "keras": keras.__version__,
                        "machine": f"{platform.system()} "
                                   f"{platform.machine()}, CPU",
                        "runtime_s": round(time.time() - t_start)},
        "pretrained_phase1_rerun": {
            "epochs_run": len(val_hist),
            "val_accuracy_per_epoch": [round(v, 4) for v in val_hist],
            "best_epoch": best_epoch,
            "val_accuracy_best_epoch": round(val_hist[best_epoch - 1], 4),
            "val_accuracy_last_epoch": round(val_hist[-1], 4),
            "val_accuracy_evaluated": round(val_acc, 4),
            "matches_original_phase1_log_4dp": bool(matches_4dp),
            "max_abs_diff_vs_original_history": max_diff,
            "test": pre,
        },
        "original_phase1": original_phase1,
        "fine_tuned": ft,
        "majority_class_floor": floor,
    }
    json.dump(out, open(HERE / "pretrained_baseline.json", "w"), indent=1)
    write_md(out)
    print("wrote pretrained_baseline.json and pretrained_baseline.md")


def pct(x):
    return f"{100 * x:.1f}%"


def write_md(o):
    pre = o["pretrained_phase1_rerun"]
    pt = pre["test"]
    ft = o["fine_tuned"]
    op = o["original_phase1"]
    fl = o["majority_class_floor"]
    env = o["environment"]
    L = []
    L.append("# Model A - pre-trained baseline vs fine-tuned")
    L.append("")
    L.append("The pre-trained model here is the ImageNet MobileNetV3Small "
             "backbone with its weights frozen. Only a new 4-class head "
             "(GAP, dropout 0.3, dense 4) is trained on the v4 train split. "
             "This is phase 1 of `train_model_a.py`. The fine-tuned model is "
             "the shipped `model_a.keras` (phase 1 then phase 2, top 30 "
             "backbone layers unfrozen). The ImageNet model on its own "
             "predicts 1,000 object classes and has no posture classes, so "
             "a new head is the smallest change that lets it be scored on "
             "this task.")
    L.append("")
    L.append("Both are scored on the same 235 held-out v4 test images.")
    L.append("")
    L.append("## Test set (235 images)")
    L.append("")
    L.append("| Model | Test accuracy | Macro-F1 | Val accuracy |")
    L.append("|---|---|---|---|")
    L.append(f"| Majority-class floor (always predict one of the 62-image "
             f"classes) | {fl['accuracy_always_largest_test_class']:.4f} "
             f"({fl['correct']}/{fl['total']}) | - | - |")
    L.append(f"| Pre-trained, frozen backbone (phase 1 only, re-run) | "
             f"{pt['accuracy']:.4f} ({pt['correct']}/{pt['total']}) | "
             f"{pt['macro_f1']:.4f} | {pre['val_accuracy_evaluated']:.4f} |")
    L.append(f"| Fine-tuned (phase 1 + phase 2, `model_a.keras`) | "
             f"{ft['accuracy']:.4f} ({ft['correct']}/{ft['total']}) | "
             f"{ft['macro_f1']:.4f} | {ft['val_accuracy']:.4f} |")
    L.append("")
    L.append("Per-class recall on test:")
    L.append("")
    L.append("| Class | Support | Pre-trained recall | Fine-tuned recall |")
    L.append("|---|---|---|---|")
    for c in CLASS_NAMES:
        a = pt["per_class"][c]
        b = ft["per_class"][c]
        L.append(f"| {c} | {a['support']} | {a['recall']:.3f} "
                 f"({a['correct']}/{a['support']}) | {b['recall']:.3f} "
                 f"({b['correct']}/{b['support']}) |")
    L.append("")
    L.append("Confusion matrices (rows = true, cols = predicted; order "
             "sitting, standing, lying_down, walking):")
    L.append("")
    L.append("```")
    L.append(f"pre-trained: {pt['confusion_matrix']['rows_true_cols_pred']}")
    L.append(f"fine-tuned:  {ft['confusion_matrix']['rows_true_cols_pred']}")
    L.append("```")
    L.append("")
    L.append(f"The floor uses the largest test class. sitting, lying_down and "
             f"walking each have 62 images, so any of them gives "
             f"{fl['correct']}/{fl['total']}. Always predicting the largest "
             f"train class ({fl['train_majority_class']}) would score "
             f"{fl['accuracy_always_train_majority_class']:.4f} on test.")
    L.append("")
    L.append("## Phase 1 validation: this re-run vs the original run")
    L.append("")
    L.append("| | Epochs run | Best epoch | Val acc at best epoch | "
             "Val acc at last epoch |")
    L.append("|---|---|---|---|---|")
    L.append(f"| Original run (`train.log`, `history.json`) | "
             f"{op['epochs_run']} | {op['best_epoch']} | "
             f"{op['val_accuracy_best_epoch']:.4f} | "
             f"{op['val_accuracy_last_epoch']:.4f} |")
    L.append(f"| This re-run | {pre['epochs_run']} | {pre['best_epoch']} | "
             f"{pre['val_accuracy_best_epoch']:.4f} | "
             f"{pre['val_accuracy_last_epoch']:.4f} |")
    L.append("")
    L.append("Early stopping restores the best epoch's weights, so the "
             "pre-trained test numbers above come from the re-run's best "
             f"epoch ({pre['best_epoch']}). In the original run the weights "
             f"carried into phase 2 were also from epoch {op['best_epoch']} "
             f"(val {op['val_accuracy_best_epoch']:.4f}); "
             f"{op['val_accuracy_last_epoch']:.4f} is the last phase-1 epoch. "
             "The original run never scored the test set after phase 1, "
             "which is why this re-run was needed.")
    L.append("")
    L.append("## Notes")
    L.append("")
    if pre["matches_original_phase1_log_4dp"]:
        repro = ("The re-run reproduced the original phase-1 log: train "
                 "accuracy, train loss, val accuracy and val loss match "
                 "`history.json` to 4 decimal places for every epoch. ")
    else:
        repro = ("The re-run does not match the original phase-1 log "
                 "exactly (largest per-epoch differences are in "
                 "`pretrained_baseline.json`). Seeded TF training is not "
                 "bit-identical across machines and library versions. ")
    L.append("- This is a separate re-run of phase 1 with the same seed, "
             "split, augmentation, optimizer and callbacks, using the code "
             "imported from `train_model_a.py`. The original ran on a Linux "
             "machine, CPU only (`train.log`); this one ran on "
             f"{env['machine']} with Python {env['python']}, TensorFlow "
             f"{env['tensorflow']} and Keras {env['keras']}. " + repro +
             "It is still a newly trained model, not a saved copy of the "
             "original phase-1 weights (those were not kept), so the "
             "pre-trained test numbers belong to this re-run.")
    L.append("- The fine-tuned row is recomputed from `test_predictions.json` "
             "and matches `metrics.json` (accuracy and confusion matrix are "
             "checked in the script).")
    L.append("- The test set was used only for scoring. No choice in either "
             "run was made on test results.")
    L.append("")
    L.append("Script: `eval_pretrained_baseline.py`. Full numbers: "
             "`pretrained_baseline.json`.")
    L.append("")
    (HERE / "pretrained_baseline.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
