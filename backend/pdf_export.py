"""Create an illustrated, printable storybook PDF in memory."""
import io
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape

W,H=612,792

def paragraph(c,text,top,size=20,leading=29,bold=False,center=False,max_height=240):
    while size >= 10:
        style=ParagraphStyle('book',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=leading,textColor=HexColor('#302945'),alignment=1 if center else 0,splitLongWords=True)
        p=Paragraph(escape(text).replace('\n','<br/>'),style)
        _,height=p.wrap(W-100,max_height)
        if height<=max_height: break
        size-=1; leading-=1.3
    if height>max_height: raise ValueError('Text exceeds the printable page area.')
    p.drawOn(c,50,top-height)
    return top-height


def make_pdf(book, image_for):
    out=io.BytesIO(); c=canvas.Canvas(out,pagesize=(W,H)); c.setTitle(book['title'])
    def background():
        c.setFillColor(HexColor('#fff9ee')); c.rect(0,0,W,H,fill=1,stroke=0)
        c.setStrokeColor(HexColor('#e5dacc')); c.roundRect(24,24,W-48,H-48,16,stroke=1,fill=0)
    def label(text,y):
        c.setFont('Helvetica-Bold',10); c.setFillColor(HexColor('#8064a6')); c.drawCentredString(W/2,y,text)
    def art(index,x,y,w,h):
        c.drawImage(ImageReader(io.BytesIO(image_for(index))),x,y,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
    background(); label('STORYBOOK STUDIO  /  A PERSONALIZED STORY',735)
    paragraph(c,book['title'],700,34,40,True,True,130)
    art(0,48,215,516,340)
    paragraph(c,f"Made especially for {book['name']}",170,22,28,False,True,75)
    label(f"{book['theme'].upper()}  /  AGES {book['age']}  /  {len(book['pages'])} STORY PAGES",65); c.showPage()
    for i,page in enumerate(book['pages'],1):
        background(); label(f'CHAPTER {i:02d}  /  {len(book["pages"]):02d}',735)
        paragraph(c,page['heading'],704,26,32,True,False,78)
        art(i,48,315,516,330)
        paragraph(c,page['text'],286,22 if book['age']<=5 else 18,29 if book['age']<=5 else 25,max_height=215)
        label(str(i),51); c.showPage()
    background(); label('THE END',680)
    paragraph(c,'A little lesson to remember' if book['language']=='English' else 'Una lección para recordar',620,32,40,True,True,145)
    paragraph(c,book['moral'],440,26,36,False,True,220)
    label('STORYBOOK STUDIO',75); c.showPage(); c.save(); return out.getvalue()
