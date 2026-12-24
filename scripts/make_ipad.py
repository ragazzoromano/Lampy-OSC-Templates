"""Build the iPad (4:3) templates from the 3:2 templates.

Usage: python3 scripts/make_ipad.py templates/*_2256x1504_modern.tosc

Edit only the 3:2 files, then run this script. For every input file it writes
Lampy<n>_OSC_iPad_2256x1692_modern.tosc to the same folder.

Both layouts are 2256 px wide, so only vertical positions and heights change.
Commands, scripts and colours are copied as they are.
"""
import glob
import sys
import zlib
import xml.etree.ElementTree as ET

from validate_tosc import frame, prop

HEIGHT = 1692
TAB_BAR = 104
TAB_TEXT = 34
GRID = 8

# Vertical position on the 3:2 page -> position on the 4:3 page, for the edges
# of every row. Positions in between are interpolated and moved to the 8 px grid.
# Each entry applies to the controls that start left of the given x. A page that
# is not listed keeps its positions and leaves the extra height empty.
ROWS = {
    "All Faders": [
        (2048, {16: 16, 64: 64, 72: 72, 568: 616, 584: 632, 680: 744, 696: 768, 776: 872,
                792: 896, 840: 944, 848: 952, 1296: 1440, 1312: 1456, 1408: 1568}),
        # MFF mode, Master, Back, Pause, Go
        (2256, {72: 72, 176: 208, 200: 240, 240: 280, 288: 328, 296: 336, 976: 1064,
                992: 1088, 1080: 1192, 1096: 1208, 1184: 1312, 1224: 1352, 1408: 1568}),
    ],
    "MFF 11-30": [
        (2048, {16: 16, 64: 64, 72: 72, 584: 648, 600: 664, 696: 776, 728: 808, 776: 856,
                784: 864, 1296: 1440, 1312: 1456, 1408: 1568}),
        (2256, {72: 72, 176: 208, 200: 240, 304: 376}),  # MFF mode, Sync
    ],
    "Virtual Executors": [
        (1616, {16: 16, 96: 120, 112: 144, 352: 416, 376: 432, 616: 704, 640: 720,
                880: 992, 904: 1008, 1144: 1280, 1168: 1296, 1408: 1568}),
        # Chase Speed, Grand Master, Global FX Speed, Global FX Size
        (2256, {16: 16, 72: 72, 208: 224, 232: 256, 368: 408, 392: 440, 528: 592,
                552: 624, 688: 776, 696: 784, 728: 800, 784: 856, 920: 1008, 944: 1040,
                1080: 1192, 1104: 1224, 1240: 1376, 1264: 1408, 1400: 1560, 1408: 1568}),
    ],
    "Programmer": [
        # The encoders are round, so their height stays the same.
        (2256, {16: 16, 104: 120, 120: 136, 176: 200, 192: 216, 240: 272, 248: 280,
                408: 440, 640: 672, 664: 696, 808: 856, 824: 872, 968: 1032, 1000: 1064,
                1144: 1248, 1160: 1264, 1248: 1368, 1264: 1384, 1408: 1568}),
    ],
    "COOL STUFF": [
        (1968, {48: 48, 1000: 1112, 1024: 1136, 1208: 1344, 1224: 1360, 1408: 1568}),
        # Record, Highlight, Previous, Next, Clear, Sync, executors 8 and 16
        (2256, {48: 48, 184: 200, 216: 240, 352: 392, 368: 408, 504: 560, 520: 576,
                656: 728, 688: 768, 824: 920, 864: 960, 1000: 1112, 1024: 1136,
                1208: 1344, 1224: 1360, 1408: 1568}),
    ],
    "Pan/Tilt": [(2256, {48: 48, 1408: 1568})],
}


def stretch(y, rows):
    if y in rows:
        return rows[y]
    points = [(0, 0)] + sorted(rows.items())
    for (a, new_a), (b, new_b) in zip(points, points[1:]):
        if y < b:
            return GRID * round((new_a + (y - a) * (new_b - new_a) / (b - a)) / GRID)
    return y - points[-1][0] + points[-1][1]


def touchable(node):
    return prop(node, "interactive").text == "1"


def place(node, controls, rows):
    """New y and height of a control on the 4:3 page."""
    x, y, w, h = frame(node)
    under = [c for c in controls if c[0] <= x and c[1] <= y and x + w <= c[0] + c[2] and y + h <= c[1] + c[3]]
    if touchable(node) or not under:
        top = stretch(y, rows)
        return top, stretch(y + h, rows) - top
    # Labels and indicators keep their distance from the edges of the control
    # they are placed on. Small ones at its top keep their size.
    _, cy, _, ch = min(under, key=lambda c: c[2] * c[3])
    top = stretch(cy, rows) + y - cy
    below = cy + ch - (y + h)
    if below > ch / 2:
        return top, h
    return top, stretch(cy + ch, rows) - below - top


def set_number(node, key, field, value):
    target = prop(node, key)
    (target.find(field) if field else target).text = f"{value:g}"


def convert(source, target):
    root = ET.fromstring(zlib.decompress(open(source, "rb").read()))
    group = root.find("node")
    pager = group.find("children/node")
    set_number(group, "frame", "h", HEIGHT)
    set_number(pager, "frame", "h", HEIGHT)
    set_number(pager, "tabbarSize", None, TAB_BAR)
    set_number(pager, "textSizeOff", None, TAB_TEXT)
    set_number(pager, "textSizeOn", None, TAB_TEXT)
    for page in pager.findall("children/node"):
        set_number(page, "frame", "y", TAB_BAR)
        set_number(page, "frame", "h", HEIGHT - TAB_BAR)
        columns = ROWS.get(prop(page, "tabLabel").text, [(2256, {})])
        nodes = page.findall("children/node")
        controls = [frame(n) for n in nodes if touchable(n)]
        new = []
        for n in nodes:
            rows = next(r for right, r in columns if frame(n)[0] < right)
            new.append(place(n, controls, rows))
        for n, (y, h) in zip(nodes, new):
            set_number(n, "frame", "y", y)
            set_number(n, "frame", "h", h)
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    with open(target, "wb") as f:
        f.write(zlib.compress(xml, 9))
    print(f"{target}: written")


def main(args):
    # Windows shells don't expand wildcards, so expand them here.
    paths = [p for a in args for p in (sorted(glob.glob(a)) or [a])]
    if not paths:
        print(__doc__)
        return 2
    for path in paths:
        if "_OSC_2256x1504_" not in path:
            raise SystemExit(f"{path}: not a 3:2 template")
        convert(path, path.replace("_OSC_2256x1504_", f"_OSC_iPad_2256x{HEIGHT}_"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
