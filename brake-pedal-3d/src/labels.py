from timing import *
from engine import smooth,ramp
from PIL import Image, ImageDraw,ImageFont
from math import hypot,cos,sin,pi
import aggdraw as ag
import numpy as np, json,sys,glob,os
from functools import lru_cache
from pathlib import Path
W,H=1920,1080
white='#f6fafc';silver='#c3d3df';mist='#98acbc';gold='#ffb64c';aqua='#4de8e3';hot='#ff8057';navy='#0a1723';shade='#060e18';mute='#6c8393'
def clean(line):
    return line.rstrip('。，').replace('一百牛顿',' 100 牛顿').replace('四百牛顿',' 400 牛顿').replace('先看踏板。它其实','先看踏板，它其实')
def cue():
    out=[]
    for j,(start,end,n,i,line,_) in enumerate(lines):
        a=start-.08;b=min(end+.195,lines[j+1][0]-.081 if j+1<len(lines) else T-.51)
        out.append((a,b if n!='end' or i!=2 else T-.48,clean(line)))
    return out
captions=cue()
@lru_cache(None)
def font(size,style):
    if style in ('b','m'):
        return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if style=='b' else 'Regular')+'.ttc',size,index=2)
    return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+style+'.ttf',size)
def rgb(c,alpha):return tuple(int(c[i:i+2],16) for i in (1,3,5))+(int(255*alpha),)
def val(x):return round(255*min(1,max(0,x)))
def darken(im):
    im.paste(shadow,(0,822),fade)
fade=Image.fromarray(np.broadcast_to((np.linspace(0,1,H-822)**1.34*221).astype('uint8')[:,None],(H-822,W)).copy())
shadow=Image.new('RGB',(W,H-822),(3,9,15))
@lru_cache(200)
def caption_img(s,size,c,style,stroke):
    f=font(size,style)
    x0,y0,x1,y1=f.getbbox(s,stroke_width=stroke)
    b=Image.new('RGBA',(x1-x0+2,y1-y0+2))
    ImageDraw.Draw(b).text((1-x0,1-y0),s,font=f,fill=c,stroke_width=stroke,stroke_fill=rgb(shade,.89))
    return b.convert('RGB'),b.getchannel('A')
