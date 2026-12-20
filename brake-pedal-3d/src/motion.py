from brake import *
from pedal import *
from hydro import *
from timing import *
import time,os,json,sys
from pathlib import Path
def roadmodel():
    o=Model()
    o.box((0,-3.937,0),(29,.212,5.81),mat('26333e',0,.05),.084,.036)
    o.box((0,-3.835,2.38),(29,.013,.047),alum,.003,.002)
    return o
def make_lines():
    o=Model();p=[(5.595,0,0)]
    for t in np.linspace(-pi/2,0,11):p.append((5.865+.39*cos(t),.39+.39*sin(t),0))
    for t in np.linspace(pi,pi/2,11):p.append((6.645+.39*cos(t),1.158+.39*sin(t),0))
    p.append((8.439,1.548,0))
    o.pipe(p,.112,water,n=18)
    for x,y in [(5.68,0),(7.65,1.548),(7.911,1.548)]:
        o.cyl((0,0,x),.177,.206,steel if x!=7.911 else brass,.029,tr(0,y)@hx,8)
    return o,p
def rot(t,speed,begin,end):
    u=min(max(0,t-begin),end-begin)
    return -speed*(min(t,begin)+u-u*u/(end-begin)*.5)
def scene_at(frame):
    now=frame/F
    n=[k for k,v in cuts.items() if now>=v][-1]
    t=round(now-cuts[n],5)
    return n,t
class Film:
    def __init__(self):
        self.e=Engine()
        self.d=make_disk();self.c=make_caliper();self.w=make_wheel()
        self.mount,self.arm,self.pad,self.rod,self.boot=pedal()
        self.shoe=shoe()
        self.a=make_master();self.b=make_booster()
        self.body,self.pads,self.oil,self.pipe=make_clamp()
        self.tube,self.pts=make_lines()
        self.road=roadmodel()
    def mark(self,key,p,m=I):self.marks[key]=self.e.project(p,m).tolist()
    def pedal(self,q,shoe=0,m=I,boot=True):
        e=self.e
        a,p,r,f=pedal_poses(q)
        for o,t in [(self.mount,I),(self.arm,a),(self.pad,p),(self.rod,r)]:o.draw(e,m@t)
        if boot:self.boot.draw(e,m@tr(0,1.02))
        if shoe>0:self.shoe.draw(e,m@tr(-2.85*(1-shoe),-2.97*(1-shoe))@f@rz((1-shoe)*.23))
        self.mark('hinge',(0,2.02,.805),m)
        self.mark('pad',(0,0,.17),m@p)
        self.mark('pad_edge',(.864,.29,.126),m@p)
        self.mark('pin',(0,0,.522),m@r)
        self.mark('rod',(1.885,0,.093),m@r)
        self.mark('arm',(0,-2.28,.202),m@a)
    def master(self,q,s,m=I,connected=True):
        e=self.e
        x=master(e,self.a,q,s,m)
        for k,p in {'piston':(x-.25,0,.648),'water':(1.313,.531,.079),'reservoir':(-.47,1.738,.42),'hole':(-.48,.734,.267),'outlet':(3.758,0,.114),'input':(-3.682+q*.672,0,0),'master':(-1.291,-.905,0)}.items():self.mark(k,p,m)
        if connected:
            self.tube.draw(e,m,s)
            for j,p in enumerate(self.pts):self.mark('t%d'%j,p,m)
    def booster(self,q,s,c,m=I):
        x=booster(self.e,self.b,s,q,c,m)
        for k,p in {'membrane':(x,1.669,1.079),'vac':((x+1.66)/2,1.005,-.132),'air':((x-1.68)/2,1.025,-.132),'out':(x+3.45,0,0),'in':(x-3.413,0,0),'boost':(.01,-2.13,.531)}.items():self.mark(k,p,m)
    def disc(self,angle,heat=0,m=I,ca=.43,wheel=None):
        self.d.draw(self.e,m@rz(angle),heat)
        self.c.draw(self.e,m@rz(ca),heat)
        self.mark('disk',(-1.749,.893,.224),m)
        self.mark('hub',(0,0,.638),m)
        self.mark('caliper',(2.135,0,.974),m@rz(ca))
        self.mark('tire',(-3.123,1.05,.943),m)
        self.mark('ground',(0,-3.815,.488),m)
        if wheel!=None:self.w.draw(self.e,m@tr(0,0,wheel)@rz(angle))
    def clamp(self,q,s,ang):
        e=self.e
        self.d.draw(e,hx@rz(ang))
        self.body.draw(e)
        self.pipe.draw(e,I,s)
        for k in [-1,1]:
            shift=.224+.256*(1-q)
            m=scale(k,1,1)
            self.pads.draw(e,m@tr(shift),.15*q)
            left=shift+1.044
            self.oil.draw(e,m@tr((left+2.167)*.5)@scale(2.167-left,1,1),s)
            self.mark('lip'+str(k),(shift+.133,1.786,.783),m)
            self.mark('oil'+str(k),(1.882,1.808,.208),m)
            self.mark('pist'+str(k),(shift+.791,1.802,.453),m)
            self.mark('bridge'+str(k),(1.667,2.742,.184),m)
        self.mark('rot',(0,.674,2.223))
        self.mark('feed',(0,3.331,.232))
    def linkage(self,q,s,end=False,ang=0):
        # Illustrated assembly with the master cylinder connected to one wheel
        self.pedal(q,m=tr(-5.622,-1.026),boot=True)
        self.booster(q,s,0,tr(-.422,.001)@scale(.839))
        m=tr(3.737,.003)@scale(.68)
        self.master(q,s,m,connected=end)
        if end:self.disc(ang,m=m@tr(10.261,-.154)@scale(1.384),ca=2.55)
    def render(self,n,t):
        e=self.e
        self.marks={}
        r=lambda a,b:ramp(t,a,b)
        u=t/lengths[n]
        if n=='start':
            e.begin((0,0,0),10.43+1.188*r(0,4.92),47-25*r(-.5,5.8),14-9*u,-6+5*u,1.59,(.207,.026))
            self.disc(rot(t,2.31,1.88,4.96),.16*r(2.27,4.03),ca=.539)
        elif n=='pedal':
            e.begin((.408,-.027,0),13.61+.51*r(1,4),-70+49*r(-.26,7.13),9-6*r(1,6.3),-2+2*r(.1,4.1),1.81,(.044,.004))
            q=r(3.64,7.692)
            self.pedal(q,r(1.867,3.515))
        elif n=='lever':
            e.begin((1.692,.053,0),13.773,-4-1.67*u,1,0,6.031)
            q=r(9.69,11.89)
            self.pedal(q)
            for k,move in enumerate((0,1)):
                a,p,rod,f=pedal_poses(move)
                self.mark('stop'+str(k),(0,0,.165),p)
                self.mark('pinstop'+str(k),(0,0,.52),rod)
        elif n=='boost':
            e.begin((0,.006,0),12.716+.56*r(4,11.89),-33+25*r(-.8,4.2)+17*r(4,12.7),10-7*r(.2,4.3),0,1.762)
            self.booster(.093*r(3.51,4.62)+.907*r(8.539,11.45),r(3.994,6.329),1-r(1.308,2.81))
        elif n=='master':
            a=r(1.42,4.467);b=r(8.867,12.678)
            e.begin((-.026-.018*a+4.571*b,.534+.128*a-.508*b,0),12.71-2.114*a+13.84*b,16-22*r(-.17,7.91)+21*b,10-7*a+4*b,0,1.717)
            q=.33*r(.61,3.38)+.67*r(3.54,6.418)
            s=r(4.218,6.934)
            self.master(q,s)
            self.disc(-1.71*t,m=tr(10.261,-.154)@scale(1.384),ca=2.55)
        elif n=='clamp':
            e.begin((0,1.779,0),11.684-.936*r(.2,5.86),-19+20*r(0,4.64)+6*r(4.64,7.62),15-11*r(0,5.1),0,1.88)
            self.clamp(r(3.31,5.62),r(2.321,3.819),rot(t,1.43,5.601,9.94))
        elif n=='friction':
            if t<8.08:
                a=r(.776,3.717)
                e.begin((0,-.012-.502*a,0),11.413+7.794*a,35-22*r(-.32,6.473),11-7*a,0,1.924,(.054,0))
                if t>1.55:self.road.draw(e,tr(0,-5.211*(1-r(1.55,3.536)),0))
                self.disc(rot(t,2.04,2.439,7.853),.047*r(2,7.3),ca=.532,wheel=None if t<1.399 else (1-r(1.399,3.511))*14.315)
            else:
                e.begin((0,0,0),10.879-1.433*r(8.01,11.45),-18-17*r(8.1,11.58),8+6*u,-4,1.52,(.16,.022))
                self.disc(rot(t-8.08,1.413,0,2.51),.92*r(8.079,10.424),ca=.519)
        elif n=='return':
            if t<3.44:
                e.begin((-.034,-.614,0),19.312-1.302*r(0,3.45),-12+9*r(-.425,3.8),7,0,1.84)
                self.linkage(1-r(.616,2.539),1-r(1.395,3.013))
            else:
                e.begin((0,1.712,0),10.63+.823*r(3.44,6.58),1-12*r(3.476,6.727),6,0,1.9)
                self.clamp(1-r(3.854,5.63),1-r(3.462,4.973),-.218)
        elif n=='end':
            e.begin((3.479,-.469,0),25.014+.731*r(0,8.72),-13+20*r(-.29,9.58),8-5*u,0,1.994,(0,-.009))
            self.linkage(r(1.88,3.824),r(3.273,5.381),True,rot(t,1.989,5.129,7.648))
        return e.end(),self.marks
