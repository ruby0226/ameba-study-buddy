"""Build the standalone assembly viewer and 1:1 gauges. Windows MS JhengHei."""
import base64,json,io
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdf
for face,s in [('r',''),('b','bd')]:
    pdfmetrics.registerFont(TTFont(face,'C:/Windows/Fonts/msjh'+s+'.ttc'))
K='#162F40';W='#FFFFFF';B='#1459B3';T='#00776D';Y='#FFC74A';R='#B83722';V='#8144A8';O='#AF5600'
S='#4D6574';G='#DFE9EA';F='#F3F7F7';P='#FFE5A2';D='#C28B4D';L='#D9F2E9';A='#FFEDDB'
path=Path('output/pdf/啾啾_實物定位紙型.pdf')
path.parent.mkdir(exist_ok=True,parents=True)
def paint(f=None,s=None,w=.36):
    c.setStrokeColor(HexColor(s or K)); c.setFillColor(HexColor(f or W)); c.setLineWidth(w)
    return dict(fill=bool(f),stroke=bool(s))
def box(x,y,w,h,f=None,s=None,r=0,t=.36):
    c.roundRect(x,y,w,h,r,**paint(f,s,t))
def line(x,y,a,b,col=K,t=.42,dash=False):
    paint(None,col,t)
    if dash:c.setDash([2,1.45])
    c.line(x,y,a,b); c.setDash([])
def dot(x,y,r,f=None,s=None,t=.36):
    c.circle(x,y,r,**paint(f,s,t))
def poly(pts,f,s=None,t=.4):
    p=c.beginPath();p.moveTo(*pts[0])
    for a,b in pts[1:]:p.lineTo(a,b)
    p.close();c.drawPath(p,**paint(f,s,t))
def txt(x,y,st,size=3.6,col=K,anchor=.5,b=True):
    st=str(st);font='b' if b else 'r'
    w=pdfmetrics.stringWidth(st,font,size)
    if x-anchor*w<.5 or x+(1-anchor)*w>209.5:print('overflow',x,y,st)
    c.saveState();c.translate(x,y);c.scale(1,-1);c.setFillColor(HexColor(col));c.setFont(font,size)
    c.drawString(-anchor*w,0,st);c.restoreState()
def arrow(x,y,u,v,col=T,t=.8):
    from math import hypot
    n=hypot(u-x,v-y);a,b=(u-x)/n,(v-y)/n
    line(x,y,u-2*a,v-2*b,col,t)
    poly([(u,v),(u-4*a-2*b,v-4*b+2*a),(u-4*a+2*b,v-4*b-2*a)],col)
def setup(h):
    c.translate(0,h*mm);c.scale(mm,-mm);c.setLineCap(1);c.setLineJoin(1)
def page(n,title,desc):
    setup(297)
    txt(15,16,'啾啾   /   實物定位紙型     +     '+str(n)+' / 3',3.6,T,0)
    txt(15,27,title,6.6,K,0);txt(15,35,desc,3.55,S,0,False)
    line(15,277,65,277)
    for i in range(6):line(15+10*i,275,15+10*i,279)
    txt(71,278.5,'量這一段要正好 50 mm。A4 直印，實際大小 100%。',3.65,K,0)
    txt(15,287,'黑色外框才剪開。綠色虛線對摺。彩色區只用來放實物比對，不能照著挖空。',3.5,R,0)
def label(x,y,st):
    txt(x,y,st,4.1,T)
def guide(x,y,w,h,name,small):
    box(x,y,w,h,F,G,1.5);txt(x+w/2,y+h/2-1,name,4,K);txt(x+w/2,y+h/2+5,small,3.05,S)
def axis(y):
    line(15,y,195,y,B,.4,True)
    for x in (15,195):
        dot(x,y,1.2,B)
        line(x-2.8,y,x+2.8,y,B,.55)
def template():
    global c
    c=canvas.Canvas(str(path),pagesize=A4)
    c.setTitle('啾啾｜試排、輪軸定位和折架')
    page(1,'先把零件放上紙，這張是車頂面','先不剪。車頭向上，人在車尾。範例底板 180 × 200 mm，實物越界時先加大紙板。')
    box(15,46,180,200,None,K)
    txt(105,43,'↑  車頭，超音波朝這邊',3.6,T)
    guide(18,49,60,49,'相機與主板','左邊留 USB 出線空間')
    guide(80,49,55,25,'超音波架','兩個圓筒朝前')
    guide(144,49,45,42,'光敏板','感光面朝上')
    guide(20,103,170,57,'麵包板橫放','先把感測器接好再搬上來，讓用到的孔靠近感測器')
    guide(23,166,37,23,'正極端子','獨立一塊')
    guide(23,198,37,23,'負極端子','獨立一塊')
    guide(68,162,74,74,'電池盒','開關朝車尾，勿黏死')
    txt(168,179,'空著走線',3.6,T)
    txt(168,209,'線不越邊',3.6,T)
    for x in (15,195):dot(x,191,1.2,B)
    txt(105,253,'車尾  /  從這邊看，左手是左輪，右手是右輪。',3.6,T)
    txt(15,262,'先拿空電池盒試擺。主板或麵包板放不下就移位或加寬，保持兩側輪子在板外。',3.55,K,0)
    txt(15,269,'先別黏。手指要能插拔接頭，線要夠長。若尺寸合適，沿外框描兩片瓦楞板。',3.55,K,0)
    c.showPage()
    page(2,'翻到背面，兩個白色轉軸對同一條線','像翻書一樣左右翻面，車頭保持向上。這面朝地，左右輪的位置會對調。')
    box(15,46,180,200,None,K)
    txt(105,43,'↑  車頭',3.6,T)
    box(90,54,30,30,L,T,2)
    line(95,69,115,69,T,.3,True);line(105,59,105,79,T,.3,True)
    txt(105,92,'前滑腳中心，距前緣 23 mm',4,T)
    txt(105,102,'先裝兩輪，最後量高度再墊。',3.5,S)
    txt(105,121,'車身底面',7,K)
    txt(105,132,'不要剪軸線，也不用在板上鑽輪軸孔。',3.7,R)
    for x in (16,169):
        box(x,183,25,26,'#DEEBFD',None,2)
        box(x+7,166,11,61,'#FFE8B9',None,1)
    axis(191)
    txt(105,182,'距車頭 145 mm',4,B);txt(105,200,'軸心看藍線，橘帶是膠帶示意',3.8,B)
    txt(29,158,'右輪馬達',3.9,B);txt(181,158,'左輪馬達',3.9,B)
    arrow(34,191,10,191,B);arrow(176,191,200,191,B)
    txt(105,238,'車尾  /  這面朝下',4,T)
    txt(15,256,'先把紙型兩側藍點轉印到紙板邊緣，用尺連線。兩輪先試裝，確認整圈離板至少 2 mm。',3.42,K,0)
    txt(15,264,'底板改長時，從車尾往前量 55 mm 畫軸線。整車重心要在軸線前方，防止往後倒。',3.42,K,0)
    c.showPage()
    page(3,'先折一個 L 形架，探頭不用挖洞','用薄卡紙做。把模組的平背靠在立面，兩個金屬圓筒朝外。先看排針方向再決定貼多高。')
    for x,w,h,name in [(20,55,48,'超音波'),(108,40,48,'相機')]:
        box(x,47,w,h+25,None,K)
        line(x,47+h,x+w,47+h,T,.5,True)
        txt(x+w/2,59,name+'架',4.3,T)
        txt(x+w/2,72,'立面朝前',3.8)
        txt(x+w/2,87,'底邊向後折',3.4,S)
        txt(x+w/2,110,'底腳 25 mm',3.6,T)
    poly([(159,47),(187,47),(159,75)],None,K)
    poly([(159,83),(187,83),(159,111)],None,K)
    txt(177,119,'側撐 × 2',3.4)
    txt(15,132,'沿虛線把底腳往背面折直角。三角側撐的兩條直邊各貼立面背後和底腳，左右各一片。',3.45,K,0)
    txt(15,139,'相機先試排線能到的高度，太高就裁短或移近主板。新手先把超音波架固定好。',3.45,K,0)
    line(15,147,195,147,G)
    txt(15,158,'輪子有原廠接口就直接用，沒有才用這兩個圓找中心',4.7,K,0)
    for x,r in [(38,15),(88,16)]:
        dot(x,182,r,None,K);line(x-r,182,x+r,182,S,.25);line(x,182-r,x,182+r,S,.25)
        dot(x,182,.8,R);txt(x,205,'直徑 '+str(2*r)+' mm',3.6)
    txt(118,177,'瓶蓋不合這兩種尺寸時',3.8,T,0)
    txt(118,187,'沿實物描圓剪下。',3.5,K,0)
    txt(118,195,'對摺兩次，交點就是圓心。',3.5,K,0)
    txt(15,219,'紙板墊片   /   依輪子離地高度決定片數，底面包平滑膠帶。',4.05,T,0)
    for x in range(16,190,30):
        box(x,226,25,25,None,K)
        txt(x+12.5,240,'25 × 25',3.3,S)
    txt(15,263,'剪紙之前移開所有電子零件和電池。紙邊如果擋到鏡頭、排針或螺絲，先剪短紙架再裝。',3.5,K,0)
    c.showPage();c.save()
