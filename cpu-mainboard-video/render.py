from movie import *
g=setup()
total=time.time()
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    start=time.time()
    file=f'clip{i:02}.mp4'
    cmd=f'ffmpeg -v error -y -f rawvideo -pixel_format rgba -video_size {W}x{H} -framerate 24 -i - -vf vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 16 -preset veryfast -threads 3 -an {file}'
    proc=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
    first,last=times[i],times[i+1]
    for frame in range(first,last):
        u=(frame-first)/(last-first-1)
        animate(g,i,u,frame)
        proc.stdin.write(g.read())
    proc.stdin.close()
    assert proc.wait()==0
    print('Rendered',file,round(time.time()-start,2),'sec','elapsed',round(time.time()-total,2),flush=True)
    g.clear()
