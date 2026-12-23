#!/usr/bin/env python3
"""Flame Lily — Termux: two sparks weave a burning bouquet.
Run: python flame_lily.py"""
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

rng=random.Random(8)
embers=[(rng.random(),rng.random()) for _ in range(70)]
def draw(put,W,H,t):
    cx,cy=W/2,H*0.42; S=min(W,H*2)
    for ex,ey in embers:
        y=((ey-t*0.05)%1)*H; put(ex*W,y,"·",(255,170,90))
    for flower in range(5):
        fx=cx+(flower-2)*S*0.16; fy=cy-abs(flower-2)*-S*0.03+(flower%2)*2
        for petal in range(6):
            base=petal/6*6.283+t*0.3+flower
            for j in range(12):
                u=j/11; r=u*S*0.11*(1+0.08*math.sin(t*6+flower))
                a=base+math.sin(u*3)*0.35
                col=(255,int(90+120*u),int(40*u))
                put(fx+math.cos(a)*r,fy+math.sin(a)*r*0.55,"●",col)
        put(fx,fy,"●",(255,240,180))
        for j in range(14):
            u=j/13; put(fx+(cx-fx)*u*0.4,fy+u*H*0.34,"│",(90,190,110))
    for s in (-1,1):
        a=t*1.4+s*3.14
        put(cx+math.cos(a)*S*0.34,cy+math.sin(a)*S*0.17,"●",(255,220,140))
if __name__=="__main__": run(draw)