template()
cards=[]
buf=io.BytesIO()
c=canvas.Canvas(buf,pagesize=(210*mm,132*mm))
def start(tag=''):
    setup(132)
    box(0,0,210,132,'#F7F9F8')
    if tag:
        txt(9,10,tag,4,T,0)
def card(group,title,do,check,fail):
    cards.append(dict(g=group,title=title,do=do,ok=check,fail=fail));c.showPage()
def mech(*args):card('做車身',*args)
def rear():
    box(10,19,190,95,'#FAE2B6',D,2)
    line(10,83,200,83,B,.42,True)
    txt(105,27,'↑ 車頭',4.5,T)
    txt(105,109,'車尾',4,T)
def motor(x,y,s=1,band=True):
    c.saveState();c.translate(x,y);c.scale(s,1)
    # shaft is x=0, body extends toward the centre
    for j,col in enumerate((K,R,O)):
        line(21+j*1.2,-5,21+j*1.2,-12,col,1)
        line(21+j*1.2,-12,32,-19+j*1.4,col,1)
    box(6,-10,3,33,'#428CE4',K,1)
    box(3,-6,24,23,'#1F71BF',K,1)
    box(5,-6,2,23,'#549BE5')
    box(1,-5,3,10,'#337ACE',K,.8)
    box(-3,-2,5,4,W,K,.5)
    if band:
        box(10,-25,9,55,'#F5AE3C','#BA6419',1)
        for center in [-10,21]:line(10,center,19,center,'#BB7427',.35,True)
    c.restoreState()
def cylinder(x,y,r=12):
    dot(x,y,r,'#B6C8D0',K);dot(x,y,r*.84,W);dot(x,y,r*.71,K)
    for i in range(-2,3):line(x-r*.47,y+i*r*.17,x+r*.47,y+i*r*.17,S,.45)
def sonic(x,y):
    box(x-27,y-12,54,24,B,K,1)
    for i in [-1,1]:cylinder(x+i*14,y,10)
    for i in [-1.5,-.5,.5,1.5]:line(x+i*3,y+12,x+i*3,y+18,K,1.1)
def tag(x,y,t,col=T):
    dot(x,y,4.2,col);txt(x,y+1.45,t,4.1,W)
def call(x,y,tx,ty,s,col=T):
    line(x,y,tx,ty-1.7,col,.42);dot(x,y,1,col)
    txt(tx+2,ty,s,4.15,col,0)
start('完成後從前面看   /   相機與光敏板可左右互換')
box(13,109,181,6,G,None,3)
poly([(25,81),(53,49),(187,49),(159,81)],'#F8E1B3',K)
poly([(159,81),(187,49),(187,57),(159,89)],D,K)
box(25,81,134,8,'#E8AC63',K)
box(86,89,18,21,P,K);box(85,106,20,5,S,K,1)
for x in [19,168]:
    box(x,70,12,42,K,None,5);box(x+4,72,4,38,S,None,2)
    dot(x+7,91,2,W)
box(59,48,95,14,W,S,1)
for i in range(14):
    for j in range(3):dot(65+6.3*i,51+3*j,.7,S)
box(62,27,60,53,P,D);sonic(92,48)
poly([(85,68),(99,68),(92,74)],'#F17A2B',K)
box(28,44,23,36,P,D);box(30,48,19,19,K);dot(39,57,7,S,W);dot(39,57,4,K)
box(134,65,20,9,T,K);dot(141,67,5,'#ECB481',K)
call(39,47,16,32,'相機');call(121,35,134,28,'超音波');call(146,67,160,40,'光敏板')
txt(91,122,'前滑腳撐住板子',4.1);txt(167,122,'兩輪在側邊',4.1)
mech('先把整台分成上下兩面','現在只拿廢紙、尺、筆和零件。取出電池，拔掉 USB。先看圖找出兩個圓筒、鏡頭和兩顆輪子馬達。','兩個圓筒是超音波，黑色小鏡頭才是相機。紙架在上，輪子和前滑腳在下。','沒有輪子或接頭時，仍能先做紙架，或直接點上方「接感測器」。不要用未知的電池線試接。')
start('從車尾看頂面   /   尺寸以公分計')
box(53,18,90,100,'#FCE8BA',K)
for x,y,w,h,t in [(55,20,29,24,'主板'),(86,20,27,13,'探頭'),(121,20,19,21,'光敏'),(56,47,84,27,'麵包板'),(81,77,35,36,'電池盒'),(57,79,19,11,'正'),(57,94,19,11,'負')]:
    box(x,y,w,h,W,S,1);txt(x+w/2,y+h/2+1.5,t,4,K)
