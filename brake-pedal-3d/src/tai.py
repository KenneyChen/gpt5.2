from timing import *
import httpx,numpy as np,subprocess as sp,os
from concurrent.futures import ThreadPoolExecutor
os.makedirs('tw',exist_ok=True)
words="""輕踩煞車踏板
一噸多的車怎麼就慢下來了呢
你看，踏板就是一根槓桿
踩下去，踏板繞著上方的支點轉動
帶動支點旁的推桿往前移
假設腳這邊的力臂是推桿那邊的四倍
不計損耗，腳用一百牛頓
推桿就有四百牛頓的推力
不過，腳要移動更遠喔
接著，真空倍力器幫你出力
踩下踏板，空氣進入膜片的一側
另一側維持低壓
兩側的氣壓差推動膜片，幫你省力
這股合力推動煞車總泵裡的活塞
活塞通過補償孔，煞車油的壓力就升高了
煞車油很難被壓縮
壓力沿著油管，傳到車輪旁的煞車卡鉗
看這組固定式卡鉗
油壓推動兩側活塞
煞車皮從兩邊夾緊碟盤
碟盤跟著車輪一起轉，摩擦讓它們一起減速
地面對輪胎的摩擦力，讓整台車慢下來
動能大多轉換成了熱能
鬆開踏板，總泵活塞回位，油壓下降
煞車皮就不再夾緊碟盤了
再來複習一下
槓桿放大腳力，氣壓差輔助
煞車油傳遞壓力，靠摩擦減速""".splitlines()
def run(z):
 (a,b,n,i,s,f),line=z
 dst=f.replace('wav/','tw/')
 if os.path.exists(dst):return
 r=httpx.get('https://translate.google.com.tw/translate_tts',params={'client':'tw-ob','tl':'zh-TW','ie':'UTF-8','q':line},timeout=25)
 r.raise_for_status()
 x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','pipe:0','-ar','44100','-f','f32le','-'],input=r.content),dtype='<f4')
 ids=np.where(abs(x)>.008)[0];x=x[max(0,ids[0]-2400):ids[-1]+3600]
 k=len(x)/(44100*(b-a));print(n,i,round(k,2),flush=True)
 y=sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','44100','-i','pipe:0','-af','atempo='+str(k),'-f','f32le','-'],input=x.tobytes())
 sf.write(dst,np.frombuffer(y,dtype='<f4')[:round((b-a)*44100)],44100)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as ex:list(ex.map(run,zip(lines,words)))
