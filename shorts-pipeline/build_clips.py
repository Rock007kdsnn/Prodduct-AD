#!/usr/bin/env python3
"""Stream-clips pipeline: transcript -> moment selection -> captioned 9:16 4K clips.

Usage:
  python3 build_clips.py transcribe <video.mp4> [start end]   # word-level JSON
  python3 build_clips.py sfx                                  # synthesize SFX wavs
  python3 build_clips.py ass <clip.json> <out.ass>            # caption track
  python3 build_clips.py render <spec.json>                   # render one clip
"""
import json, math, os, subprocess, sys

W, H = 2160, 3840
TTF = "/workspace/shorts/fonts/anton-latin-400.ttf"
GREEN = "#3ddc5f"
CYAN  = "#2ee6d6"
WHITE = "#ffffff"
SFX_DIR = "/workspace/shorts/work/sfx"

# ---------------- transcription ----------------

def transcribe(video, start=None, end=None):
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    kwargs = {}
    if start is not None:
        kwargs["clip_timestamps"] = f"{start},{end or 1e9}"
    segments, info = model.transcribe(video, word_timestamps=True, vad_filter=True,
                                      vad_parameters={"min_silence_duration_ms": 350})
    words, sgs = [], []
    for s in segments:
        sgs.append({"start": round(s.start,2), "end": round(s.end,2), "text": s.text})
        for w in (s.words or []):
            words.append({"start": round(w.start,2), "end": round(w.end,2),
                          "word": w.word.strip(), "prob": round(w.probability,2)})
    out = {"video": video, "language": info.language, "duration": info.duration,
           "segments": sgs, "words": words}
    json.dump(out, open("/workspace/shorts/work/transcript.json", "w"), indent=1)
    print("words:", len(words), "lang:", info.language, "dur:", info.duration)

# ---------------- sfx ----------------

def synth_sfx():
    import numpy as np
    from scipy.signal import butter, sosfilt
    from scipy.io import wavfile
    SR = 48000
    os.makedirs(SFX_DIR, exist_ok=True)
    def bp(x, lo, hi):
        sos = butter(4, [lo/(SR/2), hi/(SR/2)], btype="band", output="sos")
        return sosfilt(sos, x)
    def lp(x, fc):
        return sosfilt(butter(4, fc/(SR/2), btype="low", output="sos"), x)
    rng = np.random.default_rng(42)
    # whoosh (rise)
    n = int(0.7*SR); t = np.linspace(0,1,n)
    x = bp(rng.normal(0,1,n), 400, 4000) * np.sin(np.pi*t)**2
    wavfile.write(f"{SFX_DIR}/whoosh.wav", SR, (x*0.5*32767).astype(np.int16))
    # pop (caption pop)
    n = int(0.12*SR); t = np.arange(n)/SR
    f = 900*np.exp(-t*18)+180
    x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
    x += 0.3*bp(rng.normal(0,1,n), 1500, 5000)*np.exp(-t*40)
    wavfile.write(f"{SFX_DIR}/pop.wav", SR, (x*0.4*32767).astype(np.int16))
    # impact (payoff)
    n = int(1.2*SR); t = np.arange(n)/SR
    f = 90*np.exp(-t*3)+38
    x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)
    x += 0.25*lp(rng.normal(0,1,n), 300)*np.exp(-t*7)
    wavfile.write(f"{SFX_DIR}/impact.wav", SR, (x*0.6*32767).astype(np.int16))
    # riser (into payoff)
    n = int(1.4*SR); t = np.linspace(0,1,n)
    x = bp(rng.normal(0,1,n), 300, 2500)*(t**2.4)*0.55
    wavfile.write(f"{SFX_DIR}/riser.wav", SR, (x*32767).astype(np.int16))
    print("sfx ready")

# ---------------- captions (ASS) ----------------

def ass_escape(t):
    return t.replace("{", "(").replace("}", ")").replace("\n", "\\N")

EMPH = {"BANNED","BAN","SHOCKED","NO","NO!","TROLL","WAIT","WHAT","REALLY","INSANE","CRAZY",
        "BROKE","BANNED!","LIES","STOP","SERIOUSLY","WOW","LOL","HAHA","NEVER","WHY"}

