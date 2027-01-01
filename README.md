# Chess with a minimax opponent

A chess game you play in the terminal, written in plain Python. You play white, and the computer looks 3 moves ahead to choose its reply.

## How the computer thinks

It uses **minimax**: it tries its moves, your best replies and its next moves, then picks the line that scores best. **Alpha-beta pruning** lets it skip lines that can't change the answer. Scores come from the value of the pieces.

## Run it

You only need Python 3.

```
python chess.py
```

Type moves like `e2 to e4`.

## Tested

The computer finished three games against a player making random moves. It won all three, and every move it made was legal. Its slowest move took about 4 seconds.

## Not included yet

Castling, en passant and turning a pawn into a queen.

By Amna Asif. Coursework at FAST-NUCES Islamabad.
