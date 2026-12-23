#!/usr/bin/env python3
"""Lily — Termux: a lily blooms in a web of glowing connections.
Run: python lily.py
"""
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

rng=random.Random(25)
nodes=[(rng.random(),rng.random()) for _ in range(34)]
def draw(put,W,H,t):
    for i,(nx,ny) in enumerate(nodes):
        x,y=nx*W,ny*H
        put(x,y,"●",(150,200,255))
        for j,(ox,oy) in enumerate(nodes):
            if j>i and math.hypot(nx-ox,ny-oy)<0.22:
                for k in range(8):
                    u=k/8; put(x+(ox*W-x)*u,y+(oy*H-y)*u,"·",(80,120,190))
    cx,cy=W/2,H*0.46; S=min(W,H*2)
    bloom=0.75+0.25*math.sin(t*0.8)
    for petal in range(6):
        base=petal/6*6.283-1.57
        for j in range(22):
            u=j/21; r=u*S*0.30*bloom
            a=base+math.sin(u*2.6)*0.55
            put(cx+math.cos(a)*r,cy+math.sin(a)*r*0.55,"●",(255,int(190+50*u),int(220+30*u)))
    for st in range(6):
        a=-1.57+(st-2.5)*0.3
        for j in range(12):
            u=j/11; put(cx+math.cos(a)*u*S*0.16,cy+math.sin(a)*u*S*0.09-u*2,"·",(255,215,130))
        put(cx+math.cos(a)*S*0.16,cy+math.sin(a)*S*0.09-2,"●",(255,190,80))
    for j in range(16): put(cx+math.sin(j*0.4+t)*0.7,cy+3+j,"│",(80,190,110))
if __name__=="__main__": run(draw)
