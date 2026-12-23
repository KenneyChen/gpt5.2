import numpy as np, mapbox_earcut as ear
from math import sin,cos,pi,radians,sqrt
from functools import lru_cache
V=lambda a:np.array(a,dtype='f')
def norm(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def T(x=0,y=0,z=0):
    m=np.eye(4,dtype='f')
    m[:3,3]=(x,y,z)
    return m
def S(x=1,y=1,z=1): return np.diag(V([x,y,z,1]))
def R(a,axis=2):
    a=radians(a)
    m=T()
    i,j=(axis+1)%3,(axis+2)%3
    m[i,i]=m[j,j]=cos(a)
    m[i,j]=-sin(a)
    m[j,i]=sin(a)
    return m
def X(a): return R(a,0)
def Y(a): return R(a,1)
def put(m,p): return p@m[:3,:3].T+m[:3,3]
def color(c): return [int(c[i:i+2],16)/255 for i in (0,2,4)]
def material(c,m=0): return tuple(color(c)+[m])
def rec(x,y,w,h,r=0,seg=4):
    if not r: return V([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)])
    a=np.linspace(-pi/2,0,seg+1)
    out=[]
    for j,(sx,sy) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
        out.extend(zip(x+(w/2-r)*sx+r*np.cos(a+j*pi/2),y+(h/2-r)*sy+r*np.sin(a+j*pi/2)))
    return V(out)
def circle(x,y,r,n=24):
    a=np.arange(n)*(2*pi/n)
    return V(np.c_[x+r*np.cos(a),y+r*np.sin(a)])
def tri(p,n,c):
    p=V(p).reshape(-1,3)
    return np.concatenate([p,np.broadcast_to(n,p.shape),np.broadcast_to(V(c),(len(p),4))],1)
def wall(p,q,c,outer=True,smooth=False,bevel=0):
    a,b=np.roll(p,-1,0),np.roll(q,-1,0)
    ns=norm(np.cross(a-p,q-p))*(1 if outer else -1)
    n=norm(ns+np.roll(ns,1,0)) if smooth else ns
    nn=np.roll(n,-1,0) if smooth else ns
    return tri(np.stack([p,a,q,a,b,q],1),np.stack([n,nn,n,nn,nn,n],1).reshape(-1,3),c)
def extrude(path,z,h,c,b=0,holes=[],smooth=False):
    rings=[path]+holes
    edges=[]
    faces=[]
    for k,xy in enumerate(rings):
        xy=V(xy)
        if np.cross(np.c_[xy,np.zeros(len(xy))],np.c_[np.roll(xy,-1,0),np.zeros(len(xy))])[:,2].sum()<0: xy=xy[::-1]
        top=xy
        if b:
            nx=norm((np.roll(xy,-1,0)-xy)[:,::-1]*V([-1,1]))
            adj=nx+np.roll(nx,1,0)
            top=xy+adj*(b*2/(adj**2).sum(1,keepdims=True))*(-1 if k else 1)
        def H(x,z0): return V(np.c_[x,np.full(len(x),z0)])
        faces.append(top)
        edges.append(wall(H(xy,z),H(xy,z+h-b),c,k==0,smooth))
        if b: edges.append(wall(H(xy,z+h-b),H(top,z+h),c,k==0,smooth))
    xy=np.concatenate(faces)
    idx=ear.triangulate_float32(xy,np.array([len(f) for f in faces],dtype=np.uint32).cumsum().astype('uint32'))
    edges.extend([tri(H(xy,z+h)[idx],[0,0,1],c),tri(H(xy,z)[idx],[0,0,-1],c)])
    return np.concatenate(edges)
def box(x,y,z,w,d,h,c,b=0,r=0):
    return extrude(rec(x,y,w,d,r),z,h,c,b)
def cyl(x,y,z,r,h,c,b=0,n=24):
    return extrude(circle(x,y,r,n),z,h,c,b,smooth=True)
def morph(m,p):
    out=p.copy()
    out[:,:3]=put(m,p[:,:3])
    out[:,3:6]=norm(p[:,3:6]@np.linalg.inv(m[:3,:3]))
    return out
def merge(*parts): return np.concatenate(parts)
def repeat(p,coords):
    coords=V(coords)
    out=np.tile(p,(len(coords),1,1))
    out[:,:,:3]+=coords[:,None,:]
    return out.reshape(-1,10)
def rod(p,q,r,c,n=16,b=0):
    z=norm(V(q)-V(p))
    x=norm(np.cross(z,V([0,0,1] if abs(z[2])<.95 else [0,1,0])))
    m=T(*p)
    m[:3,:3]=np.stack([x,np.cross(z,x),z],axis=1)
    return morph(m,cyl(0,0,0,r,np.linalg.norm(V(q)-V(p)),c,b,n))
def line(pts,r,c,n=12):
    return merge(*[rod(p,q,r,c,n) for p,q in zip(pts,pts[1:])])
def paint(xy,z,c):
    pts=V(xy)
    idx=ear.triangulate_float32(pts,np.array([len(pts)],dtype=np.uint32))
    return tri(np.c_[pts,np.full(len(pts),z)][idx],[0,0,1],c)
