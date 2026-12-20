from materials import *
half=(-pi/2,pi/2)
def spring(d=.52,r=.054,n=6):
    o=Model()
    pts=[(v,d*cos(v*n*2*pi),d*sin(v*n*2*pi)) for v in np.linspace(0,1,n*36+1)]
    o.pipe(pts,r,steel,n=10)
    return o
def make_booster():
    shell=Model();disk=Model();air=Model();vac=Model();front=Model()
    for k in [-1,1]:
        m=scale(k,1,1)@hx
        for part,angles in [(shell,half),(front,(pi/2,3*pi/2))]:
            part.cyl((0,0,1.708),2.05,.169,dark,.04,m,84,.261,angles)
            part.cyl((0,0,1.429),2.225,.567,steel,.11,m,84,1.968,angles)
            part.cyl((0,0,.644),2.249,1.209,carbon,.045,m,84,2.09,angles)
            part.cyl((0,0,.064),2.359,.155,dark,.038,m,84,2.074,angles)
            part.cyl((0,0,.134),2.287,.046,steel,.011,m,84,2.04,angles)
            part.cyl((0,0,1.802),.789,.354,dark,.072,m,60,.266,angles)
            part.cyl((0,0,1.985),.662,.095,steel,.03,m,60,.272,angles)
            for j in [-1,1]:
                f=scale(k,j,1)
                if part==shell:
                    part.box((1.694,.031+1.146,.016),(.189,1.57,.064),alum,.018,.009,f)
                    part.box((.802,2.168,.015),(1.551,.157,.074),alum,.042,.017,f)
                    part.box((1.901,1.475,0),(.427,.089,.094),steel,.031,.014,f)
                    part.cyl((0,0,0),.128,.169,brass,.015,f@tr(1.916,1.475,0)@hx,6)
    # return spring, power piston and diaphragm
    for j in [-1,1]:
        disk.cyl((0,0,.094*j),1.784,.148,dark,.031,hx,94)
        disk.cyl((0,0,.165*j),1.633,.072,alum,.017,hx,94)
        disk.cyl((0,0,.221*j),.813,.151,steel,.023,hx,64)
    disk.cyl((0,0,0),2.069,.145,rubber,.037,hx,94)
    disk.cyl((0,0,0),2.081,.074,orange,.018,hx,94,1.814)
    disk.cyl((0,0,0),.448,1.054,carbon,.067,hx)
    disk.cyl((0,0,-.61),.294,.39,brass,.041,hx)
    disk.cyl((0,0,-2.186),.153,3.005,bright,.026,hx)
    disk.cyl((0,0,1.824),.175,3.329,bright,.026,hx)
    disk.cyl((0,0,3.368),.221,.2,brass,.03,hx)
    air.box((0,0,-.677),(1,4.064,.305),hi,.11,.041)
    vac.box((0,0,-.676),(1,4.064,.301),low,.103,.04)
    return shell,disk,air,vac,spring(.61,.052,6),front
def booster(e,objs,s,q,cover=0,m=I):
    shell,disk,air,vac,sp,front=objs
    x=-.337+q*.695
    shell.draw(e,m)
    disk.draw(e,m@tr(x))
    air.draw(e,m@tr((x-1.641)*.5)@scale(1.70+x,1,1),s*.91)
    vac.draw(e,m@tr((1.641+x)*.5)@scale(1.70-x,1,1))
    sp.draw(e,m@tr(x+.28)@scale(1.36-x,1,1))
    if cover>0:front.draw(e,m@tr(0,(1-cover)*6,(1-cover)*3.5))
    return x
