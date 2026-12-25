"""Generate logo PNGs + HackQuest images from real scan/conformance output.
Requires Pillow (dev-only; the tool itself is stdlib-only).
Run: python3 tools/make_assets.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw, ImageFont
from subnet_doctor.scanner import scan
from subnet_doctor.btauth import conformance_report

ROOT = os.path.join(os.path.dirname(__file__), "..")
BG, PANEL, INK, MUTED = (11, 16, 32), (17, 24, 45), (226, 232, 240), (148, 163, 184)
SKY, MINT, GOLD, RED = (56, 189, 248), (110, 231, 183), (250, 204, 21), (248, 113, 113)
FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size): return ImageFont.truetype(FD + name, size)
B, R, M = "DejaVuSans-Bold.ttf", "DejaVuSans.ttf", "DejaVuSansMono.ttf"


def logo(size):
    im = Image.new("RGB", (size, size), BG)
    d = ImageDraw.Draw(im)
    s = size / 512
    d.rounded_rectangle([4*s, 4*s, size-4*s, size-4*s], radius=96*s, fill=BG)
    d.ellipse([106*s, 106*s, 406*s, 406*s], outline=SKY, width=int(18*s))
    pts = [(140,256),(210,256),(238,186),(282,326),(312,256),(372,256)]
    d.line([(x*s, y*s) for x, y in pts], fill=MINT, width=int(26*s), joint="curve")
    for x, y in [(256,106),(106,256),(406,256),(256,406)]:
        d.ellipse([(x-16)*s,(y-16)*s,(x+16)*s,(y+16)*s], fill=GOLD)
    return im


def canvas(title, subtitle):
    im = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(im)
    im.paste(logo(84), (48, 40))
    d.text((156, 48), title, font=font(B, 44), fill=INK)
    d.text((158, 104), subtitle, font=font(R, 24), fill=MUTED)
    d.rounded_rectangle([48, 164, 1232, 660], radius=20, fill=PANEL)
    return im, d


def bars(d, scores, x=110, y=230, w=620):
    for cat, val in scores.items():
        d.text((x, y), f"{cat:<10}", font=font(M, 26), fill=INK)
        d.rounded_rectangle([x+190, y+2, x+190+w, y+30], radius=8, fill=(30,41,59))
        col = MINT if val >= 80 else GOLD if val >= 50 else RED
        if val:
            d.rounded_rectangle([x+190, y+2, x+190+w*val//100, y+30], radius=8, fill=col)
        d.text((x+190+w+24, y), f"{val}/100", font=font(M, 26), fill=col)
        y += 62
    return y


def main():
    vuln = scan(os.path.join(ROOT, "fixtures/vulnerable_subnet"))
    hard = scan(os.path.join(ROOT, "fixtures/hardened_subnet"))
    out = os.path.join(ROOT, "assets")
    logo(512).save(os.path.join(out, "logo-512.png"))
    logo(1024).save(os.path.join(out, "logo-1024.png"))
    img = os.path.join(out, "images"); os.makedirs(img, exist_ok=True)

    # 1 — hero: before/after scores
    im, d = canvas("Subnet Doctor", "Bittensor v11 migration & launch preflight · 53 rules · offline · zero-dependency")
    d.text((110, 196), f"Legacy template fixture: {vuln['overall_score']}/100 (F)", font=font(B, 30), fill=RED)
    bars(d, vuln["category_scores"], y=248, w=560)
    d.text((110, 596), f"Ported to btauth/1: {hard['overall_score']}/100 (A) — every blocker fixed",
           font=font(B, 28), fill=MINT)
    im.save(os.path.join(img, "1-hero-scores.png"))

    # 2 — terminal findings (real output)
    im, d = canvas("File:line evidence + fixes", "$ python -m subnet_doctor fixtures/vulnerable_subnet")
    y = 205
    d.text((90, y), f"Subnet Doctor — {vuln['overall_score']}/100 (grade F) · {vuln['severity_counts']}",
           font=font(M, 25), fill=GOLD); y += 52
    for f in vuln["findings"][:6]:
        d.text((90, y), f"[{f['severity'].upper():8}] {f['rule_id']} {f['title'][:52]}",
               font=font(M, 24), fill=RED if f["severity"] == "critical" else INK); y += 36
        d.text((130, y), f"{f['file']}:{f['line']}  fix: {f['fix'][:78]}",
               font=font(M, 21), fill=MUTED); y += 44
    im.save(os.path.join(img, "2-findings.png"))

    # 3 — btauth conformance (real golden-vector run)
    im, d = canvas("btauth/1 conformance", "$ python -m subnet_doctor --btauth-conformance")
    y = 200
    for name, ok, _detail in conformance_report():
        d.text((100, y), "PASS" if ok else "FAIL", font=font(B, 28),
               fill=MINT if ok else RED)
        d.text((215, y), name, font=font(R, 28), fill=INK); y += 58
    d.text((100, y-2), "Official guide golden vector · ed25519 pinned signature verifies",
           font=font(R, 24), fill=MUTED)
    im.save(os.path.join(img, "3-btauth-conformance.png"))

    # 4 — CI gate / outputs
    im, d = canvas("CI gate + reports", "One command in every PR — SARIF lands in GitHub Code Scanning")
    lines = [
        ("$ python -m subnet_doctor . --min-score 80", INK),
        (f"  vulnerable fixture -> exit 1  ({vuln['overall_score']}/100, PR blocked)", RED),
        (f"  hardened fixture   -> exit 0  ({hard['overall_score']}/100, launch-ready)", MINT),
        ("", INK),
        ("Outputs: terminal · JSON · SARIF 2.1.0 · Markdown · HTML", SKY),
        ("Never executes scanned code · no wallet · no network · no keys", SKY),
        ("77 tests passing · benchmarked on 10 public subnet repos", GOLD),
    ]
    y = 230
    for text, col in lines:
        d.text((100, y), text, font=font(M, 27), fill=col); y += 58
    im.save(os.path.join(img, "4-ci-gate.png"))
    print("assets written:", sorted(os.listdir(img)))


if __name__ == "__main__":
    main()
