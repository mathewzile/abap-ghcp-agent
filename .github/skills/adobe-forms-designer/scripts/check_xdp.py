#!/usr/bin/env python3
"""Static tooling for SAP cloud Adobe Form templates (Designer 11.0 for SAP).

Subcommands:
  outline   <xdp> [--xsd XSD]          Compact structure tree, without image data.
  scripts   <xdp> [--name NAME]        Script inventory, or full bodies for one owner.
  check     <xdp> --xsd XSD [--baseline XDP] [--data XML ...]
                                       Static gate; exit 1 on any error.
  anonymize <xml> <out> [--all-text]   Synthetic copy of sample data.

Standard library only. Never prints image payloads.
"""
import argparse
import hashlib
import base64
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TEMPLATE_NS = "http://www.xfa.org/schema/xfa-template/3.3/"
UI_STATE_PI = re.compile(r"<\?templateDesigner\s+(expand|rowpattern|floatingFieldPlaceholder|[a-zA-Z]*Position)")
PII_NAME = re.compile(
    r"(By$|FullName|UserName|UserID|Email|Mail|Phone|Mobile|Telephone|FirstName|LastName|PersonName|Assignee)",
    re.I,
)
ANON_MARKER = "anonymized by check_xdp.py"
XFA_PROPS = {"value", "rawValue", "isNull", "length", "item", "all", "nodes", "name", "index", "dataValue"}
STRUCT = {"pageSet", "pageArea", "contentArea", "subform", "subformSet", "area", "field", "exclGroup", "draw"}


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def read_text(path):
    return Path(path).read_text(encoding="utf-8-sig")


def parse_template(path):
    root = ET.fromstring(read_text(path).encode("utf-8"))
    for el in root.iter():
        if local(el.tag) == "template":
            return root, el
    raise ValueError("no <template> element found")


# ---------------------------------------------------------------- XSD model
class Xsd:
    def __init__(self, path):
        self.root = ET.fromstring(read_text(path).encode("utf-8"))
        self.types = {}
        self.elements = {}
        for child in self.root:
            if local(child.tag) == "complexType" and child.get("name"):
                self.types[child.get("name")] = child
            elif local(child.tag) == "element" and child.get("name"):
                self.elements[child.get("name")] = child

    def ctype(self, el):
        t = el.get("type")
        if t:
            return self.types.get(t.split(":")[-1])
        for c in el:
            if local(c.tag) == "complexType":
                return c
        return None

    def children(self, el):
        ct = self.ctype(el)
        out = {}
        if ct is None:
            return out

        def walk(node):
            for c in node:
                n = local(c.tag)
                if n == "element":
                    out[c.get("name")] = c
                elif n in ("sequence", "choice", "all", "complexContent", "extension"):
                    walk(c)

        walk(ct)
        return out

    @staticmethod
    def repeats(el):
        mx = el.get("maxOccurs", "1")
        return mx == "unbounded" or (mx.isdigit() and int(mx) > 1)

    def resolve(self, context, ref, allow_props=False):
        """Return (element, error). context is an XSD element or None for the root."""
        ref = ref.strip()
        if ref.startswith("$record"):
            ref, context = ref[len("$record"):], self.root_element()
        elif ref.startswith("$data"):
            ref, context = ref[len("$data"):], None
        elif ref.startswith("$."):
            ref = ref[1:]
        elif ref == "$":
            ref = ""
        else:
            return None, "unsupported ref prefix"
        segs = [re.sub(r"\[.*?\]", "", s) for s in ref.split(".") if s]
        cur = context
        for i, seg in enumerate(segs):
            if cur is None:  # $data: first segment is the root element
                cur = self.elements.get(seg)
                if cur is None:
                    return None, f"root '{seg}' not in XSD"
                continue
            kids = self.children(cur)
            if seg in kids:
                cur = kids[seg]
            elif allow_props and seg in XFA_PROPS:
                break
            else:
                return None, f"'{seg}' not found under '{cur.get('name')}'"
        return cur, None

    def root_element(self, name=None):
        if name and name in self.elements:
            return self.elements[name]
        return next(iter(self.elements.values()), None)


# ---------------------------------------------------------------- scripts
def classify(code, activity=""):
    body = re.sub(r"/\*.*?\*/|//[^\n]*", "", code, flags=re.S).strip()
    if not body:
        return "empty"
    if re.search(r"xfa\.layout\.(page|pageCount)", body):
        return "page-counter"
    if re.search(r"moveInstance|instanceManager|\.sort\s*\(|\bsort", body, re.I):
        return "sort"
    if re.search(r"\.presence\s*=|\.relevant\s*=", body):
        return "hide"
    return "other"


