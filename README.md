# What if someone in the chama stops paying?

In a chama, twelve members pay KES 10,000 a month and take turns collecting the KES 120,000. In my
[SQL project](https://github.com/StacyJelagat/sql-portfolio) I found that going last costs KES 6,456 in lost interest, *if everybody pays*. This project
prices that "if", in Python.

The risk only runs one way. Until your turn, you have every reason to keep paying. After it, only your word.

## What I found

**1. One quitter in a hundred is enough.** If each member who has had their turn has a 1% chance a month of stopping, the
last member loses as much to quitters as to bank interest. At 5% a month the last pot is short by KES 28,072 on average.

![Average loss by turn](turns.png)

Average KES missing from the pot:

<!-- turns -->
| turn | 1% quit a month | 2% quit a month | 5% quit a month |
| --- | --- | --- | --- |
| 1 | 0 | 0 | 0 |
| 3 | 299 | 596 | 1,475 |
| 6 | 1,480 | 2,921 | 7,018 |
| 9 | 3,517 | 6,874 | 16,050 |
| 12 | 6,385 | 12,358 | 28,072 |
<!-- end -->

**2. The average hides the danger.** People in a chama often share a town, a trade or a harvest. When I link their luck,
the average loss does not change at all. But the chance of 5 or more missing payments goes from 0.4% to 4.5%. This is the
same trap that caught banks holding thousands of home loans in 2008.

![The last pot with separate and linked luck](linked.png)

<!-- linked -->
|  | average pot | full pot | 3 or more payments short | 5 or more short |
| --- | --- | --- | --- | --- |
| separate luck | 107,701 | 26.6% | 11.3% | 0.4% |
| linked luck | 107,663 | 42.7% | 17.2% | 4.5% |
<!-- end -->

**3. Two small chamas are safer than one big one.** Of the fixes I tried, splitting the group helps the last member most,
because fewer people have been paid before them. The price is a smaller pot, KES 60,000 in place of 120,000.

<!-- fixes -->
|  | average loss, last turn | chance of any loss | chance of losing a quarter or more |
| --- | --- | --- | --- |
| as it is | 10.3% | 57% | 17.2% |
| everyone leaves 1 payment as a deposit | 8.6% | 52% | 13.3% |
| everyone leaves 2 payments | 7.1% | 47% | 9.8% |
| two chamas of 6 instead of one of 12 | 4.9% | 23% | 5.2% |
<!-- end -->

## How it works

[`chama.py`](chama.py) is the whole model, about 60 lines. It works out the average pot twice, once by formula and once by
playing out 100,000 chamas, and the tests check that the two agree. Luck is linked with a one-factor model: each person's luck
is part shared, part their own.

```bash
pip install -r requirements.txt
python run.py            # every number and chart on this page
python -m pytest         # 14 checks
```

## What this cannot say

- **I found no public data on how often chama members quit.** The rates here are "what if" numbers, not measurements.
- It assumes a quitter never comes back and never repays, and that a deposit does not change how people behave.
- It has no room for the thing that makes chamas work: people know each other.
