"""以米建模。Y 向上，Z 正方向朝泳池。每块家具保留独立的对象名。"""
from math import *
from contextlib import contextmanager
from collections import defaultdict
from pathlib import Path
from functools import lru_cache
import json, random
import numpy as np

random.seed(1212)
R = random.uniform
H = 4.25
pi2 = 2*pi
data = defaultdict(list)
area, label, action = 'shell', 'Structure', ''
basis, origin = np.eye(3), np.zeros(3)
def zone(name):
    global area
    area = name
def item(name):
    global label
    label = name
@contextmanager
def moving(name):
    global action
    prev, action = action, name
    yield
    action = prev
@contextmanager
def at(x=0,y=0,z=0,a=0,p=0,r=0):
    global basis, origin
    old = basis,origin
    origin = basis @ [x,y,z]+origin
    if a: basis = basis @ [[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]]
    if p: basis = basis @ [[1,0,0],[0,cos(p),-sin(p)],[0,sin(p),cos(p)]]
    if r: basis = basis @ [[cos(r),-sin(r),0],[sin(r),cos(r),0],[0,0,1]]
    yield
    basis,origin = old

@lru_cache(None)
def indices(n,m):
    k = np.arange(n*m,dtype=np.int32).reshape(n,m)[:-1,:-1].reshape(-1,1)
    return (k+np.array([0,1,m+1,0,m+1,m],dtype=np.int32)).reshape(-1,3)
