"""Works out every number and chart in the README, and writes the tables into it."""
import pathlib, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from chama import PAYMENT, break_even_quit_rate, expected_pot, simulate

ROOT = pathlib.Path(__file__).parent
FULL = 12 * PAYMENT
BANK_COST = 6_456        # what going last costs in lost interest, 2024 rates: github.com/StacyJelagat/sql-portfolio
RED, TEAL, INK, SOFT, GRID = '#d92d17', '#0a9187', '#17110f', '#665b57', '#e4dedb'
plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT,
                     'axes.edgecolor': GRID, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.axisbelow': True})


def table(head, rows):
    return '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in [head, ['---'] * len(head), *rows])


def fill(name, text):
    page = ROOT / 'README.md'
    page.write_text(re.sub(rf'(<!-- {name} -->\n).*?(<!-- end -->)', lambda m: f'{m[1]}{text}\n{m[2]}', page.read_text(), flags=re.S))


def titled(title, note):
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
    fig.subplots_adjust(top=.8, bottom=.14, left=.1, right=.95)
    fig.text(.03, .94, title, size=13, weight='bold'); fig.text(.03, .88, note, size=9.5, color=SOFT)
    ax.tick_params(length=0)
    return fig, ax


def main():
    rates = (.01, .02, .05)
    fill('turns', table(['turn', *(f'{q:.0%} quit a month' for q in rates)],
                        [[t, *(f'{FULL - expected_pot(t, q):,.0f}' for q in rates)] for t in (1, 3, 6, 9, 12)]))
    even = break_even_quit_rate(BANK_COST)
    print(f'break-even quit rate {even:.2%} a month, {1 - (1 - even) ** 11:.1%} over 11 months')

    separate, linked = simulate(.02)[:, -1], simulate(.02, linked=.3)[:, -1]
    fill('linked', table(['', 'average pot', 'full pot', '3 or more payments short', '5 or more short'],
                         [[n, f'{p.mean():,.0f}', *(f'{x:.1%}' for x in ((p == FULL).mean(), (p <= FULL - 3 * PAYMENT).mean(), (p <= FULL - 5 * PAYMENT).mean()))]
                          for n, p in (('separate luck', separate), ('linked luck', linked))]))

    fixes = {'as it is': {}, 'everyone leaves 1 payment as a deposit': {'deposit': 1}, 'everyone leaves 2 payments': {'deposit': 2},
             'two chamas of 6 instead of one of 12': {'members': 6}}
    rows = []
    for name, how in fixes.items():
        pot, full = simulate(.02, linked=.3, **how)[:, -1], how.get('members', 12) * PAYMENT
        rows.append([name, f'{1 - pot.mean() / full:.1%}', f'{(pot < full).mean():.0%}', f'{(pot <= .75 * full).mean():.1%}'])
    fill('fixes', table(['', 'average loss, last turn', 'chance of any loss', 'chance of losing a quarter or more'], rows))

    fig, ax = titled('Every turn you wait, more people can let you down', 'Average KES missing from each pot, by how many members quit each month')
    for q, colour in zip(rates, (TEAL, '#8a7f7b', RED)):
        y = [FULL - expected_pot(t, q) for t in range(1, 13)]
        ax.plot(range(1, 13), y, color=colour, lw=2); ax.text(12.15, y[-1] - (900 if q == .01 else 0), f'{q:.0%}', va='center')
    ax.axhline(BANK_COST, color=SOFT, lw=1.5, ls=(0, (6, 4))); ax.text(1, BANK_COST + 500, 'cost of going last, in bank interest', color=SOFT, size=9)
    ax.set_xticks(range(1, 13)); ax.set_xlabel('turn'); ax.grid(axis='y', color=GRID, lw=.8); ax.yaxis.set_major_formatter('{x:,.0f}')
    fig.savefig(ROOT / 'turns.png')

    fig, ax = titled('Same average, very different bad days', 'The last pot in 100,000 simulated chamas, 2% quitting a month')
    short = np.arange(0, 9)
    for i, (n, p, colour) in enumerate((('separate luck', separate, TEAL), ('linked luck', linked, RED))):
        ax.bar(short + (i - .5) * .36, [100 * (p == FULL - s * PAYMENT).mean() for s in short], width=.34, color=colour, label=n)
    ax.set_xticks(short); ax.set_xlabel('payments missing from the last pot'); ax.yaxis.set_major_formatter('{x:.0f}%')
    ax.grid(axis='y', color=GRID, lw=.8); ax.legend(frameon=False)
    fig.savefig(ROOT / 'linked.png')


if __name__ == '__main__':
    main()
