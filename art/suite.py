from joinery import *

def bed():
    item('Fleur • tufted headboard')
    def crest(u):
        return 1.58+.28*exp(-8*u*u)+.055*cos(3*pi*u)-.26*u**8
    def tuft(u,v):
        h=.36+(crest(u)-.36)*v
        s=abs(sin(pi*(4.5*u+3.53*h)))*abs(sin(pi*(4.5*u-3.53*h)))
        return (1.35*u,h,.15+.12*s**.29)
    surface('velvet',tuft,seq(140,-1,1),seq(68))
    for s in [-1,1]:
        line('silk',(1.35*s,.31,.154),(1.35*s,crest(1),.154),.046)
    tube('silk',[(1.35*u,crest(u),.165) for u in seq(68,-1,1)],.042)
    for j in range(5,12):
        h=j/7.06
        for i in range(-8,9):
            if (j-i)%2==0 and h<crest(i/9)-.04:orb('glaze',i*.15,h,.181,.042,n=8)
    bow(0,1.71,.28,.88,'silk')
    item('Bed • ruffles and linen')
    box('oat',0,.33,1.29,2.33,.51,2.32,.11)
    orb('flax',0,.632,1.29,2.41,.39,2.35,30,.29)
    for i in range(3):
        off=i*.03
        def skirt(a,t):
            k=.045*cos(84*a)+.018*cos(117*a)+.085*(1-t)
            return ((1.15+off+k)*spow(cos(a),.28),.05+.142*i+.255*t+.017*sin(36*a),1.29+(1.14+off+k)*spow(sin(a),.28))
        surface('flax',skirt,arc(348),[0,.53,1])
    # 两侧和床尾均下垂，褶皱随布料离开床垫逐渐加深
    def linen(u,v,k):
        a=max(0,abs(u)-.74)/.26; b=max(0,v-.78)/.22
        x=1.56*u-.153*copysign(a*a,u)
        z=.51+2.51*v-.36*b*b
        y=.87-.49*a*a-.49*b*b+.31*a*b
        y+=.018*cos(19*u+v*11)+.012*cos(37*u-21*v)+.009*sin(57*v+u*8)
        return (x+a*.032*sin(61*v+2*a),y+k,z+.035*b*sin(33*u+3*b))
    surface('silk',lambda u,v:linen(u,v,0),seq(66,-1,1),seq(60))
    surface('flax',lambda u,v:linen(u,v,.035),seq(68,-1,1),seq(16,.04,.411))
    surface('velvet',lambda u,v:linen(u,v,.055+.014*sin(250*v)),seq(64,-1,1),seq(60,.432,.638))
    for v in [.42,.649,.99]:
        tube('flax',[linen(u,v,.024) for u in seq(60,-1,1)],.02)
    for i in [-1,1]:
        for j,m in enumerate(['silk','flax','velvet']):
            with at(i*(.65-j*.087),1.087-.052*j,.484+j*.184,0,-.23,.066*i):
                w=1.03-j*.166;h=.68-.093*j
                orb(m,0,0,0,w,h,.328,24,.51)
                panel(m,0,0,0,w,h,.015,.086)
                if j<2:
                    tube(m,[(w*.53*t,h*.502+.024*cos(t*46),.026*sin(43*t)) for t in seq(68,-.9,.9)],.026)
    cushion(0,1.024,1.069,.43)
    bow(0,1.055,1.157,.277)
    item('Demi-ciel • bed canopy')
    lathe('mould',0,3.34,.03,[(.92,0),(.927,.118),(.84,.23),(.12,.26)],48,.67)
    for a in seq(12,0,pi):
        orb('flax',.882*cos(a),3.342,.035+.605*sin(a),.297,.234,.145,12)
    bow(0,3.513,.69,.522)
    for s in [-1,1]:
        for j,m in enumerate(['flax','lace']):
            def canopy(u,t):
                x=.37+.992*(1-t**3)+u*(.51-.31*sin(t*pi))
                z=.235+.34*t*t-.107*u+.045*cos(u*12*pi)+.055*j
                return (x*s,.84+2.55*t,z)
            surface(m,canopy,seq(35),seq(20))
            tube('snow',[canopy(0,t) for t in seq(40)],.013)
        bow(s*1.36,1.35,.37,.3)
    item('Bout de lit')
    for i in [-1,1]:
        for j in [-1,1]:cyl('gilt',i*.864,.135,2.997+.203*j,.024,.26,10,.046)
    orb('velvet',0,.398,3,2.08,.401,.58,30,.38)
    for i in range(-4,5):orb('ballet',i*.2,.591,3,.036,.014,.036,8)
    books(.41,.6,3,2)
