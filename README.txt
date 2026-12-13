SCRATCH CHESS — Python 3.12
Open this folder in VS Code. In its terminal:
  py -3.12 -m pip install -r requirements.txt
  py -3.12 test.py
  py -3.12 ChessMain.py
A toggles computer opponent (Black); Z undo; R reset. Promotion: Q/R/B/N.
Tournament UCI: configure your GUI to launch Python 3.12 with the absolute path to uci.py as its argument. Or run py -3.12 uci.py and enter uci, isready, position startpos, go depth 3, then quit after bestmove.
Engine and UCI use only Python standard library. GUI alone uses pygame.
Engine uses negamax (minimax equivalent), alpha-beta, iterative deepening, material and simple positional evaluation. It is a baseline, not a guaranteed strong tournament engine.
Limitations: repetition key uses raw en passant target; claimable draws are treated as automatic; no full UCI optional command coverage, opening book, transposition table or quiescence. GUI AI search briefly blocks interaction. Tournament rules and GUI compatibility should be checked locally.
