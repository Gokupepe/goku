"""Ghép lời đọc theo mốc từng cảnh + nhạc nền, rồi xuất MP4. Chạy: python3 mix.py out <file.mp4>"""
import json, subprocess, sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from scenes_fx import lead
o, mp4 = sys.argv[1], sys.argv[2]
D = json.load(open(f"{o}/html/durs.json")); T = round(sum(D), 3)
inp, flt, off = [], [], 0
for i, d in enumerate(D):
    ms = int((off + lead(i)) * 1000); inp += ["-i", f"{o}/vo_fast/{i}.wav"]
    flt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={ms}|{ms}[a{i}]"); off += d
flt.append("".join(f"[a{i}]" for i in range(len(D))) + f"amix=inputs={len(D)}:normalize=0,apad=whole_dur={T}[v]")
run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
run(*inp, "-filter_complex", ";".join(flt), "-map", "[v]", "-ac", "1", "-ar", "44100", f"{o}/vo.wav")
run("-i", f"{o}/vo.wav", "-i", f"{o}/piano_rv.wav", "-filter_complex",
    f"[0:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=44100,apad[v];[1:a]atempo=1.15,volume=0.13,afade=t=out:st={T-2.5}:d=2.5[m];"
    f"[v][m]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-15:TP=-2.5:LRA=11,aresample=44100,atrim=0:{T}[x]", "-map", "[x]", "-ar", "44100", f"{o}/mix.wav")
run("-framerate", "30", "-i", f"{o}/fr/%05d.jpg", "-i", f"{o}/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", mp4)
print(mp4, T, "giây")