txt(98,15,'↑ 車頭',4,T)
line(53,123,143,123);line(53,120,53,126);line(143,120,143,126)
box(87,119,22,9,'#F7F9F8');txt(98,125,'18 cm',4.5)
line(47,18,47,118);line(44,18,50,18);line(44,118,50,118);txt(33,70,'20 cm',4.5)
arrow(163,43,146,43);txt(173,37,'先試擺',4.5,T)
txt(173,56,'不合就放大',4,S);txt(173,65,'不剪孔',4,R)
mech('先在紙上畫一個長方形','短邊 18 公分朝上，長邊 20 公分。上邊寫「車頭」。把手上的零件直接放在紙上，先不貼。','所有零件都放得下。USB 插頭有位置，裝杜邦線後不會拉緊。','麵包板超過 17 公分就加寬底板，至少比麵包板寬 1 公分。長度也能加，兩輪仍靠側邊。')
start('紙板側面   /   兩片紋路交叉，貼成一片')
for j in [0,1]:
    y=17+j*52
    poly([(28,y+28),(57,y),(152,y),(123,y+28)],'#F9D39D',D)
    box(28,y+28,95,4,P,D)
    poly([(123,y+28),(152,y),(152,y+4),(123,y+32)],D,K)
    if j==0:
        for i in range(10):line(33+9*i,y+26,58+9*i,y+2,D,.5)
    else:
        for i in range(6):line(32+4*i,y+25-4*i,123+4*i,y+25-4*i,D,.5)
    txt(173,y+16,['紋路直','紋路橫'][j],4.6,T)
for x in (49,101):arrow(x,53,x,70,T,1.2)
txt(105,119,'兩片同樣大，四邊對齊後壓平。',4.8,K)
mech('只剪兩片一樣大的底板','把電子零件移開。沿試好的長方形，在瓦楞紙箱上描兩次。兩片紋路交叉，沿四邊和中間貼雙面膠，壓平。','兩片邊緣齊平。用手托兩側，中間放空電池盒，板子不明顯下陷。','紙板很薄就多疊一片。先保留上面寫的車頭標記，兩面都補一個箭頭。')
start('底面朝你   /   像翻書一樣左右翻過去')
rear()
txt(105,43,'先畫藍色這一條線',5.2,B)
for x in [17,193]:dot(x,83,1.3,B);line(x,83,x,114,B,.55)
for x in [17,193]:line(x-3,114,x+3,114,B)
txt(38,100,'5.5 cm',4.5,B);txt(172,100,'5.5 cm',4.5,B)
txt(105,75,'兩邊的點用尺連起來',4.3,B)
txt(105,125,'從車尾量，底板加長也一樣。',4.25)
mech('從車尾往上量 5.5 公分','底面朝你、車頭朝上。在左右長邊各從車尾量 5.5 公分，點兩個點。用尺連成一條直線。','這條線要平行車尾。兩個白色轉軸的中心都要在這條線上。','這條線只是對齊用，不能剪開。也不用把鐵棒穿過兩顆馬達。')
start('先在桌上認零件   /   拿連續旋轉的那兩顆')
c.saveState();c.translate(32,56);c.scale(2.7,2.7);motor(0,0,1,False);c.restoreState()
call(27,55,13,29,'白色轉軸',B);call(76,69,123,72,'寬面朝你',B)
call(102,37,137,32,'出線端靠車內',T)
arrow(27,70,9,70,B,1.3)
txt(29,82,'朝板外',4.2,B)
txt(105,118,'放桌上時，白軸平行桌面，像輪子的車軸。',4.6)
mech('把藍色馬達側躺','找標示 360° 連續旋轉的兩顆。把面積較大的平面放在桌上，讓白色小齒軸指向左邊或右邊。','你從上面看到藍色的寬面。白軸是往旁邊伸，沒有朝天。','若買了第 3 顆定位型，先把它另外放好。不同型號外形很像，依訂單或包裝辨別。')
start('底面朝你   /   先不貼膠帶')
rear()
motor(12,83,1,False);motor(198,83,-1,False)
txt(105,41,'兩根轉軸朝相反方向',5)
txt(36,52,'右輪',4.5,T);txt(174,52,'左輪',4.5,T)
arrow(43,74,13,74,B,1);arrow(167,74,197,74,B,1)
txt(105,76,'白軸中心壓藍線',4.4,B)
txt(105,95,'兩條電線都往內收',4,S)
txt(105,125,'翻回上面以前，先用紙膠帶暫時固定。',4.2)
mech('兩顆馬達對齊藍線','兩顆分放在底板最左、最右，白軸朝外。先用一小段紙膠帶跨過藍色外殼，暫時貼住。','從車尾看兩軸等高。從正上方看兩個白軸都壓在藍線上。','翻到背面時左右會交換。在圖左那顆線上貼「右輪」，圖右那顆貼「左輪」，翻正後再核對。')
start('輪子拆開看   /   有合適的成品輪就略過瓶蓋')
box(13,45,40,33,B,K,2);box(53,58,9,7,W,K)
box(80,38,4,47,W,K,1);box(74,55,7,13,W,K,1)
for y in [43,49,74,80]:dot(82,y,1,S)
for y in [33,90]:line(104,y,134,y,K,2)
line(134,33,134,58,K,2);line(134,65,134,90,K,2)
line(151,61.5,173,61.5,S,2);box(173,56,4,11,K)
line(56,61.5,178,61.5,R,.25,True)
for x in [72,100,150]:arrow(x,51,x-8,51,T,.65)
for x,t in [(34,'馬達'),(81,'白舵盤'),(121,'瓶蓋'),(168,'原廠螺絲')]:txt(x,102,t,4.2)
txt(105,119,'瓶蓋開口朝馬達。先把舵盤和瓶蓋綁成一組。',4.25,T)
mech('先選輪子，再固定馬達','有配套輪子就把齒孔對準白軸，用附的中心螺絲固定。用瓶蓋時，下一步先把白色十字塑膠片裝進蓋內。','輪子中心有與軸相合的齒孔，或有原裝白色舵盤來接軸。','不要把瓶蓋直接黏在白軸。輪子接口不同就先停在這裡，做不帶輪的桌面版。')
start('瓶蓋內面朝你   /   成品輪可直接下一步')
dot(59,64,40,W,K);dot(59,64,36,None,G,1)
box(30,60,58,8,G,K,2);box(55,35,8,58,G,K,2)
dot(59,64,6,W,K);dot(59,64,2,R)
for a in [-1,1]:
    for j in [18,24]:dot(59+a*j,64,1.4,T)
    line(59+18*a,64,59+24*a,64,T,1.2)
