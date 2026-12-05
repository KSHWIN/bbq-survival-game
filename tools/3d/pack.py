# pack the rendered frames into 300x300 game frames (same size / feet line as the 2D pork) -> assets/3d/pork3d.js
#   python pack.py <render dir> <out js> [target body height px, default 269] [feet y, default 286] [outline px, default 4]
# frame sets (8 directions each): d = walk / idle (rendered as g0-g7), p = push, h = hit / falling / almost cooked, c = cheer
import sys, os, io, base64
from PIL import Image, ImageFilter
SRC, OUTJS = sys.argv[1], sys.argv[2]
TH = float(sys.argv[3]) if len(sys.argv) > 3 else 269.0
FY = float(sys.argv[4]) if len(sys.argv) > 4 else 286.0
OL = int(sys.argv[5]) if len(sys.argv) > 5 else 4
OLC = (62, 26, 12)                 # dark brown outline (the 2D art has one; at ~66 px on screen it keeps the silhouette readable)
names = [s + str(k) for s in 'dphc' for k in range(8)]
ims = {n: Image.open(os.path.join(SRC, 'pork_%s.png' % n.replace('d', 'g'))).convert('RGBA') for n in names}
R = ims['d0'].width
b0 = ims['d0'].getbbox()
s = TH / (b0[3] - b0[1])
N = round(R * s)
ox = round(150 - N / 2)            # model axis (image centre) -> x = 150
oy = round(FY - b0[3] * s)         # d0 feet -> y = FY
out, clip, total = {}, [], 0
for n in names:
    im = ims[n].resize((N, N), Image.LANCZOS)
    c = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    cx0, cy0 = max(0, -ox), max(0, -oy)   # crop to the canvas (paste with a mask would square the edge alpha)
    c.alpha_composite(im.crop((cx0, cy0, min(N, 300 - ox), min(N, 300 - oy))), (max(0, ox), max(0, oy)))
    if OL > 0:
        a = c.split()[3].filter(ImageFilter.MaxFilter(OL * 2 + 1)).filter(ImageFilter.GaussianBlur(0.8))
        o = Image.new('RGBA', (300, 300), OLC + (0,))
        o.putalpha(a.point(lambda v: min(255, int(v * 1.25))))
        o.alpha_composite(c)
        c = o
    b = im.getbbox()
    bb = (b[0] + ox - OL, b[1] + oy - OL, b[2] + ox + OL, b[3] + oy + OL)
    if bb[0] < 0 or bb[1] < 0 or bb[2] > 300 or bb[3] > 300:
        clip.append((n, bb))
    buf = io.BytesIO()
    c.save(buf, 'WEBP', quality=88, method=6)
    total += buf.tell()
    out[n] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    c.save(os.path.join(SRC, 'g_%s.png' % n))
os.makedirs(os.path.dirname(OUTJS), exist_ok=True)
with open(OUTJS, 'w', encoding='utf-8', newline='\n') as f:
    f.write('// 3D trial (?c3d=1): pork rendered with Blender. 8 directions x 4 sets: d = walk / idle, p = push, h = hit, c = cheer. 0 = facing the camera, then towards screen-right; left / right are 3/4 views (yaw 60), not pure profile.\n')
    f.write('window.BBQ_C3D=window.BBQ_C3D||{};window.BBQ_C3D.pork={\n')
    f.write(',\n'.join('%s:"%s"' % (n, out[n]) for n in names))
    f.write('\n};\n')
print('PACK_OK scale %.3f frame %d offset %d,%d webp total %d KB js %d KB' % (s, N, ox, oy, total // 1024, os.path.getsize(OUTJS) // 1024))
print('CLIPPED', clip if clip else 'none')
