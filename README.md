# DFA minimization and language equivalence

A Python classroom companion to Robin Piedeleu and Fabio Zanasi, *A String Diagrammatic Axiomatisation of Finite-State Automata*, FoSSaCS 2021. Their article uses a diagrammatic reformulation of Brzozowski minimization in a completeness proof. This repository implements the ordinary automata-theoretic algorithm and a separate exact equivalence checker, not the diagrammatic axiom system.

- [Springer chapter](https://link.springer.com/chapter/10.1007/978-3-030-71995-1_24)
- [arXiv preprint](https://arxiv.org/abs/2009.14576)

## Run

Python 3.10+, no packages to install. Use `py` in place of `python` on Windows if needed.

```text
python minimize.py
python minimize.py --dfa example.json
python -m unittest -v
```

The example accepts words ending in `a`. Its input DFA tracks an irrelevant parity bit in four reachable states. Two rounds of reverse-then-determinize leave a two-state DFA. The independent product search proves equivalence for this pair by exhausting reachable state pairs without finding an acceptance mismatch. A separate unit test checks 511 binary words of length at most eight against the explicit language specification. The demonstration does not benchmark the method. Subset construction can grow exponentially.

