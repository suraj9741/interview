"""Twelve short Python problems that DevOps interviews ask, each solved the simple, readable way.

Run the tests:  python3 -m pytest -q test_interview_problems.py
"""
from collections import Counter, defaultdict


def reverse_string(s):
    """'devops' -> 'spoved'. Slicing with step -1 walks the string backwards."""
    return s[::-1]


def is_palindrome(s):
    """Ignore case and anything that is not a letter or digit: 'A man, a plan...' counts."""
    cleaned = [c.lower() for c in s if c.isalnum()]
    return cleaned == cleaned[::-1]


def reverse_words(sentence):
    """'deploy to prod now' -> 'now prod to deploy'. split() with no argument also drops extra spaces."""
    return " ".join(sentence.split()[::-1])


def char_frequency(s):
    """Count each character, most common first. Counter does the counting in one pass (O(n))."""
    return Counter(s).most_common()


def find_duplicates(items):
    """Items that appear more than once, in first-seen order. O(n) with a Counter, not O(n^2) with list.count."""
    counts = Counter(items)
    seen, out = set(), []
    for x in items:
        if counts[x] > 1 and x not in seen:
            out.append(x)
            seen.add(x)
    return out


def two_sum(nums, target):
    """Indexes of the two numbers that add up to target. One pass with a dict of value -> index (O(n))."""
    index_of = {}
    for i, n in enumerate(nums):
        if target - n in index_of:
            return index_of[target - n], i
        index_of[n] = i
    return None


def are_anagrams(a, b):
    """'listen' and 'silent' use the same letters the same number of times."""
    return Counter(a.replace(" ", "").lower()) == Counter(b.replace(" ", "").lower())


def fizzbuzz(n):
    """1..n with Fizz for multiples of 3, Buzz for 5, FizzBuzz for both (check 15 first)."""
    out = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            out.append("FizzBuzz")
        elif i % 3 == 0:
            out.append("Fizz")
        elif i % 5 == 0:
            out.append("Buzz")
        else:
            out.append(str(i))
    return out


def flatten(nested):
    """[1, [2, [3, 4]], 5] -> [1, 2, 3, 4, 5]. Recursion: a list inside a list is flattened the same way."""
    flat = []
    for x in nested:
        if isinstance(x, list):
            flat.extend(flatten(x))
        else:
            flat.append(x)
    return flat


def second_largest(nums):
    """Second largest DISTINCT value; None if there isn't one. set() removes duplicates first."""
    uniq = sorted(set(nums))
    return uniq[-2] if len(uniq) >= 2 else None


def group_by_status(lines):
    """Group log lines by HTTP status (field 9 of an access log). defaultdict(list) creates the list on first use."""
    groups = defaultdict(list)
    for line in lines:
        parts = line.split()
        if len(parts) > 8:
            groups[parts[8]].append(parts[6])     # status -> list of paths
    return dict(groups)


def merge_dicts(defaults, overrides):
    """Config merge: overrides win. {**a, **b} copies a then b, so b's keys replace a's."""
    return {**defaults, **overrides}
