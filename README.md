# ShadowcraftAI

**Version:** 0.6.0 (hybrid project)

ShadowcraftAI now has two tracks:

1. **From-scratch research model** — the original small PyTorch character-level Transformer, kept for learning and experiments.
2. **Instruction assistant track** — Qwen3-0.6B with optional QLoRA/LoRA adapters, intended to become the useful conversational assistant.

## Recommended next step: run the Colab fine-tuning notebook

Open [ShadowcraftAI LoRA Training notebook](https://colab.research.google.com/github/windowsdemon12/ShadowcraftAIezez/blob/main/notebooks/ShadowcraftAI_LoRA_Training.ipynb).

1. Open the notebook in Google Colab.
2. In Colab, select **Runtime → Change runtime type → T4 GPU** (if available).
3. Run the cells from top to bottom.
4. Sign in to Google Drive when asked. The trained adapter is saved under `MyDrive/ShadowcraftAI/qwen3-0.6b-lora`.

The notebook uses **Qwen/Qwen3-0.6B** as its pretrained base and trains small LoRA adapters with 4-bit quantization. It does not train the 600M-parameter base model from scratch.

## Training data

- `data/shadowcraft_instructions.jsonl` — starter examples in conversational message format.
- Add more varied, high-quality examples before expecting a meaningful improvement.
- Keep a separate test set that is not used for training.
- Use only data you have permission to use. Avoid personal or confidential information.

The current starter dataset is deliberately small. It is enough to test the pipeline, **not** enough to create a highly capable assistant. Fine-tuning mainly teaches response style and task patterns; it does not reliably add broad new factual knowledge.

## Original from-scratch experiment

The original character-level Transformer remains available:

```bash
pip install -r requirements.txt
python -m shadowcraftai.train
python -m shadowcraftai.generate --prompt "Czym jest Python?"
python -m shadowcraftai.evaluate
```

It is an educational experiment and should not be confused with the Qwen3-based assistant.

## Project layout

- `shadowcraftai/` — original PyTorch experiment
- `data/tiny_corpus.txt` — original character-model corpus
- `data/shadowcraft_instructions.jsonl` — instruction fine-tuning starter data
- `notebooks/ShadowcraftAI_LoRA_Training.ipynb` — Colab QLoRA training workflow

## Honest limitations

A small adapter cannot turn a 0.6B model into a frontier-level assistant. Quality depends on the base model, dataset quality and size, training settings, and evaluation. Colab GPU availability and session limits can vary. The adapter is saved to Drive so it can be retained after a Colab session ends.
