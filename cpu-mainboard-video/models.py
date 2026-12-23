from geo import *
steel=material('a1b1c1',.88)
light=material('e0e7ee',.75)
lid=material('bec9d5',1.1)
dark=material('364357',.55)
black=material('141d2c',.15)
ebony=material('070e19')
pcb=material('11545b',.24)
green=material('178480',.24)
gold=material('ffc15a',.93)
copper=material('bf6f32',.78)
printed=material('8abec3',.25)
mint=material('50ffdb',2)
amber=material('ffb83f',2)
red=material('ff5e4b',2)
blue=material('5eaeff',2)
pitch=.11
grid=[((i-15.5)*pitch,(j-15.5)*pitch,0) for i in range(32) for j in range(32) if (abs(i-15.5)>5 or abs(j-15.5)>5) and not ((i in (0,31)) and abs(j-23)<2)]
def chip():
    path=[(-2,-1.93),(-1.93,-2),(1.93,-2),(2,-1.93),(2,.665)]
    path.extend([(2-.155*sin(a),.82-.155*cos(a)) for a in np.linspace(0,pi,12)[1:]])
    path.extend([(2,1.92),(1.92,2),(-1.92,2),(-2,1.92),(-2,.975)])
    path.extend([(-2+.155*sin(a),.82+.155*cos(a)) for a in np.linspace(0,pi,12)[1:]])
    base=extrude(path,0,.155,green,.018)
    slab=box(0,0,.155,3.56,3.35,.18,steel,.035,.14)
    cap=box(0,0,.335,3.06,3.05,.225,lid,.062,.134)
    mark=paint([(-1.89,-1.89),(-1.5,-1.89),(-1.89,-1.50)],.16,amber)
    rim=merge(*[paint(rec(0,y,2.88,.011),.156,printed) for y in (-1.84,1.84)])
    caplets=repeat(merge(box(0,0,.156,.112,.055,.042,light,.008),box(0,0,.164,.063,.056,.039,dark)),[(x,y,0) for y in [-1.75,1.75] for x in np.arange(-1.30,1.41,.216) if abs(x)>.5])
    dots=repeat(paint(circle(0,0,.024,8),.156,gold),[(x,y,0) for x in [-1.90,1.90] for y in np.arange(-1.38,1.65,.119) if abs(y-.82)>.32])
    under=merge(repeat(morph(X(180),paint(circle(0,0,.0415,12),.009,gold)),grid),
             repeat(merge(box(0,0,-.068,.178,.061,.07,steel),box(0,0,-.071,.116,.062,.075,black)),[(x,y,0) for x in [-.39,-.13,.13,.39] for y in np.arange(-.44,.49,.119)]),
             paint([(-1.91,-1.91),(-1.55,-1.91),(-1.91,-1.55)],-.004,amber))
    return merge(base,slab,cap,mark,dots,caplets,rim),under
def socket():
    base=box(0,0,.08,4.72,4.72,.34,black,.07,.15)
    bed=box(0,0,.42,4.03,4.03,.09,dark,.02,.08)
    rim=extrude(rec(0,0,4.58,4.58,.12),.42,.51,black,.032,[rec(0,0,4.045,4.045,.035)])
    keys=merge(*[cyl(s*2.015,.82,.51,.119,.48,steel,.02) for s in (-1,1)])
    marker=paint([(-2.24,-2.24),(-1.88,-2.24),(-2.24,-1.88)],.936,amber)
    brackets=merge(*[box(s*2.05,2.55,.02,.49,.45,1.1,dark,.055,.073) for s in (-1,1)])
    screws=merge(*[bolt(x,y,.38) for x in [-2.64,2.64] for y in [-2.64,2.64]])
    foot=extrude(rec(0,0,5.67,5.79,.32),.04,.34,steel,.05,[rec(0,0,4.65,4.65,.19)])
    hinge=rod((-2.2,2.54,1.04),(2.2,2.54,1.04),.121,light,24)
    clips=merge(*[box(x,-2.54,.38,.49,.39,.74,dark,.037,.055) for x in (-1.57,1.57)])
    hook=merge(box(2.68,1.82,.38,.175,.31,.94,dark,.03),box(2.83,1.82,1.32,.45,.31,.1,steel,.027))
    return merge(base,bed,rim,keys,marker,brackets,screws,foot,hinge,clips,hook)
def bolt(x,y,z):
    parts=[cyl(x,y,z,.177,.051,black,.01),cyl(x,y,z+.051,.134,.077,light,.017)]
    for a in [0,90]:parts.append(morph(T(x,y,z+.1285)@R(a),paint(rec(0,0,.19,.038),0,dark)))
    return merge(*parts)
def pins():
    tip=merge(paint(rec(.0,0,.085,.091),.511,ebony),
              box(-.027,0,.512,.023,.05,.112,copper),
              morph(T(0,0,.646)@Y(-58),box(0,0,-.011,.121,.039,.022,gold)),
              paint(circle(.031,0,.022,7),.701,gold))
    return repeat(tip,[(x-.024,y,0) for x,y,_ in grid])
def cover():
    frame=extrude(rec(0,0,4.91,4.83,.31),1.05,.138,steel,.033,[rec(0,0,3.29,3.52,.152)])
    lips=merge(*[box(s*2.35,0,.842,.167,3.94,.225,steel,.028,.047) for s in (-1,1)])
    tabs=merge(*[box(s*1.31,2.422,1.021,.57,.44,.14,light,.03,.04) for s in (-1,1)])
    rib=merge(*[box(s*2.002,0,1.188,.326,3.34,.089,light,.039,.132) for s in (-1,1)])
    tongue=box(0,-2.48,.997,.945,.54,.126,light,.033,.075)
    return merge(frame,lips,tabs,rib,tongue)
