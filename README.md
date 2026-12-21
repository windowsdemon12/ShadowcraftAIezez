# ShadowcraftAI

**Version:** 0.6.0 — Smart Upgrade

ShadowcraftAI remains the same lightweight, from-scratch PyTorch character-level Transformer. The Streamlit panel and workflow are unchanged: open the web app, train, and test the model.

## Improvements in 0.6
- Expanded the existing Polish corpus with structured Q&A and explanations.
- Increased training steps and adjusted the learning rate.
- Added weight decay and saving the best validation checkpoint.
- Improved text sampling with top-k and a lower default temperature.
- Kept the same Streamlit panel; no separate model, Colab notebook, or new workflow is required.

## Run
```bash
pip install -r requirements.txt
python -m shadowcraftai.train
python -m shadowcraftai.generate --prompt "Czym jest Python?"
python -m shadowcraftai.evaluate
```

## Limitations
This remains a small character-level model trained from scratch. It has no broad pretrained knowledge and cannot reliably reason about arbitrary questions. These changes can improve consistency on topics represented in the corpus, but they do not make it comparable to a large language model. The 0.6 checkpoint must be retrained because the training configuration and corpus changed.
