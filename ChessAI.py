import time
VALUES={'p':100,'n':320,'b':330,'r':500,'q':900,'k':0,'.':0}
def evaluate(gs):
    score=0
    for r,row in enumerate(gs.board):
        for c,p in enumerate(row):
            if p=='.': continue
            kind=p.lower(); center=7-abs(2*r-7)-abs(2*c-7)
            value=VALUES[kind]+(center*5 if kind in 'nb' else 0)
            if kind=='p': value+= (6-r if p.isupper() else r-1)*8
            score+=value if p.isupper() else -value
    return score if gs.turn=='w' else -score

def choose(gs,depth=3,seconds=None,stop=None):
    deadline=time.monotonic()+seconds if seconds is not None else float('inf')
    def check():
        if time.monotonic()>=deadline or (stop and stop.is_set()): raise TimeoutError
    def ordered(moves):
        return sorted(moves,key=lambda m: 10*VALUES[gs.board[m.end[0]][m.end[1]].lower()]-VALUES[gs.board[m.start[0]][m.start[1]].lower()]+(800 if m.promotion else 0),reverse=True)
    def search(d,a,b,ply):
        check(); moves=gs.get_valid_moves()
        if not moves: return -100000+ply if gs.in_check() else 0
        if gs.draw(): return 0
        if d==0: return evaluate(gs)
        best=-1000000
        for m in ordered(moves):
            gs.make_move(m)
            try: v=-search(d-1,-b,-a,ply+1)
            finally: gs.undo_move()
            best=max(best,v); a=max(a,v)
            if a>=b: break
        return best
    moves=gs.get_valid_moves()
    if not moves: return None
    best=moves[0]
    try:
        for d in range(1,depth+1):
            a=-1000000; candidate=best
            for m in ordered(moves):
                check(); gs.make_move(m)
                try: v=-search(d-1,-1000000,-a,1)
                finally: gs.undo_move()
                if v>a: a=v; candidate=m
            best=candidate
    except TimeoutError: pass
    return best
