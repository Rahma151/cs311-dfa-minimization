"""Brzozowski minimization: two passes of reverse then determinize."""
from collections import deque
from dataclasses import dataclass
import argparse
import json

@dataclass
class DFA:
    alphabet: tuple[str, ...]
    edges: tuple[dict[str, int], ...]
    start: int
    finals: frozenset[int]

    def __post_init__(self):
        n = len(self.edges)
        if (len(set(self.alphabet)) != len(self.alphabet)
            or any(len(a) != 1 for a in self.alphabet)
            or not 0 <= self.start < n or any(not 0 <= f < n for f in self.finals)):
            raise ValueError("Invalid DFA alphabet or states")
        for row in self.edges:
            if set(row) != set(self.alphabet) or any(not 0 <= j < n for j in row.values()):
                raise ValueError("Expected a complete transition table")

    def accepts(self, word: str) -> bool:
        q = self.start
        for a in word:
            if a not in self.alphabet:
                raise ValueError(f"symbol outside alphabet: {a!r}")
            q = self.edges[q][a]
        return q in self.finals

def reverse_determinize(dfa: DFA):
    """Return a DFA for the reversed language and its reachable subsets."""
    reverse = [{a: set() for a in dfa.alphabet} for _ in dfa.edges]
    for i, row in enumerate(dfa.edges):
        for a, j in row.items():
            reverse[j][a].add(i)
    subsets = [dfa.finals]
    seen = {dfa.finals: 0}
    rows, finals = [], set()
    for i, active in enumerate(subsets):
        if dfa.start in active:
            finals.add(i)
        row = {}
        for a in dfa.alphabet:
            dest = frozenset(q for r in active for q in reverse[r][a])
            if dest not in seen:
                seen[dest] = len(subsets)
                subsets.append(dest)
            row[a] = seen[dest]
        rows.append(row)
    return DFA(dfa.alphabet, tuple(rows), 0, frozenset(finals)), subsets

def minimize(dfa: DFA) -> DFA:
    first, _ = reverse_determinize(dfa)
    second, _ = reverse_determinize(first)
    return second

def separating_word(a: DFA, b: DFA) -> str | None:
    """Product BFS: shortest distinguishing string, or None if equivalent."""
    if set(a.alphabet) != set(b.alphabet):
        raise ValueError("compare automata over the same alphabet")
    start = (a.start, b.start)
    queue = deque([(start, "")])
    visited = {start}
    while queue:
        (i, j), word = queue.popleft()
        if (i in a.finals) != (j in b.finals):
            return word
        for symbol in a.alphabet:
            pair = (a.edges[i][symbol], b.edges[j][symbol])
            if pair not in visited:
                visited.add(pair)
                queue.append((pair, word + symbol))
    return None

def example() -> DFA:
    # 0/1: even parity, previous symbol other/a.
    # 2/3: odd parity, previous symbol other/a.
    return DFA(("a", "b"), ({"a":3,"b":2},{"a":3,"b":2},
                           {"a":1,"b":0},{"a":1,"b":0}), 0, frozenset({1,3}))

def load_dfa(filename: str) -> DFA:
    with open(filename, encoding="utf-8") as f:
        x = json.load(f)
    return DFA(tuple(x["alphabet"]), tuple(x["transitions"]), x["start"], frozenset(x["finals"]))

def show(label, dfa):
    print(f"{label}: {len(dfa.edges)} state(s), start={dfa.start}, finals={sorted(dfa.finals)}")
    for i, row in enumerate(dfa.edges):
        print(f"  {i}: {row}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dfa", help="optional JSON transition table")
    args = parser.parse_args()
    before = load_dfa(args.dfa) if args.dfa else example()
    first, sets_a = reverse_determinize(before)
    after, sets_b = reverse_determinize(first)
    show("Original", before)
    show("First pass (reverse language)", first)
    print("First-pass subsets:", [sorted(s) for s in sets_a])
    show("Second pass (original language)", after)
    print("Second-pass subsets:", [sorted(s) for s in sets_b])
    witness = separating_word(before, after)
    print("Equivalent:", witness is None)
    if witness is not None:
        print("Counterexample:", repr(witness))
        raise SystemExit(1)
    if not args.dfa:
        for w in ["", "a", "b", "ba", "ab", "baa", "aab"]:
            print(f"{w!r}: {'ACCEPT' if after.accepts(w) else 'REJECT'}")

if __name__ == "__main__":
    main()