call(83,64,119,45,'兩孔穿一條細束帶',T)
call(59,64,119,75,'中心留給起子',R)
txt(59,115,'白色塑膠片放在蓋內',4.3)
txt(154,91,'左右各綁一條',4.2,T)
mech('瓶蓋要從兩邊綁牢','只用兩個一樣的平蓋。用紙圓對摺兩次找中心，舵盤齒孔朝外，照舵盤兩臂各描兩孔。中心另留起子孔。','先取下舵盤再用適合的工具打孔。每邊一條細束帶穿過蓋子和兩孔拉緊，束帶頭留在蓋外。再鎖中心螺絲。','孔位不合或工具不適合就不要硬戳。蓋緣會磨馬達、固定不牢或明顯偏心，都先別通電。')
start('從車尾看   /   測量輪子和紙板最近的地方')
box(13,36,115,10,P,D);box(73,46,54,28,B,K)
box(127,55,16,9,W,K);box(143,23,23,74,K,None,4)
box(148,25,13,69,S,None,3);dot(154,60,3,Y)
line(128,21,128,47,R,.4,True);line(143,21,143,45,R,.4,True)
arrow(114,29,128,29,R);arrow(157,29,143,29,R)
txt(134,17,'至少 2 mm',4.3,R)
line(9,98,194,98,K,.55)
txt(45,30,'紙板',4.7);txt(99,62,'馬達',4.7,W)
txt(60,89,'馬達底部也要離地',4.1,T)
txt(105,118,'順著輪子外圈看一整圈，不要硬扭齒輪。',4.35)
mech('輪子和紙板要留縫','裝上輪子後，把車身翻正。放一片約 2 mm 厚的廢卡紙在輪子和側邊之間，對照圖檢查最窄處。','不擠壓就能放入，拿出來也不卡。輪子接地時馬達本體、束帶和線頭都沒有接地。','磨到板子就把整顆馬達向外挪一點，再對準軸線。若底部拖地，換大一點的相配輪子。')
start('回到底面   /   黃色是固定膠帶')
rear()
motor(12,83);motor(198,83,-1)
txt(105,44,'膠帶沿車頭到車尾方向貼',4.7)
arrow(44,55,44,109,O,1);arrow(166,55,166,109,O,1)
txt(105,70,'壓緊外殼兩側折角',4.3,O)
txt(105,95,'電線和軸不能被夾住',4.3,R)
txt(105,125,'先貼薄雙面膠，再跨一條強力膠帶。',4.2)
mech('確認間隙後才黏馬達','沿著每顆馬達外框描記號。一次取下一顆，在接觸板子的寬面貼薄雙面膠，放回原位。用約 1 cm 寬的強力膠帶跨過外殼。','膠帶頭尾各貼到至少 2 cm 紙板，壓緊兩邊折角。手輕推外殼不會位移，線從沒有膠帶的一側出來。','只有紙膠帶就先試排。外殼會晃就不要通電。若線從底部走，從車尾繞回上面，避開輪子。')
start('從側面看   /   左邊是車頭')
box(18,46,171,8,P,D)
box(125,54,31,16,B,K)
dot(144,62,29,None,K,3);dot(144,62,3,W,K)
line(9,93,201,93,K,.75)
for j in range(5):box(28,54+7*j,24,7,'#FFCE73',D)
box(27,89,26,4,S,None,1)
txt(103,37,'底板和桌面平行',4.7,T)
arrow(64,74,54,74,O);txt(68,76,'一層層墊高',4,O,0)
txt(37,105,'光滑面朝下',4,T);txt(144,105,'輪子著地',4,T)
txt(105,121,'輪子先著地，前端用手托平，再填滿空隙。',4.35)
mech('前腳高度用實物量','把板子托平。底面正中、距車頭約 2.3 cm 的地方，一片片疊 2.5 cm 見方的紙板，剛碰到桌面就停。','把這疊紙板黏牢，最下面包光滑膠帶。左右兩輪和前腳都著地，前後板底離桌高度差在 2 mm 內。','前高就減一片，前低就增加薄紙。裝上電池盒後若車頭翹起，先把重物往車頭移。')
start('紙架從側面看   /   車頭在左')
box(16,26,44,76,P,D)
line(16,76,60,76,T,.7,True);txt(38,52,'立面',5);txt(38,91,'底腳',4.4)
arrow(69,68,91,68,T,1.15)
box(103,29,3,72,P,D);box(106,98,38,3,P,D)
poly([(106,61),(106,98),(143,98)],'#F6BB5D',K)
box(98,39,5,35,B,K);box(81,45,17,23,G,K);line(81,46,81,67,S,2)
line(101,74,101,84,K,1.2)
call(113,82,149,65,'側撐',O)
call(104,30,143,28,'立面',T)
call(135,100,149,101,'底腳向後',T)
txt(105,119,'探頭貼在前面，兩片三角形貼在背後兩側。',4.25)
mech('折一個不用挖洞的架子','薄卡紙剪 55 × 73 mm。從底邊量 25 mm 畫折線，下半段往背後折成直角。剪兩片直角三角紙，貼在背面兩側。','先接好探頭的四個插頭再試貼。用泡棉膠墊在板背空處或紙膠帶固定兩側，避開焊點、排針和圓筒。','排針朝下時要給插頭留高度。如果不夠就把立面加高。開口朝前，不要用紙封住兩個圓筒。')
start('從前面看   /   相機和光敏板可依排線長度交換位置')
box(15,97,180,9,P,D)
box(75,38,60,59,P,D);sonic(105,62)
box(22,44,39,53,P,D);box(29,52,25,23,K,None,1)
dot(41,63,9,S,W);dot(41,63,6,K);dot(39,61,1.6,W)
box(148,82,39,15,T,K,1);dot(167,83,7,'#F3B985',K)
for x,v,s in [(41,35,'鏡頭對臉'),(105,29,'探頭朝前'),(167,69,'感光面朝上')]:
    txt(x,v,s,4.4,T)
