from geo import *
from PIL import Image, ImageDraw, ImageFont
import moderngl as gl, os
W=int(os.getenv('WIDTH','1080'))
H=W*16//9
MS=int(os.getenv('AA','4'))
def font(s,b=True,en=False):
    if en: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',s,index=2)
def stamp():
    im=Image.new('L',(1024,1024))
    d=ImageDraw.Draw(im)
    d.text((512,437),'CPU',255,font=font(188,1,1),anchor='mm')
    d.text((512,586),'L G A    /    P R O C E S S O R',248,font=font(28,True,True),anchor='mm')
    d.line((296,656,728,656),195,width=3)
    d.text((512,715),'S O C K E T    S E R I E S',208,font=font(23,False,True),anchor='mm')
    for a in range(15):
        for b in range(15):
            if a in (0,14) or b==14 or ((a*7+b*5)%11)%2:
                d.rectangle((109+a*7,771+b*7,115+a*7,777+b*7),225)
    return im
vert="""
#version 330
uniform mat4 vp,model;
in vec3 pos,nor;
in vec4 mat;
out vec3 w,n,p;
flat out vec4 al;
void main(){
   p=pos; w=(model*vec4(pos,1)).xyz;
   n=mat3(model)*nor; al=mat;
   gl_Position=vp*vec4(w,1);
}
"""
frag="""
#version 330
in vec3 w,n,p;
flat in vec4 al;
uniform vec3 eye,focus;
uniform sampler2D etch;
uniform vec4 options;
uniform vec3 illum;
out vec4 C;
float sat(float x){return clamp(x,0,1);}
void main(){
   vec3 N=normalize(n);
   vec3 v=eye;
   vec3 r=reflect(-v,N);
   vec3 base=al.rgb;
   float metal=min(1.,al.a);
   vec3 L=normalize(vec3(-.56,-.56,.89));
   float soft=dot(N,L)*.41+.65;
   float fr=pow(1.-abs(dot(N,v)),3.);
   float u=dot(w,vec3(.152,.121,.19));
   float ray=r.x+.32*r.y+.28*r.z+.38*u;
   float glint=exp(-pow(abs(ray+.28)*5.9,2.))+.44*exp(-pow(abs(ray-.49)*14.,2.));
   glint+=.31*smoothstep(.6,.65,cos(ray*8.1+2.4));
   vec3 co=base*(.34+.65*soft+N.z*.09);
   co*=mix(1.,.69+.26*cos(ray*6.3)+.41*glint,metal);
   co+=mix(vec3(.034,.048,.052),base*.19+.21,metal)*glint;
   co+=vec3(.07,.23,.28)*max(0.,dot(N,normalize(vec3(-1,.6,.23))));
   co+=vec3(.16,.19,.24)*fr+vec3(.13,.15,.19)*max(0.,dot(N,normalize(vec3(1,.28,.27))))*metal;
   if(al.a>1.05 && al.a<1.2 && p.z>.557){
       float ink=texture(etch,vec2(p.x,-p.y)/3.06+.5).r;
       co=co*(.96+.027*sin(1380.*p.y))*(1.-.76*ink);
   }
   if(options.x>.5){
       float k=max(abs(w.x),abs(w.y));
       if(w.z<.08)co*=.48+.52*smoothstep(2.6,3.39,k);
       if(w.z<.74 && k<2.04)co*=.47+.53*smoothstep(.0,.75,2.1-k);
       if(w.z<.95 && w.z<options.y-.03)
            co*=1.-.86*sat(1.22-.31*options.y)*(1.-smoothstep(1.80,2.33+options.y*.17,k));
       if(w.z<.72 && k<2.03 && options.z>0. && al.r>.8){
            co=mix(co,illum,options.z*(.46+.5*cos(12.*(w.x+.65*w.y)-options.w*10.)));
       }
       if(k>2.9) co*=.92-.59*smoothstep(3.,7.2,k);
   }
   if(options.x<-.5 && w.z<.36)co*=.6;
   co=mix(co,vec3(.8)+.2*(1.-exp(-5.*(co-.8))),step(vec3(.8),co));
   if(al.a>1.55)co=base;
   C=vec4(mix(co,illum,al.a>1.55?0.:0.),1.);
}
"""
quad="""
#version 330
out vec2 uv;
uniform vec4 rect;
void main(){
    uv=vec2(gl_VertexID%2,gl_VertexID/2);
    gl_Position=vec4((uv*rect.zw+rect.xy)*2.-1.,0.,1.);
}
"""
finish="""
#version 330
in vec2 uv;
out vec4 C;
uniform sampler2D pic;
uniform float fade;
void main(){
    vec4 s=texture(pic,uv);
    vec2 q=(uv-.5)*vec2(1.,1.778);
    float spot=clamp(1.13-length(q*vec2(.98,1.27)+vec2(-.1,.07)),0.,1.);
    vec3 bg=mix(vec3(.015,.038,.075),vec3(.061,.199,.253),spot*spot);
    float mask=smoothstep(.171,.324,uv.y)*(1.-smoothstep(.679,.843,uv.y));
    vec3 col=mix(bg,s.rgb,mask*s.a*fade);
    col*=1.-.34*smoothstep(.28,.815,length(q));
    C=vec4(col,1.);
}
"""
composite="""
#version 330
in vec2 uv;
out vec4 C;
uniform sampler2D pic;
uniform float alpha;
void main(){C=texture(pic,uv); C.a*=alpha;}
"""
class Studio:
    def __init__(self):
        ctx=self.ctx=gl.create_standalone_context(backend='egl')
        self.ob={}
        self.main=ctx.program(vertex_shader=vert,fragment_shader=frag)
        self.end=ctx.program(vertex_shader=quad,fragment_shader=finish)
        self.fg=ctx.program(vertex_shader=quad,fragment_shader=composite)
        self.vend=ctx.vertex_array(self.end,[])
        self.vfg=ctx.vertex_array(self.fg,[])
        self.t0=ctx.texture((1024,1024),1,stamp().tobytes())
        self.t0.build_mipmaps()
        self.t1=ctx.texture((W,H),4)
        self.tmp=ctx.framebuffer(self.t1)
        self.fbo=ctx.simple_framebuffer((W,H),components=4,samples=MS)
        self.final=ctx.simple_framebuffer((W,H),components=4)
        self.cache={}
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.end['rect'].value=(0,0,1,1)
        self.main['illum'].value=(.22,.97,.93)
    def prepare(self,name,data):
        buf=self.ctx.buffer(data.astype('f').tobytes())
        self.ob[name]=self.ctx.vertex_array(self.main,[(buf,'3f 3f 4f','pos','nor','mat')])
    def cam(self,a,e,span,target,opts=(0,100,0,0),shift=0):
        a,e=radians(a),radians(e)
        eye=V([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
        right=V([cos(a),sin(a),0])
        self.vp=vp=T()
        vp[0,:3]=right*2/span
        vp[1,:3]=np.cross(eye,right)*2*.5625/span
        vp[2,:3]=-eye/40
        vp[:3,3]= -vp[:3,:3]@V(target)
        vp[1,3]+=shift
        self.main['vp'].write(vp.T.copy())
        self.main['eye'].value=tuple(eye)
        self.main['options'].value=opts
        self.fbo.use()
        self.ctx.enable_only(gl.DEPTH_TEST)
        self.fbo.clear(0,0,0,0)
        self.ctx.scissor=(0,int(H*.16),W,int(H*.7))
        self.t0.use()
    def show(self,name,m=None):
        self.main['model'].write((T() if m is None else m).T.copy())
        self.ob[name].render()
    def point(self,p):
        a,b,_=put(self.vp,V(p))
        return (540+540*a,960-960*b)
    def finish(self,fade):
        self.ctx.scissor=None
        self.ctx.copy_framebuffer(self.tmp,self.fbo)
        self.final.use()
        self.ctx.enable_only(gl.NOTHING)
        self.t1.use()
        self.end['fade'].value=fade
        self.vend.render(gl.TRIANGLE_STRIP,vertices=4)
        self.ctx.enable_only(gl.BLEND)
    def layer(self,key,make,x=540,y=960,opacity=1.,scale=1.):
        if opacity<=.001:return
        if key not in self.cache:
            im=make()
            self.cache[key]=self.ctx.texture(im.size,4,im.tobytes())
        tex=self.cache[key]
        w,h=[v*scale for v in tex.size]
        self.fg['rect'].value=((x-w*.5)/1080,1-(y-h*.5)/1920,w/1080,-h/1920)
        self.fg['alpha'].value=opacity
        tex.use()
        self.vfg.render(gl.TRIANGLE_STRIP,vertices=4)
    def read(self): return self.final.read(components=4,alignment=1)
    def image(self):
        return Image.frombytes('RGBA',(W,H),self.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
    def clear(self):
        for tex in self.cache.values():tex.release()
        self.cache={}
