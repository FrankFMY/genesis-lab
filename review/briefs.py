"""Build the three review sheets with ReportLab, IBM Plex Sans and Lora."""
from pathlib import Path
import os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
font=Path(os.environ.get('ARTIFACT_FONT_DIR','/usr/share/fonts/truetype/artifacts'))
for alias,folder,name in [('B','ibm-plex-sans','IBMPlexSans_700Bold'),('R','ibm-plex-sans','IBMPlexSans_400Regular'),('S','lora','Lora_400Regular'),('SB','lora','Lora_700Bold')]:
    pdfmetrics.registerFont(TTFont(alias,str(font/folder/(name+'.ttf'))))
pdfmetrics.registerFontFamily('R',normal='R',bold='B')
W,H=A4
c=canvas.Canvas(str(Path(__file__).with_name('Genesis-14-15-Review.pdf')),pagesize=A4,invariant=1)
c.setTitle('Genesis Lab   /   Three questions for independent review')
c.setAuthor('Artem Prianishnikov')
c.setSubject('State identification, cycle sampling and behavioural controls')
ink='#102740'; dark='#22394D'; muted='#4C6276'; teal='#006E63'; sky='#275794'; rust='#934419'; light='#E8F4F1'; rules='#C9D6DB'
L=40; X=W-L; width=X-L
root='https://github.com/FrankFMY/genesis-lab'
original=root+'/blob/main/studies/'
def draw(x,t,s,face='R',size=10,col=ink,right=False,center=False):
    c.setFillColor(HexColor(col));c.setFont(face,size)
    assert pdfmetrics.stringWidth(s,face,size)<=width+1,(s,size)
    (c.drawRightString if right else c.drawCentredString if center else c.drawString)(x,H-t,s)
def line(a,t,b,x,col=rules,w=.65):
    c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(a,H-t,b,H-x)
def box(x,t,w,h,fill):
    c.setFillColor(HexColor(fill));c.rect(x,H-t-h,w,h,stroke=0,fill=1)
def link(x,t,s,url,sz=9,col=teal,face='B'):
    draw(x,t,s,face,sz,col);w=pdfmetrics.stringWidth(s,face,sz)
    c.linkURL(url,(x,H-t-2,x+w,H-t+sz+1),relative=0,thickness=0)
def para(s,t,w=width,x=L,sz=11.15,lead=15,face='R',col=dark):
    p=Paragraph(s,ParagraphStyle('copy',fontName=face,fontSize=sz,leading=lead,textColor=HexColor(col),spaceBefore=0,spaceAfter=0))
    _,h=p.wrap(w,999);p.drawOn(c,x,H-t-h);return t+h
def label(t,s):
    draw(L,t+12,s,'B',12,accent);return t+18
def top(k,tag,title,q,sl):
    global accent,pale,page,slug
    page,slug=k,sl
    accent,pale=[(teal,light),(sky,'#EDF3FA'),(rust,'#FBF0E7')][k-1]
    c.bookmarkPage(sl);c.addOutlineEntry(title,sl)
    box(L,27,width,3,accent)
    draw(L,49,'GENESIS LAB    /    '+tag,'B',9,accent)
    draw(X,49,'REQUEST FOR REVIEW     •     31 DEC 2026','B',8.4,muted,True)
    draw(L,85,title,'SB',22,ink)
    return para(q,99,sz=12.1,lead=16,face='R')+14
def footer(y,refs,src):
    print(slug,'ends at',y)
    assert y<733
    line(L,741,X,741)
    for x,s,url in refs:link(x,758,s,url,8.5,accent)
    link(L,776,'Full note',root+'/blob/main/review/'+slug+'.md',8.5,accent)
    link(L+68,776,'Standalone check',root+'/blob/main/review/'+src,8.5,accent)
    link(L+174,776,'Base study  /  c4ead3e',root+'/tree/c4ead3eaf34b5f8d2d719b5a5f7774e57a2c0cba/studies',8.5,accent)
    draw(X,776,'EXPLORATORY    /    '+str(page)+' OF 3','B',8,muted,True)
    draw(L,798,'Artem Prianishnikov    /    Independent research    /    Working paper for review','R',8.65,muted)
    draw(L,811,'These are internal checks. Independent assessment and prior references are welcome. No priority claim is made.','R',8.65,muted)
    c.showPage()
