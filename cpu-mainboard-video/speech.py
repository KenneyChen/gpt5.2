import numpy as np
from pathlib import Path
import sherpa_onnx as sh
from scipy.io import wavfile
lines=[
"一颗处理器，底下有上千个触点。|装进主板时，怎么让它们一一对齐？",
"把处理器翻过来。|看到这些平坦的金色小圆片了吗？",
"再看主板。|插槽里密密麻麻的，其实是有弹性的金属片。",
"这种设计叫做触点阵列封装。|每个焊盘，都对应插槽里的一枚弹片。",
"动手前，先断电，做好防静电准备。|再查主板的支持列表，确认处理器兼容。",
"松开锁杆，抬起压盖。|拿处理器时只捏边缘，别碰焊盘和弹片。",
"先看这个金色小三角。|它标出了第一号触点所在的角。",
"在插槽上找到对应的标记。|让两个角朝向同一边，方向就确定了。",
"再看侧边。处理器上的缺口，|正好能避开插槽内侧的凸块。",
"如果转错了方向，凸块就会挡住边缘。|这时候要拿起来重新对准，千万别硬压。",
"对准以后，保持水平，垂直轻放。|检查四个角，看看有没有哪一边翘起来。",
"为什么不能贴着插槽来回推？|因为横向的力，很容易把细小的弹片刮弯。",
"确认放平后，合上金属压盖。|再按主板说明，把锁杆压进卡扣。",
"锁杆带动压盖，压住处理器的边缘。|把接触的地方放大，你就能看清了。",
"压力让弹片稍稍弯曲。|弹片的回弹力，又让尖端紧贴焊盘。",
"即使各处高度有一点差别，|每枚弹片也能各自弯曲，补偿这点偏差。",
"通电后，有些触点负责供电和接地，|还有些触点，负责传递信号。",
"所以，三角标记定方向，缺口帮你对准。|最后，靠压盖和弹片保持接触。"
]
root='vits-melo-tts-zh_en/'
def model():
    v=sh.OfflineTtsVitsModelConfig(model=root+'model.onnx',tokens=root+'tokens.txt',lexicon=root+'lexicon.txt',dict_dir=root+'dict',noise_scale=.48,noise_scale_w=.55)
    return sh.OfflineTts(sh.OfflineTtsConfig(model=sh.OfflineTtsModelConfig(vits=v,num_threads=3),rule_fsts=root+'new_heteronym.fst'))
if __name__=='__main__':
    tts=model()
    dur=0
    for i,line in enumerate(lines):
        st=line.replace('|','').replace('重对','重新对准')
        name=Path(f'sp{i}v2.wav' if '弹片' in st else f'sp{i}.wav')
        st=st.replace('弹片','谭片')
        if not name.exists():
            out=tts.generate(st,speed=1.06)
            a=np.array(out.samples,dtype='f')
            sr=out.sample_rate
            nz=np.where(abs(a)>.008)[0]
            a=a[max(0,nz[0]-1800):nz[-1]+3000]
            wavfile.write(name,sr,a)
        sr,a=wavfile.read(name)
        dur+=len(a)/sr+.45
        print(i,round(len(a)/sr,2),round(dur,2),line,flush=True)