def iter_scripts(template):
    """Yield (owner element, event element, script element, owner name path)."""
    def walk(el, path):
        name = el.get("name")
        here = path + ([name] if name else [])
        for c in el:
            n = local(c.tag)
            if n == "event":
                for s in c:
                    if local(s.tag) == "script":
                        yield el, c, s, ".".join(here)
            elif n == "calculate" or n == "validate":
                for s in c:
                    if local(s.tag) == "script":
                        yield el, c, s, ".".join(here)
            elif n in STRUCT or n in ("proto", "variables"):
                yield from walk(c, here)

    yield from walk(template, [])


# ---------------------------------------------------------------- outline
def draw_text(el):
    txt = "".join(el.itertext())
    return re.sub(r"\s+", " ", txt).strip()


def occur_str(el):
    for c in el:
        if local(c.tag) == "occur":
            return f"{c.get('min', '1') or '1'}..{c.get('max', '1') or '1'}"
    return ""


def outline(template, xsd=None, out=sys.stdout):
    def walk(el, depth, ctx):
        n = local(el.tag)
        if n not in STRUCT:
            return
        attrs = []
        for k in ("layout", "presence", "w", "h", "name"):
            if k == "name":
                continue
            if el.get(k):
                attrs.append(f"{k}={el.get(k)}")
        bind = next((c for c in el if local(c.tag) == "bind"), None)
        new_ctx = ctx
        if bind is not None and bind.get("ref"):
            attrs.append(f"bind={bind.get('ref')}")
            if xsd is not None:
                node, _ = xsd.resolve(ctx, bind.get("ref"))
                new_ctx = node if node is not None else ctx
        occ = occur_str(el)
        if occ:
            attrs.append(f"occur={occ}")
        label = ""
        if n == "draw":
            val = next((c for c in el if local(c.tag) == "value"), None)
            if val is not None:
                t = draw_text(val)
                label = f' "{t[:50]}"' if t else ""
                if any(local(x.tag) == "image" for x in val.iter()):
                    label = " [image]"
        out.write(f"{'  ' * depth}{n} {el.get('name', '')}{label} {' '.join(attrs)}".rstrip() + "\n")
        for c in el:
            cn = local(c.tag)
            if cn in ("event", "calculate", "validate"):
                for s in c:
                    if local(s.tag) == "script":
                        code = (s.text or "")
                        out.write(
                            f"{'  ' * (depth + 1)}script {cn}:{c.get('activity', '')} "
                            f"{s.get('contentType', '').rsplit('/', 1)[-1] or 'formcalc'} "
                            f"{len(code.strip().splitlines())} lines [{classify(code)}]\n"
                        )
            walk(c, depth + 1, new_ctx)

    root_ctx = xsd.root_element() if xsd is not None else None
    for c in template:
        walk(c, 0, root_ctx)


# ---------------------------------------------------------------- checks
def pis(text, kinds=("formServer",)):
    return sorted(set(m for m in re.findall(r"<\?(?:%s)[^?]*\?>" % "|".join(kinds), text)))