txt(105,120,'先完成接線再貼架子，排線不要拉直繃緊。',4.2)
mech('裝鏡頭和光敏板','相機用 40 × 73 mm 的卡紙同樣折架，距離和高度由排線決定。原配鏡頭接主板專用座，鏡頭對臉。光敏圓片朝天。','主板墊在不導電的平面上，USB 插頭能插拔。排線有自然弧度，臉看得到鏡頭，手能調旋鈕。','若相機已接好就不要拆。未接時先核對原配排線與插座方向。排線若太短，把主板移近，不要硬折。')
start('接線前先測主板   /   只接 USB 資料線')
box(28,22,48,82,K,None,2)
box(40,27,24,20,S,W);txt(52,40,'SD',4.4,W)
box(40,57,24,5,W)
for u in (34,60):box(u,100,10,6,G,S)
box(58,98,14,10,None,T,1,1.1);line(65,110,65,125,K,2)
call(72,105,88,100,'從卡槽面看，右邊接電腦')
txt(137,34,'Arduino IDE',5.5,T)
txt(137,49,'AMB82-MINI',5.3)
txt(137,63,'序列監控 115200',4.6)
txt(137,81,'LOCK   cm=--',5,T)
card('接感測器','先上傳程式，確認能看到 LOCK','解壓縮互動版程式，打開 Chick_Light.ino。選 AMB82-MINI、相符的 Camera Options、NN Model Load From 選 Flash。選插線後出現的 COM 埠，按上傳。','按 RESET，序列監控選 115200。看到 LOCK 和 cm=-- 就拔 USB。下一步回到金屬罩那一面。','如果早已上傳互動版，直接看 LOCK。沒有 COM 埠先確認插座和傳輸線。只有充電功能的線不能上傳。')
start('先不接電   /   只拿公對母線')
box(20,37,19,19,K,None,1.5);box(24,41,11,11,W,None,1)
line(39,46,90,46,T,2);box(90,38,20,16,K,None,1);line(110,46,133,46,S,2)
txt(28,28,'有洞是母頭',4.5,T);txt(112,28,'露針是公頭',4.5,T)
arrow(29,60,29,77,T,1);line(29,79,29,97,'#AE7514',2)
box(17,97,35,9,T,K)
txt(35,117,'套在板子或模組的針',4.2)
arrow(137,48,159,48,T,1)
box(162,28,29,65,W,K,2)
for i in range(3):
    for j in range(7):dot(169+i*7.5,34+j*8,1.75,K)
dot(169,50,4,None,T,1)
txt(169,108,'插進麵包板',4.3)
def wire(*args):card('接感測器',*args)
wire('先認杜邦線兩端','拔掉 USB、取出電池。拿一條一端有方孔、另一端伸出金屬針的線。不要同時拿一把。','母頭能套在排針上，公頭插麵包板。如果主板只有空孔就先停，不能把線鬆放進孔。','感測器需要 13 條公對母線，另準備五支 1 kΩ 電阻。沒有要用到的零件就先停在上一步。')
letters='abcdefghij'
def hole(h):return (101+8.1*letters.index(h[0])+(10 if h[0]>='f' else 0),23+(int(h[1:])-1)*6.45)
def bread():
    box(93,14,99,112,W,S,2)
    box(139,15,7,110,G,None,1)
    for s in letters:txt(hole(s+'1')[0],19,s,3.55)
    for i in range(1,17):
        y=hole('a'+str(i))[1]
        for x in (87,198):txt(x,y+1.24,i,3.45,S)
        for s in letters:dot(*hole(s+str(i)),1.28,G,S,.19)
def target(h,col):
    x,y=hole(h);dot(x,y,3.3,W,col,.76);dot(x,y,1.88,col);dot(x,y,.62,W)
    txt(x,11,h[0],4.5,col)
    txt(87 if x<141 else 198,y+1.3,h[1:],4,col)
def chip(pin,col):
    box(22,21,37,97,K,None,1)
    box(29,26,23,39,'#C3D0D5',None,1)
    txt(40.5,43,'金屬罩',4.1)
    for x in [26,46]:box(x,113,9,7,G,S)
    for i in range(15):
        for j,p in enumerate([list(map(str,range(9)))+['VDD33','V_USB','EN','GND','GND','AOUT'],list(map(str,range(9,23)))+['GND']]):
            x=25 if j==0 else 56;y=26+5.95*i
            sel=pin==p[i] and (pin!='GND' or (not j and i==12))
            dot(x,y,1.28,Y)
            if sel:
                dot(x,y,2.8,W,col,.7);dot(x,y,1.6,col)
                arrow(37 if j==0 else 44,y,29 if j==0 else 52,y,col,.66)
            txt(20 if j==0 else 61,y+1.2,p[i],3.75 if sel else 3.23,col if sel else S,1-j,sel)
    txt(41,127,'USB 朝下',3.75)
start('麵包板中溝直放   /   只用第 1 到 16 排')
bread()
for name,col in [('a',T),('f',B)]:
    x,y=hole(name+'5');box(x-3,y-2.7,38.4,5.4,None,col,1.3,.65)
txt(41,39,'左半邊',4.2,T);txt(41,48,'a b c d e',5,T)
txt(41,66,'右半邊',4.2,B);txt(41,75,'f g h i j',5,B)
txt(41,93,'中溝兩側不通',4.1,R)
wire('先用手指出第 5 排','把麵包板凹槽直放，先別管最外面的紅藍線。找到數字 5，用手指沿同一排從 a 滑到 e，再從 f 滑到 j。','圖中綠框五個洞相通，藍框五個洞相通。兩框彼此不通。之後 f1 就是 f 欄和第 1 排交會的洞。','板子沒字時，將中溝左邊五孔由左起當成 a 到 e，右邊當 f 到 j。若印字不同，照印字對孔。')
wires=[('主板','VDD33','f1',T),('光敏','VCC','j1',T),('主板','16','f4',V),('光敏','DO','j4',V),('主板','GND','e16',K),('光敏','GND','c16',K)]
rs=[('a1','a4'),('b4','b7'),('a7','a10'),('b10','b13'),('a13','a16')]
sonar=[('超音波','GND','b16',K),('主板','V_USB','f9',R),('超音波','VCC','j9',R),('主板','12','f13',O),('超音波','Trig','j13',O),('超音波','Echo','e1',B),('主板','11','e7',B)]
used={}
def resistor(h,k,col):
    x,y=hole(h);u,v=hole(k)
    line(x,y,u,v,col,.83);box(x-1.95,y+3.9,3.9,11.5,'#A5D5DF',col,.7)
    for j in [6,8,10,13]:line(x-1.95,y+j,x+1.95,y+j,col,.65)
def existing():
    bread()
    for h,(col,dst) in used.items():
        if dst:resistor(h,dst,'#748C95')
    for h in used:dot(*hole(h),1.96,'#8BA3AA')
