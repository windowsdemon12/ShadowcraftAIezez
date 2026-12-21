import torch
from .model import ShadowcraftTransformer
from .tokenizer import CharTokenizer
from .data import load_corpus, split_data, get_batch

def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    ckpt = torch.load("checkpoints/shadowcraftai.pt", map_location=device, weights_only=False)
    tokenizer = CharTokenizer.from_dict(ckpt["tokenizer"])

    class SavedConfig:
        pass
    cfg = SavedConfig()
    for key, value in ckpt["config"].items():
        setattr(cfg, key, value)

    text = load_corpus(cfg.data_path)
    _, val_data = split_data(text, tokenizer)
    model = ShadowcraftTransformer(cfg, tokenizer.vocab_size).to(device)
    model.load_state_dict(ckpt["model"])
    model.eval()

    losses = []
    with torch.no_grad():
        for _ in range(ckpt["config"]["eval_batches"]):
            xb, yb = get_batch(val_data, cfg.batch_size, cfg.block_size, device)
            _, loss = model(xb, yb)
            losses.append(loss.item())
    print(f"Validation loss: {sum(losses) / len(losses):.4f}")

if __name__ == "__main__":
    main()
