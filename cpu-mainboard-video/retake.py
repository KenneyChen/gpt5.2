from speech import *
from pack import times,marks
import subprocess
tts=model()
retakes={
0:['一颗处理器的底下，有上千个触点。','装进主板时，怎么让它们，一一对齐？'],
4:['动手之前，先切断电源，做好防静电准备。','再查主板的支持列表，确认处理器兼容。'],
5:['先松开锁杆，抬起压盖。','拿处理器时，只捏边缘。别碰焊盘和谭片。'],
9:['如果转错了方向，凸块就会挡住边缘。','这时候要拿起来重新对准。千万别硬压。'],
10:['对准以后，保持水平。垂直轻放。','检查四个角，看看有没有哪一边翘起来。'],
13:['锁杆带动压盖，压住处理器的边缘。','把接触的地方放大，你就能看清了。'],
14:['压力让谭片稍稍弯曲。','谭片的回弹力，又让尖端，紧贴焊盘。'],
17:['所以，三角标记定方向，缺口帮你对准。','最后，靠压盖和谭片保持接触。']}
retakes={9:['如果转错方向，凸块就会挡住边缘。','要拿起来重新对准，别用力往下压。'],
         10:['对准以后，保持水平，垂直放下去。','再检查四个角，看看有没有哪一边翘起来。'],
         14:['压力让谭片稍微弯曲。','谭片向上回弹，尖端就能紧贴焊盘。'],
         17:['三角标记确定方向，缺口帮你对准。','最后，靠压盖和谭片，保持接触。']}
retakes={9:['如果转错方向，凸块就会挡住边缘。','拿起来重新对准。千万不要用力按压。']}
for i,sp in retakes.items():
    chunks=[]
    for j,s in enumerate(sp):
        out=tts.generate('，'+s,speed=.96)
        sr=out.sample_rate
        a=np.array(out.samples,dtype='f')
        nz=np.where(abs(a)>.007)[0]
        a=a[max(0,nz[0]-2200):nz[-1]+2800]
        dur=marks[i]/24-.2 if not j else (times[i+1]-times[i]-marks[i])/24-(.35 if i!=17 else 1.26)
        if len(a)/sr>dur+.028:
            x=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',f'atempo={len(a)/sr/dur}','-f','f32le','-'],input=a.tobytes(),stdout=subprocess.PIPE,check=True)
            a=np.frombuffer(x.stdout,dtype='f')
        chunks.append(a)
        if not j:chunks.append(np.zeros(max(int(sr*(dur+.05))-len(a),500),'f'))
    wavfile.write(f'sp{i}v4.wav',sr,np.concatenate(chunks))
    print(i,len(np.concatenate(chunks))/sr,flush=True)
