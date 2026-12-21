"""Record predictions before locating boundaries in the other plates."""

from epistle_openings import letters
from number_lookup import write
import sys


def predict(paths):
    docs = letters(paths)
    return {
        i: dict(
            id=d["id"],
            at172=d["body"][171],
            at171=d["body"][170],
            partner=docs[20 - i]["words"][2:] if 1 <= i <= 19 and i != 10 else [],
            exposed=(i == 18),
        )
        for i, d in docs.items()
    }


if __name__ == "__main__":
    write(predict(sys.argv[1:4]), sys.argv[4])
