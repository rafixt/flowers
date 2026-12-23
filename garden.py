#!/usr/bin/env python3
"""Garden — Termux: moonlit garden grows from falling seeds, fireflies.
Run: python garden.py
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

rng=random.Random(24)
flowers=[(rng.uniform(0.08,0.92),rng.uniform(0.55,0.8),rng.choice([(255,170,200),(255,220,130),(200,170,255),(255,150,150)])) for _ in range(16)]
flies=[(rng.random(),rng.random()) for _ in range(26)]
def draw(put,W,H,t):
    mx,my=W*0.84,H*0.13
    for dy in range(-3,4):
        for dx in range(-6,7):
            if (dx/6)**2+(dy/3)**2<1: put(mx+dx,my+dy,"●",(245,240,220))
    grow=min(1,(t%10)/4)
    for fx,fy,col in flowers:
        x,y=fx*W,fy*H; stem=int(H*0.16*grow)
        for j in range(stem): put(x+math.sin(j*0.5+t)*0.5,y+j,"│",(80,190,110))
        if grow>0.5:
            for p in range(6):
                a=p/6*6.283+t*0.2
                put(x+math.cos(a)*2.4,y+math.sin(a)*1.3,"●",col)
            put(x,y,"●",(255,240,180))
    for x in range(W):
        if rng.random()<0.8: put(x,H-3,"·",(70,160,95))
    for fx,fy in flies:
        x=(fx+0.03*math.sin(t*1.3+fy*9))*W; y=(0.25+fy*0.5+0.03*math.cos(t+fx*9))*H
        glow=0.5+0.5*math.sin(t*4+fx*30)
        put(x,y,"●",(int(255*glow),int(240*glow),int(140*glow)))
if __name__=="__main__": run(draw)
