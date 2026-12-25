"""Apply the same protocol to the oration introduced in BH00018 ¶55."""
from pathlib import Path
import sys
import prayers


if __name__ == '__main__':
    prayers.QUERIES = {'Oration': ('BH00018', 56, 57)}
    prayers.NAMED = {'Oration': []}
    prayers.main(*map(Path, sys.argv[1:]))
