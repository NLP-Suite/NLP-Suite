"""torch stays below 2.16, which cannot open the model files of Stanza and the BERT tools (1.6.62)."""

import os

from packaging.requirements import Requirement

REQUIREMENTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "requirements.txt")


def test_torch_is_held_below_2_16():
    with open(REQUIREMENTS, encoding="utf-8") as f:
        lines = [line.split("#")[0].strip() for line in f]
    torch = [Requirement(line) for line in lines if line.startswith("torch") and Requirement(line).name == "torch"]
    assert len(torch) == 1, "requirements.txt should name torch once, with its upper limit"
    assert "2.15.0" in torch[0].specifier and "2.16.0" not in torch[0].specifier
