import random
from pathlib import Path
import torch
from .config import Config
from .data import load_corpus, split_data, get_batch
from .model import ShadowcraftTransformer
from .tokenizer import CharTokenizer

def main():
    cfg = Config()
    random.seed(cfg.seed)
    torch.manual_seed(cfg.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"ShadowcraftAI 0.6 Smart Upgrade | device: {device}")
    text = load_corpus(cfg.data_path)
    tokenizer = CharTokenizer(text)
    train_data, val_data = split_data(text, tokenizer)
    print(f"Corpus: {len(text):,} characters | vocabulary: {tokenizer.vocab_size}")
    model = ShadowcraftTransformer(cfg, tokenizer.vocab_size).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=cfg.learning_rate, weight_decay=0.01)

    @torch.no_grad()
    def estimate(data):
        model.eval()
        losses = []
        for _ in range(cfg.eval_batches):
            xb, yb = get_batch(data, cfg.batch_size, cfg.block_size, device)
            _, loss = model(xb, yb)
            losses.append(loss.item())
        model.train()
        return sum(losses) / len(losses)

    best_val = float("inf")
    model.train()
    for step in range(cfg.max_steps + 1):
        if step % cfg.eval_interval == 0:
            train_loss = estimate(train_data)
            val_loss = estimate(val_data)
            print(f"step {step:4d}/{cfg.max_steps} | train {train_loss:.4f} | validation {val_loss:.4f}")
            if val_loss < best_val:
                best_val = val_loss
                path = Path(cfg.checkpoint_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                torch.save({
                    "model": model.state_dict(),
                    "config": cfg.__dict__,
                    "tokenizer": tokenizer.to_dict(),
                    "version": "0.6.0",
                }, path)
                print(f"Best checkpoint saved: {path}")
        if step == cfg.max_steps:
            break
        xb, yb = get_batch(train_data, cfg.batch_size, cfg.block_size, device)
        _, loss = model(xb, yb)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
    print(f"Training finished. Best validation loss: {best_val:.4f}")

if __name__ == "__main__":
    main()
