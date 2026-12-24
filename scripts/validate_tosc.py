"""Basic checks for TouchOSC .tosc layout files.

Usage: python3 scripts/validate_tosc.py templates/*.tosc

A .tosc file is zlib-compressed XML. For every file this script checks that:
  * it decompresses and parses as XML
  * every control has a unique ID
  * every control lies inside its page
  * every OSC message that is sent or received uses a /lampy/... address
  * names, numbers, states, percentages and lamps belong to the button or fader
    they are shown on
  * controls listening to an address the console renamed also listen to the new one
  * no control sends or receives MIDI
  * the document script sends the messages that keep the console connected, and no
    script sends anything else
  * the script of a fader changes the colour of its own numbers
When several files are given, pages with the same tab label must be identical in
all files of the same size, and the document script in all files.
Exits with status 1 if any check fails.
"""
import glob
import re
import sys
import zlib
import xml.etree.ElementTree as ET


# Addresses renamed by the console software: old -> new.
RENAMED = {
    "/lampy/mff/mode/name": "/lampy/mff/page/name",  # software 2.1.0
}

# Messages sent by the document script, the only one that may send any. Without
# them the console does not know that TouchOSC is connected.
DOCUMENT_MESSAGES = ["/ping", "/LAMPY", "/lampy/sync"]

# A call in a script, such as sendOSC("/ping").
SEND = re.compile(r"""\bsend(?:OSC|MIDI)\b\s*\(?\s*(?:(?P<quote>["'])(?P<address>.*?)(?P=quote))?""")

# Height of the row above a fader that holds its number, state and percentage.
ROW_ABOVE = 56

# A numbered playback, MFF or executor, or a programmer button with a lamp.
ELEMENT = re.compile(r"/lampy/(?:(pbf|mff|virtual_executor)/(\d+)/|(programmer)/(\w+)/(?:btn|led)$)")


def prop(node, key):
    props = node.find("properties")
    if props is None:
        return None
    for p in props:
        if p.find("key").text == key:
            return p.find("value")
    return None


def frame(node):
    f = prop(node, "frame")
    return [float(f.find(c).text) for c in "xywh"]


def osc_path(osc):
    return "".join(p.find("value").text or "" for p in osc.find("path"))


def osc_messages(node):
    msgs = node.find("messages")
    return [] if msgs is None else msgs.findall("osc")


def is_fixed(osc):
    """True when the address is a literal, not built from control properties."""
    return all(p.find("type").text == "CONSTANT" for p in osc.find("path"))


def element(node):
    """(kind, number or name) of the console element a control belongs to."""
    for osc in osc_messages(node):
        m = ELEMENT.match(osc_path(osc))
        if m:
            return tuple(g for g in m.groups() if g)
    return None


def is_indicator(node):
    return node.get("type") == "BUTTON" and prop(node, "interactive").text == "0"


def caption(node):
    for v in node.findall("values/value"):
        if v.find("key").text == "text":
            return v.find("default").text or ""
    return ""


def check_overlays(page):
    """Everything shown on a button or fader must belong to it."""
    errors = []
    label = prop(page, "tabLabel").text
    nodes = page.findall("children/node")
    targets = []
    for n in nodes:
        if n.get("type") == "BUTTON":
            targets.append((n, frame(n), element(n)))
        elif n.get("type") == "FADER":
            # The number, state and percentage of a fader sit in the row above it.
            x, y, w, h = frame(n)
            targets.append((n, [x, y - ROW_ABOVE, w, h + ROW_ABOVE], element(n)))
    for n in nodes:
        # Buttons that cannot be touched are used as state indicators.
        if n.get("type") not in ("LABEL", "TEXT", "BOX") and not is_indicator(n):
            continue
        x, y, w, h = frame(n)
        cx, cy = x + w / 2, y + h / 2
        for node, (tx, ty, tw, th), target in targets:
            if node is n or target is None or not (tx <= cx <= tx + tw and ty <= cy <= ty + th):
                continue
            own, text = element(n), caption(n)
            name = prop(n, "name").text
            if own is not None and own != target:
                errors.append(f"page '{label}': '{name}' shows {' '.join(own)} on {' '.join(target)}")
            if text.isdigit() and text != target[1]:
                errors.append(f"page '{label}': '{name}' reads {text} on {' '.join(target)}")
            # The script of a fader writes to the label named after it.
            if name.startswith("pct_") and name[4:] != prop(node, "name").text:
                errors.append(f"page '{label}': '{name}' is shown on {' '.join(target)}")
    return errors


def script_text(node):
    script = prop(node, "script")
    return "" if script is None else script.text or ""


