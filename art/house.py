from mesh import *

blocks=[]
def block(level,x,z,w,d,act=''):
    blocks.append([level,x,z,w,d,act])
def partition(level,x,z,w,d,mat='wall'):
    box(mat,x,level*H+2,z,w,4,d,0,.26)
    block(level,x,z,w,d)
def arch(x,y,z,width,height,cap,mat='mould',depth=.2,rise=.8):
    # 圆拱内缘到过梁顶的实体及两侧线脚
    for s in [-1,1]:
        t=z+s*depth/2
        surface(mat,lambda a,j:(x+width/2*cos(a),y+(height+rise*sin(a))*(1-j)+cap*j,t),seq(32,0,pi),[0,1],s==1)
        for dr,b in [(0,.048),(.078,.021)]:
            pts=[(x+width/2+dr,y,t)]+[(x+(width/2+dr)*cos(a),y+height+(rise+dr)*sin(a),t) for a in seq(36,0,pi)]+[(x-width/2-dr,y,t)]
            tube(mat,pts,b)
    surface(mat,lambda a,b:(x+width/2*cos(a),y+height+rise*sin(a),z+depth*b),seq(32,0,pi),[-.5,.5])
def wall(level,axis,c,a,b,mid,w,mat='wall'):
    for lo,hi in [(a,mid-w/2),(mid+w/2,b)]:
        if axis=='x':partition(level,c,(lo+hi)/2,.2,hi-lo,mat)
        else:partition(level,(lo+hi)/2,c,hi-lo,.2,mat)
    with at(c if axis=='x' else mid,level*H,mid if axis=='x' else c,pi/2 if axis=='x' else 0):
        arch(0,0,0,w,2.24,4,rise=min(.86,w*.42))
def glass(x,z,y,w,h,frame='ebony',anim='',pane='window'):
    with moving(anim):
        box(pane,x,y+h/2,z,w,h,.014)
        for s in [-1,1]:
            box(frame,x+s*w/2,y+h/2,z,.035,h,.055)
            box(frame,x,y+h/2+s*(h/2-.032),z,w,.06,.055)
        if anim:line('gilt',(x+w*.38,y+.82,z+.07),(x+w*.38,y+1.38,z+.07),.024)
def stair():
    item('Nautilus • 25 risers')
    with at(-2.4,0,1.65):
        amax=pi*1.5
        for i in range(25):
            turn=seq(4,i*amax/25,(i+1)*amax/25)
            h=(i+1)*H/25
            for y,mat in [(h,'stone'),(h-.205,'shell')]:
                surface(mat,lambda a,r:(r*cos(a),y,r*sin(a)),turn,[.95,2.5])
            surface('wall',lambda r,y:(r*cos(turn[0]),y,r*sin(turn[0])),[.95,2.5],[h-.205,h])
            line('gilt',(.98*cos(turn[0]),h, .98*sin(turn[0])),(2.46*cos(turn[0]),h,2.46*sin(turn[0])),.009)
        t=seq(112,0,amax)
        for r in [.95,2.5]:
            for rr in (r-.055,r+.055):
                surface('shell',lambda a,k:(rr*cos(a),a/amax*H+k,rr*sin(a)),t,[-.22,.04,.32,.68,1])
            for k in [-.22,1]:
                surface('shell',lambda a,rr:(rr*cos(a),a/amax*H+k,rr*sin(a)),t,[r-.055,r+.055])
            for a in [0,amax]:
                surface('shell',lambda q,k:(q*cos(a),a/amax*H+k,q*sin(a)),[r-.055,r+.055],[-.22,1])
            tube('oak',[(r*cos(a),a/amax*H+1.022,r*sin(a)) for a in t],.046,10)
            tube('strip',[((r+(.06 if r<1 else -.06))*cos(a),a/amax*H+.31,(r+(.06 if r<1 else -.06))*sin(a)) for a in t],.012,6)
        surface('shell',lambda a,r:(r*cos(a),a/amax*H-.21,r*sin(a)),t,[.95,2.5])
    box('stone',-1.44,H-.125,-.075,1.92,.25,1.55,0,.15)
    for x,z,w,d in [(-3.7,-.85,2.6,.04),(2.26,-.85,5.48,.04),(-1.44,.70,1.92,.04),(-.48,-.075,.04,1.55),(-5,3.58,.05,8.84)]:
        box('crystal',x,H+.5,z,w,1,d)
        box('oak',x,H+1,z,max(.075,w),.072,max(.075,d),.018)
        for s in [-1,1]:box('bronze',x+w*s*.48,H+.5,z+d*s*.48,.04,1,.04)
def edge(x,r=14.4):
    return 8.55+1.7*exp(-((x-9.2)/5)**2)+.9*exp(-((x+10)/4)**2)-(2.8-sqrt(max(0,2.8**2-max(0,abs(x)-r+2.8)**2)))