def check(args):
    errors, warnings, info = [], [], []
    text = read_text(args.xdp)

    m = re.search(r'<\?xfa\s+generator="([^"]+)"', text)
    if not m:
        errors.append("missing <?xfa generator?> instruction")
    elif not m.group(1).endswith("_SAP") or "AdobeLiveCycleDesigner_V11" not in m.group(1):
        errors.append(f"generator is not Designer 11.x for SAP: {m.group(1)}")
    else:
        info.append(f"generator {m.group(1)}")

    try:
        _, template = parse_template(args.xdp)
    except (ET.ParseError, ValueError) as e:
        print(f"ERROR not well-formed or no template: {e}")
        return 1
    if local(template.tag) != "template" or not template.tag.startswith("{" + TEMPLATE_NS):
        errors.append(f"template namespace is not {TEMPLATE_NS}")

    if args.baseline:
        base = read_text(args.baseline)
        lost = set(pis(base, ("formServer", "templateDesigner fileDigest"))) - set(pis(text, ("formServer", "templateDesigner fileDigest")))
        for p in sorted(lost):
            errors.append(f"processing instruction lost or changed: {p}")
        bcs = re.search(r"<connectionSet.*?</connectionSet>", base, re.S)
        ncs = re.search(r"<connectionSet.*?</connectionSet>", text, re.S)
        if bcs and (not ncs or bcs.group(0) != ncs.group(0)):
            errors.append("connectionSet differs from baseline")

    xsd = None
    if args.xsd:
        try:
            xsd = Xsd(args.xsd)
        except ET.ParseError as e:
            errors.append(f"XSD not well-formed: {e}")
        if xsd:
            digest = re.search(r'fileDigest shaHash="([^"]+)"', text)
            if digest:
                sha = base64.b64encode(hashlib.sha1(Path(args.xsd).read_bytes()).digest()).decode()
                if sha != digest.group(1):
                    info.append("fileDigest differs from SHA1 of the XSD file (Designer may use another algorithm; informational)")

    # bindings
    if xsd:
        rootname = re.search(r"<rootElement>([^<]+)</rootElement>", text)
        root_el = xsd.root_element(rootname.group(1) if rootname else None)

        def walk(el, ctx):
            n = local(el.tag)
            if n not in STRUCT:
                return
            bind = next((c for c in el if local(c.tag) == "bind"), None)
            new_ctx = ctx
            if bind is not None and bind.get("ref"):
                node, err = xsd.resolve(ctx, bind.get("ref"))
                if err:
                    errors.append(f"bind {el.get('name')}: {bind.get('ref')} -> {err}")
                else:
                    new_ctx = node
                    occ = next((c for c in el if local(c.tag) == "occur"), None)
                    el_repeats = occ is not None and occ.get("max") not in (None, "", "1")
                    if el_repeats and not xsd.repeats(node):
                        warnings.append(f"{el.get('name')} repeats but XSD node '{node.get('name')}' is maxOccurs=1")
                    if xsd.repeats(node) and not el_repeats and "[*]" in bind.get("ref"):
                        warnings.append(f"{el.get('name')} binds a repeating node with [*] but has no occur max")
            for c in el:
                walk(c, new_ctx)

        for c in template:
            walk(c, root_el)

        # $record paths inside scripts
        for owner, ev, s, path in iter_scripts(template):
            for ref in set(re.findall(r"\$record(?:\.\w+(?:\[[^\]\"']*\])?)+", s.text or "")):
                node, err = xsd.resolve(root_el, ref, allow_props=True)
                if err:
                    warnings.append(f"script on {path}: {ref} -> {err}")

    # scripts, forbidden features
    inv = {}
    for owner, ev, s, path in iter_scripts(template):
        code = s.text or ""
        inv[classify(code)] = inv.get(classify(code), 0) + 1
        for pat, msg in ((r"\bapp\.", "Acrobat-only 'app.'"), (r"event\.target", "Acrobat-only 'event.target'")):
            if re.search(pat, code):
                errors.append(f"script on {path}: {msg} is not available in ADS rendering")
        if re.search(r"xfa\.host\.", code):
            warnings.append(f"script on {path}: xfa.host.* has no effect or fails in server rendering")
    info.append("scripts: " + (", ".join(f"{k}={v}" for k, v in sorted(inv.items())) or "none"))

    for el in template.iter():
        n = local(el.tag)
        if n in ("submit", "execute", "signature", "signData", "soapAction"):
            errors.append(f"interactive feature <{n}> is out of scope for print forms")
        if n == "image" and (el.get("href") or "").lower().startswith(("http:", "https:", "file:")):
            errors.append(f"linked image {el.get('href')[:60]}; embed images instead")

    # data files
    for data in args.data or []:
        try:
            ET.fromstring(Path(data).read_bytes())
        except ET.ParseError as e:
            errors.append(f"{data}: not well-formed: {e}")
            continue
        if xsd:
            for p in validate_data(xsd, data):
                warnings.append(f"{data}: {p}")
        hits = scan_pii(data)
        if hits:
            warnings.append(f"{data}: possible personal data in {len(hits)} element(s) ({', '.join(sorted({h[0] for h in hits})[:6])}); run 'anonymize' before rendering")

    for i in info:
        print("INFO   ", i)
    for w in warnings:
        print("WARNING", w)
    for e in errors:
        print("ERROR  ", e)
    print(f"STATIC RESULT: {'FAIL' if errors else 'PASS'} ({len(errors)} errors, {len(warnings)} warnings)")
    return 1 if errors else 0


