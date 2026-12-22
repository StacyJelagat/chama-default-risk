"""A chama where people can stop paying after they have had their turn.

Twelve members pay KES 10,000 a month and take turns collecting the pot. Until your turn you have every reason
to keep paying. After it, you have none but your word. So quitting is only possible after your own turn.
"""
from statistics import NormalDist
import numpy as np

PAYMENT = 10_000


def expected_pot(turn, quit_rate, members=12, deposit=0):
    """The average pot at a turn, by formula. Everyone still waiting pays; everyone already paid MIGHT pay."""
    waiting = members - turn + 1
    chances = [(1 - quit_rate) ** max(turn - earlier - deposit, 0) for earlier in range(1, turn)]
    return PAYMENT * (waiting + sum(chances))


def simulate(quit_rate, linked=0.0, members=12, deposit=0, chamas=100_000, seed=1):
    """Play out many chamas. Returns the pot collected at every turn: one row per chama, one column per turn.

    quit_rate  chance each month that a member who has had their turn stops paying for good
    linked     0 = everyone's luck is separate, 1 = everyone's luck is the same (a drought, a factory closing)
    deposit    payments each member leaves with the treasurer at the start, used to cover the first ones they miss
    """
    rng = np.random.default_rng(seed)
    shared = rng.standard_normal((chamas, 1))
    own = rng.standard_normal((chamas, members))
    luck = np.sqrt(linked) * shared + np.sqrt(1 - linked) * own        # low number = bad luck

    # A member has quit within n months if their luck is below this line. The line rises as months pass.
    line = [-np.inf] + [NormalDist().inv_cdf(1 - (1 - quit_rate) ** n) for n in range(1, members)]

    pots = np.zeros((chamas, members))
    for turn in range(1, members + 1):
        payments = np.full(chamas, members - turn + 1)                 # those still waiting, and this turn's own
        for earlier in range(1, turn):
            months_unpaid_for = max(turn - earlier - deposit, 0)
            payments += luck[:, earlier - 1] > line[months_unpaid_for]
        pots[:, turn - 1] = payments * PAYMENT
    return pots


def break_even_quit_rate(loss, turn=12):
    """The quit rate at which the average loss at a turn reaches `loss`. Found by halving the gap 50 times."""
    low, high = 0.0, 0.5
    for _ in range(50):
        middle = (low + high) / 2
        if 12 * PAYMENT - expected_pot(turn, middle) < loss:
            low = middle
        else:
            high = middle
    return middle
