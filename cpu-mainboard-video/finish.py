from wide import run
from pack import pack,probe,times
from pathlib import Path
import subprocess,time
def ready(i):
    if i<17:return Path(f'clip{i+1:02}.mp4').exists()
    src=f'clip{i:02}.mp4'
    if not Path(src).exists():return False
    try:return int(probe(src)['streams'][0]['nb_frames'])==times[i+1]-times[i]
    except (subprocess.CalledProcessError,KeyError):return False
for i in range(10,18):
    while not ready(i):
        time.sleep(2.)
    if i==17:pack('clip')
    run(i)
pack('wide')
