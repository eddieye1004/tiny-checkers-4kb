# tiny-checkers-4kb

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/eddieye1004/tiny-checkers-4kb/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/eddieye1004/tiny-checkers-4kb/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English draughts (8x8 checkers, OpenSpiel dialect) engine in one Python file, for make.fun's "The strongest checkers engine in 4 KB of Python".

- Bitboards: three 32-bit ints (black, white, kings).
- Alpha-beta with a transposition table, killer and history ordering, iterative deepening to a fixed budget of 40,000 nodes a move (no clock, ~0.25 s a move), and capture-line extension so no leaf has a forced capture.
- Evaluation: material (man 100, king 130), piece-square terms, mobility, back-rank guard, trade bonus when ahead.

MIT licensed.

main.py is 3,891 bytes as committed, inside the 4 KB cap; practice trial-0 scored Elo 1279 at 40,000 nodes a move.