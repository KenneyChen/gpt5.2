import time,subprocess
from concurrent.futures import ThreadPoolExecutor
from simplelabels import *
import subprocess as sp
heads=['煞車踏板如何讓車減速？','踏板是一根槓桿','踩踏板能省多少力？','真空倍力器','煞車油傳遞壓力','卡鉗怎麼夾緊碟盤？','摩擦讓車子慢下來','鬆開踏板之後','一腳煞車的四個步驟']
points=['腳力從哪裡來？','從踏板到車輪','槓桿原理','繞著支點轉動','推桿向前移動','力臂比   4 ∶ 1','腳力   100 N','推力   400 N','省力，但移動距離變長','真空輔助','空氣進入','另一側仍是低壓','氣壓差產生推力','總泵活塞前進','補償孔關閉','煞車油近乎不可壓縮','油壓傳到卡鉗','固定式卡鉗','兩側活塞向內推','煞車皮夾緊碟盤','碟盤與車輪一起減速','地面摩擦力向後','動能轉為熱能','活塞回位，油壓降低','解除夾緊','回顧煞車過程','槓桿放大腳力  ·  氣壓差助力','油壓傳遞  ·  摩擦煞車']
def draw(i):
 p='renders/%04d'%i
 n,t,m=json.load(open(p+'.json'));j=list(cuts).index(n);now=i/25
 k=max([0]+[u for u,(a,b,s) in enumerate(captions) if a<=now])
 w=[1120,1320,1460,1340,1920,1360,1480,1920,1920][j]
 x=[1360,986,912,960,960,960,1070,960,960][j]
 if j==6 and t>=8.08:x=1270;w=1280
 if j==7 and t>=3.44:w=1320
 im=Image.new('RGB',(1080,1920),'#080f19')
 h=round(1080*1080/w)
 pic=Image.open(p+'.jpg').crop((x-w//2,0,x+w//2,1080)).resize((1080,h),Image.Resampling.BILINEAR)
 y=826-h//2
 im.paste(pic,(0,y))
 g=Canvas(im)
 g.text(540,151,'汽 車 構 造    /    3D 科 普',36,aqua,'c')
 g.text(540,261,heads[j],77 if j else 76,white,'c')
 if j==1:
    for name,word in [('hinge','支點'),('rod','推桿')]:
        u,v=m[name];g.tag(((u-x)*1080/w+540,y+v*h/1080),259 if name=='hinge' else 913,488 if name=='hinge' else 795,word,gold,size=40)
 if j==2:
    g.text(829,974,'4 ∶ 1',74,gold,'c')
    g.text(829,1062,'力臂比示例',36,silver,'c')
 if j==5:
    for side in [-1,1]:
        u,v=m['oil'+str(side)];u=(u-x)*1080/w+540;v=y+v*h/1080
        g.arrow((u+side*49,v),(u-side*96,v),aqua,ramp(t,2,3))
 if j in [3,4,5,7]:g.text(540,1273,'剖面示意   ·   行程與間隙放大',29,mist,'c')
 g.text(540,1395,points[k],53,gold if j<4 else aqua,'c')
 a,b,s=captions[k]
 if a<=now<b:
    split=s.find('，')+1
    if split<4 or len(s)-split>12:split=(len(s)+1)//2
    ls=[s] if len(s)<=13 else [s[:split].rstrip('，'),s[split:]]
    for q,line in enumerate(ls):g.text(540,1575+(q-(len(ls)-1)/2)*91,line,62,white,'c')
 for l in range(9):g.box(90+l*101,1766,91,7,aqua if l<=j else mute,.95 if l<=j else .45)
 return g.finish()
for i in [250,550,1450]:draw(i).resize((270,480)).save('mobile%d.jpg'%i)
args=['ffmpeg','-nostdin','-y','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','25','-i','pipe:0','-i','taiwan.wav','-i','chapters.ffmeta','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-metadata:s:a:0','language=zho','-af','volume=1.2dB','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf','22','-maxrate','1820k','-bufsize','2800k','-g','50','-profile:v','high','-level','4.1','-c:a','aac','-b:a','192k','-movflags','+faststart','/workspace/简体版-竖屏.mp4']
proc=subprocess.Popen(args,stdin=subprocess.PIPE)
t0=time.time()
def get(j):return draw(j).tobytes()
with ThreadPoolExecutor(max_workers=2) as pool:
    for first in range(0,round(T*F),12):
        for i,b in enumerate(pool.map(get,range(first,min(round(T*F),first+12)))):
            proc.stdin.write(b)
        if first%120==0:print(first,'frames',round(time.time()-t0,2),flush=True)
proc.stdin.close()
assert proc.wait()==0
print('done',time.time()-t0)
