import math, numpy as np, moderngl as gl
from math import pi,cos,sin,sqrt,atan2,radians as rad
from functools import lru_cache
from PIL import Image
I=np.eye(4)
def tr(x=0,y=0,z=0):
    m=I.copy();m[:3,3]=[x,y,z];return m
def scale(x,y=None,z=None):return np.diag([x,y if y!=None else x,z if z!=None else x,1.])
def rx(a):
    c=cos(a);s=sin(a)
    return np.array([[1.,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1]])
def ry(a):
    c=cos(a);s=sin(a)
    return np.array([[c,0,s,0],[0,1.,0,0],[-s,0,c,0],[0,0,0,1]])
def rz(a):
    c=cos(a);s=sin(a)
    return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1.,0],[0,0,0,1]])
hx=ry(pi/2);hy=rx(-pi/2)
def unit(x):return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def smooth(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def rgb(c):return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def mat(c,metal=.15,gloss=.35,mode=0):return (*rgb(c),metal,gloss,mode)
def strip(a,b):
    a=np.array(a);b=np.array(b)
    return np.stack([a[:-1],a[1:],b[1:],a[:-1],b[1:],b[:-1]],1).reshape(-1,6)
def cap(v,n):
    a=np.array(v);b=np.column_stack([a,np.tile(n,(len(a),1))]);o=b.mean(0)
    return np.stack([b[:-1],b[1:],np.tile(o,(len(b)-1,1))],1).reshape(-1,6)
def transform(v,m):
    out=v.copy()
    out[:,:3]=v[:,:3]@m[:3,:3].T+m[:3,3]
    out[:,3:6]=unit(v[:,3:6]@np.linalg.inv(m[:3,:3]))
    return out
def lathe(profile,N=80,angles=(0,2*pi),closed=True,smooth=False):
    t=np.linspace(*angles,N+1);cs=np.cos(t);ss=np.sin(t);fs=[]
    def ring(p,n):
        r,z=p;q,w=n
        return np.column_stack([cs*r,ss*r,ss*0+z,cs*q,ss*q,ss*0+w])
    P=np.array(profile,float)
    if closed:P=np.vstack([P,P[0]])
    D=unit(np.diff(P,axis=0)[:,::-1]*[1,-1])
    for i,(a,b,d) in enumerate(zip(P,P[1:],D)):
        n1=n2=d
        if smooth:
            if i>0 or closed:n1=unit(d+D[i-1])
            if i+1<len(D) or closed:n2=unit(d+D[(i+1)%len(D)])
        if N<=12:
            u=ring(a,d);v=ring(b,d)
            for j in range(N):
                h=(t[j]+t[j+1])*.5;tri=strip(u[j:j+2],v[j:j+2])
                tri[:,3:]=[cos(h)*d[0],sin(h)*d[0],d[1]];fs.append(tri)
        else:fs.append(strip(ring(a,n1),ring(b,n2)))
    if closed and angles[1]-angles[0]<2*pi-.0001:
        for h in angles:fs.append(cap([(r*cos(h),r*sin(h),z) for r,z in P],[-sin(h),cos(h),0]))
    return np.concatenate(fs)
def extrude(contours,z,bevel=0,n=3):
    # contour returns x,y,nx,ny
    b=min(z*.49,bevel)
    levels=[]
    for d in (-1,1):
        for a in np.linspace(pi/2,0,n+1)[::(-d)]:
            C=np.array(contours(b*(1-cos(a))))
            zz=d*(z/2-b+b*sin(a))
            levels.append(np.column_stack([C[:,:2],C[:,0]*0+zz,C[:,2:]*cos(a),C[:,0]*0+d*sin(a)]))
    return np.concatenate([cap(levels[0][:,:3],[0,0,-1]),cap(levels[-1][:,:3],[0,0,1])]+[strip(a,b) for a,b in zip(levels,levels[1:])])
@lru_cache(None)
def block(x,y,z,r=.04,b=.015):
    r=max(.00001,min(r,x*.5,y*.5));b=min(r,b)
    def contour(d):
        a=[]
        for i,(dx,dy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for t in np.linspace(i*pi/2,(i+1)*pi/2,6):
                a.append((dx*(x/2-r)+(r-d)*cos(t),dy*(y/2-r)+(r-d)*sin(t),cos(t),sin(t)))
        return a+[a[0]]
    return extrude(contour,z,b)
def tubular(points,r,n=12):
    p=np.asarray(points);t=unit(np.gradient(p,axis=0))
    na=unit(np.cross(t,np.eye(3)[np.argmin(abs(t[0]))]));last=na[0]
    for i in range(1,len(t)):
        last=last-t[i]*np.dot(last,t[i]);last/=np.linalg.norm(last);na[i]=last
    nb=np.cross(t,na)
    a=np.linspace(0,2*pi,n+1)
    N=na[:,None,:]*np.cos(a)[None,:,None]+nb[:,None,:]*np.sin(a)[None,:,None]
    V=np.concatenate([p[:,None,:]+r*N,N],2)
    return np.concatenate([strip(x,y) for x,y in zip(V,V[1:])])
class Model:
    def __init__(self):self.data=[]
    def add(self,v,m,c):
        a=transform(v,m);self.data.append(np.column_stack((a,np.broadcast_to(c,(len(a),6)))).astype('f4'))
    def box(self,p,d,c,r=.04,b=.015,m=I):self.add(block(*d,r,b),m@tr(*p),c)
    def cyl(self,p,r,d,c,b=.012,m=I,n=64,hole=0,angles=(0,2*pi)):
        b=min(b,.49*d,(r-hole)*.45);a=d/2
        P=[(hole,-a),(r-b,-a),(r,-a+b),(r,a-b),(r-b,a),(hole,a)]
        if hole>0:P=[(hole+b,-a)]+P[1:-1]+[(hole+b,a),(hole,a-b),(hole,-a+b)]
        if not b:P=[(hole,-a),(r,-a),(r,a),(hole,a)]
        self.add(lathe(P,n,angles,closed=(hole!=0 or angles[1]-angles[0]<6.28)),m@tr(*p),c)
    def profile(self,P,c,m=I,n=96,angles=(0,2*pi),**kw):self.add(lathe(P,n,angles,**kw),m,c)
    def pipe(self,points,r,c,m=I,n=12):self.add(tubular(points,r,n),m,c)
    def merge(self,o,m=I):
        self.data.append(transform(np.concatenate(o.data),m))
    def build(self,engine):
        self.vao=engine.ctx.vertex_array(engine.prog,[(engine.ctx.buffer(np.concatenate(self.data)),'3f 3f 3f 3f','p','n','base','opt')])
        self.data=[]
    def draw(self,e,m=I,energy=0):
        if not hasattr(self,'vao'):self.build(e)
        M=e.view@m
        e.prog['MV'].write(M.T.astype('f4').tobytes())
        e.prog['N'].write(np.linalg.inv(M[:3,:3]).astype('f4').tobytes())
        e.prog['energy'].value=float(energy)
        self.vao.render()
vert="""#version 330
uniform mat4 MV,P;
uniform mat3 N;
in vec3 p,n,base,opt;
out vec3 col,normal,vpos,local,option;
void main(){
 vec4 v=MV*vec4(p,1);gl_Position=P*v;vpos=v.xyz;local=p;
 normal=N*n;col=base;option=opt;
}
"""
frag="""#version 330
in vec3 col,normal,vpos,local,option;
uniform float energy;
out vec4 color;
float box(float x,float a,float b,float r){return smoothstep(a-r,a+r,x)*(1.-smoothstep(b-r,b+r,x));}
float rnd(vec2 v){vec3 p3=fract(vec3(v.xyx)*.1031); p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
void main(){
 vec3 V=normalize(-vpos),N=normalize(normal);
 if(dot(V,N)<0.) N=-N;
 vec3 R=reflect(-V,N);
 float fres=1.-max(dot(N,V),0.);fres*=fres;fres*=fres;
 float metal=option.x,g=option.y;int kind=int(option.z+.5);
 float soft=.035+.26*(1.-g);
 float key=max(dot(N,vec3(-.513,.722,.465)),0.);
 float fill=max(dot(N,vec3(.733,.50,.46)),0.);
 float sky=R.y+.29*R.x;
 vec3 blu=vec3(.72,.865,1.);
 vec3 warm=vec3(1.,.97,.91);
 vec3 env=vec3(.11,.137,.19)+blu*(.22+.22*R.y);
 env+=blu*.64*box(sky,-.76,-.46,soft);
 env+=warm*1.05*box(sky,.17,.64,soft);
 env+=blu*.58*box(sky,.74,1.3,soft);
 float side=R.x+.13*R.y;
 vec3 spec=warm*box(side,-.79,-.31,soft)*box(R.y,.08,.82,soft)*1.4;
 spec+=blu*box(side,.52,.70,soft*.65)*box(R.y,-.68,.58,soft);
 spec+=vec3(.92,.97,1.)*box(sky,.79,1.38,soft)*1.12;
 spec+=vec3(.52,.78,1.)*box(side,-1.5,-.89,soft)*box(R.y,-.45,.65,.1);
 vec3 cs=col;
 vec3 lit=cs*(vec3(.36,.41,.50)+key*.66*warm+fill*.31*blu+N.y*.19);
 lit=mix(lit,cs*env,metal*.85);
 lit+=spec*(.035+g*g*.34+metal*.22);
 lit+=blu*(.15+g*.29+metal*.14)*fres;
 if(kind==1){
   float r=length(local.xy);
   float an=atan(local.y,local.x);
   float streak=.48+.38*cos(2.*an+1.5)+.14*sin(5.*an-.1);
   float brushed=.034*sin(165.*r)+.012*sin(450.*r)+.024*sin(82.*r);
   lit=lit*.54+cs*(.12+streak*.61+brushed)+vec3(.035);
   if(energy>0.)lit+=vec3(1.,.185,.018)*energy*(.32+.15*cos(25.*r)+.36*smoothstep(1.1,2.3,r));
 }else if(kind==2){
    lit=mix(lit,cs*(.88+.15*N.y),.75)+vec3(.14,.25,.24)*energy;
 }else if(kind==3){
    lit=mix(lit,cs,.82)+energy*vec3(.09,.28,.28);
 }else if(kind==4){
    lit=mix(lit,cs,.75)+energy*vec3(.82,.355,.052);
 }else if(kind==5){
    lit=cs*(.78+.22*N.y)+vec3(.14,.15,.15)*fres;
 }else if(kind==6){
    lit=lit+vec3(.8,.17,.015)*energy;
 }
 lit+=(rnd(gl_FragCoord.xy)-.5)*.019;
 color=vec4(lit,1.);
}
"""
screen="""#version 330
out vec2 uv;
void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0,1.);uv=v;}
"""
post="""#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image,depth,bg;
uniform vec2 size;
uniform float strength;
float dif(vec2 v,float d,float r){
 float h=(d-texture(depth,v).x)*strength/r;
 return clamp(h,-1.,1.)*(1.-smoothstep(1.2,6.,abs(h)));
}
void main(){
 vec4 a=texture(image,uv);
 if(a.a<.01){color=texture(bg,uv);return;}
 float d=texture(depth,uv).x;
 float f=0.;
 vec2 q=vec2(.0036,0.);
 for(int i=0;i<10;++i){
   vec2 t=q*vec2(.5625,1.);
   float r=length(q);
   f+=max(0.,dif(uv+t,d,r)+dif(uv-t,d,r)-.052);
   q=mat2(.485,1.268,-1.268,.485)*q;
 }
 vec3 c=a.rgb*(1.-min(.65,.051*f));
 if(a.a<.998)c+=texture(bg,uv).rgb*(1.-a.a);color=vec4(c,1.);
}
"""
class Engine:
    def __init__(self,w=1920,h=1080):
        self.w=w;self.h=h;self.ctx=ctx=gl.create_standalone_context(backend='egl')
        self.prog=ctx.program(vertex_shader=vert,fragment_shader=frag)
        self.comp=ctx.program(vertex_shader=screen,fragment_shader=post)
        self.quad=ctx.vertex_array(self.comp,[])
        self.tex=ctx.texture((w,h),4);self.depth=ctx.depth_texture((w,h))
        self.depth.compare_func='';self.depth.repeat_x=self.depth.repeat_y=False
        self.resolved=ctx.framebuffer([self.tex],self.depth)
        self.main=ctx.simple_framebuffer((w,h),components=4,samples=4)
        self.final=ctx.simple_framebuffer((w,h),components=4)
        self.comp['image']=0;self.comp['depth']=1;self.comp['bg']=2
        y,x=np.mgrid[0:h,0:w].astype('f4');y/=h;x/=w
        fog=np.exp(-((x-.53)**2*4.8+(y-.61)**2*5.4))
        rim=np.exp(-((x-.76)**2*32+(y-.89)**2*6))
        rgb0=np.array([6.,11.,19.])+np.outer(fog,[22,33,40]).reshape(h,w,3)+np.outer(rim,[1,6,10]).reshape(h,w,3)
        v=(np.mod(x*1920-38+1,64)<1.5)&(np.mod(y*1080-28+1,64)<1.5)
        rgb0+=np.expand_dims(v*10+np.random.default_rng(18).normal(0,.96,(h,w)),2)
        self.bg=ctx.texture((w,h),3,data=rgb0.astype('u1').tobytes())
    def begin(self,focus,span,yaw=0,tilt=0,roll=0,dist=1.7,offset=(0,0)):
        # Horizontal span at the focal plane
        w,h=self.w,self.h
        self.dist=d=span*dist
        self.view=tr(0,0,-d)@rz(rad(roll))@rx(rad(tilt))@ry(rad(-yaw))@tr(*(-np.array(focus)))
        near=.3*d;far=2*d
        self.proj=P=np.array([[2*d/span,0,-offset[0]*2,0],[0,2*d/span*w/h,-offset[1]*2,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])
        self.prog['P'].write(P.T.astype('f4').tobytes())
        self.comp['strength'].value=(far-near)*d*d/(far*near*span)*w/h
        self.main.use();self.main.clear(0,0,0,0)
        self.ctx.enable(gl.DEPTH_TEST)
    def project(self,p,m=I):
        q=self.proj@self.view@m@np.array([*p,1])
        return np.array([960*(1+q[0]/q[3]),540*(1-q[1]/q[3])])
    def end(self):
        self.ctx.disable(gl.DEPTH_TEST)
        self.ctx.copy_framebuffer(self.resolved,self.main)
        self.final.use()
        self.tex.use(0);self.depth.use(1);self.bg.use(2)
        self.quad.render(vertices=3)
        return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=4),'raw','RGBX',0,-1)