class Canvas:
    def __init__(self,im):
        self.im=im;self.d=ag.Draw(im);self.words=[]
    def line(self,pts,c=white,width=3,a=1):
        if a<=0:return
        self.d.line([float(v) for p in pts for v in p],ag.Pen(c,width,val(a)))
    def polygon(self,pts,c=white,a=1):
        if a>0:self.d.polygon([float(v) for p in pts for v in p],ag.Brush(c,val(a)))
    def box(self,x,y,w,h,c,a=1):
        if a>0:self.d.rectangle((x,y,x+w,y+h),ag.Brush(c,val(a)))
    def circle(self,p,r,c,a=1,outline=0):
        x,y=p
        if a>0:self.d.ellipse((x-r,y-r,x+r,y+r),ag.Pen(c,outline,val(a)) if outline else ag.Brush(c,val(a)))
    def text(self,x,y,s,size,c=white,anchor='l',style='b',a=1,stroke=0):
        if a>.005:self.words.append((round(x),round(y),s,size,c,anchor,style,min(1,a),stroke))
    def finish(self):
        self.d.flush()
        for x,y,s,size,c,anchor,style,a,stroke in self.words:
            txt,mask=caption_img(s,size,c,style,stroke)
            xx=x-((txt.width//2) if anchor=='c' else txt.width-1-stroke if anchor=='r' else 1+stroke)
            if a<.999:mask=mask.point([int(i*a) for i in range(256)])
            self.im.paste(txt,(xx,y-txt.height//2),mask)
        return self.im
    def arrow(self,p,q,c=gold,a=1,w=9,head=29,back=True):
        if a<=0:return
        x,y=p;u,v=q;L=hypot(u-x,v-y)
        if L<3:return
        k=min(head,.43*L);dx=(u-x)/L;dy=(v-y)/L
        px=u-k*dx;py=v-k*dy
        if back:self.line([p,(px,py)],shade,w+5,a*.62)
        self.line([p,(px+dx,py+dy)],c,w,a)
        self.polygon([q,(px-dy*k*.577,py+dx*k*.577),(px+dy*k*.577,py-dx*k*.577)],c,a)
    def tag(self,pt,x,y,s,c=aqua,a=1,size=39):
        if a<=0:return
        tx,ty=pt
        sign=1 if x<tx else -1
        x=x-(1-a)*12*sign
        j=x+sign*24
        k=tx-sign*min(abs(y-ty)*.98+28,abs(tx-j)*.592)
        pts=[(j,y),(k,y),pt]
        self.line(pts,shade,6,a*.66);self.line(pts,c,2.7,a*.91)
        self.circle(pt,11,shade,a*.84);self.circle(pt,8.5,c,a);self.circle(pt,3.25,white,a)
        self.text(x,y,s,size,white,'r' if sign==1 else 'l','b',a,1)
    def point(self,pt,c,rad=19,a=1):
        self.circle(pt,rad,shade,.67*a,6)
        self.circle(pt,rad,c,a,3)
    def dash(self,p,q,c=silver,a=.71,width=2,space=16):
        p=np.array(p);q=np.array(q)
        l=np.linalg.norm(q-p)
        if l<1:return
        v=(q-p)/l
        for u in np.arange(0,l,space):self.line([p+v*u,p+v*min(l,u+space*.56)],c,width,a)
    def measure(self,x,y1,y2,s,c,a,side=-1):
        mid=(y1+y2)/2
        self.line([(x,y1),(x,y2)],c,3.8,a)
        for yy in (y1,y2):self.line([(x-13,yy),(x+13,yy)],c,4,a)
        self.text(x+side*31,mid,s,48,c,'r' if side<0 else 'l','BoldItalic',a,2)
    def pulse(self,pts,t,a=1):
        if a<=0:return
        p=np.array(pts);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        for frac in np.arange(t%1,1,.99999):
            op=a*min(1,(1-frac)*9,frac*10)
            for k in range(16):
                u=frac*s[-1]-k*7
                if u<0:continue
                xy=np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])
                self.circle(xy,11-k*.519,aqua,op*(1-k/16)*.7)
                if k<4:self.circle(xy,7-k,white,op*.92)
def header(g,n,t):
    titles={
    'pedal':('01','踏板是一根杠杆','踏板总成',gold),
    'lever':('01','踏板能省多少力？','力臂比示例  /  忽略损耗',gold),
    'boost':('02','真空助力器','剖面示意  /  行程放大',gold),
    'master':('03','制动液传递压力','主缸剖面  /  仅示意一路',aqua),
    'clamp':('04','刹车片夹紧刹车盘','固定式卡钳  /  间隙放大',aqua),
    'friction':('04','摩擦让汽车减速','车轮制动' if t<8.08 else '热量分布示意',hot if t>=8.08 else aqua),
    'return':('','松开踏板后','回位过程  /  行程放大',aqua),
    'end':('','一脚刹车的四个步骤','真空助力液压制动系统',aqua)}
    num,s,note,c=titles[n]
    a=ramp(t,0,.349)
    if num:
        g.text(89,103,num,63,c,style='ExtraBoldItalic',a=a)
        g.line([(199,71),(181,136)],mute,3,a*.74)
        x=223
    else:
        g.box(93,73,9,60,c,a)
        x=128
    g.text(x,105+12*(1-a),s,57,white,a=a,stroke=1)
    g.text(1829,105,note,30,silver,'r','m',a,1)
def decorate(im,n,t,m,poster=False):
    m={k:np.array(v) for k,v in m.items()}
    r=lambda a,b:ramp(t,a,b)
    def on(a,b=999,d=.37):return r(a,a+d)*(1-r(b-d,b))
    darken(im)
    g=Canvas(im)
    if n!='start':header(g,n,t)
    if n=='start':
        a=r(.006,.6);b=r(.163,.83)
        if poster:a=b=1
        for j in range(3):
            x=119+21*j;y=288
            g.polygon([(x,y+18),(x+13,y+18),(x+25,y-18),(x+12,y-18)],aqua,a*(1-j*.231))
        g.text(218,288,'3D  机械原理',37,aqua,style='b',a=a)
        g.text(111,437+25*(1-a),'刹车踏板',135,white,a=a)
        g.text(114,598+22*(1-b),'如何让车减速？',104,white,a=b)
        g.box(119,718,63*b,5,aqua,b)
        g.text(207,719,'真空助力液压制动系统',38,silver,style='m',a=b)
    if n=='pedal':
        g.tag(m['pad_edge'],1336,722,'刹车踏板',gold,on(.121,3.467))
        g.tag(m['arm'],552,542,'踏板臂',gold,on(1.144,3.377))
        g.tag(m['hinge'],652,271,'支点',gold,on(2.66))
        g.point(m['hinge'],gold,31,on(3.081))
        x,y=m['pad']
        a=on(3.289,8.867)
        g.arrow((x-442,y-39),(x-186,y-39),gold,a,11,36)
        g.text(x-472,y-39,'脚力',42,gold,'r','b',a,2)
        g.tag(m['pin'],681,474,'连接销',gold,on(4.862))
        g.tag(m['rod'],1534,541,'推杆',gold,on(5.889))
        x,y=m['rod']
        a=on(6.144);g.arrow((x-32,y-86),(x+173,y-86),gold,a)
    elif n=='lever':
        pin=m['pin'];hinge=m['hinge'];pad=m['pad']
        a=on(.12);b=on(1.342)
        for p in (pin,hinge,pad):g.point(p,gold,15,a)
        g.dash(hinge,[332,hinge[1]],silver,a*.8)
        g.dash(pad,[332,pad[1]],silver,a*.8)
        g.measure(353,hinge[1],pad[1],'4 L',gold,a)
        g.dash(pin,[420,pin[1]],silver,b*.83)
        g.measure(479,hinge[1],pin[1],'L',aqua,b,-1)
        g.text(1364,280,'力臂比',39,silver,style='m',a=on(.754))
        g.text(1365,381,'4  :  1',94,white,style='Bold',a=on(1.76))
        g.line([(1364,468),(1752,468)],mute,2,on(2.38))
        a=on(4.043,9.668)
        g.text(1365,564,'脚力',40,silver,a=a)
        g.text(1755,559,'100 N',59,gold,'r','Bold',a)
        g.arrow((pad[0]-282,pad[1]),(pad[0]-49,pad[1]),gold,a)
        b=on(6.517,9.67)
        g.text(1365,685,'推杆力',40,silver,a=b)
        g.text(1755,680,'400 N',61,aqua,'r','ExtraBold',b)
        g.arrow([780,pin[1]],[1054,pin[1]],aqua,b,13,33)
        a=on(9.47)
        g.text(1365,562,'踩下去的距离',40,silver,a=a)
        g.text(1365,677,'约为推杆的 4 倍',47,gold,a=a)
        for k,c in [('stop0',gold),('pinstop0',aqua)]:
            org=m[k];p=pad if k=='stop0' else pin
            yy=org[1]+(75 if k=='stop0' else 66)
            g.dash(org,(org[0],yy+9),c,a)
            g.line([(org[0],yy),(p[0],yy)],c,5,a)
            g.circle((p[0],yy),7.5,c,a)
    elif n=='boost':
        g.tag(m['in'],245,631,'输入推杆',gold,on(.296,3.416))
        g.tag(m['membrane'],1144,163,'膜片',gold,on(2.376,11.95))
        g.tag(m['air'],441,326,'空气进入',gold,on(3.472,6.484))
        g.tag(m['air'],441,326,'气压较高',gold,on(6.481))
        g.tag(m['vac'],1475,326,'保持低压',aqua,on(6.033))
        a=on(3.829,6.681)
        for j in (-1,0,1):
            y=m['air'][1]+260+38*j
            x=m['air'][0]
            g.arrow([x-307+19*sin(5*t),y],[x-43,y],gold,a,6,19)
        a=on(8.019)
        y=m['out'][1]
        g.arrow((m['out'][0]-183,y+72),(m['out'][0]+84,y+72),gold,a,12,36)
        g.text(1511,y+147,'合力',41,gold,'c','b',a,1)
        for j in [-1,1]:
            x=m['membrane'][0];yy=m['air'][1]+(288 if j>0 else 48)
            g.arrow([x-175,yy],[x-48,yy],gold,a,8,25)
    elif n=='master':
        g.tag(m['reservoir'],1236,259,'储液罐',aqua,on(.197,3.714))
        g.tag(m['piston'],416,431,'主缸活塞',gold,on(.683,6.898))
        x,y=m['input']
        g.arrow((x-183,y+77),(x+69,y+77),gold,on(.513,5.632),10,32)
        g.tag(m['hole'],1271,391,'补偿孔',aqua,on(3.186,6.748))
        g.point(m['hole'],aqua,28,on(3.316,5.836))
        g.tag(m['water'],1491,416,'制动液',aqua,on(6.479,10.043))
        x,y=m['outlet']
        a=on(5.578,9.835)
        g.arrow((x-50,y+79),(x+151,y+79),aqua,a)
        g.text(x+49,y+161,'压力升高',39,aqua,'c','b',a,2)
        a=on(9.408)
        pts=[m['outlet']]+[m['t%d'%j] for j in range(24)]
        g.pulse(pts,(t-9.533)*.691,a)
        g.tag(m['outlet'],805,764,'制动管路',aqua,on(10.747))
        g.tag(m['caliper'],1526,215,'刹车卡钳',hot,on(11.494))
        g.tag(m['master'],337,742,'制动主缸',aqua,on(11.406))
    elif n=='clamp' or (n=='return' and t>=3.44):
        back=n=='return'
        a=on(.303,2.877) if not back else 0
        g.tag(m['bridge-1'],376,269,'固定卡钳',hot,a)
        g.tag(m['rot'],1328,803,'刹车盘',silver,on(.691,4.637) if not back else on(3.6))
        g.tag(m['feed'],1401,221,'制动液',aqua,on(1.767,4.678) if not back else 0)
        g.tag(m['pist-1'],384,699,'活塞',aqua,on(2.296,4.713) if not back else 0)
        g.tag(m['lip-1'],445,787,'刹车片',gold,on(4.548) if not back else on(3.64))
        if not back:g.tag(m['lip1'],1463,785,'刹车片',gold,on(4.548))
        for k in (-1,1):
            x,y=m['oil'+str(k)]
            a=on(2.497,6.992) if not back else on(3.893,6.467)
            p=(x+k*57,y);q=(x-k*127,y)
            if back:p,q=q,p
            g.arrow(p,q,aqua if not back else gold,a,10,32)
        if back:g.text(1509,528,'解除夹紧',39,gold,'l','b',on(4.621),2)
    elif n=='friction':
        g.tag(m['disk'],419,279,'刹车盘',aqua,on(0,1.999))
        if 2.887<t<8.08:
            g.tag(m['tire'],456,324,'轮胎',silver,on(3.12,7.996))
            a=on(4.098,7.864)
            g.arrow((1352,299),(1643,299),silver,a,7,24)
            g.text(1494,241,'行驶方向',36,silver,'c','m',a)
            x,y=m['ground'];y-=7
            g.circle([x,y],11,gold,a)
            g.arrow([x-8,y],[x-427,y],gold,a,12,37)
            g.text(x-468,y-5,'地面对轮胎的摩擦力',40,gold,'r','b',a,2)
        if t>=8.08:
            a=on(8.113)
            g.text(174,448,'动能',90,white,a=a)
            g.arrow([398,448],[534,448],hot,a,10,28)
            g.text(578,448,'热量',90,hot,a=on(8.813))
            g.text(182,587,'刹车盘和刹车片升温',40,silver,style='m',a=on(9.531))
    elif n=='return':
        g.tag(m['pad'],641,756,'踏板回位',gold,on(.266,3.366))
        g.tag(m['water'],1618,317,'液压下降',aqua,on(1.486,3.398))
        x,y=m['piston']
        a=on(1.041,3.38)
        g.arrow((x+76,y+141),(x-144,y+141),gold,a,9,26)
        g.text(x-29,y+206,'活塞回位',39,gold,'c','b',a)
    elif n=='end':
        for j,(x,key,s,col,when) in enumerate([(278,'hinge','杠杆放大脚力',gold,1.726),(659,'membrane','气压差助力',gold,3.104),(1048,'reservoir','液压传递',aqua,4.518),(1493,'caliper','摩擦制动',hot,5.937)]):
            a=on(.262+.136*j);b=on(when)
            c=col if b>.3 else mist
            g.text(x,254,s,43,c,'c','b',a,1)
            y=min(m[key][1]-68,330)
            g.line([(x,305),(x,y)],c,3,a)
            g.circle((x,y),6,c,a)
            if b>0:g.box(x-43*b,185,86*b,6,col,b)
        pts=[m['outlet']]+[m['t%d'%j] for j in range(24)]
        g.pulse(pts,(t-4.642)*.805,on(4.642,6.104))
    if not poster:
        tm=t+cuts[n]
        for a,b,s in captions:
            if a<=tm<b:
                op=ramp(tm,a,a+.084)*(1-ramp(tm,b-.068,b))
                g.text(960,974,s,49,white,'c','b',op,3)
                break
        if n!='start':
            g.box(93,1044,1734,4,mute,.284)
            g.box(93,1044,1734*(tm/T),4,aqua,.81)
    im=g.finish()
    if not poster:
        left=lengths[n]-t
        decay=(.29 if n=='start' else .14)
        if n=='end':decay=.726
        a=1-(1-ramp(t,0,.254 if n=='start' else .116))*(.32 if n!='start' else .79)
        a*=1-(1-ramp(left,0,decay))*(.32 if n!='end' else 1)
        if a<.999:im=Image.blend(Image.new('RGB',im.size,(3,9,14)),im,a)
    return im
def frame(path,poster=False):
    n,t,m=json.load(open(path+'.json'))
    return decorate(Image.open(path+'.jpg').convert('RGB'),n,t,m,poster)
if __name__=='__main__':
    out=Path('captioned');out.mkdir(exist_ok=True)
    for path in sorted(glob.glob('renders/sample*.jpg')):
        dest=out/Path(path).name
        im=frame(path[:-4])
        im.resize((1152,648),Image.Resampling.LANCZOS).save(dest,quality=94)
