import json
from pathlib import Path

import pytest

from prohibited_word import contains, normalize

CASES = json.loads((Path(__file__).resolve().parents[2] / "core" / "evasion-cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("text", CASES["blocked"])
def test_blocked(text):
    assert contains(text, lang=CASES["lang"]) is True


@pytest.mark.parametrize("text", CASES["clean"])
def test_clean(text):
    assert contains(text, lang=CASES["lang"]) is False


def test_normalize():
    assert normalize("741 b4b1! (4njing)") == "741 babi! (anjing)"
    assert normalize("кontol привет") == "kontol привет"
