# ShadowcraftAI

**Version:** 0.3.0  
An experimental, educational decoder-only Transformer written in Python and PyTorch.

> This is a tiny model-training project, not a capable general-purpose assistant yet. It learns only patterns present in its training text.

## Quick start

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows:
# .venv\\Scripts\\activate
pip install -r requirements.txt
python -m shadowcraftai.train
python -m shadowcraftai.generate --prompt "Cześć"
python -m shadowcraftai.evaluate
```

On Google Colab, install requirements (or `pip install torch`) and run the same module commands from the repository directory.

## Project layout

- `shadowcraftai/config.py` — model and training settings
- `shadowcraftai/tokenizer.py` — simple character tokenizer
- `shadowcraftai/model.py` — causal Transformer
- `shadowcraftai/data.py` — corpus loading and train/validation split
- `shadowcraftai/train.py` — training and checkpoint saving
- `shadowcraftai/generate.py` — text generation
- `shadowcraftai/evaluate.py` — held-out loss evaluation
- `data/tiny_corpus.txt` — small starter corpus

## Important limitations

The starter corpus is deliberately tiny and is only for verifying that the training pipeline works. It cannot teach broad Polish, programming, factual knowledge, or reliable reasoning. For meaningful experiments, add legally usable, high-quality text to the corpus and keep a separate validation set.

The tokenizer is character-level for simplicity. Later versions can replace it with BPE or another subword tokenizer. Training from scratch at useful scale requires substantial data and compute.

## Checkpoints

Training writes `checkpoints/shadowcraftai.pt`. The checkpoint contains model weights, model configuration, and tokenizer vocabulary.

## Safety

Treat generated text as untrusted output. Do not execute generated code or commands automatically.
