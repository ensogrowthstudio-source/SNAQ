import sys, glob
from PIL import Image
pat, out, per = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
fs = sorted(glob.glob('/home/claude/snaq_v5/qa/shots-checkout/' + pat))
w = int(sys.argv[4]) if len(sys.argv) > 4 else 380
ims = []
for f in fs:
    im = Image.open(f).convert('RGB'); h = round(im.height * w / im.width); ims.append(im.resize((w, h), Image.LANCZOS))
H = max(i.height for i in ims)
rows = [ims[i:i+per] for i in range(0, len(ims), per)]
for k, r in enumerate(rows):
    sh = Image.new('RGB', (w * len(r) + 8 * (len(r) - 1), H), (200, 200, 200))
    for j, im in enumerate(r): sh.paste(im, (j * (w + 8), 0))
    sh.save(f'/home/claude/snaq_v5/qa/shots-checkout/{out}_{k}.png')
print(len(fs), len(rows))
