from joinery import *

def piano():
    item('Pianoforte • ebony grand')
    with at(-2.95,0,5.55,.53):
        outline=[(-.71,.49),(.71,.49),(.71,-.33)]+curve([(.71,-.33),(.64,-.74),(.1,-.52),(.075,-1.12)],10)+curve([(.075,-1.12),(-.055,-1.61),(-.71,-1.49),(-.71,-1.14)],12)+[(-.71,.49)]
        def body(y,h,mat):
            grid(mat,[[(x,k,z) for x,z in outline] for k in [y,y+h]])
            grid(mat,[[(x*k,y+h,-.3+(z+.3)*k) for x,z in outline] for k in [.001,1]])
        body(.668,.237,'ink')
        tube('gilt',[(x,.91,z) for x,z in outline],.009)
        with at(-.71,.938,0,r=.398):
            with at(.71,0,0):body(0,.044,'ink')
        line('gilt',(.51,.881,.117),(.61,1.516,.117),.016)
        for i in range(19):
            x=i*.049-.56
            line('gilt',(x,.929,.31),(x*.55-.16,.929,-1.06+i*.026),.007,5)
        box('ink',0,.686,.597,1.489,.085,.35,.024)
        for i in range(52):
            box('ivory',(i-25.5)*.0262,.747,.609,.0252,.042,.263)
            if i%7 not in (2,6) and i<51:box('ebony',(i-25)*.0262,.781,.563,.014,.046,.156)
        for x,z in [(-.61,.46),(.61,.46),(-.32,-1.19)]:
            cyl('ink',x,.369,z,.045,.649,12,.072)
            cyl('gilt',x,.043,z,.069,.077,12)
        box('ebony',0,.471,1.167,.782,.139,.408,.058)
        for s in [-1,1]:
            for t in [-1,1]:box('ebony',s*.31,.218,1.167+t*.15,.06,.437,.06,.01)
        for s in [-1,0,1]:orb('gilt',.063*s,.095,.432,.047,.044,.177,10)
    block(0,-2.99,5.54,2.07,2.78)
def lounge():
    item('Salon • linen sectional')
    rug(1.36,4.62,5.4,4.49,False)
    sofa(1.61,2.872,3.521)
    block(0,1.61,2.872,3.52,1.01)
    orb('flax',2.93,.363,3.825,1.039,.495,1.4,24,.37)
    block(0,2.93,3.825,1.04,1.34)
    cushion(2.578,.793,3.035,.489,'cocoa',-.14)
    cushion(.835,.741,3.094,.45,'linenBlue',.22)
    item('Travertine and walnut coffee tables')
    for x,z,m,r,h in [(1.25,4.697,'marble',.814,.365),(2.06,5.315,'walnut',.521,.5)]:
        cyl('walnut',x,h/2,z,r*.64,h-.035,30,r*.47,.82)
        cyl(m,x,h,z,r,.088,42,scale=.81)
        block(0,x,z,1.52*r,1.22*r)
    books(.912,.412,4.772,3);bouquet(1.44,.411,4.54,1,8,True)
    lathe('ebony',2.05,.546,5.29,[(0,0),(.089,.021),(.165,.089),(.155,.092),(0,.024)])
    item('Lounge • sculpted chairs')
    chair(.02,5.613,2.52,'oat')
    block(0,.02,5.61,.983,.911)
    with at(2.654,0,6.539,-2.63):
        for s in [-1,1]:
            for t in [-1,1]:line('oak',(s*.428,.03,t*.435),(s*.408,.647,t*.31),.039)
            line('walnut',(s*.408,.65,-.416),(s*.408,.65,.391),.04)
        orb('flax',0,.413,0,.81,.238,.82,20,.43)
        with at(0,.697,-.298,0,-.246):orb('flax',0,0,0,.79,.735,.226,20,.47)
    block(0,2.65,6.54,.934,.866)
    item('Reading lamp')
    cyl('bronze',3.87,.039,2.71,.269,.065)
    cyl('gilt',3.87,.83,2.71,.024,1.594,12)
    lathe('bulb',3.87,1.412,2.71,[(.37,0),(.304,.414)],36,1,18)
    for i in range(2):
        with at(4.863,0,4.979, -pi/2):
            if i==0:box('oak',0,2,-.013,4.92,4,.065)
            if i==0:
                for j in range(23):box('walnut',-2.396+j*.066,2,.025,.035,4,.063,.009)
            else:
                box('stone',.469,1.915,.058,2.49,3.82,.089,.032)
                box('ebony',.469,.689,.115,2.011,.44,.048)
                box('strip',.469,.513,.145,1.861,.032,.046)
                box('marble',.316,.361,.194,3.446,.146,.41,.042)
                for rad,m in [(.732,'gilt'),(.625,'bronze'),(.405,'stone')]:
                    with at(.469,2.351,.187-.063*rad,0,pi/2):ring(m,0,0,0,rad,.023 if m=='gilt' else .08)
    block(0,4.69,4.961,.431,3.51)
    item('Swell • suspended glass sculpture')
    for j in range(3):
        with at(1.22,5.16+j*.622,4.55,a=j*.84,p=.242*(-1)**j,r=.143):
            ring('gilt',0,0,0,1.59-.18*j,.034,.749,68)
            ring('bulb',0,-.035,0,1.59-.18*j,.019,.749,68)
    for i in range(18):
        a=i*2.4;x=1.22+1.15*cos(a);z=4.55+.858*sin(a)
        h=4.784+1.03*(.5+.5*sin(a*.414))
        line('bronze',(x,8.2,z),(x,h,z),.006,5)
        orb('bulb' if i%3==0 else 'crystal',x,h,z,.154,.256,.154,12)
def build():
    zone('salon')
    piano()
    lounge()
    item('Dining • gathering')
    with at(2.525,0,-5.147):
        box('walnut',0,.803,0,2.53,.121,1.14,.057)
        for s in [-1,1]:
            cyl('oak',s*.769,.36,0,.19,.741,20,.136)
            for q in [-1,1]:
                with at(s*.62,0,q*1.014):
                    orb('oat',0,.472,0,.615,.193,.614,14,.51)
                    orb('oat',0,.697,.28*q,.595,.732,.12,14,.52)
                    for a in [-.219,.219]:
                        for b in [-.196,.196]:line('walnut',(a,0,b),(a,.417,b),.026,6)
                cyl('ivory',s*.62,.885,q*.344,.169,.026,18)
            line('bronze',(s*.62,4,0),(s*.62,2.481,0),.013)
            lathe('gilt',s*.62,2.334,0,[(.31,0),(.239,.148),(.1,.231),(.01,.263)])
        bouquet(0,.869,0,.94,9,True)
    block(0,2.526,-5.14,2.57,2.714)
    with at(-4.83,0,-5.907,pi/2):
        item('Entry console')
        box('walnut',0,.641,.287,2.21,.306,.421,.031)
        for x in [-.93,.93]:box('oak',x,.251,.276,.071,.503,.356,.022)
        mirror(0,1.817,.083,1.33,1.33)
        bouquet(.583,.805,.337,1.43,13,True)
    block(0,-4.55,-5.91,.6,2.25)
    item('Linen courts')
    for s in [-1,1]:
        with at(s*4.441,0,7.69):
            surface('flax',lambda a,t:(a*.716-.358,8.116*t+.043,.103*cos(a*10*pi)+.08*sin(9*t)),seq(38),seq(20))
