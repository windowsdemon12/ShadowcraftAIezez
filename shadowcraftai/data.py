from pathlib import Path
import torch

def load_corpus(path: str):
    text = Path(path).read_text(encoding="utf-8")
    if len(text) < 20:
        raise ValueError("Corpus is too small. Add more text to the data file.")
    return text

def split_data(text: str, tokenizer, train_fraction: float = 0.8):
    ids = torch.tensor(tokenizer.encode(text), dtype=torch.long)
    split = int(len(ids) * train_fraction)
    if split <= 1 or len(ids) - split <= 1:
        raise ValueError("Corpus needs more tokens for a train/validation split.")
    return ids[:split], ids[split:]

def get_batch(data, batch_size: int, block_size: int, device: str):
    if len(data) <= block_size + 1:
        raise ValueError(
            f"Dataset split is too short ({len(data)} tokens) for block_size={block_size}. "
            "Add more training text or reduce block_size."
        )
    starts = torch.randint(len(data) - block_size - 1, (batch_size,))
    x = torch.stack([data[i:i + block_size] for i in starts])
    y = torch.stack([data[i + 1:i + block_size + 1] for i in starts])
    return x.to(device), y.to(device)
