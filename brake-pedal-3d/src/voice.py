import sherpa_onnx as so, soundfile as sf, numpy as np, os, json
from pathlib import Path
sections=[
('start',[
'轻轻踩下刹车踏板，',
'为什么就能让一吨多的汽车慢下来？']),
('pedal',[
'先看踏板。它其实是一根杠杆。',
'踩下去，踏板绕着上方的支点转动，',
'带动靠近支点的推杆向前移动。']),
('lever',[
'假设脚踩这边的力臂，是推杆那边的四倍。',
'忽略损耗，脚用一百牛顿的力，',
'推杆就能得到四百牛顿的推力。',
'代价是，脚要移动更远的距离。']),
('boost',[
'接下来，真空助力器再帮你推一把。',
'踩下踏板时，空气进入膜片的一侧，',
'另一侧仍然保持低压。',
'两侧的气压差推动膜片，帮你一起出力。']),
('master',[
'这股合力，推动制动主缸里的活塞。',
'活塞越过补偿孔后，制动液的压力开始升高。',
'制动液几乎不能被压缩，',
'压力就沿着管路，传到车轮旁的刹车卡钳。']),
('clamp',[
'看这个固定式卡钳。',
'液压推动两侧的活塞，',
'刹车片从两面夹紧刹车盘。']),
('friction',[
'刹车盘跟着车轮一起转，摩擦让它们一起减速。',
'地面对轮胎的摩擦力，让整辆车慢下来。',
'车子的动能，主要变成了热量。']),
('return',[
'松开踏板，主缸活塞回位，液压下降，',
'刹车片也就不再夹紧刹车盘。']),
('end',[
'回顾一下这四步。',
'杠杆放大脚力，气压差提供助力，',
'制动液传递压力，摩擦实现制动。'])]
if __name__=='__main__':
    p='vits-melo-tts-zh_en/'
    c=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=p+'model.onnx', tokens=p+'tokens.txt',lexicon='lexicon.txt',dict_dir=p+'dict',noise_scale=.44,noise_scale_w=.50),num_threads=3))
    tts=so.OfflineTts(c)
    Path('wav').mkdir(exist_ok=True)
    for name,lines in sections:
        for i,line in enumerate(lines):
            f='wav/%s%d.wav'%(name,i)
            if os.path.isfile(f):continue
            a=tts.generate(line,sid=0,speed=.945)
            x=np.array(a.samples)
            r=a.sample_rate
            ids=np.where(abs(x)>.013)[0]
            x=x[max(0,ids[0]-int(r*.060)):ids[-1]+int(r*.115)]
            x[:500]*=np.linspace(0,1,500)
            x[-600:]*=np.linspace(1,0,600)
            print(f,len(x)/r,line,flush=True)
            sf.write(f,x,r)
