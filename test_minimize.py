import itertools
import unittest
from minimize import DFA, example, minimize, reverse_determinize, separating_word

def words(limit):
    for n in range(limit + 1):
        for p in itertools.product("ab", repeat=n):
            yield "".join(p)

class Tests(unittest.TestCase):
    def test_four_to_two(self):
        self.assertEqual(len(minimize(example()).edges), 2)
    def test_reversal_changes_ending_to_beginning(self):
        mid, _ = reverse_determinize(example())
        for w in words(6):
            self.assertEqual(mid.accepts(w), w.startswith("a"))
    def test_all_511_words_against_spec(self):
        for w in words(8):
            self.assertEqual(minimize(example()).accepts(w), w.endswith("a"))
    def test_exact_equivalence(self):
        self.assertIsNone(separating_word(example(), minimize(example())))
    def test_shortest_nonempty_counterexample(self):
        b = DFA(("a","b"), ({"a":0,"b":0},), 0, frozenset())
        self.assertEqual(separating_word(example(), b), "a")
    def test_epsilon_can_distinguish(self):
        a = DFA(("a",), ({"a":0},), 0, frozenset({0}))
        b = DFA(("a",), ({"a":0},), 0, frozenset())
        self.assertEqual(separating_word(a,b), "")
    def test_empty_language(self):
        a = DFA(("a",), ({"a":0},), 0, frozenset())
        self.assertEqual(len(minimize(a).edges), 1)
        self.assertFalse(minimize(a).accepts(""))
        self.assertFalse(minimize(a).accepts("a"))
    def test_removes_unreachable(self):
        a = DFA(("a",), ({"a":0},{"a":1}), 0, frozenset({1}))
        self.assertEqual(len(minimize(a).edges), 1)
        self.assertIsNone(separating_word(a,minimize(a)))

if __name__ == "__main__":
    unittest.main()

