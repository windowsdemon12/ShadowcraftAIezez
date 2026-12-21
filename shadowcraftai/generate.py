import argparse
import torch
from .model import ShadowcraftTransformer
from .tokenizer import CharTokenizer

def main():
    parser = argparse.ArgumentParser(description="Generate a reply with ShadowcraftAI")
    parser.add_argument("--prompt", default="Cześć")
    parser.add_argument("--tokens", type=int, default=220)
    parser.add_argument("--temperature", type=float, default=0.75)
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

    prompt = f"### Użytkownik:\\n{args.prompt.strip()}\\n### ShadowcraftAI:\\n"
    unknown = sorted(set(prompt) - set(tokenizer.stoi))
    if unknown:
        print("Pytanie zawiera znaki spoza słownika modelu: " + repr(unknown))
        return
    idx = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long, device=device)
    output = model.generate(idx, args.tokens, args.temperature)[0].tolist()
    generated = tokenizer.decode(output)
    print(generated[len(prompt):].split("### Użytkownik:", 1)[0].strip())

if __name__ == "__main__":
    main()
