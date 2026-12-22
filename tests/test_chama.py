import pathlib, sys
import numpy as np
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from chama import PAYMENT, break_even_quit_rate, expected_pot, simulate


def test_nobody_quits():
    assert (simulate(0.0000001, chamas=1000) == 120_000).all()


def test_first_turn_is_always_safe():
    assert (simulate(.3, linked=.5, chamas=5000)[:, 0] == 120_000).all()


@pytest.mark.parametrize('linked', [0, .3, .8])
@pytest.mark.parametrize('deposit', [0, 1, 2])
def test_simulation_agrees_with_the_formula(linked, deposit):
    """Two separate ways to the same average. Linking people's luck must not change it."""
    pots = simulate(.03, linked, deposit=deposit)
    want = [expected_pot(t, .03, deposit=deposit) for t in range(1, 13)]
    assert pots.mean(axis=0) == pytest.approx(want, abs=250)


def test_two_member_chama_by_hand():
    assert expected_pot(2, .10, members=2) == pytest.approx(PAYMENT * 1.9)       # your own payment, and a 90% chance of theirs


def test_break_even():
    q = break_even_quit_rate(6_456)
    assert 120_000 - expected_pot(12, q) == pytest.approx(6_456, abs=.01)


def test_who_quits_stays_gone():
    """Without a deposit, payments from people already paid can only fall away, never come back."""
    pots = simulate(.1, chamas=2000) / PAYMENT
    drops = np.diff(pots, axis=1)
    assert (drops <= 0).all()
