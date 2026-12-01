# Model A - pre-trained baseline vs fine-tuned

The pre-trained model here is the ImageNet MobileNetV3Small backbone with its weights frozen. Only a new 4-class head (GAP, dropout 0.3, dense 4) is trained on the v4 train split. This is phase 1 of `train_model_a.py`. The fine-tuned model is the shipped `model_a.keras` (phase 1 then phase 2, top 30 backbone layers unfrozen). The ImageNet model on its own predicts 1,000 object classes and has no posture classes, so a new head is the smallest change that lets it be scored on this task.

Both are scored on the same 235 held-out v4 test images.

## Test set (235 images)

| Model | Test accuracy | Macro-F1 | Val accuracy |
|---|---|---|---|
| Majority-class floor (always predict one of the 62-image classes) | 0.2638 (62/235) | - | - |
| Pre-trained, frozen backbone (phase 1 only, re-run) | 0.6766 (159/235) | 0.6714 | 0.7410 |
| Fine-tuned (phase 1 + phase 2, `model_a.keras`) | 0.7489 (176/235) | 0.7438 | 0.7770 |

Per-class recall on test:

| Class | Support | Pre-trained recall | Fine-tuned recall |
|---|---|---|---|
| sitting | 62 | 0.726 (45/62) | 0.871 (54/62) |
| standing | 49 | 0.592 (29/49) | 0.633 (31/49) |
| lying_down | 62 | 0.823 (51/62) | 0.839 (52/62) |
| walking | 62 | 0.548 (34/62) | 0.629 (39/62) |

Confusion matrices (rows = true, cols = predicted; order sitting, standing, lying_down, walking):

```
pre-trained: [[45, 6, 8, 3], [15, 29, 3, 2], [6, 3, 51, 2], [12, 12, 4, 34]]
fine-tuned:  [[54, 2, 4, 2], [11, 31, 2, 5], [7, 1, 52, 2], [12, 9, 2, 39]]
```

The floor uses the largest test class. sitting, lying_down and walking each have 62 images, so any of them gives 62/235. Always predicting the largest train class (standing) would score 0.2085 on test.

## Phase 1 validation: this re-run vs the original run

| | Epochs run | Best epoch | Val acc at best epoch | Val acc at last epoch |
|---|---|---|---|---|
| Original run (`train.log`, `history.json`) | 15 | 11 | 0.7410 | 0.7338 |
| This re-run | 15 | 11 | 0.7410 | 0.7338 |

Early stopping restores the best epoch's weights, so the pre-trained test numbers above come from the re-run's best epoch (11). In the original run the weights carried into phase 2 were also from epoch 11 (val 0.7410); 0.7338 is the last phase-1 epoch. The original run never scored the test set after phase 1, which is why this re-run was needed.

## Notes

- This is a separate re-run of phase 1 with the same seed, split, augmentation, optimizer and callbacks, using the code imported from `train_model_a.py`. The original ran on a Linux machine, CPU only (`train.log`); this one ran on Darwin arm64, CPU with Python 3.12.16, TensorFlow 2.19.0 and Keras 3.15.1. The re-run reproduced the original phase-1 log: train accuracy, train loss, val accuracy and val loss match `history.json` to 4 decimal places for every epoch. It is still a newly trained model, not a saved copy of the original phase-1 weights (those were not kept), so the pre-trained test numbers belong to this re-run.
- The fine-tuned row is recomputed from `test_predictions.json` and matches `metrics.json` (accuracy and confusion matrix are checked in the script).
- The test set was used only for scoring. No choice in either run was made on test results.

Script: `eval_pretrained_baseline.py`. Full numbers: `pretrained_baseline.json`.
