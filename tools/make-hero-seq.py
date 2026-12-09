# Builds a hero frame sequence (WebP frames packed in one file, coarse frames first) from a hero video.
# Dev tool, not part of the build. Needs ffmpeg with libwebp.
#   python3 tools/make-hero-seq.py site/assets/hero-desktop-original.mp4 site/assets/hero-seq-d 10 1120 630 45
# writes site/assets/hero-seq-d.bin and site/assets/hero-seq-d.json (the format js/hero-v4.js reads).
import glob, json, os, subprocess, sys, tempfile

src, out, fps, w, h, q = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
tmp = tempfile.mkdtemp()
subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps={fps},scale={w}:{h}:flags=lanczos",
                "-c:v", "libwebp", "-quality", str(q), "-compression_level", "5", os.path.join(tmp, "f%04d.webp")], check=True)
frames = sorted(glob.glob(os.path.join(tmp, "f*.webp")))
n = len(frames)
# coarse to fine: every 32nd frame and the last one first, then every 16th, 8th ... so any scroll position has a near frame early
order, seen = [], set()
for step in (32, 16, 8, 4, 2, 1):
    for i in list(range(0, n, step)) + ([n - 1] if step == 32 else []):
        if i not in seen: seen.add(i); order.append(i)
sizes = []
with open(out + ".bin", "wb") as f:
    for i in order:
        data = open(frames[i], "rb").read(); sizes.append(len(data)); f.write(data)
json.dump({"w": w, "h": h, "fps": fps, "n": n, "order": order, "sizes": sizes}, open(out + ".json", "w"), separators=(",", ":"))
print(f"{n} frames, {sum(sizes) / 1e6:.1f} MB -> {out}.bin")