def lever():
    return merge(line([(-2.1,-2.54,1.06),(-.75,-2.54,1.06),(-.54,-2.54,1.211),(.54,-2.54,1.211),(.75,-2.54,1.06),(2.89,-2.54,1.06),(2.953,-2.414,1.06),(2.953,2.135,1.06),(3.112,2.32,1.06),(3.43,2.32,1.06)],.087,light,24),rod((3.07,2.32,1.06),(3.57,2.32,1.06),.138,steel,24,.04))
 
def board():
    parts=[box(0,0,-.24,18.9,21,.24,material('0b2636'),.06,.365)]
    rng=np.random.default_rng(889)
    strip=material('286575',.32)
    for i in range(46):
        x=(i-22.5)*.114
        y=3.1+i*.07
        h=1+rng.random()*1.9
        parts.extend([paint(rec(x,(y+2.82)*.5,.023,y-2.82),.004,strip),
          paint([(x-.012,y),(x+.012,y),(x+h+.012,y+h),(x+h-.012,y+h)],.004,strip),
          paint(rec(x+h,(9.7+y+h)/2,.023,9.7-y-h),.004,strip),paint(circle(x+h,y+h,.044,10),.006,steel)])
    traces=merge(*parts[1:])
    parts.extend([morph(R(a),traces) for a in (90,180,270)])
    cap=merge(cyl(0,0,0,.242,.69,dark,.032),cyl(0,0,.69,.22,.032,steel,.011),
              paint(rec(0,0,.31,.035),.723,dark),paint(rec(0,0,.035,.31),.723,dark))
    parts.append(repeat(cap,[(-3.27,y,.01) for y in np.arange(-2.37,2.48,.607)]+[(x,3.26,.01) for x in np.arange(-2.5,2.6,.62)]))
    choke=merge(box(0,0,.01,.721,.7,.674,dark,.03,.068),box(0,0,.684,.415,.27,.013,steel),box(0,0,.697,.266,.056,.009,dark))
    parts.append(repeat(choke,[(-4.1,y,0) for y in np.arange(-2.42,2.8,.84)]+[(x,4.12,0) for x in np.arange(-2.62,2.77,.849)]))
    ram=merge(box(0,0,.007,.345,12.75,.65,black,.036,.041),box(0,0,.658,.115,12.4,.012,ebony),
         repeat(box(0,0,.672,.077,.041,.028,copper),[(0,i,0) for i in np.arange(-5.91,6,.114)]),
         box(0,0,.65,.27,.093,.12,steel))
    parts.append(repeat(ram,[(x,0,0) for x in [4.21,4.85,5.68,6.32]]))
    fin=merge(box(0,0,0,2.197,7.4,.37,black,.072,.16),
        repeat(box(0,0,.37,2.167,.118,1.3,dark,.031),[(0,y,0) for y in np.arange(-3.56,3.6,.23)]),
        box(-.34,0,1.67,.052,7.31,.018,green))
    parts.extend([morph(T(-6.12,0,0),fin),morph(T(0,5.98,0)@R(90),fin)])
    slot=merge(box(0,0,0,9.2,.455,.72,black,.053),box(0,0,.72,9.07,.297,.174,steel,.049),box(0,0,.894,8.81,.129,.007,black))
    parts.extend([morph(T(0,y,.01),slot) for y in [-5.06,-6.58,-8.89]])
    chiplet=merge(box(0,0,0,.86,.869,.135,black,.033),repeat(box(0,0,0,.154,.034,.098,steel),[(x,y,0) for x in [-.49,.49] for y in np.arange(-.315,.36,.083)]))
    parts.append(repeat(chiplet,[(x,-3.941,.015) for x in [-3.85,-1.54,1.54,3.83]]))
    parts.append(repeat(merge(box(0,0,0,.223,.09,.079,steel),box(0,0,.009,.135,.092,.084,copper)),[(x,y,.012) for x in np.arange(-3.45,3.45,.334) for y in [-3.063,-3.24,-4.60] if rng.random()<.7]))
    parts.extend([bolt(s*3.38,-3.685,.04) for s in [-1,1]])
    return merge(*parts)

def microbase():
    return merge(box(0,0,-.49,9.8,3.9,.49,pcb,.049,.12),
          repeat(merge(box(0,0,-.32,1.485,.98,.65,black,.084,.101),box(0,0,.33,1.16,.67,.016,dark),
            box(-.406,0,0,.205,.31,.83,gold,.032),box(-.406,-.062,-.41,.32,1.78,.122,copper)),
            [(x,y,0) for x in [-3.22,-1.61,0,1.61,3.22] for y in [0,1.22]]))

def microtop(off=0):
    return merge(box(0,0,.146,9.8,1.30,.434,green,.044,.064),
            box(0,0,.58,9.8,1.30,.094,printed,.014),box(0,0,.674,9.8,1.30,.44,green,.044,.061),
            repeat(cyl(.263,0,0,.553,.149,gold,.026,36),[(x,0,0) for x in [-3.22,-1.61,0,1.61,3.22]]))

def spring():
    # a formed contact with a rounded crown
    path=[(-.49,.58),(-.49,.902),(-.30,.996),(-.55,1.23),(-.459,1.367),(.045,1.716),(.14,1.862),(.22,1.9),(.321,1.9),(.432,1.804),(.388,1.706),(.284,1.788),(.221,1.788),(.146,1.621),(-.36,1.26),(-.123,.999),(-.18,.912),(-.327,.84),(-.327,.58)]
    return morph(X(90),extrude(path,-.157,.314,gold,.022))
