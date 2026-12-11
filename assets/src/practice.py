"""Screenshots of the practice tools for the README artwork (plates 07 and 08).

    python assets/src/practice.py

Runs the DEMO-STUDY example and the skills' own examples into a scratch folder, renders their
real outputs (Word and PowerPoint through LibreOffice, HTML reports through Chromium with
assets/src/shoot_page.js) and writes PNGs to assets/src/screens/practice/, which make_art.py
embeds. Needs LibreOffice (soffice), pdftoppm, Node with Playwright, Tesseract (vie+eng),
python-docx, python-pptx and openpyxl. Every input is simulated or fictional.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "skills"
OUT = ROOT / "assets" / "src" / "screens" / "practice"
PY = sys.executable
ENV = {"PYTHONDONTWRITEBYTECODE": "1"}


def run(*args, cwd=None, ok=(0,)):
    import os
    env = dict(os.environ, **ENV)
    r = subprocess.run([str(a) for a in args], cwd=cwd, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode not in ok:
        raise SystemExit("failed: {}\n{}{}".format(" ".join(map(str, args)), r.stdout, r.stderr))
    return r.stdout


def trim(im, pad=24, bg=(255, 255, 255)):
    im = im.convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, bg)).getbbox()
    if not box:
        return im
    l, t, r, b = box
    return im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))


def cut(im, frac):
    """Crop at the last fully white row above `frac` of the height, so no line of text is cut in half."""
    g = im.convert("L")
    y = int(im.height * frac)
    while y > im.height // 4:
        row = g.crop((0, y, im.width, y + 1))
        if row.getextrema()[0] > 245:
            break
        y -= 1
    return im.crop((0, 0, im.width, y))


def cut_at_rule(im, frac, light=235, share=0.6):
    """Crop just above the last table rule (a row mostly darker than `light`) above `frac` of the height."""
    g = im.convert("L")
    y = int(im.height * frac)
    while y > im.height // 4:
        dark = sum(g.crop((0, y, im.width, y + 1)).histogram()[:light])
        if dark > share * im.width:
            break
        y -= 1
    return im.crop((0, 0, im.width, y - 1))


def render(office: Path, tmp: Path, pages, dpi=110):
    """Pages of a .docx or .pptx as images, through LibreOffice and pdftoppm."""
    d = tmp / ("r-" + office.stem + "-" + office.parent.name)
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(office, d / office.name)
    run("soffice", "--headless", "--convert-to", "pdf", office.name, cwd=d)
    out = []
    for p in pages:
        run("pdftoppm", "-r", dpi, "-f", p, "-l", p, "-png", "-singlefile", office.stem + ".pdf", "p%d" % p, cwd=d)
        out.append(Image.open(d / ("p%d.png" % p)).convert("RGB"))
    return out


def shoot(html: Path, png: Path, width=1180):
    run("node", ROOT / "assets" / "src" / "shoot_page.js", html, png, width)
    return trim(Image.open(png), pad=8)


def save(im, name, width=None):
    if width and im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / (name + ".png"), optimize=True)
    print("assets/src/screens/practice/{}.png {}x{}".format(name, im.width, im.height))


def synthetic_ct(path: Path):
    """A drawn screenshot of a viewer: a light header with fictional identifiers above a CT-like image."""
    im = Image.new("L", (900, 760), 8)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 110), fill=228)
    d.ellipse((150, 150, 750, 700), fill=60)
    d.ellipse((190, 190, 710, 660), fill=25)
    for x0 in (240, 500):
        d.ellipse((x0, 320, x0 + 160, 490), fill=150 if x0 == 240 else 30)
    d.ellipse((290, 380, 330, 420), fill=235)
    d.rectangle((420, 260, 480, 580), fill=110)
    font = None
    for cand in ("DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Arial.ttf", "arial.ttf"):
        try:
            font = ImageFont.truetype(cand, 22)
            break
        except OSError:
            continue
    font = font or ImageFont.load_default()
    for y, text in ((14, "NGUYEN VAN AN"), (44, "PID: 20231456"), (74, "DOB: 12/03/1958")):
        d.text((20, y), text, fill=20, font=font)
    for y, text in ((14, "CT SINUS AXIAL"), (44, "W:2000 L:400")):
        d.text((660, y), text, fill=20, font=font)
    im.convert("RGB").save(path)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="practice-"))
    # 07 · DEMO-STUDY: protocol → analysis → abstract → talk.
    run("sh", ROOT / "examples" / "demo-study" / "check.sh")
    X = ROOT / "examples" / "demo-study"
    crf = render(X / "protocol" / "crf.docx", tmp, [1])[0]
    save(trim(cut(crf, 0.62)), "study-crf", 900)
    t1 = render(X / "analysis" / "table1.docx", tmp, [1])[0]
    save(trim(t1), "study-table1", 1100)
    for lang in ("vi", "en"):
        for i, im in zip((3, 4, 5, 6, 8), render(X / "deck" / lang / "out" / "demo-study.pptx", tmp, [3, 4, 5, 6, 8], dpi=90)):
            save(im, "study-{}-{}".format(lang, i), 1200)
    AB = S / "conference-abstract" / "assets" / "example"
    lines = []
    for f, rules, tag in (("abstract_en.md", "rules.json", "en"), ("abstract_vi.md", "rules_vi.json", "vi")):
        res = json.loads(run(PY, S / "conference-abstract" / "scripts" / "abstract.py", "check", AB / f, "--rules", AB / rules,
                             "--call", AB / "call.txt", "--values", X / "analysis" / "values.json", "--json"))
        m = res["measured"]
        lines.append({"file": f, "words": m["words"]["body"], "title": m["title"]["words"], "headings": [s["heading"] for s in m["sections"]],
                      "numbers": len(m["numbers"]), "errors": len(res["errors"]), "warnings": len(res["warnings"])})
    cmp_out = run(PY, S / "conference-abstract" / "scripts" / "abstract.py", "compare", AB / "abstract_vi.md", AB / "abstract_en.md").strip()
    (OUT / "abstract-check.json").write_text(json.dumps({"checks": lines, "compare": cmp_out.splitlines()[-1]}, ensure_ascii=False, indent=1) + "\n",
                                             encoding="utf-8")

    # 08 · everyday tools.
    jc = S / "journal-club"
    run(PY, jc / "scripts" / "appraise.py", "report", jc / "assets" / "example" / "appraisal.json",
        "--paper", jc / "assets" / "example" / "paper.md", "--out", tmp / "jc" / "appraisal.md")
    save(shoot(tmp / "jc" / "appraisal.html", tmp / "jc.png", 1100), "tool-journal-club", 1100)

    rr = S / "reviewer-response"
    run(PY, rr / "scripts" / "respond.py", "export", rr / "assets" / "example" / "response.json", "--out", tmp / "rr" / "response.docx")
    page = render(tmp / "rr" / "response.docx", tmp, [1])[0]
    save(trim(cut_at_rule(trim(page, 0), 0.66, light=200, share=0.9)), "tool-response", 1000)

    tm = S / "teaching-materials" / "assets" / "example"
    run(PY, S / "teaching-materials" / "scripts" / "objectives.py", "blueprint", tm / "objectives.json", "--questions", tm / "questions.json",
        "--source", tm / "lecture.md", "--out", tmp / "bp" / "blueprint.md")
    save(shoot(tmp / "bp" / "blueprint.html", tmp / "bp.png", 760), "tool-blueprint", 1000)

    sys.path.insert(0, str(ROOT / "tests"))
    from thesis_fixture import make_thesis
    th = S / "thesis-format"
    make_thesis(tmp / "thesis.docx", faulty=True)
    run(PY, th / "scripts" / "thesis_check.py", "check", tmp / "thesis.docx", "--rules", th / "assets" / "example" / "rules.json",
        "--regulation", th / "assets" / "example" / "regulation.txt", "--out", tmp / "th" / "report", ok=(0, 1))
    html = next((tmp / "th").glob("*.html"))
    im = shoot(html, tmp / "th.png", 1100)
    save(cut_at_rule(im, min(1.0, 1700 / im.height), light=236, share=0.7), "tool-thesis", 1100)

    de = S / "image-deidentify"
    (tmp / "ct").mkdir()
    synthetic_ct(tmp / "ct" / "ct.png")
    run(PY, de / "scripts" / "deidentify.py", "scan", tmp / "ct", "--out", tmp / "scan", ok=(0, 1))
    run(PY, de / "scripts" / "deidentify.py", "redact", tmp / "ct", "--scan", tmp / "scan" / "scan.json", "--out", tmp / "clean", ok=(0, 1))
    before = Image.open(tmp / "ct" / "ct.png").convert("RGB")
    after = Image.open(next((tmp / "clean").rglob("ct.png"))).convert("RGB")
    both = Image.new("RGB", (before.width * 2 + 24, before.height), "white")
    both.paste(before, (0, 0))
    both.paste(after, (before.width + 24, 0))
    save(both, "tool-deidentify", 1100)

    cp = S / "case-presentation"
    shutil.copytree(cp / "assets" / "example", tmp / "case")
    run(PY, cp / "scripts" / "case_deck.py", "build", tmp / "case" / "case.json", "--out", tmp / "case" / "deck.json")
    run(PY, S / "pptx-deck-building" / "scripts" / "pptx_from_spec.py", tmp / "case" / "deck.json", tmp / "case" / "case.pptx")
    spec = json.loads((tmp / "case" / "deck.json").read_text(encoding="utf-8"))
    k = next(i for i, s in enumerate(spec["slides"], 1) if s["type"] == "diagram")
    save(render(tmp / "case" / "case.pptx", tmp, [k], dpi=90)[0], "tool-case", 1200)
    shutil.rmtree(tmp, ignore_errors=True)
    run("git", "checkout", "--", "examples/demo-study", cwd=ROOT, ok=(0, 1))


if __name__ == "__main__":
    main()
