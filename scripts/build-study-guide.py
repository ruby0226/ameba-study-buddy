"""Build the beginner's A4 guide on Windows with ReportLab. Measurements in mm."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor as C
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for f,s in [('R',''),('B','bd')]:
    fm.registerFont(TTFont(f,'C:/Windows/Fonts/msjh'+s+'.ttc'))
out = Path('output/pdf/啾啾_互動版_接線與手作設計圖.pdf')
out.parent.mkdir(exist_ok=True,parents=True)
c = canvas.Canvas(str(out),pagesize=A4)
c.setTitle('啾啾互動版｜接線與手作設計圖')
K='#142F40'; S='#445967'; T='#006C68'; B='#205BB5'; R='#B83B20'; P='#7242A3'
Y='#FFCB43'; W='#FFFFFF'; M='#E3F3EF'; G='#DFE7EB'; A='#FFF0D7'; F='#F1F5F6'
def H(y):return (297-y)*mm
def txt(x,y,s,size=10.5,col=K,b=0,align=0,lim=184):
    f='B' if b else 'R'
    width=fm.stringWidth(s,f,size)/mm
    x-=width*align
    if width>lim or x<7 or x+width>203: print('width',round(width,2),s)
    c.setFont(f,size);c.setFillColor(C(col));c.drawString(x*mm,H(y),s)
def mid(x,y,s,z=10.5,col=K,b=1):txt(x,y,s,z,col,b,.5)
def sty(fill,stroke,w):
    c.setFillColor(C(fill or W));c.setStrokeColor(C(stroke or K));c.setLineWidth(w*mm)
def box(x,y,w,h,fill=None,stroke=None,r=0,sw=.3):
    sty(fill,stroke,sw);c.roundRect(x*mm,H(y+h),w*mm,h*mm,r*mm,fill=int(bool(fill)),stroke=int(bool(stroke)))
def dot(x,y,r,fill=None,stroke=None,sw=.3):
    sty(fill,stroke,sw);c.circle(x*mm,H(y),r*mm,fill=int(bool(fill)),stroke=int(bool(stroke)))
def poly(points,fill,stroke=None,sw=.38):
    sty(fill,stroke,sw);q=c.beginPath();q.moveTo(points[0][0]*mm,H(points[0][1]))
    for x,y in points[1:]:q.lineTo(x*mm,H(y))
    q.close();c.drawPath(q,stroke=int(bool(stroke)),fill=1)
def line(x,y,u,v,col=K,w=.4,d=False):
    sty(None,col,w);c.setDash([2*mm,1.3*mm] if d else []);c.line(x*mm,H(y),u*mm,H(v));c.setDash()
def path(points,col,w=1):
    for a,b in zip(points,points[1:]): line(*a,*b,col,w)
    for x,y in points[1:-1]:dot(x,y,w/2,col)
def link(x,y,w,url):c.linkURL(url,(x*mm,H(y+2),(x+w)*mm,H(y-5)),relative=0,thickness=0)
def page(n,group,title,sub):
    global page_no
    page_no=n
    box(14,11,7,5,Y,None,1);txt(24,15,'啾啾   /   互動雙輪版',9.5,K,1)
    txt(196,15,group,9.5,T,1,1)
    txt(14,28,title,20,K,1);txt(14,36,sub,10,S)
    line(14,279,196,279,G);txt(14,285,'AMB82-MINI    /    HC-SR04    /    A047    /    SG90 360°',8.5,S,1)
    txt(196,285,f'{n:02}    /    14',9.5,T,1,1)
def head(y,s):txt(14,y,s,13,T,1)
def note(y,title,*lines,caution=False):
    box(14,y,182,13+6.2*len(lines),A if caution else M,None,2)
    txt(19,y+7.4,title,11,R if caution else T,1)
    for i,s in enumerate(lines):txt(19,y+14+i*6.2,s,10,K,lim=172)
def rows(y,items,gap=10):
    for i,(tag,s) in enumerate(items):
        v=y+i*gap
        line(14,v-6,196,v-6,G,.24);txt(14,v,tag,10.4,T,1,lim=35);txt(51,v,s,10.2,lim=145)
def step(x,y,num,s,col=T):
    dot(x,y-1.3,3.4,col);mid(x,y-.1,str(num),9,W);txt(x+6,y,s,10.4,K,1,lim=191-x)
def lens(x,y,r):
    dot(x,y,r,'#A7B9C5',K,.55);dot(x,y,.80*r,W);dot(x,y,.68*r,K)
    for j in [-1,0,1]:line(x-r*.43,y+j*r*.20,x+r*.43,y+j*r*.20,'#607B8E',.36)
    dot(x-.25*r,y-.31*r,.13*r,W)
def bird():
    # three-quarter view
    box(37,111,108,7,'#D8E5E5',None,3)
    box(53,97,14,19,'#B3C9CC',K,3)
    box(23,87,11,25,K,None,3)
    poly([(32,60),(57,45),(139,45),(114,60)],'#FFF1B2',K)
    poly([(114,60),(139,45),(139,94),(114,108)],'#E8A73F',K)
    box(32,60,82,48,'#FFD764',K,0,.4)
    poly([(64,54),(72,49),(91,49),(83,54)],T,K)
    dot(76,51.5,2.6,'#F0D5BC',K)
    path([(74,51),(75,52.4),(76,50.5),(77,52.3),(78,51.5)],R,.4)
    for x in [59,87]:lens(x,78,10.6)
    poly([(67,90),(79,90),(73,96)],'#F7792A',K)
    for x in [45,101]:box(x-4,92,8,3,'#F89274',None,1.5)
    box(122,83,12,28,K,None,4);box(126,85,6,24,S,None,2);dot(129,97,2,Y)
    for v,cap,pt in [(50,'頭頂留透光孔',(80,51)),(69,'正面雙探頭',(98,78)),(93,'兩側驅動輪',(130,97)),(119,'前方滑腳',(60,113))]:
        path([pt,(144,v),(149,v)],T,.38);dot(*pt,.82,T);txt(151,v+1,cap,9.6,T,1)
page(1,'先看成品     /     約 16 × 14 × 9 cm 的盒子','做一隻會回應你的啾啾','先做手工看第 11、12、14 頁。接線從第 2 頁開始。只有鏡頭、主板和 USB 線也能先試第 14 頁。')
box(14,41,182,84,F,None,3);bird()
head(137,'先把材料分成三堆')
rows(148,[('① 感測','AMB82-MINI、USB 資料線、麵包板、公對母杜邦線至少 15 條。'),
('放在同一堆','HC-SR04、四針光敏板 A047、五支 1 kΩ 電阻。原配鏡頭見第 11 頁。'),
('② 動力','兩顆 SG90 連續旋轉伺服、舵盤與螺絲、四節 AA 電池盒及電池。'),
('接頭也要備好','無接頭電池盒還要分接材料。先看第 6 頁，備齊前可完成第 2 至 5 頁。'),
('③ 車身','小瓦楞紙箱或有蓋塑膠盒、厚紙板、束帶、雙面膠、尺、剪刀和小起子。'),
('輪子與支點','相配的伺服輪一對，或兩個同徑瓶蓋加橡皮筋。另留一個光滑瓶蓋當前腳。')])
note(209,'第一次做，先翻到第 10 頁剪線標','第 2 頁認板子和上傳程式。第 3 至 5 頁照孔號接線，每次只接一個模組。','第 6 至 7 頁處理電池和輪子。第 8 頁裝車身。第 9 頁有紙型和故障排查。')
note(245,'每次插拔線之前，先拔掉 USB 並取出電池','主板、感測器和馬達均先放在不導電的平面。電池盒開關保持關閉，直到第 7 頁。',caution=True)
c.showPage()
page(2,'準備     /     還不接感測器','認清板子的兩面，先上傳程式','先確認型號是 AMB82-MINI。兩張圖都讓 USB 接口朝下，翻面時像翻書一樣左右翻。')
box(14,43,182,116,F,None,2)
mid(69,52,'接線時看金屬罩面',12,T)
box(47,58,44,90,K,None,2);box(57,62,24,40,'#C0CDD1',None,1)
dot(60,66,1.6,Y);mid(69,86,'金屬罩',9,K)
for side,labels in enumerate([list(map(str,range(9)))+['VDD33','V_USB','CHIP_EN','GND','GND','AOUT'],list(map(str,range(9,23)))+['GND']]):
    for i,s in enumerate(labels):
        x=49.7 if not side else 88.3;y=62+5.3*i
        use=({1:P,2:P,3:P,9:T,10:R,12:K,13:K} if not side else {2:B,3:'#AE5900',7:T}).get(i)
        dot(x,y,1.3,Y if use else S,W,.23)
        x2=43 if not side else 95
        if use:line(x,y,x2,y,use,.57)
        txt(41.5 if not side else 96.5,y+1.2,s,9.6,use or '#697F89',int(bool(use)),1-side)
for x in [54,75]:box(x,144,9,5,'#A2B3BC',K)
line(115,50,115,152,G)
mid(155,52,'插 USB 看卡槽面',12,T)
box(134,58,42,89,K,None,2);box(145,63,20,24,'#8DA3AE',None,1);mid(155,76,'SD',10,W)
box(144,96,22,5,W);mid(155,93,'AMB82-MINI',7.5,W)
for x in [141,161]:box(x,143,9,5,'#A2B3BC',K)
box(160,142,11,7,None,T,1,1);line(165.5,148,165.5,152,T,.7)
mid(165.5,156,'右邊接電腦',9,T)
mid(155,117,'不要把正反面',9,W);mid(155,123,'的左右看反',9,W)
head(170,'板上只印數字也沒關係')
rows(181,[('左排','1、2 是左右輪。VDD33 給光敏板，V_USB 給超音波。跳過 CHIP_EN。'),
('左排兩個 GND','上面那個給麵包板，下面那個留給馬達負極。右排最下方的 GND 先空著。'),
('右排','11 接分壓後的 Echo，12 接 Trig，16 接光敏 DO。D16 就是標 16 的腳。')])
note(209,'Arduino IDE 操作   /   暫時只接 USB','打開 Chick_Light 資料夾裡的 Chick_Light.ino。板型選 AMB82-MINI，選插線後新增的 COM 埠。','按上傳。若無法進入下載模式，按住 UART_DOWNLOAD，按一下 RESET，放開前者再重試。','上傳後按 RESET，開啟序列監控視窗，設為 115200。看到 LOCK 和 cm=-- 就可以先拔掉 USB。')
txt(14,256,'找不到 COM 埠時，先試可傳資料的線。若板子只有空孔，先請人焊好排針，別把線鬆插在空孔。',9.8,R,1)
txt(14,268,'瑞昱官方圖    /    查看完整腳位圖',9,T,1);link(14,268,80,'https://www.amebaiot.com.cn/wp-content/uploads/2022/12/amb82-mini/P02.png')
txt(111,268,'查看 USB 和按鈕位置',9,T,1);link(111,268,83,'https://www.amebaiot.com.cn/wp-content/uploads/2022/12/amb82-mini/P03.png')
c.showPage()
# Socket names are independent of board pin numbers. Only these ten strips are used.
letters='abcdefghij'
def hole(s):
    j=letters.index(s[0])
    return (23+6*j+(9 if j>=5 else 0),61+7*int(s[1:])-7)
def bread(groups):
    box(14,44,84,135,F,G,2)
    box(52,54,5,118,'#D4DFE4',None,1)
    for i,k in enumerate(letters):
        mid(hole(k+'1')[0],52,k,10,S)
    for i in range(1,17):
        y=61+7*(i-1)
        for k in ['a','f']:
            if k+str(i) in groups:box(hole(k+str(i))[0]-2.4,y-2.6,28.8,5.2,groups[k+str(i)],None,1)
        mid(17.8,y+1.1,str(i),8.1,S)
        mid(92,y+1.1,str(i),8.1,S)
        for k in letters:dot(*hole(k+str(i)),.92,W,'#95AAB5',.23)
    mid(55,176,'每個橫排分左右兩組，中間不通',8.6,S)
def plug(s,color,num=None):
    x,y=hole(s);dot(x,y,2.48,color,W,.24)
    if num!=None:mid(x,y+.97,str(num),7.6,W)
    else:dot(x,y,.7,W)
def tag(y,i,label,holecode,col):
    dot(108,y-1.35,2.9,col);mid(108,y-.32,str(i),8.4,W)
    txt(113.5,y,label,10.1,K,1,lim=66)
    box(179,y-5.7,17,8,col,None,1.3);mid(187.5,y-.35,holecode,10,W)
def parts(y,labels,cols):
    for j,(s,col) in enumerate(zip(labels,cols)):
        txt(105,y+6*j,s,9.35,col,lim=91)
def resistors():
    for i,(s,u) in enumerate(Rs):
        x,y=hole(s);v,z=hole(u)
        line(x,y,v,z,S,.65)
        box(x-1.95,y+4.3,3.9,12.4,'#92D5E8',K,.6)
        for k,col in enumerate(['#91431B',K,K,'#91431B','#91431B']):line(x-1.9,y+6+k*1.95,x+1.9,y+6+k*1.95,col,.52)
        for point in [s,u]:dot(*hole(point),1.35,K)
        mid(x+7,y+11.3,'R'+str(i+1),8.3,K)
Rs=[('a1','a4'),('b4','b7'),('a7','a10'),('b10','b13'),('a13','a16')]
light=[('板子 VDD33','f1',T),('光敏 VCC 或 +','j1',T),('板子 16','f4',P),('光敏 DO 或 D0','j4',P),('板子上方 GND','e16',K),('光敏 GND 或負極','c16',K)]
sonar=[('板子 V_USB','f9',R),('超音波 VCC','j9',R),('板子 12','f13','#975400'),('超音波 Trig','j13','#975400'),('超音波 GND','b16',K),('超音波 Echo','e1',B),('板子 11','e7',B)]
allholes=[s for _,s,_ in light+sonar]+[s for pair in Rs for s in pair]
assert len(set(allholes))==len(allholes)
def group(s):return ('a' if s[0]<'f' else 'f')+s[1:]
assert [group(s) for s in allholes[:13]]==['f1','f1','f4','f4','a16','a16','f9','f9','f13','f13','a16','a1','a7']
assert [(group(s),group(u)) for s,u in Rs]==[('a'+str(j),'a'+str(j+3)) for j in range(1,16,3)]
page(3,'感測  1 / 3     •     先拔 USB','第一個成功訊號，遮光就變 DARK','板子和模組先平放在麵包板旁。每條線有一端是小方孔，套在零件的針上，露出的金屬針插進圖中圓點。')
bread({'f1':'#B9E4DB','f4':'#E4D8F3','a16':'#D1DFEC'})
for i,(label,s,col) in enumerate(light):
    plug(s,col,i+1);tag(59+12*i,i+1,label,s,col)
txt(105,48,'一行一條公對母線，共六條',10.6,T,1)
parts(132,['同一底色內的五個洞在內部相通。','例如 f1 和 j1 中間不用再加線。','AO 或 A0 保持空著，只接 DO。'],[S,S,R])
box(107,152,14,7,K,None,.6);box(108,154,2.8,2.8,W);line(121,155.5,153,155.5,T,1.3)
box(153,152,12,7,K,None,.6);line(165,155.5,176,155.5,S,1.3)
txt(106,167,'母頭套針腳',9.6,K,1);txt(152,167,'公頭插麵包板',9.6,K,1)
txt(105,176,'送電前，沿著每條線核對兩端。',9.5,T,1)
head(191,'麵包板怎麼擺？')
txt(14,199,'凹槽直放，第 1 排在最上面。用中間的十個洞，忽略兩側紅藍長條。a 到 e 是一組，f 到 j 是另一組。',10,lim=182)
txt(14,206,'有印字就跟著字母認孔。若左右剛好相反，整張圖左右鏡射。沒印字就從左數 a 到 j，往下數 1 到 16。',10,lim=182)
note(215,'插 USB 測試   /   室內開燈，等半秒看一行','沒遮住應顯示 LIGHT。用手蓋住感光圓片約一秒，變 DARK。放開再變回 LIGHT 就成功。','這時 cm=-- 正常。若一直不變，微調光敏板的小旋鈕，每次轉一點再試，勿碰到旁邊的針腳。')
note(245,'通過後拔掉 USB，保留這六條線','這是四針光敏板 A047 的接法，請照板上印字找腳位。只用 VDD33 供電，別碰旁邊的 V_USB。',caution=True)
c.showPage()
page(4,'感測  2 / 3     •     保持斷電','五支電阻，先接好再碰 Echo','準備同一包標示 1K 的五支電阻。每支兩腳沒有方向，先插一端，再插另一端。淡色圓點是上頁的舊線。')
bread({**{'a'+str(n):'#CFE0FA' for n in [1,4,7,10,13]},'a16':'#D1DFEC'})
for label,s,col in light:plug(s,'#9EACB8')
resistors()
txt(105,49,'電阻的兩隻腳要分別插在',10.6,T,1)
for i,(s,u) in enumerate(Rs):
    v=61+12*i
    txt(106,v,'R'+str(i+1),11,T,1)
    for x,t in [(131,s),(169,u)]:
        box(x,v-5.8,21,8.4,K,None,1);mid(x+10.5,v-.1,t,11,W)
    line(152,v-1.8,169,v-1.8,S,.5)
parts(124,['第 4 排的 a4 與 b4 內部相通。','第 7、10、13 排也都用這個原理。','電阻放不平時，讓它站起來。','不要硬折本體，裸腳不能互碰。'],[K,K,T,R])
line(110,171,190,171,S,.55);box(121,154,5,12,'#93D6E5',K,.8)
path([(123.5,166),(123.5,173)],S,.55);path([(123.5,154),(123.5,151),(134,151),(134,173)],S,.55)
txt(141,165,'側面看，兩腳分開',9.2,S,1)
head(191,'斷電檢查，藍線的中途不能少任何一支電阻')
for i,n in enumerate([1,4,7,10,13,16]):
    x=24+i*32
    if i<5:
        line(x,207,x+32,207,K,.48);box(x+8,203,16,8,W,K,.8);mid(x+16,208.3,'1 kΩ',8.8,K)
    dot(x,207,2.1,B if i in (0,2) else K);mid(x,199,'排 '+str(n),9.3)
for x,s in [(24,'Echo 進來'),(88,'到板子 11'),(184,'到 GND')]:mid(x,217,s,9.7,T)
note(226,'第 7 排是安全降壓後的訊號點','左邊兩支、右邊三支。當 Echo 是 5 V，第 7 排約為 3.0 V。板子 11 只能接第 7 排。','請再看一次 R5。它要插在 a13 和 a16，最後經第 16 排接到板子的 GND。',caution=True)
txt(14,265,'沒有五支同值 1 kΩ，或對不準孔號時，先停在光敏測試，不要將 Echo 直接接到板子。',10,K,1)
c.showPage()
page(5,'感測  3 / 3     •     接好前不通電','接上超音波，讀出距離','保留前兩頁的六條線和五支電阻。圖上有編號的七個點是新線。依模組印字辨認腳位，接完才插 USB。')
bread({'f1':'#D1E7E3','f4':'#E8E1F5','f9':'#FAD7CD','f13':'#F3E4B6','a1':'#CFE0FA','a7':'#CFE0FA','a16':'#D1DFEC'})
for label,s,col in light:plug(s,'#9EACB8')
resistors()
txt(105,48,'一行一條公對母線，共七條',10.6,T,1)
for i,(label,s,col) in enumerate(sonar):
    plug(s,col,i+7);tag(59+11*i,i+7,label,s,col)
box(110,136,76,30,B,K,1.5)
for x in [128,168]:lens(x,149,10.8)
for i,s in enumerate(['VCC','Trig','Echo','GND']):
    x=123+i*17;line(x,166,x,170,S,.95);mid(x,164.3,s,7.8,W);mid(x,175,str([8,10,12,11][i]),9.5)
head(191,'沿著線走一遍，確認共十三條')
rows(201,[('紅色供電','V_USB 和超音波 VCC 都在右邊第 9 排，光敏 VCC 在右邊第 1 排。'),
('黑色地線','左邊第 16 排有四隻腳。a16 電阻、b16 超音波、c16 光敏、e16 板子 GND。'),
('藍色回波','超音波 Echo 到 e1。板子 11 到 e7。兩個插點之間有兩支電阻。')])
note(230,'插 USB，打開序列監控視窗   /   115200','在兩個圓筒前方約 30 cm 放一本直立的書，保持一秒，再移到約 60 cm。數字應跟著變大。','看到 LOCK  LIGHT  cm=30.0 這類讀值就算成功。實際數字不必完全一樣。','如果一直是 cm=--，先拔 USB，再查 7 至 13 號線和電阻。此時即使沒有輪子也能展示兩種感測。')
c.showPage()
page(6,'動力  1 / 2     •     拔掉 USB，取出電池','電池盒分兩路，正負極各用一塊端子','無 DC 頭電池盒通常只伸出兩條線。馬達的供電要分給兩顆，左右訊號仍需各自獨立。')
note(43,'準備兩塊彼此獨立的五孔撥桿端子，例如 WAGO 221-415','另備四條「單端絕緣公針、另一端剝線」的供電線，及一條「母頭轉剝線」的共地線。','選用與插頭相合的 2.54 mm 線端。接頭、線徑和電池盒要能承受兩輪同時啟動的電流。')
head(79,'一個圓點代表一條線，兩塊端子絕對不能相連成一排')
def block(y,name,labels,col,bg):
    box(14,y,182,42,bg,None,2);txt(19,y+7,name,11,col,1)
    box(20,y+12,69,23,W,S,1)
    line(27,y+29,82,y+29,col,.9)
    for i,s in enumerate(labels):
        x=27+13.6*i
        box(x-4.6,y+14,9.2,10,'#F6A644',K,1)
        mid(x,y+20.8,str(i+1),9.6)
        dot(x,y+29,2.3,W,K)
        if s:
            dot(x,y+29,1.35,col);line(x,y+29,x,y+39,col,1.15)
    for i,s in enumerate(labels):
        txt(95,y+9+i*6.6,str(i+1)+'    '+(s or '空著'),9.7,col if s else S,int(bool(s)),lim=99)
block(85,'正極端子    +',['電池盒正極線，通常是紅色','接左馬達紅線的公針尾線','接右馬達紅線的公針尾線','',''],R,'#FFEBE2')
block(131,'負極端子    -',['電池盒負極線，通常是黑色','接左馬達棕線或黑線的公針尾線','接右馬達棕線或黑線的公針尾線','母頭尾線，套板子左排下方 GND',''],K,'#E6EDF3')
head(185,'夾線時，一個孔只放一條線')
rows(196,[('1    查線徑','221-415 適用 0.14 至 4 mm² 的多股軟線。太細或無法確認就請店家代接。'),
('2    插到盡頭','依端子外殼標尺剝線。抬起撥桿，插入裸銅端，壓下，再輕拉確認夾緊。'),
('3    看外面','外面只能看到絕緣皮。不要把杜邦接頭的金屬針插進端子，也不要用膠帶纏裸線。')])
note(224,'缺接頭就先不裝電池。拿這段給電子材料行看','「兩顆 SG90 用同一個電池盒，請幫我做免焊供電分接。兩條訊號各自接開發板，負極再留一條母頭共地。」','電池正極只接兩顆馬達的電源。不要接回 V_USB、VDD33 或麵包板。電容先不裝。',caution=True)
txt(14,263,'查規格    /    WAGO 221-415 端子',9,T,1);link(14,263,89,'https://www.wago.com/us/wire-splicing-connectors/compact-splicing-connector/p/221-415')
txt(106,263,'Adafruit 伺服電源與共地',9,T,1);link(106,263,90,'https://learn.adafruit.com/using-servos-with-circuitpython/hardware')
c.showPage()

page(7,'動力  2 / 2     •     輪子先懸空','每顆三條線，分開測試左右輪','先看馬達線的顏色和隨附標示，再把對應的公針插進同色線的插孔。圖中顏色是示意，翻過插頭左右就會對調。')
for j,(name,pin) in enumerate([('左輪','1'),('右輪','2')]):
    y=43+44*j
    box(14,y,182,40,F,None,2);box(19,y+8,28,24,B,K,2)
    dot(26,y+15,4,W,K);dot(26,y+15,1,K);mid(35,y+27,name,10,W)
    box(69,y+5,21,30,K,None,1.3)
    for i,(label,col) in enumerate([('橘或黃', '#B65A00'),('紅',R),('棕或黑',K)]):
        v=y+10+i*10
        line(47,v,69,v,col,1.3);mid(79.5,v+1.2,label,8.3,W)
        box(90,v-2,6,4,'#ADB8BE',K);box(96,v-2.5,10,5,K)
        line(106,v,120,v,col,1.15)
        dest=[f'板子 {pin}   /   公對母訊號線',f'正極端子第 {2+j} 孔',f'負極端子第 {2+j} 孔'][i]
        txt(123,v+1.3,dest,10.1,col,1,lim=71)
head(137,'按順序上電')
rows(148,[('① 先確認','馬達須為連續旋轉型，支援四顆 1.2 V 鎳氫 AA 電池與 3.3 V PWM 控制。'),
('② 再裝電池','開關切 OFF，依正負標記放入四顆同款同電量的鎳氫電池。不要使用 14500 鋰電池。'),
('③ 後開開關','固定車身，兩輪離地。先插 USB，確認 LOCK，再開電池盒。手指離開輪子。')])
head(181,'序列監控視窗輸入一個小寫字母，再按送出')
rows(192,[('l    左輪','是英文小寫 L。只測左輪半秒，看到 LEFT TEST 再回 LOCK。'),
('r    右輪','只測右輪半秒。兩輪下緣都應往車尾。若單側轉反，見第 9 頁。'),
('g    自動','先確認 LIGHT，再輸入 g。短暫遮光後放開會扭動。測試時輪子仍要離地。'),
('x    停車','回到 LOCK。關閉電池盒後才放下，換線要再拔 USB、取出電池。')])
note(232,'若輪子不停、線材發熱或板子一直重啟，立刻關電池盒','先拔 USB。確認接頭沒插反、正負分開、兩邊共地。電源和接線沒確認前，先用感測模式。','LOCK 仍能執行 l、r 單輪測試，無法取代斷電。重新上電會回到 LOCK。',caution=True)
c.showPage()

page(8,'組裝     /     全部斷電再施工','紙箱當外殼，先做可拆的底板','找一個能打開的盒子，內部先試排約 16 × 14 × 9 cm。若麵包板較長，把盒子加寬，USB 插頭旁留 3 cm。')
mid(60,48,'從上面看，盒蓋打開',11,T);mid(154,48,'側面看，前方在左邊',11,T)
box(24,60,71,77,'#FDF1CC',K,1)
box(43,58,33,6,B,K)
for x in [51,68]:dot(x,59,3,W,K)
mid(59.5,55,'前方眼睛',9)
box(31,70,57,16,W,S,1);mid(59.5,79.6,'麵包板',10)
box(32,91,28,29,S,K,1);mid(46,103,'電池盒',9,W);mid(46,110,'開關朝外',8,W)
box(67,92,20,39,T,K,1);mid(77,107,'主板',9,W);mid(77,125,'USB ↓',8,W)
box(32,125,12,7,R);box(48,125,12,7,K);mid(38,130.3,'正',9,W);mid(54,130.3,'負',9,W)
line(77,131,77,142,T,1.3)
for x in (15,96):box(x,101,8,27,K,None,1)
line(14,114.5,105,114.5,'#CE671D',.4,True)
mid(59,149,'虛線是兩支馬達的同一條軸線',8.7,S)
box(119,72,70,42,'#FDF1CC',K)
box(114,81,6,11,S,K);line(110,86,113,86,B,.6)
box(143,70,15,4,T);mid(150,65,'光敏圓片露出',9,T)
box(119,114,70,3,'#CC9947',K)
box(125,117,14,7,'#CCA471',K)
box(124,124,16,7,'#DBE9EE',K,1)
box(161,117,19,8,B,K)
dot(167,121,10,None,K,1.2);dot(167,121,1.3,K)
line(110,131.6,195,131.6,K,.5)
mid(132,138,'前腳加墊片',9);mid(170,138,'舵盤中心',9)
mid(154,149,'裝好後讓盒底與桌面平行',8.7,S)
head(161,'先拿零件比畫，再下剪刀')
rows(172,[('1    托盤','剪兩片比盒底小一圈的瓦楞板，紋路交叉貼合。底板先別黏死，試放再用束帶固定。'),
('2    前臉','正面上半部用探頭描孔，取出電子零件才剪。兩個圓筒略突出，紙板不能擋住開口。'),
('3    頭頂','在上蓋開小窗，光敏圓片朝外，背面固定，旋鈕可調。留一段鬆線方便開蓋。'),
('4    馬達','兩顆側躺在盒底外側，輸出軸分別朝外。沿同一橫線定位，穿束帶固定，勿壓線。'),
('5    輪子','先試裝輪子，整圈離盒壁至少 2 mm。依第 9 頁裝瓶蓋，前腳用紙板逐層墊平。'),
('6    裝回','電池盒放低，左右調到不歪，開關伸手可及。端子分開固定，線沿內壁走，遠離輪子。')],9.9)
note(235,'先在地面做三次動作，再考慮桌面展示','這台沒有防墜感測，轉身也可能偏移。桌面須有實體擋邊。USB 線留鬆弛量，不能讓輪子捲到。','只有紙箱時，可剪一條對摺的厚紙板做前腳，底面貼平滑膠帶。若向前栽，先把重物往輪軸移。')
c.showPage()

page(9,'收尾     /     實際尺寸與排錯','瓶蓋找中心，讓兩輪一樣高','A4 選實際大小或 100%。先量下方刻度，兩端應相距 50 mm。沒有印表機也能直接用實物描輪廓。')
line(15,46,65,46,K,.55)
for i in range(6):line(15+i*10,42,15+i*10,47,K,.4)
txt(70,47,'50 mm',10,K,1)
for x,r in [(32,15),(70,15),(123,16),(164,16)]:
    dot(x,70,r,None,K,.4);line(x-r+1,70,x+r-1,70,R,.25);line(x,71-r,x,69+r,R,.25);dot(x,70,.8,W,R)
mid(51,93,'直徑 30 mm 一對',9.6);mid(143,93,'直徑 32 mm 一對',9.6)
head(105,'瓶蓋怎麼跟馬達一起轉？')
box(18,119,25,15,B,K,1);box(43,124,6,5,W,K)
box(56,114,3,25,W,K);box(52,123,5,7,W,K)
path([(67,111),(79,111),(79,142),(67,142)],K,1.4)
box(78,125.3,2,2.4,W)
line(89,126.5,100,126.5,S,1.2);box(100,124,2,5,K);line(48,126.5,90,126.5,R,.28,True)
for x,s in [(31,'輸出軸'),(56,'舵盤'),(77,'瓶蓋'),(97,'螺絲')]:mid(x,149,s,8.8)
parts(114,['剪下合尺寸的圓貼在瓶蓋外側，標中心。','尺寸不合就描圓，再對摺兩次找交點。','開口朝馬達。用小束帶穿舵盤孔和蓋孔固定。','中心留孔讓小起子能鎖原廠固定螺絲。','兩輪各套相同數量的橡皮筋，輕推試轉。','卡住、磨殼或舵盤鬆脫就換相配的輪子。'],[K,K,K,K,K,R])
head(161,'遇到問題，先看這一欄')
rows(172,[('沒有任何字','換可傳資料的 USB 線，檢查第 2 頁的插座、COM 埠和 115200。按一下 RESET。'),
('一直 DARK','保持光敏圓片朝亮處。調整旋鈕，再核對 DO 接 j4、AO 留空、VCC 接 j1。'),
('距離亂跳','先關馬達。確認兩個圓筒前方沒有紙邊，書本正對探頭，重查第 4 頁五支電阻。'),
('按 g 沒動','先送 x，等 LIGHT 顯示後送 g。看到 AUTO 才遮住一秒放開，出現 HAPPY。'),
('一輪反轉','斷開馬達電源。只把程式 LEFT_DIR 或 RIGHT_DIR 那一側的正負號反過來，重新上傳。'),
('想示範互動','遮光約 1 秒再放手會扭動。長遮光與點頭、搖頭的互動請看第 13 頁。')])
note(234,'最後核對一次','感測器只接主板供電。兩輪只接電池盒供電。共用的是 GND。搬動、改線或收納前都先斷電。','電池盒與馬達的實際規格、外殼大小需依實物確認。下方文字可點開查看原廠或店家資料。')
for x,s,u in [(14,'光敏板 A047','https://www.jmaker.com.tw/products/product212'),(56,'SG90 連續型','https://www.jmaker.com.tw/products/product320-1'),(100,'超音波腳位','https://learn.adafruit.com/ultrasonic-sonar-distance-sensors/pinouts'),(146,'麵包板導通原理','https://www.sparkfuneducation.com/how-to/how-to-use-a-breadboard.html')]:
    txt(x,270,s,9,T,1);link(x,270,40,u)
c.showPage()
page(10,'剪下貼線     /     免背線色','一條線，一張標籤','沿外框剪下，虛線處對摺夾住電線，用透明膠帶貼好。沒有印表機就抄編號在紙膠帶上，貼近零件那一端。')
head(49,'感測器與主板   /   兩面都看得到孔號')
def flag(x,y,code,s,dest,col):
    for i in range(2):
        u=x+44*i
        box(u,y,44,13.5,F)
        box(u+1.5,y+1.7,9,10,col,None,1)
        mid(u+6,y+8.1,code,9.3,W)
        txt(u+12,y+5.6,s,8.8,K,1,lim=31)
        txt(u+12,y+10.7,dest,9.4,col,1,lim=31)
    box(x,y,88,13.5,None,S,0,.2);line(x+44,y,x+44,y+13.5,S,.22,True)
for i,(s,d,col) in enumerate(light+sonar):
    flag(14+94*(i//7),54+15.6*(i%7),str(i+1),s,'插 '+d,col)
box(108,147.6,88,13.5,M);mid(152,153,'板子 16 是訊號腳，接 f4。',9.3,T)
mid(152,158.5,'麵包板第 16 排左側是共地。',9.3,T)
head(176,'兩側馬達和共地   /   請貼在線皮上，不要蓋住接頭')
for i,info in enumerate([('L','左輪訊號','板子 1',P),('L+','左輪紅','正極端子 2',R),('L-','左輪棕或黑','負極端子 2',K),('G','板子下方 GND','負極端子 4',K),('R','右輪訊號','板子 2',P),('R+','右輪紅','正極端子 3',R),('R-','右輪棕或黑','負極端子 3',K)]):
    flag(14+94*(i//4),181+15.6*(i%4),*info)
note(248,'最後口訣    /    先 USB 開機再開電池，先關電池再拔 USB','所有接線都在沒有電的時候做。線色以實物為準。馬達端子第 1 孔各留給電池盒的正、負極。')
c.showPage()
page(11,'手作先看這頁    /    位置示意','固定鏡頭與探頭，頭頂留給紙偶','先用紙膠帶試排。圖中左右以面向啾啾為準。孔位依實物調整，先試鏡頭排線長度，再剪紙箱。')
box(14,43,182,95,F,None,3)
def chick(x,y,k):
    box(x-20*k,y-18*k,40*k,36*k,Y,K,4*k)
    for a in [-1,1]:
        dot(x+a*9*k,y-2*k,2.6*k,K);dot(x+(a*9-1)*k,y-3*k,.7*k,W)
        box(x+(a*13-3)*k,y+4*k,6*k,2.4*k,'#F58967',None,1*k)
    poly([(x-4*k,y+2*k),(x+4*k,y+2*k),(x,y+6*k)],'#F47728',K)
    for j in range(3):dot(x+(j-1)*3*k,y-13*k,1.8*k,R)
box(28,75,96,54,'#FFE29A',K)
box(25,116,7,18,K,None,1);box(120,116,7,18,K,None,1)
box(68,129,16,5,S)
box(63,67,28,8,'#D4AD78',K)
box(65,61,19,12,B,K)
chick(76,57,.60)
box(39,81,13,13,K,None,1);dot(45.5,87.5,4,S,W);dot(45.5,87.5,2,K);dot(44.5,86,.9,W)
for x in [68.2,83.8]:lens(x,105,5.1)
box(101,72,14,3,T);dot(108,71,3,'#F1BA96',K)
for s,pt,v in [('紙偶可省略',(88,55),54),('頂蓋光敏板',(111,71),70),('固定鏡頭',(52,87),87),('超音波探頭',(89,105),105),('寬 160、高 90 mm',(124,125),125)]:
    path([pt,(135,v),(140,v)],T,.32);dot(*pt,.72,T);txt(143,v+1.2,s,9.5,T,1)
head(149,'剪孔定位    /    從正面左上角量起，長度用 mm')
rows(160,[('鏡頭中心','往右 29、往下 21。主板移至鏡頭後方，排線有餘裕再描孔。鏡頭略仰向臉。'),
('兩顆圓筒','往右 67 和 93、往下 50。先用下圖比對模組，尺寸有差就用真品描圓。'),
('光敏板','上蓋右後方，離紙偶陰影和板上燈遠一些。圓片朝上，旋鈕留在手能碰到的地方。'),
('電池與麵包板','以第 8 頁為起點，配合鏡頭移位。厚紙板墊高主板，USB 線從側面或背面出。')])
head(203,'探頭試孔紙型    /    先用廢紙試套')
box(18,209,66,29,None,S)
for x in [38,64]:
    dot(x,223.5,9,None,B,.36);line(x-10,223.5,x+10,223.5,S,.2,True);line(x,213.5,x,233.5,S,.2,True)
txt(92,216,'直徑 18 mm，兩圓心相距 26 mm。',10,B,1)
txt(92,224,'印 A4，選 100%。先量下方線段。',10)
line(93,233,143,233,K);line(93,231,93,235);line(143,231,143,235);txt(148,234,'50 mm',9,K,1)
note(245,'斷電才碰相機排線。已裝好的排線維持原樣','使用原配鏡頭插座，不接麵包板。新裝時依模組說明確認鎖扣及接點方向，插平再鎖好。','不要硬折、拉扯或夾住排線。若長度不足，改移主板或孔位。鏡頭和探頭都固定在箱體上。',caution=True)
c.showPage()

page(12,'選配    /    多一顆定位伺服','做一顆會上下點頭的紙頭','兩輪帶動整台左右搖。要上下點頭才加一顆 180° 定位伺服。沒買就把紙頭貼在盒頂，略過這頁接線。')
head(49,'1    薄卡紙剪下外框，沿虛線向背面折 90°')
chick(39,78,1)
box(59,66,16,24,A,K);line(59,66,59,90,R,.48,True)
mid(67,74,'折耳',8.6);dot(71,78,1.5,None,S);mid(67,86,'貼背面',7.5)
mid(47,104,'正面 40 × 36 mm，加右耳 16 mm',9,S)
box(94,55,102,54,F,None,2)
box(103,99,84,4,'#E2B366',K);box(116,89,37,10,'#F0D295',K)
box(119,72,27,17,B,K,1);dot(124,78,4,W,K)
line(124,78,124,64,W,3.5);box(122,63,4,15,W,K,1)
box(111,62,16,24,None,R,0,.5)
line(111,56,111,92,K,1.2);dot(124,78,1.5,K)
line(111,78,103,78,T,.6);poly([(101,78),(105,76),(105,80)],T)
line(124,64,152,64,S);txt(154,65,'朝上舵臂',9,K,1)
line(128,78,152,78,S);txt(154,79,'軸朝你',9,K,1)
line(146,94,152,94,S);txt(154,95,'墊高避卡',9,K,1)
mid(145,116,'側視，左方是車頭。輸出軸橫向。',9,T)
head(128,'2    先不要裝舵臂。拔 USB、取出電池後，照第 6 頁加三條線')
for i,(s,dest,col) in enumerate([('訊號    橘或黃','板子 3，金屬罩面左排由上數第 4 針',P),('電源    紅','正極端子第 4 孔，第 5 孔仍空著',R),('地線    棕或黑','負極端子第 5 孔，第 4 孔保留給板子 GND',K)]):
    y=139+i*10;box(14,y-5,34,8,col,None,1);mid(31,y+.5,s,9,W)
    line(48,y-1,66,y-1,col,1);dot(66,y-1,1.3,col);txt(71,y+.4,dest,10.2,col,1)
txt(14,170,'另備 1 條公對母訊號線及 2 條公針供電尾線。裝好後看清開關，確認舵臂轉動範圍沒碰到線。',9.5)
head(182,'3    先置中，再黏紙頭')
rows(193,[('① 先試空軸','輪子架空。依第 7 頁上電，LOCK 下送 h，等定位後關電池、拔 USB、取出電池。'),
('② 裝舵臂','保持軸位置，舵臂朝上鎖原螺絲。把紙耳貼在臂上，避開螺絲，紙頭下緣留 1 cm。'),
('③ 試點一次','重新上電，送 h 再送 n。若往後仰，斷電後把 HEAD_DELTA 的正負反過來再上傳。'),
('④ 互動','送 g 後才會自動點頭。送 x 停止並取消點頭授權。下次要用，再送 h。')])
note(232,'供電沒確認就先跳過這一頁，仍能用相機和計時器','確認三顆伺服支援實際電池電壓與 3.3 V 訊號，電池盒、開關、導線能承受三顆合計堵轉電流。','若抖動、卡住或發熱，立刻斷電。只帶動薄紙頭，鏡頭和主板都不跟著動。',caution=True)
txt(14,269,'伺服種類與定位原理    /    Adafruit RC Servos',9,T,1);link(14,269,116,'https://learn.adafruit.com/adafruit-motor-selection-guide/rc-servos')
c.showPage()
page(13,'啟用互動    /    115200','先不開馬達，坐好試一次','程式上電預設 LOCK，鏡頭關閉。先不裝電池，只插 USB，打開序列監控視窗。每次送一個小寫字母。')
note(44,'第一關    /    讓光敏板記住你的桌燈設定','把啾啾放在平常的位置，調整藍色旋鈕到開燈顯示 LIGHT，關小桌燈顯示 DARK。反覆試兩次。','DO 只能分出門檻兩側。這個設定代表你覺得夠亮的程度，無法測量照度或判斷是否符合閱讀標準。')
rows(82,[('暗約 5 秒','超音波在 120 cm 內測到物體時顯示 TOO DIM，綠燈閃爍。沒有物體時進入 SLEEP。'),
('亮約 2 秒','恢復後顯示 LIGHT OK 或 WAKE。若提示一直不準，試著避開手影、直射光或牆面。')])
head(107,'第二關    /    保持 LIGHT，讓鏡頭只看見一張臉')
for j,s in enumerate(['正視，等 READY','低頭，再抬回','向左、向右、回正']):
    x=43+j*62;box(x-29,113,58,42,F,None,2)
    dot(x,129,11,'#FFD874',K)
    for a in [-1,1]:dot(x+a*4.3,127+(3 if j==1 else 0),1.05,K)
    mid(x,149,s,9.7,T)
    if j==1:
        line(x+16,122,x+16,135,T,1);poly([(x+16,138),(x+13,133),(x+19,133)],T)
    if j==2:
        for a in [-1,1]:
            line(x+a*13,130,x+a*21,130,T,1);poly([(x+a*23,130),(x+a*18,127),(x+a*18,133)],T)
rows(166,[('c    校準','在 LOCK 送 c，正面看鏡頭，保持不動約 1 至 2 秒。角度跑掉時再送 c。'),
('點頭    或 y','開始或繼續 25 分鐘專注。已開始時不會重設。看 FOCUS 和剩餘秒數。'),
('搖頭    或 p','暫停，保留剩餘時間。動作在約 1.8 秒內完成，兩側各稍停，再回正。'),
('v    關鏡頭','先送 x 回 LOCK，再送 v。鍵盤 y、p 和光線提醒仍可使用。')])
head(211,'第三關    /    需要實體動作時才接馬達')
note(218,'先架空兩輪，確認前面幾關成功，再送 g','點頭時綠燈回應，有加第 12 頁的伺服且送過 h 才會點頭。搖頭時兩輪帶動整台左右轉。','移動、過暗或臉部不清楚時，先等它停穩、恢復 LIGHT 並正視鏡頭。要立即停馬達就送 x。','攝影機只在板上估算臉部相對動作。角度、眼鏡和背光會影響結果，先用 y、p 確認計時功能。')
txt(14,269,'瑞昱 SDK    /    人臉特徵點 API',9,T,1);link(14,269,90,'https://ameba-doc-arduino-sdk.readthedocs-hosted.com/en/latest/ameba_pro2/amb82-mini/API_Documents/NeuralNetwork/Class%20FaceDetection.html')
c.showPage()
page(14,'直接剪貼    /    A4 原尺寸','正面定位紙型，貼在盒外描孔','用 100% 或實際大小列印，關閉符合頁面。對準紙箱正面左上角，剪之前取出所有零件，別割到排線。')
line(25,46,75,46,K,.4)
for i in range(6):line(25+10*i,43,25+10*i,48,K,.3)
txt(80,47,'先量這段，應為 50 mm。外框是 160 × 90 mm。',10,T,1)
box(25,55,160,90,None,K)
for x in [25,185]:
    for y in [55,145]:
        line(x-3,y,x+3,y,K,.25);line(x,y-3,x,y+3,K,.25)
mid(105,63,'↑ 這邊朝盒蓋',10,T)
dot(54,76,6,None,S,.25)
line(45,76,63,76,T,.32,True);line(54,67,54,85,T,.32,True)
txt(68,76,'鏡頭只標中心，先比排線，再按實物描邊。',10,T,1)
txt(68,82,'請勿照灰圈直接剪。',9.5,S)
for x in (92,118):
    dot(x,105,9,None,B,.45)
    line(x-11,105,x+11,105,S,.22,True)
    line(x,94,x,116,S,.22,True)
mid(105,123,'藍圈各 18 mm。兩個圓筒先試套紙型，再剪紙箱。',10,B)
poly([(98,129),(112,129),(105,135)],'#F9A344',K)
for x in [65,145]:box(x-8,126,16,5,'#FEB596',None,2.5)
head(159,'手邊只有鏡頭、板子和 USB 資料線？')
rows(170,[('1    裝好鏡頭','保持斷電，按第 11 頁確認原配鏡頭。先不接感測器、馬達或電池盒。'),
('2    選型號','依第 2 頁選板。Camera Options 選實物型號，NN Model Load From 選 Flash。'),
('3    送出 k','上傳後在 115200 送 k。這次開機只用鏡頭，顯示 SENSORS OFF，馬達指令停用。'),
('4    看 READY','光線充足時正視鏡頭，再照第 13 頁試點頭與搖頭。若一直不行，先用 y、p。'),
('5    裝感測器','先拔 USB 再接線。重新開機恢復一般模式。感測器接齊後用 c 開鏡頭。')])
note(220,'要試超音波，但光敏板還沒拿到？','不送 k，照第 4、5 頁先裝五支電阻與超音波。還要補第 3 頁第 5 號線，板子上方 GND 接 e16。','先看 cm 的數字。沒有接光敏板時，程式預設 DARK，會停用自動動作，這是正常的。')
txt(14,258,'輕紙頭用定位型，車輪用連續型。點下方連結可以比對店家款式。',10,K,1)
for x,s,u in [(14,'定位型 SG90','product320'),(75,'連續型 SG90','product320-1'),(136,'四針光敏板','product212')]:
    txt(x,269,s,9.6,T,1);link(x,269,53,'https://www.jmaker.com.tw/products/'+u)
c.showPage()
c.save()
print(out)
