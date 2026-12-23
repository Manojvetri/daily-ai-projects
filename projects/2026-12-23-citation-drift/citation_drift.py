"""Check whether an exact quotation still resolves in a revised document."""
import argparse
import json
from pathlib import Path


def locate(document, quote, prefix="", suffix=""):
    if not quote:
        raise ValueError("Quote must be nonempty.")
    matches = []
    offset = document.find(quote)
    while offset != -1:
        end = offset + len(quote)
        if document[:offset].endswith(prefix) and document[end:].startswith(suffix):
            matches.append({"start": offset, "end": end})
        offset = document.find(quote, offset + 1)
    status = {0: "missing", 1: "resolved"}.get(len(matches), "ambiguous")
    return {"status": status, "matches": matches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    parser.add_argument("quote")
    parser.add_argument("--prefix", default="")
    parser.add_argument("--suffix", default="")
    args = parser.parse_args()
    try:
        document = args.document.read_text(encoding="utf-8")
        result = locate(document, args.quote, args.prefix, args.suffix)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
