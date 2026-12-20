const find=id=>document.getElementById(id);
const movie=find('movie'),watch=find('watch'),sharing=find('sharing'),shareLink=find('shareLink'),statusText=find('status');
watch.hidden=false;
movie.controls=false;
watch.onclick=async()=>{
  watch.hidden=true;
  movie.controls=true;
  try{await movie.play();}catch(e){statusText.textContent='浏览器无法预览时，可用“下载视频”保存后播放。';}
};
movie.onended=()=>{watch.hidden=false;movie.controls=false;};
sharing.onclick=async()=>{
  const address=location.origin+location.pathname;
  try{
    await navigator.clipboard.writeText(address);
    sharing.lastElementChild.textContent='链接已复制';
    setTimeout(()=>{sharing.lastElementChild.textContent='复制链接';},2300);
  }catch(e){
    shareLink.hidden=false;
    shareLink.value=address;
    shareLink.focus();shareLink.select();
    shareLink.onblur=()=>{shareLink.hidden=true;};
  }
};
