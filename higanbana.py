#!/usr/bin/env python3
"""Higanbana — Termux: red spider lilies made of points, swaying.
Run: python higanbana.py"""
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

rng=random.Random(11)
motes=[(rng.random(),rng.random()) for _ in range(60)]
def draw(put,W,H,t):
    for mx,my in motes: put(mx*W,((my-t*0.015)%1)*H,"·",(255,160,170))
    S=min(W,H*2)
    for flower in range(3):
        fx=W*(0.28+0.22*flower)+math.sin(t*0.8+flower*2)*1.5
        fy=H*(0.36+0.08*(flower%2))
        for j in range(18):
            put(fx+math.sin(j*0.4+t)*0.6,fy+j*(H*0.5/18),"│",(70,160,95))
        for petal in range(8):
            base=petal/8*6.283-1.57
            for j in range(20):
                u=j/19; r=u*S*0.17
                a=base+u*u*1.1*(1 if petal%2 else -1)
                put(fx+math.cos(a)*r,fy+math.sin(a)*r*0.55,"●",(255,int(45+60*u),int(70+40*u)))
        for st in range(7):
            a=-1.57+(st-3)*0.32
            for j in range(14):
                u=j/13; r=u*S*0.20
                put(fx+math.cos(a)*r,fy+math.sin(a)*r*0.55-u*2,"·",(255,150,150))
            put(fx+math.cos(a)*S*0.20,fy+math.sin(a)*S*0.11-2,"●",(255,210,120))
        put(fx,fy,"●",(255,120,130))
if __name__=="__main__": run(draw)
