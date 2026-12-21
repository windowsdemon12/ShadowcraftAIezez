from dataclasses import dataclass

@dataclass
class Config:
    data_path: str = "data/tiny_corpus.txt"
    checkpoint_path: str = "checkpoints/shadowcraftai.pt"
    seed: int = 42
    batch_size: int = 16
    block_size: int = 128
    max_steps: int = 1800
    eval_interval: int = 300
    learning_rate: float = 2e-4
    eval_batches: int = 8
    n_embd: int = 80
    n_head: int = 4
    n_layer: int = 2
    dropout: float = 0.1
