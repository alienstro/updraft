import pytest

from updraft.core import SafetyPolicy
from updraft.types import Action, ActionKind, Point, Risk

P = SafetyPolicy(screen_size=(100, 80))


def risk(a, policy=P):
    d = policy.decide(a)
    assert d.reason
    return d.risk


def test_safe():
    assert risk(Action(ActionKind.CLICK, Point(5, 5), label="Notes icon")) == Risk.SAFE
    assert risk(Action(ActionKind.TYPE, text="hello")) == Risk.SAFE
    assert risk(Action(ActionKind.KEY, keys=("cmd", "n"))) == Risk.SAFE
    assert risk(Action(ActionKind.DONE, text="finished")) == Risk.SAFE


@pytest.mark.parametrize("word", ["Send", "DELETE", "remove", "erase", "trash", "buy",
                                  "purchase", "pay", "checkout", "order", "submit", "post",
                                  "publish", "share", "transfer", "Sign Out", "uninstall"])
def test_review_words(word):
    assert risk(Action(ActionKind.CLICK, Point(1, 1), label=f"{word} button")) == Risk.REVIEW


def test_review_in_reason_and_text():
    assert risk(Action(ActionKind.CLICK, Point(1, 1), reason="to send it")) == Risk.REVIEW
    assert risk(Action(ActionKind.TYPE, text="please pay now")) == Risk.REVIEW


def test_whole_words_only():
    assert risk(Action(ActionKind.CLICK, Point(1, 1), label="Sender list")) == Risk.SAFE
    assert risk(Action(ActionKind.CLICK, Point(1, 1), label="Postcard")) == Risk.SAFE


def test_review_keys():
    assert risk(Action(ActionKind.KEY, keys=("return",))) == Risk.REVIEW
    assert risk(Action(ActionKind.KEY, keys=("Enter",))) == Risk.REVIEW
    assert risk(Action(ActionKind.KEY, keys=("cmd", "delete"))) == Risk.REVIEW
    assert risk(Action(ActionKind.KEY, keys=("cmd", "backspace"))) == Risk.REVIEW


def test_blocked_out_of_bounds():
    assert risk(Action(ActionKind.CLICK, Point(100, 5))) == Risk.BLOCKED
    assert risk(Action(ActionKind.CLICK, Point(-1, 5))) == Risk.BLOCKED
    assert risk(Action(ActionKind.CLICK, Point(500, 500)), SafetyPolicy()) == Risk.SAFE


def test_blocked_type():
    assert risk(Action(ActionKind.TYPE, text="a" * 2001)) == Risk.BLOCKED
    assert risk(Action(ActionKind.TYPE, text="a" * 2000)) == Risk.SAFE
    assert risk(Action(ActionKind.TYPE, text="x\x1b[0m")) == Risk.BLOCKED
    assert risk(Action(ActionKind.TYPE, text="line1\nline2\tok")) == Risk.SAFE


def test_open_app():
    assert risk(Action(ActionKind.OPEN_APP, text="Notes")) == Risk.SAFE
    assert risk(Action(ActionKind.OPEN_APP, text="Visual Studio-Code 2.0")) == Risk.SAFE
    assert risk(Action(ActionKind.OPEN_APP, text="a;b")) == Risk.BLOCKED
    assert risk(Action(ActionKind.OPEN_APP, text="")) == Risk.BLOCKED
    assert risk(Action(ActionKind.OPEN_APP, text="x" * 65)) == Risk.BLOCKED


def test_unknown_key():
    assert risk(Action(ActionKind.KEY, keys=("cmd", "banana"))) == Risk.BLOCKED