def validate_data(xsd, data_path):
    """Structural check: element names exist in XSD, minOccurs=1 children present."""
    problems = []
    root = ET.fromstring(Path(data_path).read_bytes())
    rel = xsd.root_element()
    if rel is None or local(root.tag) != rel.get("name"):
        return [f"root element is '{local(root.tag)}', XSD expects '{rel.get('name') if rel is not None else '?'}'"]

    def walk(node, xel, path):
        kids = xsd.children(xel)
        seen = {}
        for c in node:
            n = local(c.tag)
            seen[n] = seen.get(n, 0) + 1
            if n not in kids:
                problems.append(f"{path}/{n} not in XSD")
                continue
            walk(c, kids[n], f"{path}/{n}")
        for n, k in kids.items():
            if k.get("minOccurs", "1") != "0" and n not in seen and len(problems) < 20:
                problems.append(f"{path}/{n} missing (minOccurs=1)")
            if seen.get(n, 0) > 1 and not xsd.repeats(k):
                problems.append(f"{path}/{n} occurs {seen[n]}x but maxOccurs=1")

    walk(root, rel, "/" + local(root.tag))
    counts = {}
    for p in problems:
        counts[p] = counts.get(p, 0) + 1
    # Shorten long paths to the last three segments and show how often each problem repeats.
    out = []
    for p, n in counts.items():
        path, _, rest = p.partition(" ")
        short = "/".join(path.split("/")[-3:])
        out.append(f".../{short} {rest}" + (f" (x{n})" if n > 1 else ""))
    return out[:20]


def scan_pii(data_path):
    raw = Path(data_path).read_text(encoding="utf-8-sig")
    if ANON_MARKER in raw:
        return []
    hits = []
    for el in ET.fromstring(raw.encode("utf-8")).iter():
        if len(el) == 0 and (el.text or "").strip() and PII_NAME.search(local(el.tag)):
            hits.append((local(el.tag), el.text.strip()))
    for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", raw):
        hits.append(("email", m))
    return hits


# ---------------------------------------------------------------- anonymize
def scramble(value, digits):
    out = []
    for i, ch in enumerate(value):
        h = int(hashlib.sha1(f"{value}|{i}".encode()).hexdigest(), 16)
        if ch.isalpha() and ch.isascii():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr(base + h % 26))
        elif ch.isdigit() and digits:
            out.append(str(h % 10))
        else:
            out.append(ch)
    return "".join(out)


def anonymize(args):
    raw = Path(args.xml).read_text(encoding="utf-8-sig")
    keep = re.compile(r"^(true|false|X|-?\d+([.,]\d+)?|\d{4}-\d{2}-\d{2}.*|\d{2}:\d{2}:\d{2}.*|)$", re.I)
    root = ET.fromstring(raw.encode("utf-8"))
    count = 0
    for el in root.iter():
        if len(el) or not (el.text or "").strip():
            continue
        pii = bool(PII_NAME.search(local(el.tag)))
        if pii or (args.all_text and not keep.match(el.text.strip())):
            el.text = scramble(el.text, digits=pii)
            count += 1
    body = ET.tostring(root, encoding="unicode")
    Path(args.out).write_text(
        f'<?xml version="1.0" encoding="utf-8"?>\n<!-- {ANON_MARKER}; {count} values replaced -->\n{body}\n',
        encoding="utf-8",
    )
    print(f"wrote {args.out}: {count} values replaced" + ("" if args.all_text else " (personal-data elements only; use --all-text for free text)"))
    return 0


# ---------------------------------------------------------------- main
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("outline")
    o.add_argument("xdp")
    o.add_argument("--xsd")
    s = sub.add_parser("scripts")
    s.add_argument("xdp")
    s.add_argument("--name")
    c = sub.add_parser("check")
    c.add_argument("xdp")
    c.add_argument("--xsd")
    c.add_argument("--baseline")
    c.add_argument("--data", nargs="*")
    a = sub.add_parser("anonymize")
    a.add_argument("xml")
    a.add_argument("out")
    a.add_argument("--all-text", action="store_true")
    args = ap.parse_args()

    if args.cmd == "anonymize":
        return anonymize(args)
    if args.cmd == "check":
        return check(args)
    _, template = parse_template(args.xdp)
    if args.cmd == "outline":
        outline(template, Xsd(args.xsd) if args.xsd else None)
        return 0
    for owner, ev, s, path in iter_scripts(template):
        code = (s.text or "").strip()
        if args.name:
            if owner.get("name") == args.name and code:
                print(f"== {path} [{local(ev.tag)}:{ev.get('activity', '')} ref={ev.get('ref', '')}]\n{code}\n")
        else:
            print(f"{classify(code):13} {path} [{ev.get('activity', '')}] {len(code.splitlines())} lines")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
