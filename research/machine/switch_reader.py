"""A scoped calculator, not a free-text parser. Each call closes its local state."""

from dataclasses import dataclass, field
from typing import Optional
from switches import profile, ab, numbers, LETTERS, val

SHORT = dict(zip(LETTERS, "الف لام ميم صاد را كاف ها يا عين طا سين حا قاف نون".split()))
LEVELS = {"large": 0, "middle": 1, "small": 2}


@dataclass
class Calculation:
    """The caller has identified a unit and its boundaries from the text."""

    unit: str
    memory: str = "none"
    operands: list = field(default_factory=list)
    interpretation: Optional[str] = None
    extra_lam: bool = False
    finished: bool = False

    def read(self, *groups):
        if self.finished:
            raise ValueError("Start a new calculation")
        for raw in groups:
            word = raw.replace("ّ", "").replace(" ", "")
            if not word or set(word) - ab.keys():
                raise ValueError("Use normalized operands")
            self.operands.append(word)
        return self

    def cue(self, label):
        if self.finished:
            raise ValueError("Scope already closed")
        if label == "double_lam" and self.unit == "affirmation" and not self.extra_lam:
            self.extra_lam = True
        elif (
            label in (*LEVELS, "without_number", "vahids")
            and self.unit == "value"
            and self.interpretation is None
        ):
            self.interpretation = label
        else:
            raise ValueError("Ambiguous cue or unsupported scope")
        return self

    def finish(self):
        if self.finished or not self.operands:
            raise ValueError("No open calculation")
        self.finished = True
        seq = self.operands
        if self.memory == "groups":
            seq = list(dict.fromkeys(seq))
        word = "".join(seq)
        if self.memory == "letters":
            word = "".join(dict.fromkeys(word))
        elif self.memory not in ("none", "groups"):
            raise ValueError("Unknown memory rule")
        if self.unit == "short_names":
            return sum(len(SHORT[c]) for c in word)
        if self.unit == "affirmation":
            if self.memory != "none" or word != "الاالله":
                raise ValueError("Check the affirmation")
            return len(word) + int(self.extra_lam)
        if self.unit != "value":
            raise ValueError("Unsupported unit")
        if self.interpretation == "without_number":
            return None
        if self.interpretation == "vahids":
            if word != "كلشيء" or self.memory != "none":
                raise ValueError("Only the conventional Kull-i-Shay’ example")
            units, rest = divmod(val(word), val("واحد"))
            if rest:
                raise ValueError("Not whole units")
            return units
        return profile(word)[LEVELS[self.interpretation or "large"]]


def demo():
    series = numbers()["openings"]
    named = [
        Calculation("short_names", m).read(*series).finish()
        for m in ("none", "groups", "letters")
    ]
    assert named == [213, 103, 37]
    print("Length of opening names, all / distinct groups / distinct letters", named)
    for mem in ("none", "letters"):
        print("Pair", mem, Calculation("value", mem).read("المص", "المر").finish())
    for s in ["الله", "صمد", "وحيد", "واحد", "المصر", "كل شيء"]:
        print(s, [Calculation("value").read(s).cue(level).finish() for level in LEVELS])
    print("Affirmation", Calculation("affirmation").read("الا الله").finish())
    print(
        "After lām instruction",
        Calculation("affirmation").read("الا الله").cue("double_lam").finish(),
    )
    print(
        "Expressed in Váḥids",
        Calculation("value").read("كلّ شيء").cue("vahids").finish(),
    )
    print(
        "Without number",
        Calculation("value").read("واحد").cue("without_number").finish(),
    )


if __name__ == "__main__":
    demo()
