"""Readable three-page PDF exported from the same generated article and figures."""
from pathlib import Path
import re,html
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

R=Path(__file__).resolve().parents[1]
fonts=Path('C:/Windows/Fonts')
if (fonts/'arial.ttf').exists():
    for name,file in [('Article','arial.ttf'),('Article-Bold','arialbd.ttf'),('Article-Italic','ariali.ttf'),('Article-BoldItalic','arialbi.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
    pdfmetrics.registerFontFamily('Article',normal='Article',bold='Article-Bold',italic='Article-Italic',boldItalic='Article-BoldItalic')
    face='Article'
else:face='Helvetica'
styles={
    'title':ParagraphStyle('title',fontName=face+'-Bold',fontSize=23,leading=27,textColor=HexColor('#123647'),spaceAfter=9),
    'subtitle':ParagraphStyle('subtitle',fontName=face,fontSize=11,leading=15,textColor=HexColor('#53616a'),spaceAfter=8),
    'byline':ParagraphStyle('byline',fontName=face,fontSize=9,leading=12,textColor=HexColor('#53616a'),spaceAfter=18),
    'heading':ParagraphStyle('heading',fontName=face+'-Bold',fontSize=13,leading=17,textColor=HexColor('#123647'),spaceBefore=8,spaceAfter=9,keepWithNext=True),
    'body':ParagraphStyle('body',fontName=face,fontSize=10.5,leading=15.2,spaceAfter=10),
    'caption':ParagraphStyle('caption',fontName=face,fontSize=8.2,leading=11,textColor=HexColor('#53616a'),spaceAfter=12),
}
def markup(text):
    text=html.escape(text)
    text=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',text)
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)',lambda m:f'<a href="{m[2]}" color="#176c85">{m[1]}</a>',text)

qmd=(R/'index.qmd').read_text(encoding='utf8')
body=qmd.split('---',2)[2].strip()
story=[Paragraph('What Follows an Unexpected Rate Hike?',styles['title']),Paragraph('Output, prices and uncertainty in a Bayesian structural vector autoregression',styles['subtitle']),Paragraph('Zhenxin Li  |  December 13, 2026',styles['byline'])]
for block in body.split('\n\n'):
    block=block.strip()
    if not block:continue
    if block.startswith('## '):
        title=block[3:]
        if title in ['Estimate a distribution, not one response','Follow the shock over three years']:story.append(PageBreak())
        story.append(Paragraph(markup(title),styles['heading']))
    elif block.startswith('!['):
        match=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',block)
        file=R/match[2];w,h=ImageReader(str(file)).getSize()
        story.append(Image(str(file),width=516,height=516*h/w))
        story.append(Spacer(1,6))
        story.append(Paragraph(markup(match[1]),styles['caption']))
    else:story.append(Paragraph(markup(block.replace('\n',' ')),styles['body']))

def footer(c,doc):
    c.setStrokeColor(HexColor('#dce2e6'));c.line(48,36,564,36)
    c.setFont(face,8);c.setFillColor(HexColor('#66737d'))
    c.drawString(48,23,'What Follows an Unexpected Rate Hike?')
    c.drawRightString(564,23,str(doc.page))

pdf=R/'blog11.pdf'
doc=SimpleDocTemplate(str(pdf),pagesize=(612,792),rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=48,title='What Follows an Unexpected Rate Hike?',author='Zhenxin Li')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(pdf)