def drawWire(i,row):
    device,p,h,col=row
    start('線標 '+str(i)+'  /  '+device+' '+p+'   →   '+h)
    existing();target(h,col)
    if device=='主板':chip(p,col)
    else:
        if device=='超音波':sonic(41,34)
        else:
            box(19,22,44,23,B,K,1)
            dot(28,34,7,'#F0B78F',K)
            box(42,26,13,13,T,W);dot(48.5,32.5,4,W);line(46,32.5,51,32.5,S,.75)
        txt(41,64,'在實物找這個字',4.2,S)
        box(11,70,60,24,col,None,3)
        txt(41,86,{'DO':'DO / D0','VCC':'VCC / +','GND':'GND / -'}.get(p,p),6.9,W)
        txt(41,106,'不要照圖猜第幾支針',3.8,R)
        txt(41,116,'腳位以板上印字為準',3.8)
    assert h not in used
    used[h]=(col,None)
    tip={'VDD33':'選 VDD33，別插到下一針 V_USB。','16':'16 是主板腳位，線的另一端在第 4 排。','DO':'只接 DO 或 D0，AO 不接。','V_USB':'這條供電只給超音波，遠離光敏板。','Echo':'不能把 Echo 直接接主板，先確認五支電阻全在。','11':'只能接 e7，不接 e1。'}.get(p,'不要拔灰色舊線。插頭要套正，不能跨到隔壁針。')
    name=device+' '+p
    if name=='主板 GND':name='主板左排上方 GND'
    wire(name+' 接 '+h,'拿一條新線，有洞的母頭套在「'+name+'」。金屬公針插進麵包板 '+h[0]+' 欄第 '+h[1:]+' 排。','手指從 '+name+' 順線摸到 '+h+'。新線只佔一個麵包板孔。',tip)
for i,row in enumerate(wires):drawWire(i+1,row)
start('第一次只接 USB   /   確認 VCC 是 VDD33 供電')
existing()
for h,(col,dst) in used.items():dot(*hole(h),2.15,col)
txt(42,38,'燈下',4.4,S);txt(42,52,'LIGHT',8,T)
txt(42,76,'用手遮住',4.4,S);txt(42,90,'DARK',8,K)
wire('停下來，只測這六條線','確認主板 VDD33 接 f1、16 接 f4、上方 GND 接 e16。光敏板 VCC 接 j1、DO 接 j4、GND 接 c16。只插 USB，開啟序列監控 115200。','開燈看到 LIGHT，遮住感光圓片約一秒看到 DARK，放開又回 LIGHT。完成就拔 USB。','不變時先拔 USB 確認 DO、VDD33 和 GND，調一點光敏板小旋鈕再試。若送過 k，重開機。')
for i,(h,k) in enumerate(rs):
    start('電阻 '+str(i+1)+'   /   斷電插入')
    existing();resistor(h,k,B);target(h,B);target(k,B)
    txt(39,34,'每支 1 kΩ',5);txt(39,63,h,8,B);txt(39,94,k,8,B)
    arrow(39,68,39,82,B)
    assert h not in used and k not in used
    used[h]=(B,k);used[k]=(B,None)
    wire('第 '+str(i+1)+' 支電阻，'+h+' 到 '+k,'拿一支 1 kΩ 電阻，把兩隻腳分別插進 '+h+' 和 '+k+'。方向不限，只看藍色標記。','兩腳都在中溝左邊，隔兩個空排。裸金屬腳沒有互碰。','電阻太長就讓它站立，一隻腳回折。五支要同為 1 kΩ，缺少或數值不確定就不要接 Echo。')
for i,row in zip([11,7,8,9,10,12,13],sonar):drawWire(i,row)
assert len(used)==23
def group(h):return ('L' if h[0]<'f' else 'R')+h[1:]
assert [group(h) for _,_,h,_ in wires+sonar]==['R1','R1','R4','R4','L16','L16','L16','R9','R9','R13','R13','L1','L7']
assert [(group(h),group(k)) for h,k in rs]==[('L'+str(j),'L'+str(j+3)) for j in range(1,16,3)]
start('斷電核對   /   共 13 條線、5 支電阻')
existing()
for _,_,h,col in wires+sonar:dot(*hole(h),2.05,col)
for j,t in enumerate(['e1   超音波 Echo','上方 2 支電阻','e7   主板 11','下方 3 支電阻','e16   主板 GND']):
    txt(42,31+19*j,t,4.45,B if j in (0,2) else K)
wire('最後檢查一次，再插 USB','第 16 排左邊應有 a16 電阻、b16 超音波地、c16 光敏地、e16 主板地。Echo 在 e1，主板 11 在 e7。','插 USB，在探頭前直立一本書，先距離約 30 cm 再退到 60 cm。cm 數值會變大。','若一直顯示 cm=--，拔 USB，重查 GND、Trig、Echo 和五支電阻。禁止短接 Echo 來除錯。')
start('把零件搬上車   /   拔 USB、電池盒保持空的')
box(53,18,90,100,'#FCE8BA',K)
for x,y,w,h,t in [(55,20,29,24,'主板'),(86,20,27,13,'探頭'),(121,20,19,21,'光敏'),(56,47,84,27,'麵包板'),(81,77,35,36,'電池盒'),(57,79,19,11,'正'),(57,94,19,11,'負')]:
    box(x,y,w,h,W,S,1);txt(x+w/2,y+h/2+1.5,t,4,K)
for x in (46,145):box(x,82,5,17,K,None,1)
txt(98,15,'↑ 車頭',4,T)
arrow(34,29,53,29);txt(27,24,'USB',4.3)
arrow(168,62,142,62);txt(175,55,'固定兩端',4.05,T)
arrow(126,122,111,109);txt(149,125,'開關朝外',4.2,T)
wire('感測器通過測試再固定','拔 USB，先用紙膠帶貼住兩個 L 架底腳。把接好線的麵包板橫放，用膠帶固定兩端。主板四角墊絕緣泡棉，沿板邊固定，不蓋住接口。','換成牢固的雙面膠貼住架子底腳。電池盒用可拆束帶或黏扣帶固定，開關留在外側。整理鬆線，離輪子至少一指寬。','輕晃車身，零件不能滑。線太短就移零件，不能靠排線吊住主板。再做一次距離與遮光測試後才往下。')
def drive(*args):card('接馬達',*args)
start('保持斷電   /   先看你手上的接頭')
box(16,28,50,60,K,None,3)
for j in range(4):
    box(19+j*11.5,35,9,45,'#C8D4D8',W,1);txt(23.5+11.5*j,60,'AA',3.8)
for j,col in enumerate((R,K)):
    line(66,44+j*20,94,44+j*20,col,1.5)
    line(94,44+j*20,103,44+j*20,'#B67A36',1.1)
    box(121,31+40*j,55,23,W,col,2)
    for k in range(5):
        box(124+k*10,34+40*j,8.5,11,'#F7A54A',K,1)
        dot(128+k*10,49+40*j,1.8,col)
    txt(185,46+40*j,['+','-'][j],7,col)
