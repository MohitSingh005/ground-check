# Grounded check

A dependency-free Python checker for comparing a support answer with a policy. It reports a verdict, the closest policy sentence and the fraction of claim words found in that sentence.

## Run

Use Python 3.10 or newer. From this directory, run the mixed example with one command.

```sh
python grounded.py examples/policy.txt examples/mixed.txt
```

Replace the two paths with UTF-8 text files to check your own material. The Python API is `check(reference_text, answer_text)` in `grounded.py`.

Run all tests with

```sh
python -m unittest -v
```

## Examples

The policy and three answers in `examples/` were written for this project.

| Answer | Expected result |
| --- | --- |
| `supported.txt` | Both claims supported |
| `unsupported.txt` | Free gift unsupported |
| `mixed.txt` | Return window supported, refund timing partial, gift unsupported |

## Approach and limits

The checker splits sentences and semicolon-separated clauses, normalizes a small set of word variants, and compares content words against each policy sentence. Full coverage with matching negation yields `supported`. A close match with conflicting numbers or explicit negation can yield `contradicted`. At least half the claim words matching yields `partial`. Other claims are `unsupported`.

These are lexical heuristics, not proof of entailment. Word order, conditions, exceptions, paraphrases and multi-sentence evidence can fool the checker. A partial match can reflect an unrelated sentence, and the closest sentence is only a candidate for inspection. It does not check omitted policy requirements.

With more time, I would evaluate against a labeled set of real support answers and add clause-level matching for conditions and exceptions.

## Development

Codex helped implement the CLI, examples and tests. The implementation uses a small deterministic matcher so its decisions can be inspected and run offline.
