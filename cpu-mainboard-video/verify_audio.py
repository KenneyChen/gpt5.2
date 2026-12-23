from scipy.io import wavfile
from scipy.signal import resample_poly
from pack import times,lines
import sherpa_onnx as sh
import numpy as np,sys
asr=sh.OfflineRecognizer.from_sense_voice(model="asr-model.int8.onnx",tokens="asr-tokens.txt",num_threads=2,language="zh")
from pathlib import Path
for i in range(len(times)-1):
    if len(sys.argv)>1 and i not in [int(a) for a in sys.argv[1:]]:continue
    s=asr.create_stream()
    src=next(p for p in [Path(f'sp{i}v4.wav'),Path(f'sp{i}v3.wav'),Path(f'sp{i}v2.wav'),Path(f'sp{i}.wav')] if p.exists())
    r,b=wavfile.read(src)
    y=np.pad(resample_poly(b,16000,r),(4000,6000))
    s.accept_waveform(16000,y)
    asr.decode_stream(s)
    print(i,s.result.text,flush=True)