def norm(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def grid(mat,pts,uv=None,nor=None,flip=False):
    v = np.asarray(pts,dtype=float)
    n,m,_=v.shape
    if nor is None:
        du=np.diff(v,axis=1); dv=np.diff(v,axis=0)
        du=np.concatenate([du[:,:1],du[:,:-1]+du[:,1:],du[:,-1:]],1)
        dv=np.concatenate([dv[:1],dv[:-1]+dv[1:],dv[-1:]],0)
        nor=norm(np.cross(du,dv))
    if uv is None:
        u=np.linalg.norm(np.diff(v,axis=1),axis=-1).mean(0).cumsum()
        w=np.linalg.norm(np.diff(v,axis=0),axis=-1).mean(1).cumsum()
        uv=np.stack(np.meshgrid(np.r_[0,u],np.r_[0,w]),axis=2)
    tri=indices(n,m)
    if flip: tri,nor=tri[:,::-1],-nor
    out=np.column_stack((v.reshape(-1,3)@basis.T+origin,nor.reshape(-1,3)@basis.T,np.asarray(uv).reshape(-1,2)))
    data[(area,label,action,mat)].append((out.astype('f'),tri))
def surface(mat,fn,u,v,flip=False):
    grid(mat,[[fn(i,j) for i in u] for j in v],flip=flip)
def seq(n,start=0,end=1):
    return [start+(end-start)*i/n for i in range(n+1)]
def arc(n=32):return seq(n,0,pi2)
def box(mat,x,y,z,w,h,d,b=0,step=0):
    dims=np.array([w,h,d])*.5
    b=min(b,dims.min()*.98)
    def samples(v):
        if step: t=np.linspace(-v+b,v-b,max(2,ceil((2*v-2*b)/step)+1))
        else: t=[-v+b,v-b]
        return np.array([-v,*t,v] if b else t)
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3
        u,v=np.meshgrid(samples(dims[i]),samples(dims[j]))
        for s in [-1,1]:
            pos=np.empty((*u.shape,3))
            pos[:,:,i],pos[:,:,j],pos[:,:,k]=u,v,dims[k]*s
            if b:
                core=pos.clip(-dims+b,dims-b)
                no=norm(pos-core)
                pos=core+b*no
            else:
                no=np.zeros_like(pos);no[:,:,k]=s
            uv=pos[:,:,[i,j]] if k!=1 else pos[:,:,[j,i]]
            if k==0: uv=uv[:,:,::-1]
            grid(mat,pos+[x,y,z],uv,no*s,flip=s<0)
def lathe(mat,x,y,z,profile,n=24,scale=1,flute=0):
    a=np.linspace(0,pi2,n+1)
    t=np.array(profile)
    rad=np.maximum(t[:,0,None],.00012)
    if flute: rad=rad*(1+.035*np.cos(a*flute))
    v=np.empty((len(t),len(a),3))
    v[:,:,0]=rad*np.cos(a)+x;v[:,:,1]=t[:,1,None]+y;v[:,:,2]=rad*np.sin(a)*scale+z
    # Normals for a bottom-to-top section
    dr,dy=np.gradient(t,axis=0).T
    no=norm(np.stack([np.outer(dy,np.cos(a)),-np.outer(dr,np.ones_like(a)),np.outer(dy,np.sin(a))/scale],2))
    grid(mat,v,nor=-no if not flute else None,flip=True)
def cyl(mat,x,y,z,r,h,n=24,rt=None,scale=1):
    if rt is None:rt=r
    lathe(mat,x,y,z,[(0,-h/2),(r*.97,-h/2),(r,-h*.47),(rt,h*.47),(rt*.97,h/2),(0,h/2)],n,scale)
def spow(x,e):return copysign(abs(x)**e,x)
def orb(mat,x,y,z,w,h=None,d=None,n=16,e=1):
    h=h if h!=None else w; d=d if d!=None else w
    t=np.linspace(-pi/2+.002,pi/2-.002,max(n//2,5)+1)[:,None]
    a=np.linspace(0,pi2,n+1)[None,:]
    points=np.stack([np.cos(t)*np.cos(a),np.sin(t)+a*0,np.cos(t)*np.sin(a)],2)
    s=[w/2,h/2,d/2]
    g=np.sign(points)*abs(points)**e
    no=norm(np.sign(points)*abs(points)**(2-e)/s)
    grid(mat,g*s+[x,y,z],nor=-no,flip=True)
def tube(mat,points,rad,n=8):
    v=np.asarray(points,dtype=float)
    t=norm(np.gradient(v,axis=0))
    up=np.array([0,1,0]) if np.max(abs(t[:,1]))<.999 else np.array([0,0,1])
    a=norm(np.cross(t,up))
    if (np.sum(a[1:]*a[:-1],axis=1)<0).any():
        for k in range(1,len(a)):
            a[k]=norm(np.cross(t[k],np.cross(a[k-1],t[k])))
    b=np.cross(t,a)
    theta=np.linspace(0,pi2,n+1)[None,:,None]
    no=a[:,None]*np.cos(theta)+b[:,None]*np.sin(theta)
    v=v[:,None]+no*np.asarray(rad).reshape(-1,1,1)
    grid(mat,v,nor=no)
def line(mat,a,b,r,n=8):
    tube(mat,[a,b],r,n)
def ring(mat,x,y,z,r,th,scale=1,n=36):
    tube(mat,[(x+r*cos(a),y,z+r*scale*sin(a)) for a in arc(n)],th,6)
def curve(points,n=16):
    return [tuple(sum(comb(len(points)-1,i)*(1-t)**(len(points)-1-i)*t**i*k for i,k in enumerate(v)) for v in zip(*points)) for t in seq(n)]
def panel(mat,x,y,z,w,h,b=.015,c=.04):
    pts=[]
    for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        pts.extend([(x+u*(w/2-c)+c*cos(a),y+v*(h/2-c)+c*sin(a),z) for a in seq(4,i*pi/2,(i+1)*pi/2)])
    tube(mat,pts+[pts[0]],b,8)
def save():
    info=[];v0=t0=0
    with open('work/v.bin','wb') as f,open('work/f.bin','wb') as g:
        for (region,title,anim,mat),parts in data.items():
            vs=[];ts=[];count=0
            for vert,tri in parts:
                vs.append(vert);ts.append(tri+count)
                count+=len(vert)
            v=np.vstack(vs);t=np.vstack(ts)
            assert np.isfinite(v).all(),title
            v.tofile(f);t.tofile(g)
            info.append(dict(zone=region,title=title,anim=anim,mat=mat,v=v0,n=len(v),t=t0,f=len(t)))
            v0+=len(v);t0+=len(t)
    Path('work/scene.json').write_text(json.dumps(info,indent=1))
    print(len(info),'parts,',v0,'vertices,',t0,'triangles')