txt(40,102,'電池盒先清空',4.3);txt(150,106,'兩塊分開的五孔端子',4.1)
txt(105,121,'線頭不同，先停在這一步。',4.6,R)
drive('先對照電池盒，有沒有這些接頭','以下只適用於兩條分開的電池盒尾線、兩塊獨立五孔共通端子、四條絕緣公針轉剝線、一路母頭轉剝線共地。','四節 1.2 V 鎳氫電池的實際電壓、伺服規格、3.3 V 訊號和兩顆合計堵轉電流均已核對，端子和線徑匹配。','若電池盒有圓頭、只有裸線沒有端子、規格不明或只買杜邦線，就停在感測版。不要剪接頭或用膠帶接裸線。')
def block(y,labels,col):
    box(17,y,176,35,W,col,2)
    for i,label in enumerate(labels):
        x=33+36*i
        box(x-8,y+3,16,12,'#F9AA49',K,1);txt(x,y+11,i+1,4.35)
        dot(x,y+20,2.3,col if label else W,K)
        txt(x,y+31,label or '空著',3.95,col if label else S)
for j,(title,desc,check,fail) in enumerate([
    ('正極這塊只接三條','端子先貼「＋」。孔 1 夾電池盒正極，孔 2 和 3 分別夾兩條公針尾線的剝線端，公針分別插左、右伺服紅線對應的插孔。','第 4、5 孔空著。每孔一條，絕緣皮外沒有裸銅，輕拉不會掉。','遵照端子外殼上的剝線長度。不要把公針插進撥桿端子。電池正極不能接主板或麵包板。'),
    ('負極另一塊接四條','另一塊貼「負」。孔 1 接電池負極。孔 2、3 用公針尾線接左右伺服的負極，常見棕或黑色。孔 4 的母頭尾線套到主板左排下方 GND。','主板金屬罩朝你、USB 向下，左排兩個 GND 上面那個已接 e16，下面這個接負極端子。','端子內全部相通，正、負絕不能進同一塊。若腳色與標示不同，以馬達規格為準。')]):
    start('兩塊端子分開   /   撥桿掀起、放入剝線端、壓下')
    txt(105,21,'正極端子',4.1,R)
    block(25,['電池＋','左輪紅','右輪紅','',''],R)
    txt(105,77,'負極端子',4.1,K)
    block(81,['電池負','左輪負','右輪負','板 GND',''] if j else ['']*5,K)
    drive(title,desc,check,fail)
for side,pin in [('左','1'),('右','2')]:
    start('金屬罩面朝你   /   USB 朝下')
    chip(pin,V)
    box(91,33,23,65,K,None,2)
    for j,(s,col) in enumerate([('訊號  →  主板 '+pin,V),('正極  →  正端子 '+str(int(pin)+1),R),('負極  →  負端子 '+str(int(pin)+1),K)]):
        y=46+20*j;line(77,y,91,y,col,1.45);dot(104,y,4.2,W);dot(104,y,2,col)
        line(110,y,127,y,col,1.3);txt(130,y+1.6,s,4.2,col,0)
    txt(140,22,side+'輪的三孔插頭',4.5,T)
    txt(142,111,'對照實際線色，別照上下順序插。',3.6,R)
    drive(side+'輪訊號接主板 '+pin,'底板翻正，人從車尾看。拿一條公對母線，公針插'+side+'輪伺服訊號孔，通常對應橘色或黃色。母頭套主板 '+pin+'。','伺服的三個孔各有一條線，電源兩條走端子，只有訊號走數字腳。','確認正負極和共地。未確認馬達型號是連續型之前，不要試輪。')
start('兩輪架空，手離開輪子')
box(18,48,174,9,P,D);box(68,57,74,38,G,K)
for x in (30,164):box(x,34,16,47,K,None,3)
line(9,95,201,95,K)
txt(105,76,'穩固的墊塊',4.5)
txt(105,26,'先 USB，看見 LOCK 再開電池盒',4.6,T)
txt(105,116,'l  左輪半秒      r  右輪半秒      x  鎖輪',4.8)
drive('只試半秒，先左再右','先確定電池開關 OFF，確認極性後裝四顆同款同電量鎳氫 AA。用穩固墊塊架空兩輪。插 USB，看到 LOCK 再打開電池開關。','送小寫 l（英文字母 L），左輪轉半秒就停。再送 r 試右輪。兩輪最下面的點都應往車尾移。送 x，關電池，再拔 USB。','只要輪子不停、抖動、發熱、重開機，就先關電池。不要在沒擋邊的桌面送 g。改線前先拔 USB 並取出電池。')
start('初次互動   /   先不用馬達')
for j,(cmd,t) in enumerate([('c','正視等 READY'),('y','開始專注'),('p','暫停'),('x','鎖輪')]):
    x=30+j*50;box(x-17,31,34,36,L,T,4)
    txt(x,56,cmd,16,T);txt(x,81,t,4.15)
txt(105,104,'沒裝光敏板時，送 k 可試鏡頭。',4.8)
txt(105,117,'回到一般模式請重開機。',4,T)
drive('底盤驗收後，再加互動','先只插 USB。在 LIGHT 下送 c，正視鏡頭等 READY。低頭再抬回開始計時，向左、右再回正暫停。也能用 y 和 p 測試。','重開機回 LOCK。要讓兩輪搖動，依上一步架空測試後在 LIGHT 送 g，短遮光約 1 秒後放開。','x 只鎖馬達，v 在 LOCK 關閉鏡頭。第三顆定位型是選配，沒有實物規格前先不要併接。')
c.save()
doc=pdf.PdfDocument(buf.getvalue())
assert len(doc)==len(cards)
preview=Path('.build/assembly-frames');preview.mkdir(parents=True,exist_ok=True)
for i,item in enumerate(cards):
    im=doc[i].render(scale=1.95).to_pil()
    im.save(preview/(str(i)+'.png'))
    b=io.BytesIO();im.save(b,format='PNG',optimize=True)
    item['img']=base64.b64encode(b.getvalue()).decode()
