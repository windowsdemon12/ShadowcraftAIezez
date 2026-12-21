# ShadowcraftAI

**Version:** 0.5.0  
An experimental decoder-only Transformer trained from scratch with Python and PyTorch.

## What changed in 0.5

- Added a structured Polish question-and-answer section to the training corpus.
- Generation now wraps a prompt in a simple user/assistant chat format.
- Increased context length and model capacity modestly.
- Added a clearer separation between a user prompt and the generated assistant continuation.

## Quick start

Python 3.10+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m shadowcraftai.train
python -m shadowcraftai.generate --prompt "Czym jest Python?"
python -m shadowcraftai.evaluate
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## Project layout

- `shadowcraftai/config.py` — model and training settings
- `shadowcraftai/tokenizer.py` — character tokenizer
- `shadowcraftai/model.py` — causal Transformer
- `shadowcraftai/data.py` — corpus loading and train/validation split
- `shadowcraftai/train.py` — training and checkpoint saving
- `shadowcraftai/generate.py` — chat-style text generation
- `shadowcraftai/evaluate.py` — held-out loss evaluation
- `data/tiny_corpus.txt` — starter prose and Q&A examples

## Honest limitations

This is still a small from-scratch experiment, not a capable general-purpose assistant. The corpus is small, the tokenizer is character-level, and the model has no pretrained knowledge. It may repeat examples, produce incorrect answers, or fail on questions that differ from its training data. A larger architecture alone cannot solve the data and compute requirements.

The next major engineering steps are a subword tokenizer, a larger legally usable dataset, a held-out evaluation suite, and more capable training hardware. Generated text must not be treated as verified fact, and generated code or commands must never be executed automatically.