def signature(y,s):
    box(L,y,width,41,pale);draw(W/2,y+26,s,'SB',13,accent,center=True);return y+52
def table(y,heads,rows,widths):
    assert sum(widths)<=width
    for i,row in enumerate([heads]+rows):
        if not i or i%2==0:box(L,y,width,21,pale if not i else '#F4F7F9')
        x=L+9
        for txt,w in zip(row,widths):
            assert pdfmetrics.stringWidth(txt,'B' if not i else 'R',10.1)<w-8
            draw(x,y+14.5,txt,'B' if not i else 'R',10.1,accent if not i else ink);x+=w
        y+=21
    return y+9
y=top(1,'14    /    FINITE AUTOMATA','One scan identifies every clock','<b>Question for review.</b> Does the lower bound for a fixed sequence extend to all counts of untouched coordinates? The preset test is a new addition to the original state bound.','14')
y=label(y,'The interface')
y=para('There are n ≥ 2 named clocks with delays 0 through 4, initially zero. One update acts on one clock by P or Q. In image order these maps are (2, 3, 4, 0, 1) and (2, 4, 1, 0, 3). Each query compares two delays, reports less, equal or greater, and leaves them intact. We charge only for updates. A deterministic emulator has no past input log or external clock.',y)+10
y=label(y,'State count   /   original claim, shorter proof')
y=para('P adds two modulo five, so all tuples are reachable. Choose a reference clock i. Compare it to every other clock j initially and after each of four updates P on i. Clock i visits all five delays. The number of readings with i strictly below j is the initial delay of j. If equality occurs at step t, the initial delay of i is the delay of j minus 2t modulo five.',y)+9
y=signature(y,'One fixed scan recovers the tuple.   For n = 4, exactly 625 states.')
y=para('Thus no two tuples can share a state in an exact emulator. The tuple itself suffices. For a known pair of candidates, two updates suffice. On two clocks the partitions at depths 0, 1 and 2 have sizes 3, 23 and 25. Project onto any pair containing a difference. Constant tuples of zeros and ones agree through depth one.',y)+10
y=label(y,'Preset identification   /   proposed extension')
y=para('Give the observer every pairwise comparison initially and after each update. Up to renaming, three updates use one of five address patterns. Each has eight P/Q words. The entries below give the largest number of distinct transcripts over these words and the number of initial tuples tested.',y)+9
y=table(y,['Address pattern','All clocks touched','One untouched clock'],[['000','Outside n ≥ 2','24 / 25'],['001','23 / 25','120 / 125'],['010','24 / 25','124 / 125'],['011','24 / 25','124 / 125'],['012','120 / 125','609 / 625']],[148,172,194])
y=para('Each maximum falls short. With several untouched clocks, copy a single untouched clock within each candidate. The same collision survives. A shorter successful preset could be padded to three updates. Four therefore suffice and are necessary. Adaptive identification is outside this claim.',y)
footer(y,[(L,'Vaandrager et al.  /  Apartness','https://arxiv.org/abs/2107.05419'),(L+185,'Panteleev  /  Preset distinguishing sequences','https://arxiv.org/abs/1412.0034')],'check14.py')
y=top(2,'15    /    GRAPH SAMPLING','One cycle or two at the threshold?','<b>Question for review.</b> Does parity give exact total variation after the common cards cancel? A reference for the fixed-size identity would also be useful.','15')
y=para('Choose with equal priors between A, a cycle on 2m vertices, and B, two disjoint cycles of m vertices each. For m ≥ 3, observe the unlabelled subgraph induced by a uniform k-subset. Below m the distributions agree. At k = m the optimal accuracy is',y)
box(L,y+9,width,53,pale)
draw(W/2-67,y+41,'P*  =  1/2  +','SB',15,accent,center=True)
draw(W/2+57,y+27,'2','SB',13,accent,center=True);draw(W/2+62,y+21,'m−1','B',8.5,accent)
line(W/2+9,y+32,W/2+117,y+32,accent,.9)
draw(W/2+63,y+47,'binom(2m, m)','SB',11,accent,center=True)
y+=74
y=label(y,'1    Pair the cards that miss a column')
y=para('Lay out two rows of m vertices. Neighbouring columns have horizontal edges. To close each row, connect the last column to the first, crossing the two edges in A and keeping them straight in B. For a subset with an empty column, swap the rows strictly before the first such column. This involution moves the discrepancy to a cut with no selected edge. If the first column is empty, the closure is already invisible. The paired induced graphs are isomorphic.',y)+11
y=label(y,'2    Separate the remaining cards by a visible statistic')
y=para('At k = m there is now exactly one vertex per column. There are 2<super>m</super> such subsets per graph. In B, a missing edge means a change of row, and a circular binary word has an even number of changes. In A the crossed closure toggles one of these conditions. Thus m minus the number of observed edges is even for B and odd for A. This statistic survives forgetting all labels.',y)+11
y=label(y,'3    Count the residual mass')
y=para('The common histogram cancels type by type. The residual histograms have disjoint support, even if a type also occurred in the common histogram. Their absolute count difference sums to 2<super>m+1</super>. Divide by twice the number of subsets to obtain total variation. Equal-prior accuracy is one half plus half this distance.',y)+9
y=table(y,['m','Subsets per graph','Absolute difference','Optimal accuracy'],[['3','20','16','7 / 10'],['4','70','32','43 / 70'],['5','252','64','71 / 126']],[55,151,154,154])
y=para('<b>Context.</b> Spinoza and West proved more general deck equality below the threshold. McGregor and Sengupta used the empty-pair coupling in Theorem 10 for random deletions. The question here concerns exact equality at fixed size. Only the original menu comparison requires odd m.',y)
footer(y,[(L,'Spinoza & West  /  Degree two','https://arxiv.org/abs/1609.00284'),(L+177,'McGregor & Sengupta  /  ICALP 2022, Theorem 10','https://doi.org/10.4230/LIPIcs.ICALP.2022.96')],'check15.py')
y=top(3,'14 + 15    /    BEHAVIOURAL CONTROLS','What does the gate actually sense?','<b>Question for review.</b> Which intervention would best separate sensitivity to attainable outcomes from sensitivity to visible wiring? These controls concern specific behavioural tests.','controls')
y=label(y,'14    A race can mimic a preference for a wider menu')
y=para('Four terminals A, B, C and D emit in a uniformly random strict order. Each branch has three buttons. The visible wiring is ABC versus DDD. The first pulse wins. The visibly wider branch wins in 18 of 24 orders. If the true wiring agrees, the actually wider branch wins with probability 3/4. Reversing only the downstream wiring reduces that probability to 1/4. The hidden change has no path to the race by construction.',y)+12
y=label(y,'15    Two measures of future control')
y=para('Each cycle vertex is a button. Pressing it produces one of its two incident edges with equal probability. For n buttons the ordinary one-step channel capacity is log<sub>2</sub>(n) − 1 bits. Uniform input makes the output uniform, and each input leaves one bit of conditional uncertainty.',y)+8
y=para('Our external measure M counts the largest one-use menu of buttons with disjoint output supports. It equals the sum of the integer parts of half the cycle lengths. With 6 buttons in one ring, M = 3. With two triangles, M = 2. Capacity is identical. Any positive uniform full-support noise collapses both literal zero-error menus to one.',y)+11
y=label(y,'A transfer test with the same rule and readout')
y=para('Each cell updates synchronously. Rows give the cell’s current state and columns the sum of its two neighbours. Set one uniformly chosen site per door to 1, all others to 0, independently. A site emits if its state is 2. Read the two starting sites after 4n steps. A sole emission selects that door.',y)+8
y=table(y,['State / sum','0','1','2','3','4'],[['0','0','1','2','2','0'],['1','1','1','1','2','2'],['2','1','2','2','2','2']],[134,76,76,76,76,76])
y=table(y,['Cycle sizes A vs B','M for A / B','A wins','B wins','Tie'],[['6 vs 3 + 3','3 / 2','1','0','0'],['13 vs 3 + 3 + 3 + 4','6 / 5','0','4 / 13','9 / 13']],[158,112,83,85,76])
y=para('The gate detects the parity of the component that received the pulse. In the second test every strict choice favours the smaller menu. The researchers chose the rule family, wiring, test statistic and readout. Neither mechanism receives rewards. These results do not establish intrinsic motivation.',y)
footer(y,[(L,'Klyubin, Polani & Nehaniv  /  Empowerment','https://doi.org/10.1109/CEC.2005.1554676'),(L+228,'Clock model',original+'14/REVIEW.md'),(L+326,'Channel model',original+'15/REVIEW.md')],'check_controls.py')
c.save()