print('steps',len(cards))
html="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>啾啾｜一步一步做</title>
<style>
*{box-sizing:border-box} body{margin:0;font:17px/1.64 system-ui,"Microsoft JhengHei",sans-serif;background:#f0f4f3;color:#142f40}main{max-width:1190px;padding:18px;margin:auto}header,nav,footer,.row{display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap}h1{font-size:24px;margin:0}h1 span{display:inline-flex;background:#ffce55;width:38px;height:38px;align-items:center;justify-content:center;border-radius:14px}button,select{font:inherit;background:white;color:inherit;border:1px solid #cddada;border-radius:10px;padding:9px 14px;cursor:pointer;font-weight:650}button:hover{border-color:#00776d}button:disabled{opacity:.38;cursor:default}button.active,#next{background:#00675f;color:white;border-color:#00675f}nav{margin:15px 0}#tabs{display:flex;gap:5px}select{max-width:100%;font-size:15px}progress{width:100%;height:9px;accent-color:#00776d}section{background:white;border-radius:20px;padding:20px;display:grid;grid-template-columns:1.45fr 1fr;gap:24px;align-items:center;box-shadow:0 3px 12px #142f4009}img{width:100%;display:block;border-radius:12px}figure{margin:0}#pic{padding:0;border:0;display:block;width:100%;cursor:zoom-in}figcaption,small{font-size:14px;color:#486470}figcaption{text-align:center;margin-top:5px}h2{margin:6px 0;font-size:26px;line-height:1.35}p{margin:10px 0}#stage{font-weight:700;color:#00776d}aside{background:#e3f5ef;padding:11px 15px;border-radius:12px;margin:10px 0}aside b{color:#00675f}aside:last-child{background:#fff1e2}aside:last-child b{color:#9b400d}footer{margin:12px 0;position:sticky;bottom:0;padding:8px 0;background:#f0f4f3}#next{flex:1}a{color:#00675f}dialog{width:96vw;max-width:1250px;border:none;border-radius:14px;padding:10px}dialog img{width:100%;min-width:800px}dialog div{overflow:auto;max-height:76vh}dialog::backdrop{background:#142f40ad}#status{color:#46626c;font-size:14px}#close{margin-bottom:6px}
@media(max-width:820px){section{grid-template-columns:1fr;gap:4px;padding:12px}main{padding:10px}nav{margin:9px 0;gap:7px}nav button{padding:6px 10px;font-size:16px}#tabs{width:100%}#tabs button{flex:1}select{width:100%;padding:7px}h1{font-size:20px}h2{font-size:22px}aside{padding:9px 11px}body{font-size:16px}footer button{padding:10px 12px}}
@media print{nav,header,footer,small,progress,figcaption{display:none}section{display:block}figure{max-width:150mm}}
</style>
<main><header><h1><span>啾</span> 一步一步做</h1><div id="status"></div></header>
<nav><div id="tabs"></div><select id="jump" aria-label="直接到步驟"></select></nav><progress id="bar"></progress>
<section><figure><button id="pic" aria-label="放大施工圖"><img id="diagram"></button><figcaption>點圖放大　·　示意圖不能當原尺寸裁切</figcaption></figure>
<article aria-live="polite"><div id="stage"></div><h2 id="title"></h2><p id="how"></p><aside><b>做到這樣就對了</b><br><span id="ok"></span></aside><aside><b>注意</b><br><span id="fail"></span></aside></article></section>
<footer><button id="back">← 上一步</button><button id="next">核對好了，下一步 →</button></footer>
<small>拔 USB、取出電池再動線。每個接線步驟依印字插，灰點是已經插好的位置。<br>
<a href="pdf/啾啾_實物定位紙型.pdf">A4 紙型</a>　<a href="Chick_Light_Code.zip">互動版程式</a>　·　沿用舊版線標，接超音波先接 11 號地線，再接 7 號。<br>
<a href="https://www.jmaker.com.tw/products/product212">四針光敏板</a>　<a href="https://www.jmaker.com.tw/products/product320-1">連續伺服</a>　<a href="https://learn.adafruit.com/ultrasonic-sonar-distance-sensors/pinouts">超音波分壓</a>　<a href="https://learn.adafruit.com/using-servos-with-circuitpython/hardware">伺服供電</a></small></main>
<dialog id="zoom"><button id="close">關閉大圖 ×</button><div><img id="big" alt="本步放大圖"></div></dialog>
<script>
const data=__DATA__, by=id=>document.getElementById(id), groups=[...new Set(data.map(s=>s.g))];
let n=0;
data.forEach((s,i)=>by("jump").add(new Option((i+1)+"　"+s.title,i)));
groups.forEach(g=>{let b=document.createElement("button");b.textContent=g;b.onclick=()=>render(data.findIndex(s=>s.g===g));by("tabs").append(b)});
function render(i){
 n=Math.max(0,Math.min(i,data.length-1));const s=data[n],group=data.filter(a=>a.g===s.g);
 by('status').textContent='總進度 '+(n+1)+' / '+data.length;
 by('stage').textContent=s.g+'　'+(group.indexOf(s)+1)+' / '+group.length;
 by('title').textContent=s.title;by('how').textContent=s.do;by('ok').textContent=s.ok;by('fail').textContent=s.fail;
 by('diagram').src='data:image/png;base64,'+s.img;by('diagram').alt=s.title;
 by('jump').value=n;by('bar').value=(n+1)/data.length;
 by('back').disabled=!n;by('next').textContent=n===data.length-1?'完成，回到第一步':'核對好了，下一步 →';
 for(const b of by('tabs').children)b.classList.toggle('active',b.textContent===s.g);
 try{localStorage.setItem('chick44',String(n))}catch{}
 window.scrollTo(0,0)
}
by('jump').onchange=e=>render(+e.target.value);by('next').onclick=()=>render((n+1)%data.length);by('back').onclick=()=>render(n-1);
by('pic').onclick=()=>{by('big').src=by('diagram').src;by('zoom').showModal()};by('close').onclick=()=>by('zoom').close();
document.addEventListener('keydown',e=>{if(e.target.tagName==='SELECT'||by('zoom').open)return;if(e.key==='ArrowLeft')render(n-1);if(e.key==='ArrowRight')render(n+1)});
try{n=Number(localStorage.getItem('chick44'))||0}catch{}
render(n)
</script></html>"""
output=Path('output/啾啾_一步一步做.html')
output.write_text(html.replace('__DATA__',json.dumps(cards,ensure_ascii=False)),encoding='utf-8')
print(output,output.stat().st_size)
from zipfile import ZipFile,ZIP_DEFLATED
code=Path('output/Chick_Light_Code.zip')
with ZipFile(code,'w',ZIP_DEFLATED) as z:
    for f in Path('Chick_Light').iterdir():
        if f.suffix in ('.ino','.h'):z.write(f)
bundle=Path('output/Chick_HandsOn.zip')
with ZipFile(bundle,'w',ZIP_DEFLATED) as z:
    for f in [output,path,code]:z.write(f,f.relative_to('output'))
for f in (code,bundle):
    with ZipFile(f) as z:
        assert z.testzip() is None
        print(z.namelist())
