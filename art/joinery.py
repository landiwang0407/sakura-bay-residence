"""工作室共用细部。正面为 +Z，家具底标高为零。"""
from house import *

def bow(x,y,z,w,m='velvet'):
    with at(x,y,z):
        for s in [-1,1]:
            def loop(a,t):
                r=.065+.16*sin(t*1.95)
                return (s*w*(.04+t*.41+.047*t*sin(a)),w*(.048*t*t+r*cos(a)+.021*sin(4*a)*sin(t*pi)),w*(.044*t+.12*sin(a)*(.4+.6*t)+.025*cos(5*a)*sin(pi*t)))
            surface(m,loop,arc(18),seq(7))
            tube(m,[loop(a,1) for a in arc(20)],.011*w,6)
            def tail(u,t):
                return (s*w*(.06+.22*t+.034*sin(6*t)+u*.086),-w*(.52*t-.068*t**6*abs(u)),w*(.028*sin(t*7)+.022*u*u+.035))
            surface(m,tail,seq(6,-1,1),seq(10))
        orb(m,0,0,.055*w,.19*w,.22*w,.22*w,14,.53)
        for k in [-1,1]:orb(m,k*.068*w,0,.076*w,.045*w,.222*w,.16*w,10,.59)

def lamp(x,y,z,s=.18):
    with at(x,y,z):
        line('gilt',(0,0,0),(0,0,s*1.6),.026)
        line('gilt',(0,0,s*1.6),(0,s*1.55,s*1.6),.02)
        orb('gilt',0,0,.024,.16,.25,.085)
        lathe('bulb',0,s*1.2,s*1.6,[(s,.0),(.65*s,s*1.42)],32,1,16)
        ring('gilt',0,s*1.2,s*1.6,s,.009)

def chandelier(x,z,ceiling,drop=1,n=6,r=.74):
    with at(x,ceiling,z):
        cyl('gilt',0,-.033,0,.165,.068)
        cyl('gilt',0,-drop/2,0,.022,drop)
        orb('gilt',0,-drop+.13,0,.21)
        for i in range(n):
            with at(a=pi2*i/n):
                h=-drop+.12*(i%2)
                tube('gilt',curve([(0,-drop+.13,0),(.21,-drop+.46,0),(r,h+.57,0),(r,h,0)]),.017)
                cyl('gilt',r,h,0,.081,.085,18,.044)
                orb('bulb',r,h-.158,0,.32,.36,.32,22)
        orb('bulb',0,-drop-.32,0,.4,.44,.4,24)
        cyl('gilt',0,-drop-.14,0,.054,.36)
def drape(x,y,z,w,h,action='',m='silk',tie=True):
    with at(x,y,z):
        line('gilt',(-w*.62,h,0),(w*.62,h,0),.024)
        for s in [-1,1]:
            with moving((action+('L' if s<0 else 'R')) if action else ''):
                for j,fabric in enumerate(([m,'lace'] if tie else [m])):
                    def cloth(u,t):
                        pinch=exp(-((t-.393)/.204)**2) if tie else 0
                        width=w*((.24+.07*t)*(1-.67*pinch)+j*.092)
                        return (s*(w*.591-u*width+.025*sin(22*t+u*6)),h*t+.033*cos(u*11*pi)*(1-t)**5,(.051*sin(u*12*pi)+.02*sin(31*u)+.027*cos(t*4))*(1-.47*pinch)-.092*j)
                    surface(fabric,cloth,seq(40),seq(19))
                    tube(fabric,[cloth(1,k) for k in seq(19)],.016)
                if tie:bow(w*.526*s,h*.39,.077,.43)
def frenchwindow(x,z,w,h=3.7,action='',cross=True):
    with at(x,0,z):
        k=h-.94
        for r,th in [(0,.065),(.099,.03)]:
            tube('mould',[(w/2+r,0,0)]+[((w/2+r)*cos(a),k+(.84+r)*sin(a),0) for a in seq(36,0,pi)]+[(-w/2-r,0,0)],th)
        box('mould',0,k,0,w,.09,.09)
        for a in seq(6,0,pi)[1:-1]:line('mould',(0,k,0),(w*.5*cos(a),k+.84*sin(a),0),.016)
        tube('mould',[(.51*cos(a),k+.35*sin(a),0) for a in seq(24,0,pi)],.021)
        if cross:
            for s in [-1,1]:
                box('mould',s*w*.27,k/2,0,.04,k,.042)
                for t in [1,2,3]:box('mould',s*w*.375,k*t/4,0,w*.25,.028,.038)
        drape(0,0,-.15,w,h+.09,action)

def rug(x,z,w,d,scallop=True):
    with at(x,.012,z):
        for layer,(size,m) in enumerate([(1,'flax'),(.974,'rugRose'),(.905,'rug')]):
            def edge(a,t):
                q=t*size*(1+(.032*cos(14*a) if scallop else 0))
                return (w/2*q*cos(a),layer*.006,d/2*q*sin(a))
            surface(m,edge,arc(154),seq(12,.0001,1))
            tube(m,[edge(a,1) for a in arc(154)],.018 if not layer else .011,6)

def books(x,y,z,n=3):
    for i in range(n):
        with at(x,y+i*.042+.021,z,R(-.19,.19)):
            w=R(.216,.31)
            box('ivory',0,0,0,w,.033,.174)
            m=['cocoa','paint','oak','tide'][i%4]
            for s in [-1,1]:box(m,0,s*.017,0,w+.01,.005,.186)
            box(m,0,0,.089,w,.037,.009)
            for s in [-1,1]:box('gilt',s*w*.39,0,.095,.007,.033,.004)
