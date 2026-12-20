from materials import *
# Overhead pivot, clevis and foot pad
L=4.04
def pedal_poses(q):
    a=-.23+.315*q
    arm=tr(0,2.02,0)@rz(a)
    pad=arm@tr(0,-L,0)@rz(-.21)@ry(-pi/2)@tr(0,0,.223)
    pin=tr(1.01*sin(a),2.02-1.01*cos(a),0)
    foot=arm@tr(0,-L,0)@rz(pi/2-.21)@tr(-1.13,.404,0)
    return arm,pad,pin,foot
def pedal():
    mount=Model()
    mount.box((.494,2.157,0),(1.52,.503,.768),dark,.142,.086)
    mount.box((.584,2.441,0),(1.989,.152,1.185),steel,.059,.049)
    mount.box((.584,2.548,0),(1.927,.072,1.12),carbon,.031,.018)
    for j in [-1,1]:
        mount.box((.252,2.054,.426*j),(1.137,.737,.169),alum,.304,.041)
        mount.cyl((0,2.02,.528*j),.277,.153,dark,.027)
        mount.cyl((0,2.02,.612*j),.233,.05,orange,.009)
        screw(mount,tr(0,2.02,.639*j)@scale(1,1,j),.191)
        screw(mount,tr(.654,2.078,.5*j)@scale(1,1,j),.102)
        for x in [-.237,1.375]:screw(mount,tr(x,2.359,.331*j)@rx(pi/2),.101)
    arm=Model()
    arm.box((0,-1.945,0),(.397,4.205,.303),steel,.184,.048)
    arm.box((0,-2.492,.15),(.277,2.134,.044),dark,.13,.009)
    arm.box((-.012,-2.49,.174),(.104,1.781,.023),carbon,.052,.007)
    for j in (-1,1):arm.box((j*.174,-2.523,0),(.046,2.813,.287),alum,.022,.009)
    arm.cyl((0,-1.01,0),.277,.427,steel,.04)
    arm.cyl((0,-4.002,0),.249,.483,dark,.036)
    arm.box((.103,-3.951,0),(.205,.483,.795),steel,.093,.054)
    pad=Model()
    pad.box((0,0,-.132),(1.808,1.004,.129),dark,.184,.039)
    pad.box((0,0,-.066),(1.92,1.133,.166),alum,.224,.035)
    pad.box((0,0,.052),(1.813,1.036,.151),rubber,.19,.032)
    for j in range(-3,4):
        for k in [-1,1]:
            m=tr(.414*k,j*.127,.142)@rz(.074*k)
            pad.box((0,0,0),(.728-abs(j)*.019,.073,.046),carbon,.032,.014,m)
    for x in [-.825,.825]:
        for y in [-.382,.382]:screw(pad,tr(x,y,.115),.047)
    rod=Model()
    for j in (-1,1):
        rod.box((.26,0,.263*j),(.92,.376,.113),alum,.159,.03)
        rod.cyl((0,0,.356*j),.16,.102,orange,.014)
        screw(rod,tr(0,0,.415*j)@scale(1,1,j),.119)
    rod.box((.704,0,0),(.216,.361,.621),steel,.085,.05)
    for i in range(8):rod.cyl((0,0,.922+i*.047),.119,.028,dark,.005,hx,24)
    rod.cyl((0,0,1.5),.098,1.734,steel,.015,hx)
    rod.cyl((0,0,1.282),.173,.134,brass,.018,hx,6)
    rod.cyl((0,0,2.61),.145,2.556,bright,.021,hx)
    boot=Model()
    boot.cyl((0,0,2.738),.225,1.147,carbon,.043,hx)
    for j in range(7):boot.cyl((0,0,2.312+j*.132),.298+.024*j,.117,rubber,.044,hx)
    boot.cyl((0,0,3.25),.51,.294,dark,.047,hx)
    boot.cyl((0,0,3.129),.477,.09,alum,.018,hx)
    boot.cyl((0,0,3.36),.66,.163,steel,.043,hx)
    boot.cyl((0,0,3.721),.278,.667,bright,.027,hx)
    return mount,arm,pad,rod,boot
def shoe():
    o=Model()
    leather=mat('365974',.08,.19)
    suede=mat('1f3c54',.07,.12)
    mesh=mat('243648',.055,.09)
    cream=mat('dae1db',.03,.17)
    def shape(xs,ys,hh,ww,c):
        v=[]
        t=np.linspace(0,2*pi,41)
        for x,y,h,w in zip(xs,ys,hh,ww):
            a=lambda s:np.sign(s)*np.abs(s)**.60
            v.append(np.column_stack([t*0+x,y+h*a(np.sin(t)),w*a(np.cos(t))]))
        v=np.array(v);norm=unit(np.cross(np.gradient(v,axis=0),np.gradient(v,axis=1)))
        b=np.concatenate([v,norm],axis=2)
        o.add(np.concatenate([strip(p,q) for p,q in zip(b,b[1:])]),I,c)
    x=[-2.365,-2.316,-2.21,-1.98,-1.696,-1.1,-.52,.22,.718,1.166,1.513,1.696,1.789,1.833,1.844]
    w=np.array([.014,.269,.433,.528,.573,.569,.494,.527,.608,.608,.51,.379,.23,.132,.01])
    r=np.array([.148,.083,.041,.018,0,0,.048,.019,.006,.007,.046,.087,.134,.177,.225])
    shape(x,r+.065,[.051]*len(x),w*.99,black)
    shape(x,r+.201,[.124,.126,.132,.139,.147,.145,.132,.125,.113,.109,.093,.094,.079,.062,.036],w,cream)
    h=np.array([.38,.81,1.122,1.366,1.412,1.308,1.269,1.022,.778,.682,.61,.53,.481,.383,.289])
    shape(x,(r+.264+h)/2,(h-r-.264)/2,w*.959,leather)
    shape(x[-7:],(r[-7:]+.24+h[-7:])/2,(h[-7:]-r[-7:]-.24)/2+.018,w[-7:]*.966,suede)
    for k in (-1,1):
        m=scale(1,1,k)
        o.pipe([(x[j],r[j]+.263,w[j]*.952) for j in range(2,13)],.021,dark,m)
        o.pipe([(.77,.314,.55),(.81,.52,.566),(.905,.694,.411),(.986,.708,.203),(1.01,.727,0)],.02,dark,m)
        for j in range(3):o.pipe([(-.708+j*.189,.352,.493),(-.426+j*.19,.67,.509),(-.213+j*.19,.907,.483)],.047,suede,m)
        o.pipe([(.575,.703,.438),(.189,.939,.372),(-.43,1.163,.315),(-.75,1.291,.281)],.099,mesh,m)
    for j in range(5):
        x0=.54-.24*j;y0=.902+.094*j
        o.pipe([(x0,y0-.124,-.38),(x0+.032,y0-.046,-.23),(x0,y0,0),(x0-.061,y0-.026,.241),(x0-.137,y0-.088,.377)],.043,cream)
    for i in range(13):
        o.box((-1.947+i*.263,.029,0),(.157,.058,.922),rubber,.025,.019)
    return o
