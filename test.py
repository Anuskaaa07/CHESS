from ChessEngine import GameState
from ChessAI import choose

def perft(gs,d):
    if not d: return 1
    n=0
    for m in gs.get_valid_moves():
        gs.make_move(m); n+=perft(gs,d-1); gs.undo_move()
    return n
s=GameState()
for d,n in [(1,20),(2,400),(3,8902)]:
    assert perft(s,d)==n; print('Perft',d,n,'PASS')
for m in ['f2f3','e7e5','g2g4','d8h4']: s.play(m)
assert 'checkmate' in s.status(); print('Checkmate PASS')
s=GameState('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1'); s.play('e1g1'); assert s.board[7][5]=='R'; s.undo_move(); assert s.board[7][7]=='R'; print('Castling PASS')
s=GameState();
for m in ['e2e4','a7a6','e4e5','d7d5','e5d6']: s.play(m)
assert s.board[3][3]=='.'; s.undo_move(); assert s.board[3][3]=='p'; print('En passant PASS')
s=GameState('7k/P7/8/8/8/8/8/7K w - - 0 1'); assert len([m for m in s.get_valid_moves() if m.promotion])==4; s.play('a7a8n'); assert s.board[0][0]=='N'; print('Promotion PASS')
s=GameState('k7/8/1QK5/8/8/8/8/8 b - - 0 1'); assert s.status()=='Stalemate'; print('Stalemate PASS')
s=GameState(); assert choose(s,2) in s.get_valid_moves(); print('AI PASS')
print('ALL TESTS PASSED')
