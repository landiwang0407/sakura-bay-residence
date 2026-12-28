from house import *

def palm(x,z,h,lean):
    with at(x,0,z):
        item(f'Cocos {x:.1f}')
        t=seq(33)
        tube('walnut',[(lean*s**1.6,s*h,0) for s in t],[.134+.11*(1-s)**4+.018*(i%2) for i,s in enumerate(t)],11)
        with at(lean,h,0):
            for j in range(15):
                with at(a=j*2.4):
                    l=R(2.25,3.85)
                    up=2.2-j*.196
                    def point(t):
                        return (l*t,up*t+2.8*t*(1-t)-.56*t*t,.12*sin(pi*t))
                    tube('leaf',[point(s) for s in seq(9)],np.linspace(.046,.009,10),5)
                    m=random.choice(['leaf','palm','pine'])
                    # 狭长小叶逐对下垂，叶中脉和叶脊分别建模
                    for s in [-1,1]:
                        for i,t in enumerate(seq(16,.045,.95)):
                            w=(.13+.42*sin(pi*t)**.68)*R(.78,1.12)
                            a,b,c=point(t); a2,b2,c2=point(t+.071)
                            grid(m,[[(a,b,c),(a2,b2,c2)],[(a+.18,b+.08,c+s*w*.42),(a2+.12,b2+.04,c2+s*w*.42)],[(a+.4,b-w*.9,c+s*w),(a+.45,b-w*1.06,c+s*w)]])
            for i in range(5):orb('leaf',R(-.18,.18),-.16,R(-.18,.18),.23,.3,.24,8)
    block(0,x,z,.45,.45)
def shrubs(x,z,size):
    with at(x,0,z):
        for j in range(26):
            a=2.4*j
            l=R(.28,.94)*size; w=R(.045,.12)*size
            b=R(.2,.82)
            with at(a=a):
                surface(random.choice(['pine','leaf','sage','palm']),lambda u,t:(l*t**1.45,b*size*(1.6*t-.93*t**3)-abs(u)*.044,w*u*sin(pi*t)**.65),[-1,0,1],seq(4))
        if random.random()<.65:
            m=random.choice(['silk','berry','snow'])
            for i in range(7):
                a=R(-.3,.3);b=R(-.3,.3);h=R(.4,.75)*size
                line('leaf',(0,.1,0),(a,h,b),.009,4)
                orb(m,a,h,b,.13,.12,.14,7)
def parasol(x,z):
    item('Riviera scalloped canopy')
    with at(x,0,z):
        cyl('marble',0,.07,0,.32,.14)
        cyl('gilt',0,1.42,0,.033,2.85,12)
        for i in range(18):
            m='silk' if i%2 else 'snow'
            a=seq(6,i*pi/9,(i+1)*pi/9)
            surface(m,lambda q,t:(t*cos(q),2.83-.24*t*t+.026*cos(q*18),t*sin(q)),a,seq(6,.002,1.58))
            surface(m,lambda q,t:(1.58*cos(q),2.23-t*(.115-.07*cos(q*18)),1.58*sin(q)),a,[0,1])
        orb('gilt',0,2.87,0,.11)
    block(0,x,z,.46,.46)
def poolpoint(a,k=0):
    return ((9.6+k)*spow(cos(a),.66),15.1+(3.6+k)*spow(sin(a),.66))
