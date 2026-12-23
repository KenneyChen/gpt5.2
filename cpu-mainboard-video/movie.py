import time,sys,subprocess
import models as m
from typography import *
from pathlib import Path

def setup():
    g=Studio()
    top,under=m.chip()
    for name,geo in [('cpu',top),('pads',under),('socket',m.socket()),('board',m.board()),('pins',m.pins()),('cover',m.cover()),('lever',m.lever()),('bottom',m.microbase()),('upper',m.microtop()),('spring',m.spring())]:
        g.prepare(name,geo)
    for key,col in [('teal',m.mint),('yellow',m.amber),('pink',m.red),('blue',m.blue)]:
        g.prepare(key,m.cyl(0,0,0,1,1,col,0,16))
        g.prepare(key+'line',m.box(0,0,0,1,1,1,col))
        g.prepare(key+'dot',m.paint(circle(0,0,1,20),0,col))
    for j,(key,c) in enumerate([('yellow',m.amber),('teal',m.mint),('blue',m.blue)]):
        g.prepare(key+'dots',m.repeat(m.paint(circle(0,0,.04,12),.003,c),
                  [(x,y,0) for x,y,_ in m.grid if (0 if x<-.66 else 1 if x<.66 else 2)==j]))
    return g
def animate(g,i,u,frame):
    t=frame/24
    s=e(u)
    sec=(times[i+1]-times[i])/24
    marks=[]
    show=g.show
    def ring(pt,rad=1,c=gold,a=1):
        x,y=g.point(pt)
        marks.append(('ring','',c,x,y,rad*(1+.065*sin(t*6)),a))
    def tag(txt,x,y,c=mint,a=1):
        marks.append(('tag',txt,c,x,y,1,a))
    def arr(pt,angle=0,c=mint,sz=.8,a=1):
        x,y=g.point(pt)
        marks.append(('arr',angle,c,x,y,sz,a))
    def label(txt,x,y,c=mint,a=1):
        tag(txt,*g.point((x,y[0],y[1])),c,a)
    def chip(mat,bottom=True):
        show('cpu',mat)
        if bottom:show('pads',mat)
    def board(a,ang,span,target,z=7,plate=None,arm=None,pins=True,light=0,shift=0):
        g.cam(a,ang,span,target,(1,z,light,t),shift)
        show('board')
        show('socket')
        if pins: show('pins')
        if plate!=None:show('cover',T(0,2.54,1.04)@X(-plate)@T(0,-2.54,-1.04))
        if arm!=None:
            dx=.26*(e(arm,0,3)-e(arm,5,12))
            show('lever',T(dx,-2.54,1.06)@X(arm)@T(0,2.54,-1.06))
    def micro(span,az,el,start,comp=0,uneven=0,side=0,tar=(0,0,1.36),top=True):
        g.cam(az,el,span,tar,(-1,0,0,0))
        show('bottom')
        for k in range(-2,3):
            x=k*1.61
            height=1.90-.30*comp
            dh=[.015,.133,-.074,.085,-.062][k+2]*uneven
            h=min(start,1.9+dh)
            for y in [0]:
                spring_mtx=T(x,y,.58+dh)@S(1,1,(h-.58-dh)/1.32)@T(0,0,-.58)
                spring_mtx[0,2]=(1.9+dh-h)*.26
                spring_mtx[0,3]-=spring_mtx[0,2]*.58
                show('spring',spring_mtx)
        if top:show('upper',T(side,0,start))
    def dash(x,y,z0,z1,color='teal'):
        for a in np.arange(z0,z1,.216):
            show(color,T(x,y,a)@S(.013,.013,min(.127,z1-a)))
    if i==0:
        z=3.88-.54*s
        board(37-20*u,28+7*u,7.45-.92*s,(0,0,2.34),z,light=.54)
        chip(T(0,0,z))
        if u>.40:
            for sign in (-1,1):
                dash(sign*1.93,-1.93,z-(z-.88)*e(u,.40,.64),z)
        if u>.50:
            for p in [(-1.76,-1.76,z+.17),(-2.12,-2.12,.95)]:
                ring(p,.63,gold,e(u,.5,.65))
    elif i==1:
        a=180*e(u,.026,.49)
        g.cam(27-34*u,48+19*s,6.1-1.56*s,(0,0,.1))
        chip(R(3-12*s)@T(0,0,.2)@X(a)@T(0,0,-.2))
        tag('镀金焊盘',540,1352,gold,e(u,.50,.66))
    elif i==2:
        board(-8+37*s,56-25*s,6.1-4.38*e(u,.06,.84),(.75*s,-1.21*s,.64),light=e(u,.25,.66))
        tag('弹性金属触点',540,1346,gold,e(u,.3,.55))
    elif i==3:
        z=3.714-1.395*s
        micro(6.45-1.86*s,17-24*u,-11+7*u,z,tar=(.2,0,1.98))
        for x in (-1.61,0,1.61):
            dash(x+.26,0,1.88,z)
        tag('焊盘',751,647,gold)
        tag('弹片',321,1294,mint)
    elif i==4:
        board(27-32*s,50+31*s,11.3-3.09*s,(0,0,.53),9,0,0,True)
        tag('断电  /  防静电',540,1321,mint,1-e(u,.48,.55))
        tag('核对插槽型号与兼容性',540,1321,mint,e(u,.53,.59))
    elif i==5:
        if u<.51:
            a=86*e(u,.03,.21)
            plate=106*e(u,.20,.465)
            board(17-25*e(u,0,.5),54-20*e(u,0,.5),8.4,(0,0,.77+1.0*e(u,.1,.5)),8,plate,a)
            tag('松开锁杆',536,1340,mint,1-e(u,.15,.23))
            tag('抬起压盖',536,1340,mint,e(u,.2,.26))
        else:
            g.cam(-23+40*e(u,.51,1),26+12*e(u,.51,1),6.49,(0,0,.34))
            chip(T())
            for x in [-2,2]:ring((x,-.4,.12),.77,mint)
            tag('只捏两侧边缘',540,1310)
    elif i==6:
        g.cam(13-18*s,67+13*s,5.67-3.44*e(u,0,.58),(-1.57*e(u,0,.6),-1.49*e(u,0,.60),.31))
        chip(T())
        pt=(-1.756,-1.756,.17)
        ring(pt,.72+.92*e(u,0,.60),gold,e(u,.10,.33))
        tag('Pin 1',760,1228,gold,e(u,.49,.69))
    elif i==7:
        z=3.45-.49*s
        board(20-21*s,39-5*s,5.43-1.83*s,(-1.73,-1.87,2.04),z)
        chip(T(0,0,z))
        dash(-1.992,-1.992,.94,z,'yellow')
        for pt in [(-1.76,-1.76,z+.16),(-2.1,-2.1,.934)]:ring(pt,.87,gold)
    elif i==8:
        z=2.55-.91*s
        board(101-25*u,34+12*u,3.47-1.13*s,(1.938,.82,1.69-.32*s),z)
        chip(T(0,0,z))
        ring((1.95,.82,z+.1),1.12,gold)
        ring((2.01,.82,.98),1.0,mint,e(u,.29,.47))
        tag('缺口',786,720,gold)
        tag('凸块',294,1190,mint,e(u,.29,.47))
    elif i==9:
        z=1.85-.845*e(u,0,.30)+1.19*e(u,.49,.72)
        board(85-15*u,28+10*s,3.1+1.47*e(u,.47,.92),(1.91,.82,1.33),z)
        chip(T(0,0,z)@R(180*(1-e(u,.64,.93))))
        a=e(u,.15,.26)-e(u,.54,.66)
        ring((2.01,.82,1.04),1.21,red,a)
        tag('凸块挡住边缘',540,1312,red,a)
        arr((2.,.82,z+.52),180,mint,.68,e(u,.43,.53)-e(u,.61,.68))
        ring((1.95,.82,z+.09),.97,mint,e(u,.84,.95))
        tag('重新对准',540,1312,mint,e(u,.84,.95))
    elif i==10:
        z=lerp(3.47,.714,e(u,.026,.514))
        board(23-23*s,32+54*e(u,.31,.88),7.85-1.69*s,(0,0,2.14-1.33*e(u,.17,.58)),z,106,86,u<.49)
        chip(T(0,0,z),u<.51)
        for x in [-1.96,1.96]:
            dash(x,-1.96,.94,z)
            arr((x,-1.95,(z+.8)/2),0,mint,.66,1-e(u,.28,.43))
        for j,(x,y) in enumerate([(-1.89,-1.89),(1.89,-1.89),(1.89,1.89),(-1.89,1.89)]):
            ring((x,y,z+.16),.57,mint,e(u,.6+.07*j,.70+.07*j))
        tag('检查四角',540,1306,mint,e(u,.53,.7))
    elif i==11:
        z=2.404-.365*e(u,0,.39)
        micro(5.18-2.46*s,13-19*u,-6+3*s,z,side=.4*e(u,.24,.52),tar=(.254,0,1.94))
        arr((-.43-.28*sin(7*u),0,z+.60),-90,red,1.01,1-e(u,.39,.58))
        arr((.92+.28*sin(7*u),0,z+.60),90,red,1.01,1-e(u,.39,.58))
        ring((.26,0,1.89),1.06,red,e(u,.35,.56))
        tag('避免横向受力',540,1351,red)
    elif i==12:
        plate=106*(1-e(u,.025,.42))
        arm=86*(1-e(u,.479,.861))
        zoom=e(u,.41,.845)
        board(22-25*s,43+16*s,8.62-2.74*zoom,(1.61*zoom,.58*zoom,2.09-1.16*e(u,.05,.47)),.714,plate,arm,False)
        chip(T(0,0,.714),False)
        if u>.69:
            ring((2.93,1.82,1.23),1.04,mint,e(u,.69,.833))
        tag('锁杆扣入卡钩',540,1335,mint,e(u,.76,.896))
    elif i==13:
        board(28-32*s,64-31*s,6.41-3.45*s,(1.76*s,-.36*s,1.03),.714,0,0,False)
        chip(T(0,0,.714),False)
        for x in [-1.91,1.91]:
            arr((x,0,2.15+.16*sin(t*6)),0,gold,1.07,e(u,.02,.12)-(e(u,.20,.31) if x<0 else e(u,.64,.79)))
        ring((1.63,0,1.104),1.19,gold,e(u,.54,.74))
        tag('压盖受力处',540,1333,gold,e(u,.51,.66))
    elif i==14:
        comp=e(u,.272,.566)
        z=2.33-.43*e(u,.02,.272)-.30*comp
        micro(3.32-1.58*s,13-20*s,-7+6*s,z,comp,tar=(.177,0,1.79-.28*s))
        arr((.26,0,z+.55),0,gold,.75,1-e(u,.35,.49))
        arr((.26,-.23,1.13+.041*sin(9*t)),180,mint,.64,e(u,.54,.68))
        ring((.34,0,1.60),1.18,mint,e(u,.47,.67))
        tag('弹片回弹',540,1332,mint,e(u,.46,.59))
    elif i==15:
        comp=e(u,.338,.702)
        z=2.36-.76*comp
        micro(6.52-1.34*s,-8+10*u,-3,z,comp,1,tar=(.23,0,1.63))
        for k,dh in zip([-1,0,1],[.133,-.074,.085]):
            x=k*1.61+.269
            h=min(1.9+dh,z)
            ring((x+.35*(1.9+dh-h),0,h),.65,gold if comp<.88 else mint,e(u,.05,.21))
        tag('高度略有不同',540,1334,gold,1-e(u,.39,.56))
        tag('各自贴紧焊盘',540,1334,mint,e(u,.64,.77))
    elif i==16:
        mat=R(7-16*s)@X(180)
        g.cam(-11+20*u,51+25*s,5.81-.60*s,(0,0,-.1))
        chip(mat)
        for j,(key,st,col,txt) in enumerate([('yellow',.05,gold,'供电'),('teal',.26,mint,'接地'),('blue',.536,'#79baff','信号')]):
            if u<=st:continue
            vis=e(u,st,st+.21)
            show(key+'dots',mat@T(0,0,-.019*vis))
            tag(txt,283+252*j,1357,col,vis)
    elif i==17:
        if u<.49:
            z=3.0-.78*e(u,.03,.49)
            board(4+12*e(u,0,.49),43,6.46,(0,0,1.84),z)
            chip(T(0,0,z))
            dash(-1.974,-1.974,.942,z,'yellow')
            for p in [(-1.76,-1.76,z+.161),(-2.1,-2.1,.94)]:
                ring(p,.731,gold,1-e(u,.225,.376))
            for x in [-1.98,1.98]:
                ring((x,.82,z+.16),.65,mint,e(u,.2,.32))
        else:
            r=e(u,.49,.95)
            board(-14+30*r,69-29*r,6.39+2.09*r,(0,0,1.04),.714,0,0,False)
            chip(T(0,0,.714),False)
            tag('通电前，先装好散热器',540,1323,mint,e(u,.64,.77))
    fade=(.88+.12*e(u*sec,0,.24)) if i!=17 else 1-e(u,.93,1)
    g.finish(fade)
    draw(g,i,u,frame,marks,fade)
    if i==17 and u>.939:
        g.layer('out',lambda:Image.new('RGBA',(1080,1920),'#020710'),opacity=e(u,.94,1.))

def test(scene_indices,steps):
    g=setup()
    out=Image.new('RGB',(270*len(steps),480*len(scene_indices)))
    for row,i in enumerate(scene_indices):
        for k,p in enumerate(steps):
            animate(g,i,p,round(lerp(times[i],times[i+1],p)))
            out.paste(g.image().resize((270,480),Image.Resampling.LANCZOS),(270*k,row*480))
        g.clear()
    out.save(f'check{scene_indices[0]}.jpg',quality=94)
if __name__=='__main__':
    test(list(map(int,sys.argv[1:])),[.15,.44,.78,.97])
