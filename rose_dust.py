#!/usr/bin/env python3
"""Rose Dust — Termux: a rose blooms from swirling dust.
Run: python rose_dust.py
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

rng=random.Random(27)
dust=[(rng.random(),rng.random()) for _ in range(160)]
def draw(put,W,H,t):
    cx,cy=W/2,H*0.44; S=min(W,H*2)
    bloom=0.7+0.3*math.sin(t*0.7)
    for dx,dy in dust:
        a=t*0.6+dx*6.28; r=(0.2+dy*0.35)*S
        put(cx+math.cos(a)*r,cy+math.sin(a)*r*0.55,"·",(255,170,195))
    for layer in range(5):
        n=6+layer*2; rr=S*(0.07+layer*0.045)*bloom
        for p in range(n):
            base=p/n*6.283+t*0.25+layer*0.4
            for j in range(10):
                u=j/9; a=base+math.sin(u*3)*0.4
                put(cx+math.cos(a)*rr*u,cy+math.sin(a)*rr*u*0.55,"●",(235-layer*18,int(60+layer*22),int(105+layer*18)))
    put(cx,cy,"●",(255,190,205))
    for j in range(16): put(cx+math.sin(j*0.4+t)*0.7,cy+4+j,"│",(80,190,110))
    for j in range(7):
        put(cx-j,cy+10+j*0.4,"●",(90,205,125)); put(cx+j,cy+13+j*0.4,"●",(90,205,125))
if __name__=="__main__": run(draw)
