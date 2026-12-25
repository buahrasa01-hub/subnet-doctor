"""Render demo.mp4 from real assets + flite narration + burned captions.
Dev-only (Pillow + ffmpeg). Run: python3 tools/make_video.py
"""
import math, os, struct, subprocess, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
TMP = "/tmp/subnet-doctor-video"
os.makedirs(TMP, exist_ok=True)
FD = "/usr/share/fonts/truetype/dejavu/"

SCENES = [
    ("assets/images/1-hero-scores.png",
     "Bittensor eleven deleted Axon, Dendrite and Synapse, and archived the "
     "subnet template. Subnet Doctor is the preflight gate that tells you, "
     "before registration, exactly what will break. Fifty three rules, five "
     "categories, offline, zero dependencies."),
    ("assets/images/2-findings.png",
     "Run it on a legacy template subnet: thirty three out of one hundred. "
     "Migration zero. Removed APIs, a pre-v-eleven pin, hardcoded secrets, "
     "no replay guard. Every finding carries file and line evidence, why it "
     "matters, and a concrete fix. Some include an auto-fix diff."),
    ("assets/images/3-btauth-conformance.png",
     "And it does not just pattern match. The btauth conformance check "
     "verifies the official guide golden vector: the exact eight line "
     "payload, S S fifty eight checksums, the pinned ed twenty five five "
     "one nine signature, and tamper rejection. Fake auth headers, trusting "
     "the crypto header, and hashing re-serialized JSON are all flagged."),
    ("assets/images/4-ci-gate.png",
     "Port the same subnet to signed H T T P with receiver binding, nonce "
     "freshness and replay protection, and it scores one hundred. Put the "
     "min-score gate in C I, upload S A R I F to GitHub Code Scanning, and "
     "seventy seven tests keep it honest. It never executes your code, and "
     "needs no wallet, no network, no keys."),
    (None,
     "Subnet Doctor. The preflight every subnet runs before registration. "
     "Free C L I and GitHub Action today. Honest limit: one hundred means "
     "no known preflight blocker, not unexploitable."),
]

CAPTIONS = ['Bittensor 11 deleted Axon, Dendrite and Synapse. Subnet Doctor is the preflight gate: 53 rules, 5 categories, offline, zero dependencies.', 'Legacy template subnet: 33/100. Migration 0 — removed APIs, pre-v11 pin, hardcoded secrets, no replay guard. File:line evidence + concrete fixes.', 'btauth/1 conformance vs the official golden vector: 8-line payload, SS58 checksums, pinned ed25519 signature, tamper rejection. Fake X-BT-* headers flagged (MIG011-013).', 'Ported to signed HTTP: 100/100. CI min-score gate, SARIF to GitHub Code Scanning, 77 tests. Never executes your code; no wallet, network, or keys.', 'Subnet Doctor — the preflight every subnet runs before registration. Honest limit: 100 means no known blocker, not unexploitable.']


def wrap(text, width=72):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width:
            lines.append(cur); cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur: lines.append(cur)
    return lines


def scene_image(src, caption, idx):
    if src:
        im = Image.open(os.path.join(ROOT, src)).convert("RGB")
    else:
        im = Image.new("RGB", (1280, 720), (11, 16, 32))
        d = ImageDraw.Draw(im)
        logo = Image.open(os.path.join(ROOT, "assets/logo-512.png")).resize((300, 300))
        im.paste(logo, (490, 60))
        f = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 54)
        d.text((640, 400), "Subnet Doctor", font=f, fill=(226, 232, 240), anchor="ma")
        f2 = ImageFont.truetype(FD + "DejaVuSans.ttf", 27)
        d.text((640, 472), "github.com/buahrasa01-hub/subnet-doctor",
               font=f2, fill=(56, 189, 248), anchor="ma")
    # caption bar
    lines = wrap(caption)
    bar_h = 34 + 30 * len(lines)
    overlay = Image.new("RGB", (1280, bar_h), (5, 8, 18))
    im.paste(overlay, (0, 720 - bar_h))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FD + "DejaVuSans.ttf", 23)
    y = 720 - bar_h + 16
    for line in lines:
        d.text((640, y), line, font=f, fill=(241, 245, 249), anchor="ma")
        y += 30
    path = os.path.join(TMP, f"scene{idx}.png")
    im.save(path)
    return path


def narration(text, idx):
    path = os.path.join(TMP, f"voice{idx}.wav")
    safe = text.replace("'", "").replace(":", " ")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", f"flite=text='{safe}':voice=slt", path], check=True)
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path])
    return path, float(out)


def music(duration):
    path = os.path.join(TMP, "music.wav")
    sr = 44100
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
              [196.0, 246.94, 293.66], [164.81, 196.0, 246.94]]
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        frames = bytearray()
        for i in range(int(duration * sr)):
            t = i / sr
            chord = chords[int(t // 4) % len(chords)]
            fade = min(1.0, t / 2, max(0.0, (duration - t) / 3))
            v = sum(math.sin(2 * math.pi * f * t) for f in chord) / len(chord)
            frames += struct.pack("<h", int(0.05 * fade * v * 32767))
        w.writeframes(bytes(frames))
    return path


def main():
    parts, total = [], 0.0
    for i, (src, text) in enumerate(SCENES):
        img = scene_image(src, CAPTIONS[i], i)
        voice, dur = narration(text, i)
        dur += 0.7
        total += dur
        part = os.path.join(TMP, f"part{i}.mp4")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img,
            "-i", voice, "-t", f"{dur:.2f}", "-r", "30",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium",
            "-af", "apad", "-c:a", "aac", "-ar", "48000", "-ac", "2",
            "-shortest", part], check=True)
        parts.append(part)
        print(f"scene {i}: {dur:.1f}s")
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as fh:
        fh.write("".join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(TMP, "joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat",
                    "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    out = os.path.join(ROOT, "demo.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", joined, "-i", music(total),
        "-filter_complex",
        "[0:a]volume=1.0[v];[1:a]volume=0.5[m];[v][m]amix=inputs=2:duration=first[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
        "-movflags", "+faststart", out], check=True)
    print(f"demo.mp4 rendered: {total:.1f}s")


if __name__ == "__main__":
    main()
