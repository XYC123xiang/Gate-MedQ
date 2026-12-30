# Data audit (2026-12-16)

## SLAKE (English subset of the public release)

- Official train: 9,835 QA / 586 images (4935 EN + 4900 ZH); English = 4,919 QA / 450 images.
- Validation: 2,099 QA / 174 images; English = 1,053 QA / 96 images.
- Test: 2,094 QA / 180 images; English = 1,061 QA / 96 images.
- Total 14,028 QA, 642 images; 5,232 bilingual KG triples (EN/ZH), 10 question types.
- Answer types in English train: OPEN 2,976 / CLOSED 1,943.
- Official image-level train/val/test split; no train/test image overlap (0).
- Knowledge graph files: `KG/en_organ.csv`, `KG/en_disease.csv`, relations; format `head#relation#tail`.

## VQA-RAD (OctoMed parquet, official 3,515-QA split)

- Train 3,064 QA / 314 images; test 451 QA / 203 images.
- Answer types: train 1,823 CLOSED / 1,241 OPEN; test 272 CLOSED / 179 OPEN.
- 22 training rows share an exact (image, question) pair with the test set (14 unique pairs).
  These were removed for all training/DPO experiments: `vqarad_train_clean.json` has 3,042 rows.
- The public VQA-RAD release also has an OSF JSON with 2,248 entries; we use the OctoMed
  3,515 split to match the commonly used 3,064/451 split.

## Combined training / DPO

- Combined SFT train (SLAKE-EN + cleaned VQA-RAD): 7,961 QA.
- MMedPO preference data: SLAKE 4,919 pairs, VQA-RAD 1,797 pairs = 6,716.
- After removing the one VQA-RAD test-leak pair: 6,715 DPO pairs.
- Image paths:
  - SLAKE: `data/raw/slake/imgs/<img_name>`
  - VQA-RAD: `data/raw/vqa_rad/images_octomed/<image_name>`
- DPO pair JSON files: `data/processed/dpo_pairs_clean.jsonl`.

## KG retrieval (third modality)

- English KG after dropping generic placeholder heads (`organ`, `disease`) and
  placeholder tails (`value`, `not clear`): 2,461 triples, 407 head token keys.
- Retrieval is token n-gram matching of question text against KG heads; the gold
  `triple` field in the QA JSON is NOT used.
- Coverage: SLAKE-EN test 432/1,061 (40.7%), VQA-RAD test 156/451 (34.6%).
- KG clean/conflicting diagnostic sets: 100 per dataset each (constructed from
  the test set only; conflict = replace a retrieved tail with an alternative tail
  of the same relation). Files: `diag_kg_{clean,conflict}_{slake,vqarad}.json`.

## Quality / conflict / missing diagnostics

- 100 stratified test samples (50 SLAKE + 50 VQA-RAD).
- `diag_quality_clean.json`: original images;
  `diag_quality_{gaussian_noise,gaussian_blur,occlusion,low_contrast}.json`:
  4 synthetic corruptions; `diag_missing_image.json`: black image;
  `diag_mismatch_image.json`: question paired with another test image.
- Quality agent: logistic regression on 8 image features (sharpness, contrast,
  brightness, size, flat-region noise, center std, center dark fraction, center
  mean), trained on synthetic corruptions of 200 training images (100 per dataset)
  with 5x5 augmentation (clean + 4 corruptions); test set only used for evaluation.

## Notes

- The VQA-RAD question field in the OctoMed parquet contained the suffix
  "Answer in a short word or phrase."; this suffix was removed for consistency.
- Test sets are never used for SFT, quality thresholds, reference log-probs,
  preference construction, or early stopping.
- Image paths in all processed JSON/JSONL files were normalized to POSIX forward
  slashes for the Linux GPU server.
