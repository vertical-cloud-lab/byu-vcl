"""Crop a region of a full-resolution frame and enlarge it for reading labels.
usage: crop.py FRAME X0 Y0 X1 Y1 OUT [SCALE=2]
Coordinates are fractions of width/height (0-1) if all <= 1, else pixels."""
import sys, cv2
f, x0, y0, x1, y1, out = sys.argv[1:7]
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 2.0
im = cv2.imread(f); h, w = im.shape[:2]
x0, y0, x1, y1 = map(float, (x0, y0, x1, y1))
if max(x0, y0, x1, y1) <= 1.0:
    x0, x1 = x0 * w, x1 * w; y0, y1 = y0 * h, y1 * h
c = im[int(y0):int(y1), int(x0):int(x1)]
c = cv2.resize(c, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
cv2.imwrite(out, c, [cv2.IMWRITE_JPEG_QUALITY, 92]); print(out, c.shape[1], "x", c.shape[0])
