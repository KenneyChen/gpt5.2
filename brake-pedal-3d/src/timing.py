from voice import sections
import soundfile as sf
F=25
T=0
cuts={};lines=[];beats={};lengths={}
for name,section in sections:
    cuts[name]=T
    start=T
    beats[name]=[]
    T+=.43 if name=='start' else .28
    for i,line in enumerate(section):
        f='wav/%s%d.wav'%(name,i)
        dur=sf.info(f).duration
        beats[name].append(round(T-start,3))
        lines.append((T,T+dur,name,i,line,f))
        T+=dur
        T+=.17 if line.endswith('，') else .32
    T=round((T+(.98 if name=='end' else .32))*F)/F
    lengths[name]=T-start
    if __name__=='__main__':print(name,start,round(T-start,2),beats[name])
if __name__=='__main__':print('Total',T,'seconds')
