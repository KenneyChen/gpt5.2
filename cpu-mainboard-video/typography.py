from stage import *
from speech import lines
import json
times,splits=json.load(open("timing.json"))
heads=[
 ('CPU 如何','对准主板？'),('翻到','处理器背面'),('主板上的','弹片'),('焊盘与弹片','一一对应'),
 ('安装前','先断电'),('打开','插槽压盖'),('找到','金色三角'),('对齐','两个标记'),('核对','侧边缺口'),
 ('方向错了','别硬压'),('保持水平','垂直轻放'),('别让芯片','横向滑动'),
 ('合上压盖','锁好压杆'),('压力','传到哪里？'),('弹片','为什么要弯？'),('微小高差','如何补偿？'),
 ('接通','电源与信号'),('定位','到接通')]
subheads=['上千个触点，怎样一次对齐？','LGA 处理器  ·  底面','LGA 插槽  ·  局部放大','LGA  /  触点阵列封装','核对型号与主板支持列表','只捏处理器边缘','Pin 1  /  一号触点','参照主板说明书','缺口与凸块相互配合','提起后重新对准','四角都应自然落座','插槽弹片容易受损','按主板说明操作','压盖与处理器的接触面','单个触点  ·  侧面剖视','独立形变  ·  放大示意','功能分区仅作示意','认方向  ·  对缺口  ·  稳接触']
groups=[0,4,6,10,12,14,18]
titles=['结构','准备','定位','落座','锁紧','接通']
mint='#58f4d5'
gold='#ffc760'
red='#ff816f'
white='#f6f9ff'
def e(t,a=0,b=1):
    v=max(0.,min(1.,(t-a)/(b-a)))
    return v*v*(3-2*v)
def lerp(a,b,u):return a+(b-a)*u
def header(i):
    im=Image.new('RGBA',(1080,339))
    d=ImageDraw.Draw(im)
    c=red if i in [9,11] else gold if i in [6,7,8] else mint
    a,b=heads[i]
    if len(a)+len(b)>8: size=83
    else: size=91
    f=font(size)
    gap=24 if i in (4,9,10,12,17) else 6
    width=d.textlength(a,font=f)+gap+d.textlength(b,font=f)
    x=540-width/2
    d.text((x,176),a,font=f,anchor='lm',fill=white)
    d.text((x+d.textlength(a,font=f)+gap,176),b,font=f,anchor='lm',fill=c)
    d.text((540,281),subheads[i],font=font(41,False),fill='#c4d8eb',anchor='mm')
    return im
def branding():
    im=Image.new('RGBA',(1080,80))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((79,21,117,59),6,outline=mint,width=3)
    d.rounded_rectangle((90,32,106,48),3,fill=mint)
    for i in [-11,0,11]:
        for s in [-1,1]:
            d.line((98+i,40+s*19,98+i,40+s*26),fill=mint,width=3)
            d.line((98+s*19,40+i,98+s*26,40+i),fill=mint,width=3)
    d.text((145,39),'硬件显微镜',font=font(32),fill=white,anchor='lm')
    d.text((1006,39),'LGA  /  结构示意',font=font(30,False),fill='#9cb9ca',anchor='rm')
    return im
def sub(s):
    s=s.rstrip('，。')
    im=Image.new('RGBA',(1080,166))
    d=ImageDraw.Draw(im)
    parts=[s]
    if len(s)>15:
        br=min(range(5,len(s)-3),key=lambda j:abs(j-len(s)/2)-(6 if s[j-1] in '，。' else 0)-(2 if s[j] in '要每来能再有与一' else 0))
        parts=[s[:br].rstrip('，。'),s[br:]]
    for k,h in enumerate(parts):
        d.text((540,80+(k-(len(parts)-1)*.5)*76),h,anchor='mm',fill=white,font=font(59),stroke_width=2,stroke_fill='#00101a')
    return im
def foot(j):
    im=Image.new('RGBA',(1080,120))
    d=ImageDraw.Draw(im)
    for k in range(6):
        x=86+k*153
        d.rounded_rectangle((x,20,x+142,26),radius=3,fill=mint if j>k else '#294351')
        d.text((x+71,73),titles[k],fill=mint if j==k else '#9ab1c4',anchor='mm',font=font(34,j==k))
    return im
def tag(s,c):
    f=font(38)
    w=int(f.getlength(s))+59
    im=Image.new('RGBA',(w,78))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,w-3,75),radius=15,fill='#041422f2',outline=c,width=2)
    d.text((w/2,36),s,fill=c,anchor='mm',font=f)
    return im
def ring(c):
    im=Image.new('RGBA',(148,148))
    d=ImageDraw.Draw(im)
    d.ellipse((7,7,141,141),outline=c,width=5)
    d.ellipse((0,0,147,147),outline=c+'65',width=2)
    return im
def arrow(c,a):
    im=Image.new('RGBA',(96,198))
    d=ImageDraw.Draw(im)
    d.polygon([(41,7),(55,7),(55,138),(88,138),(48,191),(8,138),(41,138)],fill=c,outline='#06172c',width=3)
    return im.rotate(a,expand=True,resample=Image.Resampling.BICUBIC)
def draw(g,i,u,frame,marks,fade):
    j=max(k for k,b in enumerate(groups) if i>=b)
    g.layer('brand',branding,y=121)
    g.layer(('h',i),lambda:header(i),y=292+19*(1-fade),opacity=fade)
    g.layer(('f',j),lambda:foot(j),y=1752)
    g.layer('bar',lambda:Image.new('RGBA',(142,6),mint),x=157+153*j,y=1715,scale=1.,opacity=0)
    a=(frame-times[groups[j]])/(times[groups[j+1]]-times[groups[j]])
    g.layer(('bar',round(a*142)),lambda:Image.new('RGBA',(max(1,round(a*142)),6),mint),x=86+71*a,y=1715)
    z=frame-times[i]
    part=int(z>=splits[i])
    s=lines[i].split('|')[part]
    g.layer(('sub',s),lambda:sub(s),y=1521,opacity=fade)
    for kind,val,col,x,y,scale,op in marks:
        if kind=='tag': gen=lambda:tag(val,col)
        elif kind=='ring':gen=lambda:ring(col)
        elif kind=='arr':gen=lambda:arrow(col,val)
        g.layer((kind,val,col),gen,x,y,min(1.,op*fade),scale)