def build():
    zone('coast')
    item('Clifftop promenade')
    box('sand',0,-1,4,43,1.65,38,.35)
    box('lawn',0,-.095,4,42,.15,37)
    for x,z,w,d in [(0,-10.25,27,4.5),(-14.5,0,3,16),(14.5,0,3,16),(0,9.78,28,3.56),(0,19.96,29,2.4),(-11.8,15.1,6,7.1),(11.8,15.1,6,7.1)]:
        box('stone',x,-.06,z,w,.11,d,.012)
    for s in [-1,1]:
        for i in range(11):
            box('stone',s*15.5,-.006,9+i,1.35,.018,.78,.005)
        for j in range(4):
            x=s*16.7;z=10+j*3.1
            cyl('ebony',x,.33,z,.065,.68,10)
            cyl('bulb',x,.671,z,.067,.135,10)
            cyl('bronze',x,.75,z,.087,.032,10)
    item('Sunset pier • oak')
    box('walnut',8.1,-.137,25.14,4.61,.197,6.63,.034)
    for j in range(34):box('oak',8.1,-.018,21.96+j*.193,4.59,.036,.185,.009)
    for x in [5.937,10.264]:
        for z in [22.8,25.43,28.17]:
            cyl('walnut',x,-.951,z,.119,2.601)
            cyl('bulb',x,.39,z,.083,.124)
    item('Infinity lip')
    t=arc(124)
    def rim(a,k,y):
        x,z=poolpoint(a,k);return (x,y,z)
    surface('marble',lambda a,k:rim(a,k,.127),t,[0,.15])
    surface('pool',lambda a,h:rim(a,0,h),t,[-.05,.13])
    surface('tide',lambda a,h:rim(a,.15,h),t,[-.035,.125])
    # 平静水面仅用于 Blender，实时版单独渲染镜面
    zone('master')
    surface('pool',lambda a,q:(q*poolpoint(a)[0],.115,15.1+q*(poolpoint(a)[1]-15.1)),t,[0,1])
    box('tide',0,-1.88,0,900,.08,900)
    zone('coast')
    item('West arcade')
    for j in range(6):
        z=-6+j*4
        with at(-18+.019*z*z,0,z,pi/2+atan(.038*z)):
            arch(0,0,-1.52,4.04,2.38,3.63,'shell',.32,1.19)
            box('shell',0,3.69,.0,4.34,.24,3.56,.075)
            box('tile',0,-.041,0,4.32,.08,3.52)
            cyl('bulb',0,3.555,0,.132,.04)
            for side in [-1,1]:
                lathe('shell',-2,0,side*1.51,[(.22,0),(.155,.28),(.133,2.3),(.19,2.74),(.32,3.36)],14)
            box('window',0,.51,-1.64,4,.99,.035)
            box('snow',0,1.02,-1.64,4,.075,.085)
        if j in (1,3,5):
            with at(-18+.019*z*z,0,z):
                box('oak',-.85,.48,0,.48,.095,1.64,.04)
                for s in [-1,1]:box('snow',-.85,.21,.63*s,.39,.44,.11,.03)
        for side in [-1,1]:block(0,-18+.019*z*z+side*1.5,z+2,.4,.44)
    for x,z,s in [(11.45,12.4,1),(-11.55,13.3,-1)]:
        parasol(x,z)
        for i in [-1,1]:
            with at(x+i*.78,0,z+1.38,s*.14):
                box('oak',0,.32,0,.76,.11,2.1,.04)
                for k in [-.83,.83]:box('walnut',0,.16,k,.65,.32,.09,.025)
                box('flax',0,.441,.45,.72,.15,1.16,.067)
                with at(0,.64,-.585,0,.48):
                    box('flax',0,0,0,.72,.17,.99,.065)
                    orb('stripe',0,.14,-.26,.65,.135,.31,16,.5)
            block(0,x+i*.78,z+1.38,.82,2.1)
    for args in [(-15,10,7.2,1),(-14.72,15.7,5.6,-1.54),(-17.6,19.4,8.9,2),(15.9,7.3,8.25,-.63),(17.9,12.1,6.4,-1),(14.55,-5,7.4,1.2),(-12,-11,6.3,-.44),(9,-12,6.8,1.25),(17,18,6.3,.8)]:
        palm(*args)
    item('Ocean swing')
    with at(-10.4,0,19.83):
        for s in [-1,1]:
            for k in [-1,1]:line('oak',(s*1.583,0,.611*k),(s*1.377,2.623,0),.076)
            for k in [-1,1]:line('flax',(s*.834,.474,.295*k),(s*.834,2.599,0),.018)
        line('oak',(-1.651,2.627,0),(1.651,2.627,0),.081)
        box('walnut',0,.444,0,1.992,.084,.72,.029)
        orb('flax',0,.557,0,1.929,.182,.688,20,.47)
        orb('stripe',0,.818,-.304,1.882,.544,.194,20,.453)
    block(0,-10.4,19.83,3.21,1.26)
    zone('botany')
    item('Border planting')
    for s in [-1,1]:
        for i in range(25):shrubs(s*R(16.6,19.5),R(8,21),R(.62,1.45))
        for i in range(14):shrubs(s*R(2,13),R(-12.85,-11.8),R(.7,1.24))
        for i in range(50):
            x=s*R(1.75,19)
            if abs(x-8.1)>1.6:shrubs(x,R(20.8,22.12),R(.48,.99))
        for i in range(10):shrubs(s*R(13.8,15.6),R(1,10),R(.78,1.51))
