from typing import Iterable


def fancy_print(txt: str):
    lines = txt.splitlines()
    l = len(max(lines))
    print(f"\n{'='*l}\n")
    print(f"{txt}")
    print(f"\n{'='*l}\n")


