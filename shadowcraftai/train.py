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
    print(f"ShadowcraftAI 0.5.0 | device: {device}")

    text = load_corpus(cfg.data_path)
    tokenizer = CharTokenizer(text)
    train_data, val_data = split_data(text, tokenizer)
    model = ShadowcraftTransformer(cfg, tokenizer.vocab_size).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=cfg.learning_rate)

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

    model.train()
    for step in range(cfg.max_steps + 1):
        if step % cfg.eval_interval == 0:
            train_loss = estimate(train_data)
            val_loss = estimate(val_data)
            print(f"step {step:4d} | train loss {train_loss:.4f} | val loss {val_loss:.4f}")
        if step == cfg.max_steps:
            break
        xb, yb = get_batch(train_data, cfg.batch_size, cfg.block_size, device)
        _, loss = model(xb, yb)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

    checkpoint = {
        "model": model.state_dict(),
        "config": cfg.__dict__,
        "tokenizer": tokenizer.to_dict(),
    }
    path = Path(cfg.checkpoint_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(checkpoint, path)
    print(f"Saved checkpoint: {path}")

if __name__ == "__main__":
    main()
