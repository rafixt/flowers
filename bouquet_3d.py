#!/usr/bin/env python3
"""Bouquet 3D — Termux: roses and tulips in wrapping paper with a bow.
Run: python bouquet_3d.py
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

def flower(put,x,y,col,t):
    for p in range(7):
        a=p/7*6.283+t*0.15
        for j in range(8):
            u=j/7; put(x+math.cos(a)*u*3.4,y+math.sin(a)*u*1.9,"●",col)
    put(x,y,"●",(255,240,200))
def draw(put,W,H,t):
    cx,cy=W/2,H*0.36
    heads=[(-12,-4,(235,70,100)),(-6,-8,(255,120,160)),(0,-10,(235,70,100)),(6,-8,(255,190,90)),
           (12,-4,(255,120,160)),(-9,2,(255,190,90)),(0,-2,(255,90,130)),(9,2,(235,70,100)),(0,4,(255,160,190))]
    for dx,dy,col in heads: flower(put,cx+dx,cy+dy,col,t)
    for j in range(int(H*0.34)):
        u=j/(H*0.34); half=int(W*0.30*(1-u*0.75))
        for dx in range(-half,half+1,2):
            put(cx+dx,cy+8+j,"·",(245,225,200))
    put(cx-3,cy+12,"◀",(235,80,130)); put(cx+3,cy+12,"▶",(235,80,130)); put(cx,cy+12,"●",(255,120,170))
if __name__=="__main__": run(draw)