def canopy():
    item('Ribbon roof • rising east eave')
    t=seq(180,-pi/2,pi/2)
    def front(a):return 14.4*sin(a)
    def roof(a):return 8.23+.66*(.5+.5*tanh((front(a)-5)*.62))
    for h in [0,.37]:
        surface('shell',lambda a,v:(front(a),roof(a)+h,edge(front(a))*(1-v)-9*v),t,seq(16))
    surface('shell',lambda a,y:(front(a),roof(a)+y,edge(front(a))),t,[0,.37])
    surface('shell',lambda a,y:(front(a),roof(a)+y,-9),t,[0,.37])
    for x in [-14.4,14.4]:
        box('shell',x,roof(copysign(pi/2,x))+.184,(edge(x)-9)/2,.035,.37,edge(x)+9)
    tube('strip',[(front(a),roof(a)-.013,edge(front(a))-.33) for a in t],.028)
    box('shell',0,8.217,0,26,.07,16)
    # 封闭上扬屋檐与室内平顶之间的檐口
    for z in [-8,8]:
        surface('shell',lambda a,t:(front(a),8.207+(roof(a)-8.207)*t,z),[a for a in seq(160,-1.1245,1.1245)],[0,1])
    box('shell',12.977,8.53,0,.06,.65,16)
    # 玻璃栏板沿两侧波浪形悬挑阳台延伸，挑空正面不跨板
    for s in [-1,1]:
        def bx(a):return s*(4.98+9.42*sin(a))
        ts=seq(72,0,pi/2)
        for h in [H-.012,H-.37]:
            surface('shell',lambda a,v:(bx(a),h,edge(bx(a))*(1-v)+6*v),ts,[0,1])
        surface('shell',lambda a,y:(bx(a),y,edge(bx(a))),ts,[H-.37,H+.12])
        surface('window',lambda a,y:(bx(a),y,edge(bx(a))-.09),ts,[H+.12,H+1.03])
        for h,m,offset in [(H+1.03,'nickel',.09),(H-.37,'strip',.24)]:
            tube(m,[(bx(a),h,edge(bx(a))-offset) for a in ts],.025)
        for x in [s*4.98,s*14.4]:
            box('shell',x,H-.125,(edge(x)+6)/2,.055,.49,edge(x)-6)
            box('window',x,H+.55,(edge(x)+6)/2,.035,.96,edge(x)-6)
        # 与落地窗相切的斜撑
        for side in [-1,1]:
            surface('shell',lambda u,v:(s*(5.0+u**4*1.36+side*.16),u*3.94,8+v*(.32+.67*u)),seq(30),[0,1])
        for v in [0,1]:
            surface('shell',lambda u,j:(s*(5+u**4*1.36+j),u*3.94,8+v*(.32+.67*u)),seq(30),[-.16,.16])
def structure():
    zone('shell')
    item('Piano nobile')
    box('tile',0,-.13,0,26,.26,16,0,.225)
    for x,z,w,d in [(-9,0,8,16),(9,0,8,16),(0,-4.425,10,7.15)]:
        box('wall',x,H-.145,z,w,.21,d,0,.38)
        box('parquet',x,H-.02,z,w,.04,d,0,.19)
    canopy()
    item('Sea façade')
    for level in [0,1]:
        y=level*H
        for s in [-1,1]:
            with at(13*s,y,-1,pi/2*s):
                for i in range(8):
                    if s==1 and i<(3 if level else 2):
                        box('shell',-6.125+i*1.75,2,0,1.75,4,.18)
                    elif level==1 and s==1 and i==5:
                        with moving('casement'):
                            glass(-6.125+i*1.75,0,0,1.75,4,'mould','casement')
                    else:glass(-6.125+i*1.75,0,0,1.75,4)
            block(level,13*s,-1,.1,14)
            for j in range(8):
                a=(j+.5)*pi/16
                x=s*(11+2*cos(a)); z=6+2*sin(a)
                with at(x,y,z,s*(pi/2-a)):
                    box('window',0,2,0,.4,4,.014)
                    if j%4==0:box('ebony',-.198*s,2,0,.05,4,.06)
                block(level,x,z,.36,.35)
            for i in range(4):
                x=s*(5.75+i*1.5)
                act=''
                if s>0 and i==2:act='terrace' if not level else 'balcony'
                glass(x,8,y,1.5,4,'ebony',act)
                block(level,x,8,1.5,.1,act)
            box('shell',s*12,4.03+y,7,2,.28,2)
            block(level,s*3,8,4,.1)
        for x in [-4,-2,0,2,4]:
            glass(x,8,y,2,H if not level else 4,'ebony','salon' if not level and x==0 else '')
        if not level:block(0,0,8,2,.1,'salon')
        for s in [-1,1]:partition(level,7*s,-8,12,.2)
        glass(0,-8,y,2,4,'walnut','entry' if level==0 else '')
        block(level,0,-8,2,.1,'entry' if level==0 else '')
    item('Ground floor • arcades')
    wall(0,'x',5,-8,-4.5,-6.4,1.31)
    wall(0,'x',5,-4.5,8,-1.5,2.5)
    wall(0,'z',1.8,5,13,9,3.65,'blush')
    partition(0,9,-4.5,8,.2)
    wall(0,'x',-5,-8,0,-3.1,1.9)
    wall(0,'x',-5,0,8,4.85,2.25)
    wall(0,'z',0,-13,-5,-9,1.65)
    wall(0,'z',-5,-13,-5,-11.98,1.23)
    item('Suite • open enfilade')
    wall(1,'x',5,-8,8,-1.9,1.72)
    wall(1,'z',1,5,13,9.25,2.02,'blush')
    wall(1,'z',-4.5,5,13,7.1,1.65,'blush')
    wall(1,'x',-5,-8,0,-2.7,2)
    partition(1,-5,4,.2,8)
    wall(1,'z',0,-13,-5,-8.8,1.8)
    # west upper wing needs a route in front of the void, via the study only
    stair()
