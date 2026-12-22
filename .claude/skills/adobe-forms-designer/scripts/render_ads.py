#!/usr/bin/env python3
"""Render an XDP with scenario XML files through SAP Forms service by Adobe (BTP).

Usage:
  render_ads.py <template.xdp> <data.xml> [<data.xml> ...] [--out DIR] [--locale en_US]
                [--trace-level 2] [--allow-unsanitized]

Environment (from the BTP service key; never commit these). Real environment variables win;
a git-ignored .env in the current directory or next to the template fills the rest
(see ../.env.example):
  ADS_TOKEN_URL      full OAuth token endpoint, e.g. https://<sub>.authentication.<region>.hana.ondemand.com/oauth/token
  ADS_CLIENT_ID
  ADS_CLIENT_SECRET
  ADS_API_URL        Forms service base URL (the service key's `uri`, without trailing slash)

Writes <out>/<scenario>.pdf and <out>/<scenario>.trace.txt. Exit 1 on any failure.

The request shape follows the SAP Forms service by Adobe REST API
(POST /v1/adsRender/pdf, JSON with base64 xdpTemplate and xmlData). Confirm field names
against the current API reference for your service plan; this script has not been
verified against a live tenant.
"""
import argparse
import base64
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_xdp import scan_pii  # noqa: E402

try:
    import requests
except ImportError:
    sys.exit("CONNECTION: 'requests' is missing. Run: pip install requests")


def load_dotenv(*dirs):
    """Fill missing ADS_* variables from the first .env found (current dir, then the template's folder)."""
    for d in dirs:
        f = Path(d) / ".env"
        if not f.is_file():
            continue
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k.startswith("ADS_"):
                os.environ.setdefault(k, v)
        return


def env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        sys.exit(f"CONNECTION: environment variable {name} is not set")
    return value


def token():
    r = requests.post(
        env("ADS_TOKEN_URL"),
        data={"grant_type": "client_credentials"},
        auth=(env("ADS_CLIENT_ID"), env("ADS_CLIENT_SECRET")),
        timeout=30,
    )
    if r.status_code != 200:
        sys.exit(f"CONNECTION: token request failed ({r.status_code})")
    return r.json()["access_token"]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xdp")
    ap.add_argument("data", nargs="+")
    ap.add_argument("--out", default="out")
    ap.add_argument("--locale", default="en_US")
    ap.add_argument("--trace-level", default="2")
    ap.add_argument("--allow-unsanitized", action="store_true",
                    help="send data even if it looks like personal data (only with the user's explicit confirmation)")
    args = ap.parse_args()

    load_dotenv(".", Path(args.xdp).resolve().parent)

    # Privacy gate first: nothing leaves the machine if any file looks unsanitized.
    for d in args.data:
        hits = scan_pii(d)
        if hits and not args.allow_unsanitized:
            sys.exit(f"INPUT: {d} may contain personal data ({', '.join(sorted({h[0] for h in hits})[:6])}). "
                     "Run 'check_xdp.py anonymize' or pass --allow-unsanitized with the user's confirmation.")

    base = env("ADS_API_URL").rstrip("/")
    xdp_b64 = base64.b64encode(Path(args.xdp).read_bytes()).decode()
    headers = {"Authorization": f"Bearer {token()}", "Content-Type": "application/json"}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    failed = 0

    for d in args.data:
        scenario = Path(d).stem
        body = {
            "xdpTemplate": xdp_b64,
            "xmlData": base64.b64encode(Path(d).read_bytes()).decode(),
            "formType": "print",
            "formLocale": args.locale,
            "taggedPdf": 1,
            "embedFont": 0,
        }
        try:
            r = requests.post(f"{base}/v1/adsRender/pdf", params={"TraceLevel": args.trace_level},
                              json=body, headers=headers, timeout=180)
        except requests.RequestException as e:
            print(f"RENDER FAIL {scenario}: {e}")
            failed += 1
            continue
        payload = {}
        try:
            payload = r.json()
        except ValueError:
            pass
        trace = payload.get("trace") or payload.get("message") or ("" if r.ok else r.text[:2000])
        (out / f"{scenario}.trace.txt").write_text(str(trace), encoding="utf-8")
        content = payload.get("fileContent")
        if r.status_code != 200 or not content:
            print(f"RENDER FAIL {scenario}: HTTP {r.status_code}; see {out / (scenario + '.trace.txt')}")
            failed += 1
            continue
        (out / f"{scenario}.pdf").write_bytes(base64.b64decode(content))
        print(f"RENDER OK   {scenario}: {out / (scenario + '.pdf')}")

    print(f"RENDER RESULT: {'FAIL' if failed else 'PASS'} ({len(args.data) - failed}/{len(args.data)} rendered)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
