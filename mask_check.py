"""Check a chosen token against an exported XGrammar int32 allow mask."""
import argparse
import json
from pathlib import Path


def inspect_mask(vocab_size, words, token):
    if type(vocab_size) is not int or vocab_size <= 0:
        raise ValueError("expected positive vocabulary size")
    if type(token) is not int or not 0 <= token < vocab_size:
        raise ValueError("token outside vocabulary")
    if not isinstance(words, list) or len(words) != (vocab_size + 31) // 32:
        raise ValueError("wrong word count")
    count = 0
    for i, word in enumerate(words):
        if type(word) is not int or not -(1 << 31) <= word < (1 << 31):
            raise ValueError("expected signed int32 mask")
        # 先限定为有效词表位数，再计数，排除负数符号扩展和尾部填充。
        width = min(32, vocab_size - i * 32)
        count += (word & ((1 << width) - 1)).bit_count()
    block, offset = divmod(token, 32)
    return dict(allowed=bool((words[block] >> offset) & 1), choices=count)


def audit(rows):
    for row in rows:
        result = inspect_mask(row["vocab_size"], row["words"], row["token"])
        yield dict(id=row["id"], token=row["token"], **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open(encoding="utf-8-sig") as src:
            rows = (json.loads(s) for s in src if s.strip())
            for report in audit(rows):
                print(json.dumps(report))
    except (OSError, TypeError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