def bedroom():
    zone('bedroom')
    with at(0,H):
        item('Boiseries • rose poudré')
        with at(12.85,0,3.62,-pi/2):
            box('blush',-.112,1.967,-.043,4.99,3.935,.086,0,.22)
            for x,w in [(-2.09,.88),(0,3.05),(1.97,.72)]:
                for d in [0,.079]:
                    panel('mould',x,1.963,.025,w-d,3.545-d,.021 if not d else .012,.17)
            for y,b,d in [(.12,.24,.083),(3.736,.094,.085),(3.818,.11,.149),(3.908,.085,.235)]:
                box('mould',-.115,y,d/2,5,b,d,.017)
            bed()
            for i in [-1,1]:
                x=1.875*i
                item('Chevet '+str(i))
                box('mould',x,.384,.394,.767,.709,.628,.046)
                for f in [-1,1]:
                    for g in [-1,1]:cyl('gilt',x+f*.314,.043,.394+g*.241,.019,.086,9,.031)
                box('marble',x,.759,.394,.807,.058,.679,.023)
                for j in range(3):drawer(x,.186+j*.21,.703,.688,.193,'snow')
                lamp(x,1.59,.087)
                if i<0:
                    books(x,.799,.47,2)
                    orb('glaze',x,.996,.415,.203,n=16)
                    ring('gilt',x,.891,.415,.077,.01)
                else:bouquet(x,.791,.357,.92)
        block(1,11.5,3.62,2.92,2.7)
        block(1,9.85,3.62,.64,2.2)
        for z in [1.74,5.49]:block(1,12.39,z,.76,.78)
        item('Rosette and drops')
        rug(10.73,3.73,5.4,4.74)
        chandelier(9.22,4.38,3.946,.84,6,.605)
        for r,m,b in [(1.84,'mould',.071),(1.68,'mould',.022),(1.59,'gilt',.009),(.4,'mould',.023)]:
            ring(m,9.22,3.91,4.38,r,b)
        item('French doors • sunrise')
        frenchwindow(8.85,7.89,3.3,3.72,'curtain')
        with at(5.146,0,4.54,pi/2):
            box('blush',0,1.955,-.025,6.77,3.91,.049)
            for x in [-2.41,-1.24,0,1.24,2.41]:
                panel('mould',x,1.932,.015,1.105,3.428,.024,.166)
            sofa(0,.865,2.44,'silk')
            for s in [-1,1]:lamp(s*1.65,1.6,.068)
        block(1,6,4.54,1.05,2.55)
        item('Window nook')
        chair(11.35,6.73,-2.36)
        block(1,11.35,6.73,.9,.88)
        cyl('gilt',10.53,.306,6.47,.05,.596)
        cyl('marble',10.53,.628,6.47,.353,.045)
        bouquet(10.53,.65,6.47,.59,6)
        with at(6.8,0,1.145):
            item('Vanity • parfum')
            box('mould',0,.762,.358,1.88,.205,.673,.046)
            for s in [-1,1]:
                for t in [.11,.586]:cyl('mould',s*.827,.35,t,.035,.705,12,.071)
                lamp(s*.786,1.421,0,.142)
                drawer(s*.439,.752,.69,.82,.16,'mould')
            mirror(0,1.801,.044,.946,1.52)
            bow(0,2.635,.108,.386)
            for i in range(7):perfume(-.69+.12*i,.875,.399,i)
            bouquet(.591,.871,.312,.71,6)
            cyl('velvet',0,.257,1.038,.303,.489,32)
            ring('gilt',0,.073,1.038,.309,.021)
        block(1,6.8,1.522,1.93,.822)
        block(1,6.8,2.18,.57,.57)
def dress(i):
    m=['flax','silk','wine','linenBlue','oat','velvet','snow','mint'][i%8]
    length=[1.26,.97,1.52,1.166,.823,1.391][i%6]
    tube('gilt',[(0,2.49,0),(-.042,2.547,0),(0,2.615,0),(.06,2.554,0),(0,2.428,0)],.01,6)
    tube('oak',[(-.24,2.307,0),(0,2.428,0),(.24,2.307,0)],.025,6)
    def width(t):
        return .12+.065*exp(-((t-.104)/.12)**2)+.085*t**2+(i%3)*.038*max(0,t-.44)
    def gown(a,t):
        w=width(t)+.016*sin(8*a+2*t)*(.48+t)
        return (w*cos(a),2.38-length*t+.026*sin(a*6)*t**6,w*.385*sin(a)+.022*cos(a*6)*t)
    surface(m,gown,arc(24),seq(14))
    if i%3!=1:
        for s in [-1,1]:
            with at(.218*s,2.3,0,r=s*.19):orb(m,0,-length*.166,0,.114,length*(.45 if i%3 else .26),.156,12,.42)
    if i%2:ring('gilt',0,2.38-length*.39,0,width(.39),.013,.428,20)
