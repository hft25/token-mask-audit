import random
import unittest

from mask_check import inspect_mask


class Tests(unittest.TestCase):
    def test_word_boundary(self):
        for token in (31, 32):
            self.assertEqual(inspect_mask(33, [-2147483648, -1], token),
                             dict(allowed=True, choices=2))

    def test_padding(self):
        self.assertEqual(inspect_mask(33, [0, -2], 32), dict(allowed=False, choices=0))
        self.assertEqual(inspect_mask(95, [-1, -1, -1], 94)["choices"], 95)

    def test_invalid(self):
        for args in [(0, [], 0), (33, [0], 32), (32, [2**31], 0),
                     (32, [True], 0), (32, [-1], 32), (32, [-1], -1)]:
            with self.assertRaises(ValueError):
                inspect_mask(*args)

    def test_reference_bytes(self):
        rng = random.Random(28)
        for n in (1, 31, 32, 33, 63, 64, 65, 95, 129):
            for _ in range(10):
                words = [rng.randrange(-(1 << 31), 1 << 31) for _ in range((n + 31) // 32)]
                data = b"".join(w.to_bytes(4, "little", signed=True) for w in words)
                flags = "".join(format(b, "08b")[::-1] for b in data)[:n]
                for token, bit in enumerate(flags):
                    result = inspect_mask(n, words, token)
                    self.assertEqual(result, dict(allowed=bit == "1", choices=flags.count("1")))
