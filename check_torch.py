"""Optional CPU comparison with a trusted XGrammar source checkout."""
from pathlib import Path
import random
import runpy
import sys

import torch

from mask_check import inspect_mask


def run(source):
    file = source / "python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py"
    apply = runpy.run_path(str(file))["apply_token_bitmask_inplace_torch"]
    rng, checks = random.Random(28), 0
    for n in (1, 31, 32, 33, 63, 64, 65, 95, 129):
        words = [[rng.randrange(-2**31, 2**31) for _ in range((n + 31) // 32)] for _ in range(10)]
        logits = torch.zeros(10, n)
        apply(logits, torch.tensor(words, dtype=torch.int32), vocab_size=n)
        for row, flags in zip(words, torch.isfinite(logits).tolist()):
            for token, allowed in enumerate(flags):
                result = inspect_mask(n, row, token)
                if result != dict(allowed=allowed, choices=sum(flags)):
                    raise AssertionError((n, token))
                checks += 1
    print("checked", checks, "token positions")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
