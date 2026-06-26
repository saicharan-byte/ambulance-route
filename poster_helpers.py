"""Helper functions for poster generation."""
from PIL import ImageDraw, ImageFont

def gf(sz, bold=False):
    names = (["arialbd.ttf","calibrib.ttf"] if bold else ["arial.ttf","calibri.ttf"])
    for n in names:
        for d in ["C:/Windows/Fonts/", ""]:
            try: return ImageFont.truetype(d+n, sz)
            except: pass
    return ImageFont.load_default()

# Fonts
FT=gf(72,True); FS=gf(30); FH=gf(28,True); FB=gf(20); FBB=gf(20,True)
FSM=gf(18); FSMB=gf(18,True); FTN=gf(15); FTNB=gf(15,True); FNUM=gf(22,True)

# Colors
NAVY="#0c1a3a"; DBLUE="#162752"; RED="#e63946"; WHITE="#fff"; BLUE="#2563eb"
PURPLE="#7c3aed"; GREEN="#059669"; CYAN="#0891b2"; LGRAY="#f1f5f9"
GRAY="#64748b"; BDR="#cbd5e1"; GOLD="#f59e0b"; TEAL="#14b8a6"
DGRAY="#1e293b"; ORANGE="#ea580c"

class PosterDraw:
    def __init__(self, draw):
        self.d = draw
    
    def rect(self, x,y,w,h, fill=None, outline=None, width=1):
        self.d.rectangle([x,y,x+w,y+h], fill=fill, outline=outline, width=width)
    
    def rrect(self, x,y,w,h,r, fill=None, outline=None, width=1):
        self.d.rounded_rectangle([x,y,x+w,y+h], r, fill=fill, outline=outline, width=width)
    
    def txt(self, x,y,t, font=None, fill="#1e293b", anchor="lt"):
        self.d.text((x,y), t, font=font or FB, fill=fill, anchor=anchor)
    
    def wrap(self, t, font, mw):
        words=t.split(); lines=[]; ln=""
        for w in words:
            test=f"{ln} {w}".strip()
            if self.d.textlength(test,font)<=mw: ln=test
            else:
                if ln: lines.append(ln)
                ln=w
        if ln: lines.append(ln)
        return lines
    
    def dwrap(self, x,y,t, font, fill, mw, sp=4):
        for ln in self.wrap(t, font, mw):
            self.d.text((x,y), ln, font=font, fill=fill); y+=font.size+sp
        return y
    
    def sec_hdr(self, x,y,w, num, title):
        self.rrect(x,y,w,38,6, fill=NAVY)
        self.d.ellipse([x+6,y+4,x+34,y+32], fill=RED)
        self.txt(x+20, y+18, str(num), FNUM, WHITE, "mm")
        self.txt(x+42, y+6, title, FH, WHITE)
        return y+42
    
    def mod_box(self, x,y,w,h, color, title, lines):
        self.rrect(x,y,w,h,5, outline=color, width=2)
        self.rrect(x,y,w,28,5, fill=color)
        self.rect(x+1,y+16,w-2,13, fill=color)
        self.txt(x+8,y+4, title, FSMB, WHITE)
        cy=y+34
        for line in lines:
            if line.startswith("**"):
                parts=line[2:].split("**",1)
                self.txt(x+8,cy, parts[0], FSMB, "#1e293b")
                if len(parts)>1:
                    bw=self.d.textlength(parts[0],FSMB)
                    self.txt(x+8+bw,cy, parts[1], FSM, GRAY)
            else: self.txt(x+8,cy, line, FSM, "#334155")
            cy+=22
        return cy

    def draw_graph(self, cx, cy, scale=1.0):
        """Draw a small weighted graph diagram."""
        s=scale
        nodes = {"S":(cx,cy),"A":(cx+int(50*s),cy-int(35*s)),"B":(cx+int(50*s),cy+int(35*s)),
                 "C":(cx+int(110*s),cy),"H":(cx+int(160*s),cy)}
        edges = [("S","A","3"),("S","B","4"),("A","C","5"),("B","C","2"),("C","H","3")]
        for (a,b,w) in edges:
            self.d.line([nodes[a],nodes[b]], fill="#94a3b8", width=2)
            mx=(nodes[a][0]+nodes[b][0])//2; my=(nodes[a][1]+nodes[b][1])//2
            self.txt(mx,my-8,w,FTN,"#64748b","mt")
        colors={"S":GREEN,"H":RED,"A":BLUE,"B":BLUE,"C":PURPLE}
        for n,(nx,ny) in nodes.items():
            self.d.ellipse([nx-12,ny-12,nx+12,ny+12], fill=colors.get(n,BLUE))
            self.txt(nx,ny,n,FTNB,WHITE,"mm")

    def draw_game_tree(self, cx, cy):
        """Draw a minimax game tree."""
        # Root MAX
        self.d.ellipse([cx-14,cy-14,cx+14,cy+14], fill="#dc2626")
        self.txt(cx,cy,"MAX",FTN,WHITE,"mm")
        # Two MIN children
        for dx in [-50,50]:
            mx,my=cx+dx,cy+40
            self.d.line([(cx,cy+14),(mx,my-14)], fill="#94a3b8", width=2)
            self.d.ellipse([mx-14,my-14,mx+14,my+14], fill=BLUE)
            self.txt(mx,my,"MIN",FTN,WHITE,"mm")
            # Leaf values
            for dx2 in [-22,22]:
                lx,ly=mx+dx2,my+35
                self.d.line([(mx,my+14),(lx,ly-8)], fill="#94a3b8", width=2)
                self.d.rounded_rectangle([lx-12,ly-8,lx+12,ly+8],3,fill=LGRAY,outline=BDR)
                val=str([3,5,2,8][(dx+50)//50*2+(dx2+22)//44])
                self.txt(lx,ly,val,FTN,DGRAY,"mm")

    def draw_bayesian(self, cx, cy):
        """Draw a Bayesian network DAG."""
        nodes=[("W",cx-40,cy),("T",cx,cy),("Tr",cx,cy+40),("A",cx+40,cy),("D",cx,cy+80)]
        for label,nx,ny in nodes:
            self.d.ellipse([nx-14,ny-14,nx+14,ny+14], fill=GREEN)
            self.txt(nx,ny,label,FTN,WHITE,"mm")
        arrows=[("W","Tr"),("T","Tr"),("A","Tr"),("Tr","D")]
        pos={n[0]:(n[1],n[2]) for n in nodes}
        for a,b in arrows:
            ax,ay=pos[a]; bx,by=pos[b]
            self.d.line([(ax,ay+14),(bx,by-14)], fill="#94a3b8", width=2)
