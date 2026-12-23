from typography import *
from pathlib import Path
import sys,subprocess,time
def splitline(l):
    l=l.rstrip('，。')
    if len(l)<=13:return [l]
    pos=[k for k in range(2,len(l)-1) if l[k] in '，。']
    if pos:
        k=min(pos,key=lambda k:abs(k-len(l)/2))
        return [l[:k],l[k+1:]]
    for w in ['金色小圆片','第一号触点','处理器','插槽','主板','哪一边','支持列表']:
        if w in l and 3<=l.index(w)<12:
            k=l.index(w)
            return [l[:k],l[k:]]
    return [l[:8],l[8:]]
def wide(i,j):
    page=Image.new('RGBA',(1920,1080),'#050d19')
    d=ImageDraw.Draw(page)
    d.rounded_rectangle((806,47,1875,1033),radius=45,fill=(0,0,0,0),outline='#243846',width=3)
    page.alpha_composite(branding().crop((60,0,347,80)),(73,63))
    d.text((360,102),' /   LGA 结构示意',fill='#95acbc',font=font(28,False),anchor='lm')
    c=red if i in [9,11] else gold if i in [6,7,8] else mint
    a,b=heads[i]
    if i==17:a='从定位'
    d.text((86,280),a,font=font(102),fill=white,anchor='lm')
    d.text((86,413),b,font=font(102),fill=c,anchor='lm')
    d.text((91,552),subheads[i],font=font(37,False),fill='#aec6d5',anchor='lm')
    lines1=splitline(lines[i].split('|')[j])
    d.line((93,638,703,638),fill='#284655',width=2)
    for k,txt in enumerate(lines1):
        d.text((88,731+69*k),txt,fill=white,font=font(min(47,int(659/len(txt)))),anchor='lm')
    ch=max(k for k,b0 in enumerate(groups) if i>=b0)
    page.alpha_composite(foot(ch).crop((78,0,1006,120)).resize((643,83),Image.Resampling.LANCZOS),(87,920))
    d.rounded_rectangle((92+106*ch,933,190+106*ch,938),radius=3,fill=mint)
    page.save(f'w{i:02}-{j}.png',compress_level=1)
def run(i):
    for j in range(2):wide(i,j)
    mix=f"[0:v]crop=1080:1000:0:430,pad=1920:1080:800:40,setsar=1[v];[v][1:v]overlay=0:0:enable='lt(n,{splits[i]})'[k];[k][2:v]overlay=0:0:enable='gte(n,{splits[i]})'"
    if i==17:mix+=",fade=out:st=6.86:d=0.34"
    t0=time.time()
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',f'clip{i:02}.mp4','-i',f'w{i:02}-0.png','-i',f'w{i:02}-1.png','-filter_complex_threads','1','-filter_complex',mix,'-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-preset','veryfast','-threads','3',f'wide{i:02}.mp4'],check=True)
    print('Wide',i,round(time.time()-t0,2),flush=True)
if __name__=='__main__':
    for i in range(int(sys.argv[1]),int(sys.argv[2])):
        run(i)
