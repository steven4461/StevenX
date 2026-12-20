from html import escape
from pathlib import Path
class Canvas:
 def __init__(self,w,h,background='white'):
  self.width,self.height=int(w),int(h)
  if self.width<=0 or self.height<=0: raise ValueError('Canvas dimensions must be positive')
  self.parts=[f'<rect x="0" y="0" width="{self.width}" height="{self.height}" fill="{_color(background)}"/>']
 def RECT(self,x,y,width,height,fill='none',stroke='none',stroke_width=1,radius=0):
  self.parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{_color(fill)}" stroke="{_color(stroke)}" stroke-width="{stroke_width}"/>'); return self
 def CIRCLE(self,x,y,radius,fill='none',stroke='none',stroke_width=1):
  self.parts.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{_color(fill)}" stroke="{_color(stroke)}" stroke-width="{stroke_width}"/>'); return self
 def LINE(self,x1,y1,x2,y2,color='black',width=2):
  self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{_color(color)}" stroke-width="{width}"/>'); return self
 def TEXT(self,x,y,content,size=24,color='black',font='sans-serif',anchor='start',weight='normal'):
  self.parts.append(f'<text x="{x}" y="{y}" font-family="{escape(str(font),quote=True)}" font-size="{size}" fill="{_color(color)}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(content))}</text>'); return self
 def SVG_TEXT(self): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}">'+''.join(self.parts)+'</svg>'
 def SAVE_SVG(self,filename):
  p=Path(str(filename)); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(self.SVG_TEXT(),encoding='utf-8'); return str(p)
def _color(v):
 s=str(v)
 if not s or any(c in s for c in '<>"\''): raise ValueError('Invalid colour value')
 return s
def new(w,h,background='white'): return Canvas(w,h,background)
EXPORTS={'NEW':new,'VERSION':'1.0.0'}
