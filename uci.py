import threading
from ChessEngine import GameState
from ChessAI import choose

def main():
    gs=GameState(); worker=None; stop=threading.Event()
    def finish():
        if worker and worker.is_alive(): stop.set(); worker.join()
    def output(s): print(s,flush=True)
    for line in __import__('sys').stdin:
        t=line.split()
        if not t: continue
        try:
            if t[0]=='uci': output('id name ScratchChess\nid author Student\nuciok')
            elif t[0]=='isready': output('readyok')
            elif t[0]=='ucinewgame': finish(); gs=GameState()
            elif t[0]=='position':
                finish(); i=t.index('moves') if 'moves' in t else len(t)
                gs=GameState() if t[1]=='startpos' else GameState(' '.join(t[2:i]))
                for m in t[i+1:]: gs.play(m)
            elif t[0]=='go':
                finish(); stop=threading.Event()
                def val(k,default): return int(t[t.index(k)+1]) if k in t else default
                depth=val('depth',64); ms=val('movetime',-1)
                if ms<0 and 'infinite' not in t and 'depth' not in t:
                    clock=val(gs.turn+'time',3000); inc=val(gs.turn+'inc',0); ms=max(10,min(clock//2,clock//30+inc//2))
                def run(state=gs,depth=depth,ms=ms,event=stop):
                    m=choose(state,depth,None if ms<0 else ms/1000,event); output('bestmove '+(m.uci() if m else '0000'))
                worker=threading.Thread(target=run); worker.start()
            elif t[0]=='stop': finish()
            elif t[0]=='quit': finish(); break
        except (ValueError,IndexError) as e: output('info string '+str(e))
    finish()
if __name__=='__main__': main()
