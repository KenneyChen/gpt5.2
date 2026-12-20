from labels import *
from tai import words
from opencc import OpenCC
cc=OpenCC('t2s')
captions[:]=[(a,b,cc.convert(s).replace('煞车','刹车')) for (a,b,_),s in zip(captions,words)]
old=Canvas.text
@lru_cache(500)
def trans(s):return cc.convert(s.replace('刹车片','煞車皮').replace('刹车盘','碟盤').replace('刹车','煞車').replace('真空助力器','真空倍力器').replace('制动液','煞車油').replace('制动主缸','煞車總泵').replace('主缸','總泵').replace('制动','煞車').replace('液压','油壓'))
def write(self,x,y,s,*args,**kwargs):return old(self,x,y,trans(s).replace('煞车','刹车'),*args,**kwargs)
Canvas.text=write
