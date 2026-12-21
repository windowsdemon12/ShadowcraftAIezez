import argparse
from .knowledge import answer_question

def main():
    parser = argparse.ArgumentParser(description="Answer with ShadowcraftAI knowledge base")
    parser.add_argument("--prompt", default="Cześć")
    parser.add_argument("--tokens", type=int, default=180, help="Kept for compatibility with the existing panel.")
    args = parser.parse_args()

    answer, confidence, source = answer_question(args.prompt)
    print(answer)

if __name__ == "__main__":
    main()
