"""Phonetic ASR for time-reference only; never used as subtitle text."""
from pathlib import Path
import numpy as np,subprocess,json
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parents[1]
b=subprocess.run(['ffmpeg','-v','error','-i',str(P/'audio/recordings/S01E03-narration-original.wav'),'-f','f32le','-ar','16000','-ac','1','-'],capture_output=True,check=True).stdout
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
segments,_=m.transcribe(np.frombuffer(b,dtype=np.float32),language='hi',word_timestamps=True,beam_size=1,condition_on_previous_text=False)
out=[]
for s in segments:
 row={'start':s.start,'end':s.end,'text':s.text,'words':[{'start':w.start,'end':w.end,'word':w.word} for w in (s.words or [])]}
 out.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
 (P/'review/phonetic-timing.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
(P/'review/asr.done').write_text('complete\n')