def build_ass(spec, out_path, words, clip_start, clip_dur):
    """spec: {keywords_cyan:[], hook_words:[]} — green default, cyan emphasis."""
    cyan_kw = {k.upper() for k in spec.get("keywords_cyan", [])}
    lines = []
    idx = 0
    group = []
    # group words into caption chunks of <=3 words / <=0.9s, break on gaps>0.35s
    for w in words:
        rel = w["start"] - clip_start
        if rel < -0.01: continue
        if rel > clip_dur: break
        if group and (w["start"] - group[-1]["end"] > 0.35 or len(group) >= 3
                      or w["end"] - group[0]["start"] > 1.1):
            lines.append(group); group = []
        group.append(w)
    if group: lines.append(group)

    def ts(t):
        t = max(0, t)
        h = int(t//3600); m = int(t%3600//60); s = t%60
        return f"{h}:{m:02d}:{s:05.2f}"

    ev = []
    for grp in lines:
        t0, t1 = grp[0]["start"] - clip_start, grp[-1]["end"] - clip_start
        t0, t1 = max(0, t0), min(clip_dur, t1 + 0.08)
        if t1 - t0 < 0.12: t1 = t0 + 0.12
        parts = []
        n = len(grp)
        for i, w in enumerate(grp):
            u = w["word"].upper().strip(",.?!\"'")
            raw = w["word"]
            if u in cyan_kw or any(k in u for k in cyan_kw if len(k) > 2):
                col = CYAN
            elif u in EMPH:
                col = CYAN
            else:
                col = GREEN
            wt0 = w["start"] - clip_start - t0
            pop = (i == n - 1) or u in EMPH or u in cyan_kw
            if pop:
                txt = r"{\fscx60\fscy60\t(0,110,\fscx112\fscy112)\t(110,220,\fscx100\fscy100)}"
            else:
                txt = r"{\fscx80\fscy80\t(0,90,\fscx100\fscy100)}"
            parts.append(f"{txt}{ass_escape(raw)}")
        ev.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{{\\an2\\pos(1080,3050)\\bord7\\shad3\\blur0.6\\1c&H5FDC3D&\\3c&H000000&\\4c&H000000&}}" + " ".join(parts))
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 2160
PlayResY: 3840
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,4,0,1,7,3,2,120,120,320,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(out_path, "w").write(header + "\n".join(ev) + "\n")
    return len(ev)

# ---------------- render ----------------

def render(spec_path):
    spec = json.load(open(spec_path))
    src = spec["video"]; t0 = spec["start"]; dur = spec["end"] - spec["start"]
    words = json.load(open(spec.get("transcript", "/workspace/shorts/work/transcript.json")))["words"]
    words = [w for w in words if t0 - 0.5 <= w["start"] < spec["end"]]
    ass = spec["out"].replace(".mp4", ".ass")
    n = build_ass(spec, ass, words, t0, dur)
    vf = (f"crop=ih*9/16:ih:(iw-ih*9/16)/2:ih*0.02,"
          f"scale={W}:{H}:flags=lanczos,"
          f"unsharp=5:5:0.3:5:5:0.0,"
          f"subtitles={ass}:fontsdir=/workspace/shorts/fonts,"
          f"format=yuv420p")
    fc = ""
    src_fps = float(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0",src],capture_output=True,text=True).stdout.strip().split("/")[0]) if False else spec.get("src_fps", 30)
    a_in = f"[0:a]"
    filt = f"[0:v]{vf}[v]"
    # audio: dialogue + sfx at hook + payoff
    mix = f"{a_in}aresample=48000,pan=stereo|c0=c0|c1=c0[d0];"
    if spec.get("sfx"):
        k = 1
        for s in spec["sfx"]:
            st = s["at"] - t0
            if st < 0 or st > dur: continue
            vol = s.get("vol", 0.5)
            mix += f"[{k}:a]aresample=48000,adelay={int(st*1000)}|{int(st*1000)},volume={vol}[s{k}];"
            k += 1
        mix += "[d0]" + "".join(f"[s{i}]" for i in range(1, k)) + f"amix=inputs={k}:duration=first:normalize=0[d]"
    else:
        mix += "[d0]anull[d]"
    cmd = ["ffmpeg","-y","-loglevel","error",
           "-ss", str(t0), "-t", str(dur), "-i", src]
    for s in spec.get("sfx", []):
        cmd += ["-i", f"{SFX_DIR}/{s['name']}.wav"]
    fps = spec.get("fps", min(60, src_fps))
    cmd += ["-filter_complex", filt + ";" + mix,
            "-map","[v]","-map","[d]",
            "-c:v","libx264","-preset","slow","-crf","17","-profile:v","high","-level","5.2",
            "-r", str(fps), "-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","256k","-movflags","+faststart",
            spec["out"]]
    subprocess.run(cmd, check=True)
    print("rendered", spec["out"], "captions:", n)

if __name__ == "__main__":
    a = sys.argv[1]
    if a == "transcribe": transcribe(sys.argv[2], *map(float, sys.argv[3:]) or None)
    elif a == "sfx": synth_sfx()
    elif a == "ass": build_ass(json.load(open(sys.argv[2])), sys.argv[3], json.load(open("/workspace/shorts/work/transcript.json"))["words"], 0, 15)
    elif a == "render": render(sys.argv[2])
