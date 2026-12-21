class CharTokenizer:
    """Minimal character tokenizer for an educational prototype."""

    def __init__(self, text: str):
        self.chars = sorted(set(text))
        if not self.chars:
            raise ValueError("Tokenizer vocabulary is empty.")
        self.stoi = {ch: i for i, ch in enumerate(self.chars)}
        self.itos = {i: ch for ch, i in self.stoi.items()}

    @property
    def vocab_size(self) -> int:
        return len(self.chars)

    def encode(self, text: str) -> list[int]:
        unknown = sorted(set(text) - set(self.stoi))
        if unknown:
            raise ValueError(f"Text contains characters outside vocabulary: {unknown!r}")
        return [self.stoi[ch] for ch in text]

    def decode(self, ids) -> str:
        return "".join(self.itos[int(i)] for i in ids)

    def to_dict(self) -> dict:
        return {"chars": self.chars}

    @classmethod
    def from_dict(cls, data: dict):
        obj = cls.__new__(cls)
        obj.chars = list(data["chars"])
        obj.stoi = {ch: i for i, ch in enumerate(obj.chars)}
        obj.itos = {i: ch for ch, i in obj.stoi.items()}
        return obj