def make_master():
    shell=Model();piston=Model();liq=Model();front=Model();out=Model()
    # Single pressure chamber, top compensation port
    for part,angles in [(front,(pi/2,3*pi/2)),(shell,half)]:
        part.cyl((0,0,-.11),.908,5.231,steel,.059,hx,66,.682,angles)
        for x in [-2.595,2.387]:
            part.cyl((0,0,x),1.012,.222,dark,.03,hx,64,.682,angles)
        part.cyl((0,0,-2.85),1.231,.254,alum,.052,hx,72,.316,angles)
        part.cyl((0,0,-3.11),.68,.336,carbon,.083,hx,64,.29,angles)
        part.cyl((0,0,2.512),.868,.341,alum,.051,hx,66,.131,angles)
        part.cyl((0,0,2.812),.412,.402,dark,.024,hx,60,.132,angles)
        part.cyl((0,0,3.017),.289,.282,brass,.021,hx,6,.137,angles)
    for j in (-1,1):
        m=scale(1,j,1)
        shell.box((-.154,.791,.017),(5.22,.22,.084),alum,.017,.009,m)
        shell.box((-.117,.693,.058),(5.006,.048,.072),bright,.011,.007,m)
        shell.box((2.48,.486,.016),(.269,.708,.072),steel,.025,.016,m)
        shell.box((-2.761,.704,.018),(.271,.754,.081),steel,.03,.016,m)
        screw(shell,tr(-2.794,1.033*j,.074),.109)
    shell.box((-.479,1.175,-.083),(.739,.642,.813),carbon,.11,.057)
    shell.box((-.479,1.04,.057),(.511,.754,.244),alum,.078,.031)
    shell.box((-.479,1.027,.26),(.169,.733,.067),water,.028,.019)
    shell.box((-.479,1.879,-.106),(2.371,1.335,.911),alum,.239,.076)
    shell.box((-.479,1.865,.324),(2.116,1.089,.113),dark,.169,.038)
    shell.box((-.479,1.746,.392),(2.058,.841,.064),fluid,.129,.029)
    shell.box((-.479,2.162,.402),(1.947,.058,.073),water,.028,.017)
    for j in range(4):
        shell.box((.324,1.544+j*.155,.436),(.186 if j%2==0 else .105,.027,.014),bright,.013,.006)
    shell.cyl((0,0,0),.492,.256,carbon,.037,tr(-.701,2.579,-.134)@hy)
    shell.cyl((0,0,0),.522,.094,orange,.019,tr(-.701,2.604,-.134)@hy)
    shell.cyl((0,0,0),.547,.167,rubber,.024,tr(-.701,2.713,-.134)@hy,16)
    # piston geometry local to the leading seal
    piston.cyl((0,0,-.743),.397,1.371,steel,.049,hx)
    piston.cyl((0,0,-.361),.561,.559,steel,.042,hx)
    piston.cyl((0,0,-1.151),.65,.517,alum,.043,hx)
    for j in [-.101,-.368,-1.299,-1.016]:
        piston.cyl((0,0,j),.676,.151,carbon,.022,hx)
        piston.cyl((0,0,j-.012),.679,.042,rubber,.005,hx)
    piston.cyl((0,0,-.242),.648,.125,brass,.021,hx)
    piston.cyl((0,0,-.023),.532,.071,bright,.013,hx)
    piston.cyl((0,0,-2.591),.179,2.991,bright,.03,hx)
    piston.cyl((0,0,-1.536),.275,.393,brass,.039,hx,6)
    piston.cyl((0,0,-2.021),.229,.644,steel,.034,hx)
    liq.box((0,0,-.325),(1,1.36,.405),fluid,.038,.017)
    out.box((2.707,0,.058),(.771,.248,.096),fluid,.032,.015)
    out.cyl((0,0,4.362),.112,2.584,water,.019,hx)
    return shell,piston,liq,spring(.382,.024,7),out,front
def master(e,objs,q,s,m=I,closed=False):
    shell,pist,liq,coil,out,front=objs
    x=-.91+1.041*q
    shell.draw(e,m)
    pist.draw(e,m@tr(x))
    liq.draw(e,m@tr((x+2.421)*.5)@scale(2.421-x,1,1),s)
    coil.draw(e,m@tr(x+.028)@scale(2.357-x,1,1))
    out.draw(e,m,s)
    if closed:front.draw(e,m)
    return x
