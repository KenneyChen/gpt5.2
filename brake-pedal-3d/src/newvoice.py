from timing import *
import glob,os,sherpa_onnx as so,numpy as np,sys
from pathlib import Path
from scipy import signal
p=glob.glob('kokoro-*/')[0]
l=open(p+'lexicon-zh.txt').read().replace('杆 ㄍ ㄢ 1\n','杆 ㄍ ㄢ 3\n').replace('差 ㄔ ㄚ 4\n','差 ㄔ ㄚ 1\n').replace('得 ㄉ ㄜ 5\n','得 ㄉ ㄜ 2\n').replace('地 ㄉ ㄜ 5\n','地 ㄉ ㄧ 4\n').replace('一 ㄧ 1\n','一 ㄧ 4\n')
open('zh.txt','w').write(l)
c=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=p+'model.int8.onnx',voices=p+'voices.bin',tokens=p+'tokens.txt',data_dir=p+'espeak-ng-data',lexicon='zh.txt',dict_dir=p+'dict',lang='zh'),num_threads=2))
tts=so.OfflineTts(c)
def make(line,sid,sp):
    a=tts.generate(line,sid=sid,speed=sp)
    x=np.asarray(a.samples)
    ids=np.where(abs(x)>.0035)[0]
    r=a.sample_rate
    x=x[max(0,ids[0]-int(.063*r)):min(len(x),ids[-1]+int(.093*r))]
    return signal.resample_poly(x,44100,r)
if __name__=='__main__' and sys.argv[1]=='trial':
    pp=glob.glob('sherpa-onnx-sense*/')[0]
    model=so.OfflineRecognizer.from_sense_voice(model=pp+'model.int8.onnx',tokens=pp+'tokens.txt',num_threads=2,language='zh',use_itn=True)
    for sid in [0,3,11,19,25,40,49,61,70,78,87,92,102]:
        x=make('轻轻踩下刹车踏板，脚要移动更远的距离。松开踏板，主缸活塞回位，液压下降。',sid,1.)
        s=model.create_stream()
        s.accept_waveform(16000,signal.resample_poly(x,160,441))
        model.decode_stream(s)
        xx=x[:len(x)//1470*1470].reshape(-1,1470)
        spec=np.abs(np.fft.rfft(xx))[:,3:11]
        print(sid,round(len(x)/44100,2),round(np.median(np.argmax(spec,1)*30+90)),s.result.text,flush=True)
        sf.write('k%d.wav'%sid,x,44100)
if __name__=='__main__' and sys.argv[1]=='lines':
 import subprocess
 sid=int(sys.argv[2])
 folder='clear%d'%sid
 Path(folder).mkdir(exist_ok=True)
 for a,b,n,i,line,f in lines[int(sys.argv[4])::2]:
    dst=folder+'/'+os.path.basename(f)
    if os.path.exists(dst):continue
    dur=b-a
    x=make(line,sid,float(sys.argv[3]))
    target=round(dur*44100)
    k=len(x)/target
    print(n,i,line,round(dur,3),round(len(x)/44100,3),round(k,3),flush=True)
    if abs(k-1)>.029:
        out=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','pipe:0','-af','atempo=%.5f'%k,'-f','f32le','pipe:1'],input=x.astype('<f4').tobytes())
        x=np.frombuffer(out,dtype='float32').copy()
    x=x[:target]
    x[:400]*=np.linspace(0,1,400)
    x[-660:]*=np.linspace(1,0,660)
    sf.write(dst,x,44100)
