from types import SimpleNamespace as N
from app.agent import YES
from app.commerce import unsafe_reason


def dish(veg="veg", jain=True, allergens=()):
    return N(name="x", veg_type=veg, jain_friendly=jain, allergens=list(allergens))


def test_guardrails():
    assert unsafe_reason(N(diet="nonveg", allergens=["nuts"]), dish(allergens=["peanut"]))
    assert unsafe_reason(N(diet="veg", allergens=[]), dish(veg="egg"))
    assert unsafe_reason(N(diet="jain", allergens=[]), dish(jain=False))
    assert not unsafe_reason(N(diet="eggetarian", allergens=[]), dish(veg="egg"))


def test_yes_is_strict():
    assert YES.fullmatch("Yes!")
    assert not YES.fullmatch("yes but make it two")
