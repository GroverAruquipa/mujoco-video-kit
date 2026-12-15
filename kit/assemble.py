"""Join the scenes without re-encoding and make a 720p copy for e-mail.

    python3 kit/assemble.py <scenes_module> [output_name]

All scenes share size, frame rate and encoder settings, so the concat demuxer joins them with -c copy.
If the 1080p file is over MAX_MB (default 50), it is re-encoded once at CRF 18 to fit.
"""
import os, sys, runpy, subprocess, tempfile

ROOT = os.environ.get("VIDEO_ROOT", os.getcwd())
mod = runpy.run_path(sys.argv[1]); name = sys.argv[2] if len(sys.argv) > 2 else "video"
os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
out = os.path.join(ROOT, "output", f"{name}.mp4"); tmp = out + ".tmp.mp4"

with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
    for s in mod["ORDER"]:
        f = os.path.join(ROOT, "scenes", f"{s}.mp4")
        if not os.path.exists(f): sys.exit(f"missing scene {s}: render it with kit/scene.py")
        lst.write(f"file '{f}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy",
                "-movflags", "+faststart", "-f", "mp4", tmp], check=True)
os.replace(tmp, out)

if os.path.getsize(out) / 1e6 > float(os.environ.get("MAX_MB", 50)):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-crf", "18", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-f", "mp4", tmp], check=True)
    os.replace(tmp, out)

small = out.replace(".mp4", "_720p.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264",
                "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                "-f", "mp4", small + ".tmp"], check=True)
os.replace(small + ".tmp", small)
d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
print(f"{out}  {d:.1f} s  {os.path.getsize(out) / 1e6:.1f} MB;  720p {os.path.getsize(small) / 1e6:.1f} MB")
