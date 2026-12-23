#!/usr/bin/env python3
"""Ice Flower — Termux: a crystal blooms into an ice flower on a frozen lake.
Run: python ice_flower.py"""
import argparse, math, random, shutil, sys, time

def sig(out):
    if not out.isatty(): return
    c,r=shutil.get_terminal_size((80,24))
    for i,l in enumerate(["╭──────────╮","│  RAFIxT  │","╰──────────╯"]):
        out.write(f"\033[{r-2+i};{max(1,c-12)}H{l}")
def run(draw):
    ap=argparse.ArgumentParser(); ap.add_argument("--frames",type=int,default=0); a=ap.parse_args()
    out=sys.stdout; f=0
    try:
        out.write("\033[?1049h\033[?25l")
        while True:
            cols,rows=shutil.get_terminal_size((80,24)); W,H=max(30,cols-2),max(18,rows-2)
            g=[[" "]*W for _ in range(H)]; c=[[None]*W for _ in range(H)]
            def put(x,y,ch,col):
                xi,yi=int(round(x)),int(round(y))
                if 0<=xi<W and 0<=yi<H: g[yi][xi]=ch; c[yi][xi]=col
            draw(put,W,H,f/24)
            px,py=max(0,(cols-W)//2),max(0,(rows-H)//2)
            buf=["\033[H"+"\n"*py]
            for yi in range(H):
                line=[" "*px]; last=None
                for xi in range(W):
                    col=c[yi][xi]
                    if col!=last: line.append("\033[0m" if col is None else f"\033[38;2;{col[0]};{col[1]};{col[2]}m"); last=col
                    line.append(g[yi][xi])
                line.append("\033[0m\033[K"); buf.append("".join(line))
            out.write("\n".join(buf)+"\033[J"); sig(out); out.flush()
            f+=1
            if a.frames and f>=a.frames: break
            time.sleep(1/24)
    except KeyboardInterrupt: pass
    finally: out.write("\033[0m\033[?25h\033[?1049l"); out.flush()

rng=random.Random(4)
snow=[(rng.random(),rng.random()) for _ in range(90)]
def draw(put,W,H,t):
    cx,cy=W/2,H/2; ph=(t%8)/8; grow=min(1,ph*2.2); fade=1 if ph<0.85 else (1-ph)/0.15
    for sx,sy in snow: put(sx*W,((sy+t*0.02)%1)*H,"·",(170,205,235))
    for ring in range(3):
        for i in range(90):
            a=i/90*6.283; r=(0.18+ring*0.13)*min(W,H*2)*grow
            put(cx+math.cos(a)*r,cy+math.sin(a)*r*0.5,"·",(90,140,190))
    for petal in range(8):
        base=petal/8*6.283+t*0.12
        for j in range(26):
            u=j/25; r=u*min(W,H*2)*0.42*grow
            spread=math.sin(u*3.14)*0.20
            for s in (-1,0,1):
                a=base+s*spread
                col=(int((170+70*u)*fade),int((225)*fade),int(255*fade))
                put(cx+math.cos(a)*r,cy+math.sin(a)*r*0.5,"●",col)
    for dy in range(-1,2):
        for dx in range(-2,3): put(cx+dx,cy+dy,"●",(255,255,255))
if __name__=="__main__": run(draw)
