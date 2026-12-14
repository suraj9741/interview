from interview_problems import (are_anagrams, char_frequency, find_duplicates, fizzbuzz, flatten, group_by_status,
                                is_palindrome, merge_dicts, reverse_string, reverse_words, second_largest, two_sum)


def test_strings():
    assert reverse_string("devops") == "spoved"
    assert is_palindrome("A man, a plan, a canal: Panama")
    assert not is_palindrome("kubernetes")
    assert reverse_words("  deploy to   prod now ") == "now prod to deploy"
    assert char_frequency("aabbbc")[0] == ("b", 3)
    assert are_anagrams("Listen", "Silent")


def test_lists():
    assert find_duplicates([3, 1, 3, 2, 1, 3]) == [3, 1]
    assert two_sum([2, 7, 11, 15], 9) == (0, 1)
    assert two_sum([1, 2], 10) is None
    assert fizzbuzz(15)[-1] == "FizzBuzz" and fizzbuzz(5)[2] == "Fizz" and fizzbuzz(5)[4] == "Buzz"
    assert flatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]
    assert second_largest([5, 9, 9, 3]) == 5
    assert second_largest([4, 4]) is None


def test_dicts_and_logs():
    lines = open("../bash/sample-access.log").read().splitlines()
    g = group_by_status(lines)
    assert len(g["200"]) == 4 and g["502"] == ["/api/v1/seal"]
    assert merge_dicts({"replicas": 2, "image": "a"}, {"replicas": 3}) == {"replicas": 3, "image": "a"}
