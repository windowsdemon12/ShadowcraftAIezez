from dataclasses import dataclass

@dataclass
class Config:
    data_path: str = "data/tiny_corpus.txt"
    checkpoint_path: str = "checkpoints/shadowcraftai.pt"
    seed: int = 42
    batch_size: int = 32
    block_size: int = 96
    max_steps: int = 600
    eval_interval: int = 100
    learning_rate: float = 3e-4
    eval_batches: int = 20
    n_embd: int = 96
    n_head: int = 4
    n_layer: int = 2
    dropout: float = 0.1
