import argparse
import torch
from .model import ShadowcraftTransformer
from .tokenizer import CharTokenizer

def main():
    parser = argparse.ArgumentParser(description="Generate a reply with ShadowcraftAI")
    parser.add_argument("--prompt", default="Cześć")
    parser.add_argument("--tokens", type=int, default=180)
    parser.add_argument("--temperature", type=float, default=0.65)
    parser.add_argument("--top-k", type=int, default=8)
    parser.add_argument("--checkpoint", default="checkpoints/shadowcraftai.pt")
    args = parser.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    ckpt = torch.load(args.checkpoint, map_location=device, weights_only=False)
    tokenizer = CharTokenizer.from_dict(ckpt["tokenizer"])
    class SavedConfig: pass
    cfg = SavedConfig()
    for key, value in ckpt["config"].items():
        setattr(cfg, key, value)
    model = ShadowcraftTransformer(cfg, tokenizer.vocab_size).to(device)
    model.load_state_dict(ckpt["model"])
    model.eval()
    prompt = f"### Użytkownik:\n{args.prompt.strip()}\n### ShadowcraftAI:\n"
    unknown = sorted(set(prompt) - set(tokenizer.stoi))
    if unknown:
        print("Pytanie zawiera znaki spoza słownika modelu: " + repr(unknown))
        return
    idx = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long, device=device)
    generated = []
    with torch.no_grad():
        for _ in range(max(1, min(args.tokens, 300))):
            context = idx[:, -cfg.block_size:]
            logits, _ = model(context)
            logits = logits[:, -1, :] / max(args.temperature, 0.05)
            if 0 < args.top_k < logits.size(-1):
                values, _ = torch.topk(logits, args.top_k)
                logits[logits < values[:, [-1]]] = float("-inf")
            next_id = torch.multinomial(torch.softmax(logits, dim=-1), 1)
            idx = torch.cat((idx, next_id), dim=1)
            generated.append(int(next_id.item()))
            decoded = tokenizer.decode(generated)
            if "### Użytkownik:" in decoded:
                print(decoded.split("### Użytkownik:", 1)[0].strip())
                return
    print(tokenizer.decode(generated).strip())

if __name__ == "__main__":
    main()
