import argparse
import torch
from .model import ShadowcraftTransformer
from .tokenizer import CharTokenizer

def main():
    parser = argparse.ArgumentParser(description="Generate text with ShadowcraftAI")
    parser.add_argument("--prompt", default="Cześć")
    parser.add_argument("--tokens", type=int, default=250)
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--checkpoint", default="checkpoints/shadowcraftai.pt")
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    ckpt = torch.load(args.checkpoint, map_location=device, weights_only=False)
    tokenizer = CharTokenizer.from_dict(ckpt["tokenizer"])
    cfg_data = ckpt["config"]

    class SavedConfig:
        pass
    cfg = SavedConfig()
    for key, value in cfg_data.items():
        setattr(cfg, key, value)

    model = ShadowcraftTransformer(cfg, tokenizer.vocab_size).to(device)
    model.load_state_dict(ckpt["model"])
    model.eval()

    safe_prompt = "".join(ch for ch in args.prompt if ch in tokenizer.stoi)
    if not safe_prompt:
        safe_prompt = tokenizer.chars[0]
    idx = torch.tensor([tokenizer.encode(safe_prompt)], dtype=torch.long, device=device)
    output = model.generate(idx, args.tokens, args.temperature)[0].tolist()
    print(tokenizer.decode(output))

if __name__ == "__main__":
    main()
