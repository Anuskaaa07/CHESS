from dataclasses import dataclass

@dataclass(frozen=True)
class Move:
    start: tuple
    end: tuple
    promotion: str = ''
    def uci(self):
        return ''.join('abcdefgh'[c]+str(8-r) for r,c in (self.start,self.end))+self.promotion.lower()

class GameState:
    def __init__(self, fen='rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'):
        placement, self.turn, self.rights, ep, half, full = fen.split()
        self.board=[]
        for rank in placement.split('/'):
            row=[]
            for ch in rank:
                row.extend(['.']*int(ch) if ch.isdigit() else [ch])
            self.board.append(row)
        self.ep=None if ep=='-' else (8-int(ep[1]),'abcdefgh'.index(ep[0]))
        self.half=int(half); self.full=int(full); self.history=[]
        self.keys=[self.key()]
    def key(self):
        return (tuple(map(tuple,self.board)),self.turn,self.rights,self.ep)
    @staticmethod
    def inside(r,c): return 0<=r<8 and 0<=c<8
    @staticmethod
    def color(p): return 'w' if p.isupper() else 'b' if p!='.' else '-'
    def attacked(self,r,c,by):
        b=self.board; pawn='P' if by=='w' else 'p'; pr=r+(1 if by=='w' else -1)
        for dc in (-1,1):
            if self.inside(pr,c+dc) and b[pr][c+dc]==pawn: return True
        for dr,dc in KNIGHTS:
            if self.inside(r+dr,c+dc) and self.color(b[r+dr][c+dc])==by and b[r+dr][c+dc].lower()=='n': return True
        for dr,dc in DIRECTIONS:
            for n in range(1,8):
                rr,cc=r+dr*n,c+dc*n
                if not self.inside(rr,cc): break
                p=b[rr][cc]
                if p=='.': continue
                if self.color(p)==by and (p.lower()=='q' or p.lower()==('b' if dr and dc else 'r') or n==1 and p.lower()=='k'): return True
                break
        return False
    def in_check(self, side=None):
        side=side or self.turn; king='K' if side=='w' else 'k'
        for r,row in enumerate(self.board):
            if king in row: return self.attacked(r,row.index(king),'b' if side=='w' else 'w')
        return True
    def pseudo(self):
        b=self.board; side=self.turn; enemy='b' if side=='w' else 'w'
        for r in range(8):
            for c in range(8):
                p=b[r][c]
                if self.color(p)!=side: continue
                kind=p.lower(); start=(r,c)
                if kind=='p':
                    d=-1 if side=='w' else 1; rr=r+d
                    if not self.inside(rr,c): continue
                    def pawnmove(cc):
                        for promo in ('q','r','b','n') if rr in (0,7) else ('',): yield Move(start,(rr,cc),promo)
                    if b[rr][c]=='.':
                        yield from pawnmove(c)
                        if r==(6 if side=='w' else 1) and b[r+2*d][c]=='.': yield Move(start,(r+2*d,c))
                    for cc in (c-1,c+1):
                        if self.inside(rr,cc) and ((self.color(b[rr][cc])==enemy and b[rr][cc].lower()!='k') or ((rr,cc)==self.ep and b[r][cc]==('p' if side=='w' else 'P'))): yield from pawnmove(cc)
                    continue
                dirs=KNIGHTS if kind=='n' else DIRECTIONS if kind in 'qk' else DIRECTIONS[:4] if kind=='r' else DIRECTIONS[4:]
                for dr,dc in dirs:
                    for n in range(1,2 if kind in 'nk' else 8):
                        rr,cc=r+dr*n,c+dc*n
                        if not self.inside(rr,cc): break
                        target=b[rr][cc]
                        if self.color(target)==side or target.lower()=='k': break
                        yield Move(start,(rr,cc))
                        if target!='.': break
                if kind=='k' and c==4 and r==(7 if side=='w' else 0) and not self.in_check():
                    for right,rookcol,empty,path,end in [('K',7,(5,6),(5,6),6),('Q',0,(1,2,3),(3,2),2)]:
                        if side=='b': right=right.lower()
                        if right in self.rights and b[r][rookcol]==('R' if side=='w' else 'r') and all(b[r][x]=='.' for x in empty) and not any(self.attacked(r,x,enemy) for x in path): yield Move(start,(r,end))
    def make_move(self,m):
        b=self.board; r,c=m.start; rr,cc=m.end; p=b[r][c]; target=b[rr][cc]
        self.history.append(([row[:] for row in b],self.turn,self.rights,self.ep,self.half,self.full))
        if p.lower()=='p' and m.end==self.ep and target=='.' and c!=cc: b[r][cc]='.'
        b[r][c]='.'; b[rr][cc]=(m.promotion.upper() if self.turn=='w' else m.promotion.lower()) if m.promotion else p
        if p.lower()=='k' and abs(cc-c)==2:
            a,z=(7,5) if cc==6 else (0,3); b[r][z]=b[r][a]; b[r][a]='.'
        remove=''
        if p=='K': remove+='KQ'
        if p=='k': remove+='kq'
        for square,right in [((7,0),'Q'),((7,7),'K'),((0,0),'q'),((0,7),'k')]:
            if m.start==square or m.end==square: remove+=right
        self.rights=''.join(x for x in self.rights if x not in remove and x!='-') or '-'
        self.ep=((r+rr)//2,c) if p.lower()=='p' and abs(rr-r)==2 else None
        self.half=0 if p.lower()=='p' or target!='.' else self.half+1
        if self.turn=='b': self.full+=1
        self.turn='b' if self.turn=='w' else 'w'; self.keys.append(self.key())
    def undo_move(self):
        if self.history:
            self.board,self.turn,self.rights,self.ep,self.half,self.full=self.history.pop(); self.keys.pop()
    def get_valid_moves(self):
        side=self.turn; result=[]
        for m in list(self.pseudo()):
            self.make_move(m)
            if not self.in_check(side): result.append(m)
            self.undo_move()
        return result
    def play(self,uci):
        for m in self.get_valid_moves():
            if m.uci()==uci: self.make_move(m); return
        raise ValueError('Illegal move: '+uci)
    def draw(self):
        pieces=[(p.lower(),(r+c)%2) for r,row in enumerate(self.board) for c,p in enumerate(row) if p.lower() not in ('.','k')]
        return self.half>=100 or self.keys.count(self.key())>=3 or not pieces or len(pieces)==1 and pieces[0][0] in 'bn' or all(p=='b' for p,_ in pieces) and len({s for _,s in pieces})==1
    def status(self):
        if not self.get_valid_moves(): return ('Black' if self.turn=='w' else 'White')+' wins by checkmate' if self.in_check() else 'Stalemate'
        if self.draw(): return 'Draw'
        return ''

KNIGHTS=[(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
DIRECTIONS=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]
