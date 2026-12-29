#!/usr/bin/env python3
"""Rebuild the static profile art from the existing project artwork.
Requires Inkscape. GitHub's daily stats refresh does not use this script.
"""
from pathlib import Path
from html import escape
import base64, subprocess, tempfile, re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/premium'
OUT.mkdir(exist_ok=True)
BG='#211b17'; CARD='#2a221d'; BORDER='#4a3a30'; FG='#f4e9db'; MUTED='#c5b5a6'; ACCENT='#efa66f'; DIM='#a88d76'
FONT='Inter, Open Sans, Arial, sans-serif'
class Panel:
    def __init__(self,w,h,r=15):
        self.w,self.h=w,h
        self.items=['<defs><linearGradient id="base" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#29211b"/><stop offset="1" stop-color="#181513"/></linearGradient><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#211b17"/><stop offset=".3" stop-color="#211b17" stop-opacity=".65"/><stop offset="1" stop-color="#211b17" stop-opacity="0"/></linearGradient></defs>']
        self.rect(.5,.5,w-1,h-1,'url(#base)',BORDER,r)
    def rect(self,x,y,w,h,fill,stroke=None,r=0):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>')
    def line(self,x1,y1,x2,y2,stroke=BORDER):
        self.items.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{stroke}" fill="none"/>')
    def txt(self,x,y,s,size=14,color=FG,weight=400,anchor='start',spacing=0):
        self.items.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(s)}</text>')
    def image(self,name,x,y,w,h,r=8):
        data=base64.b64encode((ROOT/'assets'/name).read_bytes()).decode()
        i=f'clip{len(self.items)}'
        self.items.append(f'<defs><clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath></defs><image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{data}" clip-path="url(#{i})"/>')
    def dot(self,x,y,r=3,fill=ACCENT):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
    def chip(self,x,y,s,color=ACCENT,w=None):
        w=w or len(s)*7.1+20
        self.rect(x,y,w,23,'#322820','#594233',6)
        self.txt(x+w/2,y+15.5,s,10.5,color,600,'middle')
        return x+w+7
    def save(self,name):
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">{"".join(self.items)}</svg>'
        with tempfile.NamedTemporaryFile(suffix='.svg',mode='w') as f:
            f.write(svg);f.flush()
            subprocess.run(['inkscape',f.name,f'--export-filename={OUT/name}.png','--export-dpi=144'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def hero():
    p=Panel(887,205)
    p.image('hero.jpg',561,1,325,203,14)
    p.rect(546,1,130,203,'url(#fade)')
    p.txt(29,63,'M. Talha',47,FG,650)
    p.txt(29,94,'Agentic AI Engineer  ·  Backend Developer',16,ACCENT,600)
    p.txt(29,119,'Building intelligent systems that work reliably in production.',12.6,MUTED,500)
    p.line(29,140,514,140)
    p.dot(34,163,3.5,'#91a58b')
    p.txt(46,167,'Open to remote engineering roles & collaborations',12,MUTED,500)
    p.txt(29,188,'AI agents  ·  APIs  ·  Data systems',11,DIM,400)
    p.save('hero')

def focus():
    p=Panel(887,273)
    p.txt(24,32,'Engineering specialization',20,FG,650)
    
    cards=[
      ('Agentic AI','Planning, tool calling & stateful workflows','Replanning · HITL · goal verification','AG'),
      ('Backend engineering','APIs, authentication & data modeling','Transactions · strict schemas · integrations','BE'),
      ('Applied AI','Retrieval, structured outputs & evaluation','RAG · OCR · model behavior','AI'),
      ('AI infrastructure','Model gateways, deployment & reliability','Fallbacks · observability · streaming','IN'),
    ]
    for i,(name,desc,detail,mark) in enumerate(cards):
        x=24+i%2*426;y=48+i//2*106
        p.rect(x,y,413,96,'#2b241e','#493a30',10)
        p.rect(x+13,y+13,32,32,'#453124','#664735',7)
        # Purposeful category pictograms instead of decorative abbreviations.
        cx,cy=x+29,y+29
        if mark=='AG':
            for ox,oy in [(-8,6),(8,6),(0,-7)]:
                p.dot(cx+ox,cy+oy,2.5)
            p.line(cx,cy-4,cx-7,cy+4,ACCENT);p.line(cx,cy-4,cx+7,cy+4,ACCENT);p.line(cx-5,cy+6,cx+5,cy+6,ACCENT)
        elif mark=='BE':
            for dy in (-7,0,7):
                p.rect(cx-9,cy+dy-2,18,4,'none',ACCENT,1)
        elif mark=='AI':
            p.items.append(f'<circle cx="{cx-1}" cy="{cy-1}" r="7" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>')
            p.line(cx+4,cy+4,cx+10,cy+10,ACCENT)
            p.dot(cx-1,cy-1,2)
        else:
            for dy in (-6,5):
                p.rect(cx-9,cy+dy-3,18,8,'none',ACCENT,2)
                p.dot(cx+5,cy+dy+1,1.5)
        p.txt(x+55,y+30,name,15,FG,650)
        p.txt(x+14,y+61,desc,12,MUTED)
        p.txt(x+14,y+80,detail,11,ACCENT,500)
    p.save('focus')

def logo(p, slug, x, y, color, size=21):
    source=(ROOT/'assets'/'tech-logos'/(slug+'.svg')).read_text()
    # Embed source vector shapes; original explicit fills are preserved.
    vb=re.search(r'viewBox="([^"]+)"',source).group(1)
    shapes=source[source.index('>')+1:source.rfind('</svg>')]
    shapes=re.sub(r'<title>.*?</title>', '', shapes, flags=re.S)
    p.items.append(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}" preserveAspectRatio="xMidYMid meet"><g fill="{color}">{shapes}</g></svg>')

def generic_icon(p,slug,x,y,size=21):
    # Generic symbols for technologies without a dedicated brand logo.
    c='#d5b698'
    mid=x+size/2
    if slug=='sql':
        p.items.append(f'<ellipse cx="{mid}" cy="{y+4}" rx="8" ry="3" fill="none" stroke="{c}" stroke-width="1.5"/>')
        p.items.append(f'<path d="M{mid-8} {y+4}v11c0 4 16 4 16 0V{y+4}M{mid-8} {y+10}c0 4 16 4 16 0" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>')
    elif slug=='ocr':
        p.items.append(f'<path d="M{x+1} {y+7}V{y+1}H{x+7}M{x+14} {y+1}H{x+20}V{y+7}M{x+20} {y+14}V{y+20}H{x+14}M{x+7} {y+20}H{x+1}V{y+14}M{x+5} {y+10.5}H{x+16}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>')
    else:
        p.items.append(f'<path d="M{x+1} {y+10}h3l2-5 3 11 3-14 3 15 2-7h3" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')

def stack():
    # Compact aligned logo rows: real brand artwork rather than heavy cards.
    p=Panel(887,274)
    p.txt(24,31,'Technology stack',20,FG,650)
    groups=[
        ('Languages',[
             ('typescript','TypeScript','#5ca4e4'),('javascript','JavaScript','#f7df1e'),
             ('python','Python','#72a9d7'),('cplusplus','C++','#6d9fc8'),('sql','SQL',MUTED)]),
        ('Agentic AI',[
             ('langgraph','LangGraph','#dedbd0'),('modelcontextprotocol','MCP','#f2e8da'),
             ('groq-svgl','Groq','#f54f35'),('openai_dark-svgl','GPT-OSS','#ffffff'),
             ('ocr','Tesseract.js',MUTED)]),
        ('Backend',[
             ('nodedotjs','Node.js','#8cc65b'),('nestjs','NestJS','#ed5673'),('zod','Zod','#7aa5ed')]),
        ('Frontend',[
             ('nextdotjs','Next.js','#f2e8da'),('react','React','#61dafb'),
             ('html5','HTML5','#e8846a'),('css','CSS','#ad96f4'),('speech','Web Speech',MUTED)]),
        ('Data',[
             ('postgresql','PostgreSQL','#83a8d2'),('supabase','Supabase','#3ecf8e')]),
        ('Cloud & DevOps',[
             ('vercel','Vercel','#f2e8da'),('cloudflare','Cloudflare R2','#f5a044'),
             ('git','Git','#f16043'),('githubactions','GitHub Actions','#83a9ef')])
    ]
    p.line(24,43,863,43)
    for i,(category,items) in enumerate(groups):
        y=48+i*36
        p.txt(24,y+19,category,12.3,FG,600)
        p.line(155,y+2,155,y+26,'#4b3d33')
        for j,(slug,name,color) in enumerate(items):
            x=171+j*139
            if slug in ('sql','ocr','speech'):
                generic_icon(p,slug,x,y+3)
            else:
                logo(p,slug,x,y+3,color)
            p.txt(x+28,y+18.5,name,11.7,MUTED,500)
        if i<len(groups)-1:
            p.line(24,y+32,863,y+32,'#3c3028')
    p.save('stack')

def aurum():
    p=Panel(887,358)
    p.image('aurum.jpg',591,14,282,110,10)
    p.txt(24,28,'FLAGSHIP ENGINEERING PROJECT',10,ACCENT,650,spacing=1.1)
    p.txt(23,61,'Aurum AI',30,FG,650)
    p.txt(24,85,'Domain-specific autonomous agentic system',15.8,ACCENT,600)
    p.txt(24,104,'Understands requests, plans tasks and acts on live hotel data.',11.9,MUTED)
    p.txt(24,120,'Executes multi-step workflows with verification and approvals.',11.9,MUTED)
    p.line(24,137,863,137)
    p.txt(24,158,'Agent execution loop',12,FG,650)
    steps=[('Reason & plan','Semantic routing'),('Execute tools','MCP · HITL before writes'),('Verify & replan','Goal checks / recovery'),('Finish','Stream verified outcome')]
    for i,(title,detail) in enumerate(steps):
        x=24+i*213
        p.rect(x,169,199,48,'#30251e','#4c3b2e',7)
        p.txt(x+10,186,title,12,FG,650)
        p.txt(x+10,203,detail,10.3,MUTED)
        if i<3:
            p.txt(x+204,192,'→',11,ACCENT,650)
    # Loop shows verification can make the agent plan again.
    p.items.append(f'<path d="M{24+2*213+99} 218v11H{24+99}v-7" fill="none" stroke="{ACCENT}" stroke-opacity=".78" stroke-width="1.1"/>')
    p.items.append(f'<path d="M119 225l4-5 4 5" fill="none" stroke="{ACCENT}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>')
    p.txt(342,241,'Adaptive replanning',9.7,ACCENT,500,'middle')
    p.line(24,251,863,251)
    details=[
        ('Durable orchestration','LangGraph state & Postgres checkpoints'),
        ('Grounded execution','MCP tool registry · Zod · live availability'),
        ('Knowledge & memory','Postgres FTS RAG · session context'),
        ('Reliable reasoning','GPT-OSS 20B / 120B · model fallback'),
        ('Safe transactions','Guardrails · RLS · approval-gated bookings'),
        ('Evaluation & UX','Regression evals · streaming generative UI'),
    ]
    for i,(title,detail) in enumerate(details):
        x=24+i%3*283;y=273+i//3*48
        p.dot(x+3,y-4,2.4,ACCENT)
        p.txt(x+13,y,title,12.3,FG,650)
        p.txt(x+13,y+18,detail,10.6,MUTED)
    p.save('aurum')

def project(name,title,desc1,desc2,tag):
    p=Panel(438,117)
    p.image(name+'.jpg',294,8,136,101,8)
    p.txt(15,27,title,16,FG,650)
    p.txt(15,49,desc1,11.7,MUTED)
    p.txt(15,65,desc2,11.7,MUTED)
    p.chip(15,81,tag,w=max(70,len(tag)*6.3+21))
    p.txt(263,100,'↗',15,ACCENT,600)
    p.save(name)

hero();focus();stack();aurum()
project('psx-desk','PSX Desk','Live market data, research','and investment signals.','Fintech')
project('killswitch','KillSwitch','Track trials and subscriptions.','Cancel without friction.','Productivity')
project('snaprecall','SnapRecall','Private screenshot library','with intelligent search.','Privacy-first')
project('taxdastak','TaxDastak','Local-first tax filing for','Pakistani freelancers.','Fintech')
