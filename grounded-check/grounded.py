"""A small, deterministic, lexical policy-grounding checker."""

import argparse
import json
import re
from pathlib import Path


STOP = set("a an the is are was were be been being to of for in on at by with and or that this it its as can may will must should do does customers customer you your they their".split())
NEG = {"not", "never", "no", "cannot", "can't", "doesn't", "isn't", "won't"}
ALIASES = {"days": "day", "weeks": "week", "months": "month", "hours": "hour",
           "refunds": "refund", "returned": "return", "returns": "return",
           "shipped": "ship", "shipping": "ship", "ships": "ship",
           "receipts": "receipt", "items": "item", "fees": "fee",
           "orders": "order", "eligible": "eligible"}
WORDS = re.compile(r"[a-z]+(?:'[a-z]+)?|\d+(?:\.\d+)?", re.I)


def tokens(text):
    words = WORDS.findall(text.lower().replace("’", "'"))
    return {ALIASES.get(w, w) for w in words if w not in STOP and w not in NEG}


def claims(text):
    """Split sentences and semicolon-separated clauses, retaining their wording."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|[;\n]+", text.strip())
            if s.strip()]


def negative(text):
    return bool(set(WORDS.findall(text.lower().replace("’", "'"))) & NEG)


def numbers(words):
    return {w for w in words if w[0].isdigit()}


def check(reference, answer):
    """Return claim verdicts with evidence and lexical coverage (0–1)."""
    evidence = claims(reference)
    results = []
    for claim in claims(answer):
        ct = tokens(claim)
        candidates = []
        for sentence in evidence:
            st = tokens(sentence)
            shared = ct & st
            coverage = len(shared) / len(ct) if ct else 0.0
            precision = len(shared) / len(st) if st else 0.0
            candidates.append((coverage, precision, sentence, st))
        if not candidates or not ct:
            results.append({"claim": claim, "verdict": "unsupported", "evidence": None, "coverage": 0.0})
            continue
        coverage, precision, sentence, st = max(candidates, key=lambda x: (x[0], x[1]))
        cn, sn = numbers(ct), numbers(st)
        # Only infer contradiction for a close match with explicit polarity or numbers.
        close = len((ct - cn) & (st - sn)) >= 2 and precision >= 0.65
        if close and ((cn and sn and cn != sn) or
                      (negative(claim) != negative(sentence) and ct == st)):
            verdict = "contradicted"
        elif coverage == 1 and negative(claim) == negative(sentence):
            verdict = "supported"
        elif coverage >= 0.5:
            verdict = "partial"
        else:
            verdict = "unsupported"
        results.append({"claim": claim, "verdict": verdict,
                        "evidence": sentence if coverage else None,
                        "coverage": round(coverage, 3)})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="UTF-8 policy text file")
    parser.add_argument("answer", type=Path, help="UTF-8 answer text file")
    args = parser.parse_args()
    try:
        result = check(args.reference.read_text(encoding="utf-8-sig"),
                       args.answer.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
