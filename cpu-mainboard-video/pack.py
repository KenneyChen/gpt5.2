from pathlib import Path
import subprocess,json,sys
from speech import lines
times,marks=json.load(open('timing.json'))
interval=[0,4,6,10,12,14,18]
seg=['焊盘与弹片','安装前的准备','如何确认方向','垂直放入插槽','压盖与锁杆','弹片如何保持接触']
def ts(n):return round(n*1000/24)
def stamp(n):
    ms=ts(n)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def docs():
    s=[]
    for i,row in enumerate(lines):
        at=[times[i],times[i]+marks[i],times[i+1]]
        for j,p in enumerate(row.split('|')):
            s.append(f'{1+i*2+j}\n{stamp(at[j])} --> {stamp(at[j+1])}\n{p.rstrip("，。")}\n')
    Path('/workspace/CPU-LGA-zh.srt').write_text('\n'.join(s))
    m=[';FFMETADATA1','title=CPU 如何精准对接主板？','comment=LGA 插槽结构及原理示意，安装时请参照主板说明书。']
    for i,part in enumerate(seg):
        m+=['[CHAPTER]','TIMEBASE=1/1000',f'START={ts(times[interval[i]])}',f'END={ts(times[interval[i+1]])}',f'title={part}']
    Path('chapters.metadata').write_text('\n'.join(m)+'\n')
def probe(src):
    return json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','stream=codec_name,codec_type,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate,duration,nb_frames:format=duration,size:chapter=start_time,end_time','-of','json',src]))
def pack(key):
    log=[]
    for i in range(18):
        name=f'{key}{i:02}.mp4'
        stream=probe(name)['streams'][0]
        assert int(stream['nb_frames'])==times[i+1]-times[i],(i,stream)
        assert stream['r_frame_rate']=='24/1'
        log.append('file '+name)
        log.append('duration %.9f'%((times[i+1]-times[i])/24))
    Path(key+'.list').write_text('\n'.join(log)+'\n')
    aspect='9x16' if key=='clip' else '16x9'
    out='/workspace/CPU-LGA-'+aspect+'.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',key+'.list','-i','mix.wav','-f','ffmetadata','-i','chapters.metadata','-map','0:v','-map','1:a','-map_chapters','2','-map_metadata','2','-metadata:s:a:0','language=zho','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',out],check=True)
    info=probe(out)
    assert len(info['chapters'])==6
    assert int(info['streams'][0]['nb_frames'])==times[-1]
    assert abs(float(info['streams'][1]['duration'])-times[-1]/24)<.03
    print(info,flush=True)
if __name__=='__main__':
    docs()
    for key in sys.argv[1:]:
        pack(key)