def sent_by_script(node):
    """Address of every message sent by the script, None for MIDI and for computed addresses."""
    return [m.group("address") for m in SEND.finditer(script_text(node))]


def check_document(document, pager, path, shared):
    """The document script keeps the console connected and asks it for its values."""
    errors = []
    sent = set(sent_by_script(document))
    for address in DOCUMENT_MESSAGES:
        if address not in sent:
            errors.append(f"the document script does not send '{address}'")
    if sent - set(DOCUMENT_MESSAGES):
        errors.append(f"the document script sends other messages than {', '.join(DOCUMENT_MESSAGES)}")
    if not re.search(r"""self\.parent:notify\(["']page["']""", script_text(pager)):
        errors.append("the pager does not tell the document script that a page was opened")
    first_path, first_script = shared.setdefault("document script", (path, script_text(document)))
    if first_script != script_text(document):
        errors.append(f"the document script differs from the one in {first_path}")
    return errors


def check_numbers(root):
    """A fader colours its numbers, which its script finds by name."""
    errors = []
    names = [prop(n, "name").text for n in root.iter("node")]
    numbers = {}
    for n in root.iter("node"):
        if is_indicator(n) and element(n) is not None:
            numbers.setdefault(element(n), set()).add(prop(n, "name").text)
    for n in root.iter("node"):
        if n.get("type") != "FADER" or element(n) not in numbers:
            continue
        own = numbers[element(n)]
        found = re.search(r"NUMBERS = \{(.*?)\}", script_text(n))
        listed = set(re.findall(r'"(.*?)"', found.group(1))) if found else set()
        if listed != own:
            errors.append(f"the script of '{prop(n, 'name').text}' colours {sorted(listed)} instead of {sorted(own)}")
        for name in sorted(own):
            if names.count(name) > 1:
                errors.append(f"{names.count(name)} controls are called '{name}', a script finds only the first")
    return errors


def page_contents(page):
    """Page as text without control IDs, to compare it between templates."""
    return re.sub(r' ID="[^"]*"', "", ET.tostring(page, encoding="unicode"))


def check(path, shared):
    errors = []
    try:
        root = ET.fromstring(zlib.decompress(open(path, "rb").read()))
    except Exception as exc:  # noqa: BLE001 - report any read/parse failure
        return [f"cannot read: {exc}"]

    ids = [n.get("ID") for n in root.iter("node")]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        errors.append(f"{len(dupes)} duplicate control IDs")

    document = root.find("node")
    size = tuple(frame(document)[2:])
    pager = document.find("children/node")
    if pager is None or pager.get("type") != "PAGER":
        errors.append("no pager found under the root group")
        pages = []
    else:
        pages = pager.find("children").findall("node")
        errors += check_document(document, pager, path, shared)
        errors += check_numbers(root)
    for page in pages:
        label = prop(page, "tabLabel").text
        pw, ph = frame(page)[2:]
        for n in page.find("children").findall("node"):
            x, y, w, h = frame(n)
            if x < 0 or y < 0 or x + w > pw or y + h > ph:
                errors.append(f"page '{label}': '{prop(n, 'name').text}' is outside the page")
        errors += check_overlays(page)
        first_path, contents = shared.setdefault((size, label), (path, page_contents(page)))
        if contents != page_contents(page):
            errors.append(f"page '{label}' differs from the one in {first_path}")

    for n in root.iter("node"):
        name = prop(n, "name").text
        received = set()
        for osc in osc_messages(n):
            p = osc_path(osc)
            if osc.find("send").text == "1" and not p.startswith("/lampy/"):
                errors.append(f"'{name}' sends non-LAMPY address '{p}'")
            # The pager listens to page names, not to console feedback.
            elif is_fixed(osc) and n.get("type") != "PAGER" and not p.startswith("/lampy/"):
                errors.append(f"'{name}' receives non-LAMPY address '{p}'")
            if osc.find("receive").text == "1":
                received.add(p)
        for old, new in RENAMED.items():
            if old in received and new not in received:
                errors.append(f"'{name}' receives '{old}' but not its new address '{new}'")
        if n.find("messages/midi") is not None:
            errors.append(f"'{name}' has a MIDI message")
        if n is not document and sent_by_script(n):
            errors.append(f"the script of '{name}' sends messages")

    print(f"{path}: {len(pages)} pages, {len(ids)} controls - {'OK' if not errors else 'FAILED'}")
    return errors


def main(args):
    # Windows shells don't expand wildcards, so expand them here.
    paths = [p for a in args for p in (sorted(glob.glob(a)) or [a])]
    if not paths:
        print(__doc__)
        return 2
    failed = False
    shared = {}
    for path in paths:
        for err in check(path, shared):
            failed = True
            print(f"  ERROR {err}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