def wardrobe():
    zone('wardrobe')
    with at(0,H):
        item('Dressing gallery')
        for x,w,z,a,kind in [(9.98,5.54,-4.36,0,'garments'),(6.7,2.92,.875,pi,'leather'),(11.566,2.46,.875,pi,'shoes')]:
            with at(x,0,z,a):
                item('Vitrine • '+kind)
                box('ballet',0,1.73,.05,w,3.43,.094)
                count=4 if kind=='garments' else 2
                span=w/count
                for i in range(count+1):
                    xx=-w/2+i*span
                    box('mould',xx,1.729,.356,.091,3.46,.711,.015)
                    box('mould',xx,1.724,.711,.136,3.43,.09,.023)
                    for s in [-1,1]:line('gilt',(xx+.04*s,.676,.761),(xx+.04*s,3.34,.761),.006,5)
                for h in [.075,.603,2.748,3.385]:
                    box('mould',0,h,.367,w,.098,.731,.017)
                    if h>1:box('strip',0,h-.055,.583,w-.06,.018,.026)
                for j in range(count):
                    xx=-w/2+span*(j+.5)
                    for y in [.213,.45]:drawer(xx,y,.684,span-.15,.226)
                    bag(xx,2.81,.36,j+1)
                    tube('mould',[(xx+(span*.5-.07)*cos(a),3.049+.28*sin(a),.72) for a in seq(18,0,pi)],.042,8)
                    bow(xx,3.328,.763,.241,'silk')
                    if kind=='garments':
                        line('gilt',(xx-span/2,2.583,.346),(xx+span/2,2.583,.346),.021)
                        for i in range(6):
                            with at(xx+span*(i-2.5)*.147,0,.347,pi*.365):
                                dress(j*6+i)
                        if j in [0,3]:box('window',xx,1.668,.734,span-.14,2.04,.008)
                    else:
                        for i in range(4):
                            y=.65+i*.51
                            box('mould',xx,y,.327,span-.08,.042,.614)
                            for k in [-1,1]:
                                if kind=='leather':bag(xx+k*.301,y+.021,.397,3*j+i+k)
                                else:
                                    for f in [-1,1]:
                                        with at(xx+k*.289+.083*f,y+.069,.359,a=.21*k):
                                            m=['leather','wine','oat','ebony'][i]
                                            orb(m,0,0,.08,.132,.091,.242,12,.67)
                                            orb(m,0,.076,-.052,.126,.117,.133,12,.55)
                                            if i%2:cyl('gilt',0,.015,-.039,.015,.123,8)
                                            else:bow(0,.066,.125,.076,'silk')
            block(1,x,z+(.38 if a==0 else -.38),w,.76)
        item('Bijoux • glazed island')
        with at(10.447,0,-1.764,-pi/2):
            box('paint',0,.467,0,1.03,.86,1.742,.089)
            for s in [-1,1]:
                with at(0,0,0,0 if s>0 else pi):
                    for j in range(3):drawer(0,.216+j*.241,.853,.822,.221)
            box('gilt',0,.048,0,.967,.085,1.67,.033)
            box('marble',0,.91,0,1.135,.089,1.802,.042)
            box('velvet',0,.964,0,.858,.012,1.56)
            for j in range(3):
                for i in range(2):
                    with at((i-.5)*.408,.99,(j-1)*.495):
                        ring('gilt',0,0,0,.111,.007,1.26,18)
                        orb('ivory',0,0,.135,.05,n=8)
                    box('gilt',0,.998,(j-1.5)*.49,.837,.046,.01)
            box('crystal',0,1.043,0,1,.017,1.713)
            bouquet(.094,1.055,-.582,.76,7)
            books(-.189,1.056,.54,2)
        block(1,10.447,-1.764,1.82,1.082)
        rug(10.23,-1.72,3.41,2.71)
        with at(12.918,0,-1.76,pi/2):
            frenchwindow(0,0,2.71)
        chandelier(10,-1.727,3.944,.823,5,.55)
        with at(5.124,0,-3.46,pi/2):
            mirror(0,1.38,.07,.888,2.45)
            bow(0,2.607,.17,.38)
        chair(12.2,-.669,-1.99,'silk')
        block(1,12.17,-.67,.92,.87)
def build():
    bedroom()
    wardrobe()
