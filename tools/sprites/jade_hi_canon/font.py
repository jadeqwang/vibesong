"""3x5 pixel letters for RARE EARTH"""
F={'R':["XX.","X.X","XX.","X.X","X.X"],'A':[".X.","X.X","XXX","X.X","X.X"],'E':["XXX","X..","XX.","X..","XXX"],
   'T':["XXX",".X.",".X.",".X.",".X."],'H':["X.X","X.X","XXX","X.X","X.X"],' ':["..","..","..","..",".."]}
def text_width(s, gap=1): return sum(len(F[c][0])+gap for c in s)-gap
def draw_text(px, s, x0, y0, col, gap=1):
    x=x0
    for c in s:
        g=F[c]
        for j,row in enumerate(g):
            for i,ch in enumerate(row):
                if ch=='X': px[x+i,y0+j]=col
        x+=len(g[0])+gap
