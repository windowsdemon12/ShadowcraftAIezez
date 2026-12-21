from dataclasses import dataclass

@dataclass
class Config:
    data_path: str = "data/tiny_corpus.txt"
    checkpoint_path: str = "checkpoints/shadowcraftai.pt"
    seed: int = 42
    batch_size: int = 16
    block_size: int = 96
    max_steps: int = 1200
    eval_interval: int = 200
    learning_rate: float = 3e-4
    eval_batches: int = 8
    n_embd: int = 64
    n_head: int = 4
    n_layer: int = 2
    dropout: float = 0.1
