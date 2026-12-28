"""Periodic surface signals. UVs are in metres, scaled on import."""
import numpy as np
from PIL import Image
from pathlib import Path
rng=np.random.default_rng(617)
N=512
y,x=np.mgrid[:N,:N]/N
tau=2*np.pi
def noise(u,v=None):
    if v is None:v=u
    a=rng.normal(0,1,(v,u))
    i,j=(x*u).astype(int)%u,(y*v).astype(int)%v
    s,t=x*u-i,y*v-j
    s,t=s*s*(3-2*s),t*t*(3-2*t)
    return ((1-t)*((1-s)*a[j,i]+s*a[j,(i+1)%u])+t*((1-s)*a[(j+1)%v,i]+s*a[(j+1)%v,(i+1)%u]))
def store(key,v,ratio=(1,1,1),alpha=None):
    a=np.clip(v[:,:,None]*ratio,0,255).astype(np.uint8)
    if alpha is not None:a=np.dstack([a,alpha.astype(np.uint8)])
    Image.fromarray(a).save(Path('public/estate')/(key+'.webp'),quality=86)
dust=rng.normal(size=x.shape)
m=sum(noise(2**k)/1.67**k for k in range(1,9))
phase=(x*2+y+m*.64+noise(32)*.035+noise(96)*.012)
vein=abs(np.sin(phase*tau))
rock=245+6*m-19*np.exp(-vein*9)-33*np.exp(-vein*65)+dust*1.2
store('marble',rock,(1,.99,.99));store('stone',243+noise(7)*5+dust*5+noise(90)*3)
store('floor',rock-(np.minimum(x%0.5,y%0.5)<.003)*48)
store('stucco',248+noise(128)*4+dust*4)
warp=noise(5,3)*.9
grain=228+8*noise(3,34)+7*noise(8,130)+3*dust+6*np.sin(tau*(y*67+warp))
store('wood',grain,(1,.98,.95))
planks=grain.copy()
for j in range(10):
    col=(x*2+[0,.66,.33][j%3])
    for i in range(3):
        test=((y*10).astype(int)==j)&(col.astype(int)==i)
        planks[test]+=rng.uniform(-14,13)
    planks[(y*10%1<.016)|((col%1<.003)&((y*10).astype(int)==j))]-=43
store('parquet',planks,(1,.98,.94))
store('rug',227+dust*20+noise(120)*11+noise(7)*7)
store('cloth',238+dust*9+7*np.cos(x*128*tau)*np.sin(y*118*tau)+noise(28)*3)
store('stripe',239+dust*6,np.where((x%0.25<.125)[:,:,None],np.array([1,.68,.69]),np.ones(3)))
s=np.sin(tau*4*x)*np.sin(tau*4*y)
store('lace',247+5*dust,alpha=np.where((abs(s)>.64)|(np.abs(np.cos(8*tau*x)-np.cos(8*tau*y))<.3),240,65))
