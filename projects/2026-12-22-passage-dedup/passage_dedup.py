"""Remove repeated RAG passages while preserving source IDs."""
import argparse
import json
import re
import unicodedata
from pathlib import Path


def shingles(text, width):
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())
    if not words:
        raise ValueError("Passage text must contain at least one word.")
    width = min(width, len(words))
    return {tuple(words[start:start + width]) for start in range(len(words) - width + 1)}


def deduplicate(passages, threshold=0.75, width=3):
    if not isinstance(passages, list):
        raise ValueError("Input must be a list of passages.")
    if not 0 < threshold <= 1 or type(width) is not int or width < 1:
        raise ValueError("Threshold must be in (0, 1] and width must be positive.")
    retained = []
    aliases = []
    seen = set()
    for passage in passages:
        name, body = passage["id"], passage["text"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("IDs must be unique nonblank strings.")
        seen.add(name)
        terms = shingles(body, width)
        best = None
        best_score = 0.0
        for previous, previous_terms in retained:
            score = len(terms & previous_terms) / len(terms | previous_terms)
            if score > best_score:
                best, best_score = previous, score
        if best_score >= threshold:
            aliases.append({"removed": name, "retained": best["id"], "similarity": best_score})
        else:
            retained.append((passage, terms))
    return {"retained": [passage for passage, _ in retained], "duplicates": aliases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--threshold", type=float, default=0.75)
    parser.add_argument("--width", type=int, default=3)
    args = parser.parse_args()
    try:
        data = json.loads(args.fixture.read_text(encoding="utf-8"))
        report = deduplicate(data, args.threshold, args.width)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