def bouquet(x,y,z,s=1,n=11,green=False):
    with at(x,y,z):
        lathe('ivory',0,0,0,[(.065*s,0),(.11*s,.022*s),(.145*s,.13*s),(.12*s,.218*s),(.072*s,.275*s),(.074*s,.29*s)],24,1,12)
        for i in range(n):
            with at(a=i*2.4):
                k=R(.16,.36)*s; h=R(.41,.64)*s
                tube('leaf',[(0,.21*s,0),(k*.15,.296*s,0),(k,h,0)],.006*s,5)
                def leaf(u,t):
                    return (k*(.1+1.3*t),s*(.316+.17*sin(t*2.3)-abs(u)*.04),s*u*.073*sin(t*pi))
                surface('pine' if i%2 else 'leaf',leaf,[-1,0,1],seq(6))
                if green:continue
                m=random.choice(['silk','snow','velvet','petal'])
                with at(k,h,0,r=R(-1,.25)):
                    for j in range(5):
                        with at(a=j*1.257):
                            orb(m,.028*s,0,0,.098*s,.072*s,.077*s,8)
                    orb('puff',0,.028*s,0,.041*s,n=7)
def cushion(x,y,z,w=.54,m='flax',r=0):
    with at(x,y,z,0,-.23,r):
        orb(m,0,0,0,w,w*.9,w*.34,20,.46)
        panel(m,0,0,0,w*.985,w*.889,.012,.095)
        for s in [-1,1]:
            for i in [-1,0,1]:
                tube(m,[(s*w*(.48-k*.18),w*i*.25+.014*sin(5*k),w*(.093+.07*k)) for k in seq(5)],.006,5)
def drawer(x,y,z,w,h,m='paint',handle='gilt'):
    box(m,x,y,z,w,h,.052,.013)
    panel('mould',x,y,z+.031,w-.09,h-.068,.009,.024)
    for k in ([-.32,.32] if w>.85 else [0]):
        orb(handle,x+k*w,y,z+.066,.058,n=10)
def perfume(x,y,z,i):
    with at(x,y,z):
        m=['glaze','crystal','mint','ivory','gilt'][i%5]
        h=.088+.033*(i%4)
        if i%2:orb(m,0,.062,0,.111,.107,.067,12,.62)
        else:cyl(m,0,h/2,0,.038,h,12,.034)
        cyl('gilt',0,.119 if i%2 else h+.026,0,.027,.043,10)
        if i%2:orb('crystal',0,.167,0,.071,.063,.054,10)
def bag(x,y,z,i):
    with at(x,y,z):
        m=['leather','ballet','wine','oat','ebony','mint'][i%6]
        w=.29+.03*(i%3);h=.21+.035*(i%4)
        if i%3==0:
            orb(m,0,h*.5,0,w,h,.146,16,.37)
            panel('gilt',0,h*.5,.076,w*.91,h*.81,.004,.03)
            box('gilt',0,h*.58,.084,.057,.026,.009,.004)
        elif i%3==1:
            orb(m,0,.117,0,w,.24,.14,16,.74)
            tube('gilt',[(w*.43*cos(a),.16-.077*sin(a),.07) for a in seq(12,0,pi)],.008)
        else:
            lathe(m,0,0,0,[(0,0),(w*.36,.01),(w*.56,h),(w*.515,h)],18,.46)
            for s in [-1,1]:box('bronze',s*.07,h*.56,.071,.012,h*.84,.008)
        for s in [-1,1]:
            tube('gilt' if i%2 else m,[(.088*cos(a),h*.83+.15*sin(a),s*.043) for a in seq(12,0,pi)],.009)
def mirror(x,y,z,w,h):
    with at(x,y,z):
        orb('mirror',0,0,0,w,h,.046,36)
        for k in [0,.043]:
            tube('gilt',[((w/2+k)*cos(a),(h/2+k)*sin(a),.012) for a in arc(48)],.018)
def sofa(x,z,w,m='flax',a=0):
    with at(x,0,z,a):
        box('walnut',0,.133,0,w-.26,.18,.73,.064)
        orb(m,0,.31,0,w,.43,1,24,.39)
        for i in [-1,1]:
            orb(m,i*w*.225,.51,.053,w*.466,.244,.84,22,.42)
            orb(m,i*(w/2-.118),.55,0,.299,.57,1,20,.64)
            cushion(i*(w/2-.54),.786,.01,.53,('silk' if m=='silk' else 'oat'),-.2*i)
        with at(0,.72,-.363,0,-.14):
            orb(m,0,0,0,w,.833,.315,26,.36)
def chair(x,z,a=0,m='flax'):
    with at(x,0,z,a):
        for s in [-1,1]:
            for t in [-1,1]:line('gilt',(s*.32,0,t*.31),(s*.26,.36,t*.24),.025)
        orb(m,0,.42,0,.91,.29,.86,22,.54)
        for i in range(7):
            b=i*pi/6
            with at(.379*cos(b),.63+.075*sin(b),-.352*sin(b),-b):
                orb(m,0,0,0,.19,.57+.27*sin(b),.32,16,.73)
        ring('gilt',0,.296,0,.36,.022)