def run():
    film=Film()
    out=Path('renders');out.mkdir(exist_ok=True)
    if sys.argv[1]=='demo':
        demo={'start':[1.68,4.8],'pedal':[1.17,4.8,7.9],'lever':[2,7.6,11.88],'boost':[1.15,4.7,7.33,11.1],'master':[2.04,4.58,7.81,10.48,12.745],'clamp':[1.384,3.837,6.204],'friction':[.821,1.897,2.67,3.21,5.536,10.422],'return':[1.221,5.458],'end':[2.581,6.942]}
        for j,(n,t) in enumerate([(n,t) for n,ts in demo.items() for t in ts]):
            im,mk=film.render(n,t)
            nm='sample%02d'%j
            im.save(out/(nm+'.jpg'),quality=96,subsampling=0)
            json.dump([n,t,mk],open(out/(nm+'.json'),'w'))
        return
    t0=time.time();ct=0
    for f in range(round(F*T)):
        n,t=scene_at(f)
        if 'all' not in sys.argv[1:] and n not in sys.argv[1:]:continue
        nm='%04d'%f
        if (out/(nm+'.json')).exists() and 'again' not in sys.argv:continue
        im,mk=film.render(n,t)
        im.save(out/(nm+'.jpg'),quality=96,subsampling=0)
        json.dump([n,t,mk],open(out/(nm+'.json'),'w'))
        ct+=1
        if ct%50==0:print(f,n,t,round(time.time()-t0,1),round(ct/(time.time()-t0),2),flush=True)
if __name__=='__main__':run()
