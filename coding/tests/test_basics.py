"""Tests for arrays_hashing, two_pointers, sliding_window, stack. Written before the solutions. Status: not run."""

import unittest

from coding.tests._load import load

ah = load("arrays_hashing")
tp = load("two_pointers")
sw = load("sliding_window")
st = load("stack")


class ArraysHashing(unittest.TestCase):
    def test_two_sum(self):
        self.assertEqual(ah.two_sum([2, 7, 11, 15], 9), (0, 1))
        self.assertEqual(ah.two_sum([3, 2, 4], 6), (1, 2))
        self.assertIsNone(ah.two_sum([1, 2], 7))

    def test_group_anagrams(self):
        out = ah.group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
        self.assertEqual(sorted(sorted(g) for g in out), [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]])

    def test_top_k_frequent(self):
        self.assertEqual(ah.top_k_frequent([1, 1, 1, 2, 2, 3], 2), [1, 2])
        self.assertEqual(ah.top_k_frequent(["a"], 1), ["a"])

    def test_duplicate_within_k(self):
        self.assertTrue(ah.duplicate_within_k([1, 2, 3, 1], 3))
        self.assertFalse(ah.duplicate_within_k([1, 2, 3, 1], 2))


class TwoPointers(unittest.TestCase):
    def test_palindrome(self):
        self.assertTrue(tp.is_palindrome("A man, a plan, a canal: Panama"))
        self.assertFalse(tp.is_palindrome("race a car"))
        self.assertTrue(tp.is_palindrome(""))

    def test_pair_sum_sorted(self):
        self.assertEqual(tp.pair_sum_sorted([1, 3, 4, 6, 9], 10), (0, 4))
        self.assertEqual(tp.pair_sum_sorted([1, 3, 4, 6, 8], 10), (2, 3))
        self.assertIsNone(tp.pair_sum_sorted([1, 2], 10))

    def test_three_sum(self):
        self.assertEqual(tp.three_sum([-1, 0, 1, 2, -1, -4]), [[-1, -1, 2], [-1, 0, 1]])
        self.assertEqual(tp.three_sum([0, 0, 0, 0]), [[0, 0, 0]])


class SlidingWindow(unittest.TestCase):
    def test_longest_unique(self):
        self.assertEqual(sw.longest_unique("abcabcbb"), 3)
        self.assertEqual(sw.longest_unique("pwwkew"), 3)
        self.assertEqual(sw.longest_unique(""), 0)

    def test_max_window_sum(self):
        self.assertEqual(sw.max_window_sum([2, 1, 5, 1, 3, 2], 3), 9)
        with self.assertRaises(ValueError):
            sw.max_window_sum([1], 2)

    def test_rate_limiter(self):
        # limit 2 per 10 seconds
        self.assertEqual(sw.rate_limit([0, 1, 2, 10, 11, 12], window=10, limit=2),
                         [True, True, False, True, True, False])


class Stack(unittest.TestCase):
    def test_valid_brackets(self):
        self.assertTrue(st.valid_brackets("{[()]}()"))
        self.assertFalse(st.valid_brackets("(]"))
        self.assertFalse(st.valid_brackets("(("))

    def test_daily_temperatures(self):
        self.assertEqual(st.days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]), [1, 1, 4, 2, 1, 1, 0, 0])

    def test_eval_rpn(self):
        self.assertEqual(st.eval_rpn(["2", "1", "+", "3", "*"]), 9)
        self.assertEqual(st.eval_rpn(["4", "13", "5", "/", "+"]), 6)
        self.assertEqual(st.eval_rpn(["-7", "2", "/"]), -3)


if __name__ == "__main__":
    unittest.main()
