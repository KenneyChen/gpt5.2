from simplelabels import *
import time,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
def stamp(x):
    m=round(x*1000)
    return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
sub=''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(captions))
open('/workspace/简体版.srt','w',encoding='utf-8-sig').write(sub)
titles=['刹车踏板如何让车减速？','踏板是一根杠杆','力臂比和推力','真空助力器','制动主缸与制动液','固定式卡钳','车轮减速与能量转换','松开踏板','回顾四个步骤']
with open('chapters.ffmeta','w') as f:
    f.write(';FFMETADATA1\ntitle=刹车踏板如何让车减速？\n')
    for (key,start),s in zip(cuts.items(),titles):
        f.write(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(start*1000)}\nEND={round((start+lengths[key])*1000)}\ntitle={s}\n')
poster=frame('renders/0048',True)
poster.save('/workspace/简体版.jpg',quality=96,subsampling=0)
args=['ffmpeg','-nostdin','-y','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','pipe:0','-i','taiwan.wav','-i','chapters.ffmeta','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-metadata:s:a:0','language=zho','-af','volume=1.2dB','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf','22','-maxrate','1820k','-bufsize','2800k','-g','50','-profile:v','high','-level','4.1','-c:a','aac','-b:a','192k','-movflags','+faststart','/workspace/简体版-横屏.mp4']
proc=subprocess.Popen(args,stdin=subprocess.PIPE)
t0=time.time()
def get(j):return frame('renders/%04d'%j).tobytes()
with ThreadPoolExecutor(max_workers=2) as pool:
    for first in range(0,round(T*F),12):
        for i,b in enumerate(pool.map(get,range(first,min(round(T*F),first+12)))):
            proc.stdin.write(b)
        if first%120==0:print(first,'frames',round(time.time()-t0,2),flush=True)
proc.stdin.close()
assert proc.wait()==0
print('done',time.time()-t0)
