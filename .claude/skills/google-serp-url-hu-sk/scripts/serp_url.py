#!/usr/bin/env python3
"""Generate Google Shopping / SERP / Local URLs that simulate a chosen
market (e.g. Hungarian or Slovak Google results) regardless of the real IP,
by using Google's URL parameters:

    gl   -> geolocation country (the MARKET; controls sellers + currency)
    hl   -> interface language
    udm  -> result surface; udm=28 is Google Shopping (legacy tbm=shop redirects here)
    pws  -> pws=0 disables search personalization
    uule -> precise location (Local Pack / Maps); canonical name OR GPS coords

Dependency-free: standard library only (argparse, base64, urllib.parse, time, json).

Examples:
    python3 serp_url.py --query "iphone 15 pro" --gl hu --compare
    python3 serp_url.py --query "iphone 15 pro" --type web --gl hu
    python3 serp_url.py --query "kavezo" --location "Budapest,Budapest,Hungary"
    python3 serp_url.py --query "kavezo" --lat 47.497913 --lng 19.040236 --radius 1000
"""

import argparse
import base64
import json
import time
import urllib.parse


# --- Result surface mapping -------------------------------------------------
# shopping -> udm=28  (the modern Google Shopping tab; legacy tbm=shop
# auto-redirects to udm=28). Other surfaces use their well-known udm/tbm code.
TYPE_PARAMS = {
    "shopping": {"udm": "28"},   # tbm=shop (legacy) -> udm=28
    "web": {},                   # plain web search, no surface param
    "images": {"udm": "2"},      # Google Images
    "videos": {"udm": "7"},      # Videos
    "news": {"tbm": "nws"},      # News (reliable legacy tbm value)
    "maps": {},                  # handled specially (path-based Maps URL)
}


# --- Canonical-name uule (role 2) ------------------------------------------
# Built as a protobuf byte string and base64-encoded, matching the well-known
# uule_grabber / pyuule construction:
#   header bytes [8, 2, 16, 32, 34] = (role=2, producer=32, canonicalName field)
#   followed by a varint length and the UTF-8 canonical name, then base64.
# The result is the standard "w+CAIQICI<lenChar><base64(name)>" form, where
# <lenChar> is the base64-alphabet character for the name length.
# NOTE: some gists index a "secret" string by name length to get <lenChar>;
# that shortcut is unreliable, so we build the real protobuf bytes instead.
def _varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def uule_canonical(canonical_name):
    name = canonical_name.encode("utf-8")
    payload = bytes([8, 2, 16, 32, 34]) + _varint(len(name)) + name
    return "w+" + base64.standard_b64encode(payload).decode("ascii")


# --- Coordinate uule (role 1, GPS + radius) --------------------------------
# The "a+" coordinate uule is base64 of a text-format protobuf (verified by
# decoding real Google uule values, e.g. the pyuule package's decoder). Layout:
#   role: 1
#   producer: 12
#   provenance: 6
#   timestamp: <microseconds since epoch>
#   latitude_e7: <round(lat * 1e7)>
#   longitude_e7: <round(lng * 1e7)>
#   radius: <meters, or -1 when unspecified>
# This matches the coordinate encoding used by production SERP tooling.
def uule_coordinates(lat, lng, radius=None):
    lat_e7 = int(round(lat * 1e7))
    lng_e7 = int(round(lng * 1e7))
    radius = -1 if radius is None else int(radius)
    timestamp = int(time.time() * 1_000_000)
    text = (
        "role: 1\n"
        "producer: 12\n"
        "provenance: 6\n"
        "timestamp: {ts}\n"
        "latitude_e7: {lat}\n"
        "longitude_e7: {lng}\n"
        "radius: {rad}"
    ).format(ts=timestamp, lat=lat_e7, lng=lng_e7, rad=radius)
    return "a+" + base64.standard_b64encode(text.encode("utf-8")).decode("ascii")


# --- URL building -----------------------------------------------------------
def _mirror_country(gl):
    """Return the country to compare against: hu <-> sk (default sk)."""
    return "sk" if gl.lower() == "hu" else "hu"


def build_params(args, gl, hl, uule):
    """Return an ordered list of (key, value) query params for one market."""
    params = []
    params.append(("q", args.query))

    surface = TYPE_PARAMS.get(args.type, {})
    for k, v in surface.items():
        params.append((k, v))

    params.append(("gl", gl))
    params.append(("hl", hl))
    params.append(("pws", str(args.pws)))
    if args.num is not None:
        params.append(("num", str(args.num)))
    if uule:
        params.append(("uule", uule))
    return params


def build_url(args, gl, hl, uule):
    params = build_params(args, gl, hl, uule)
    query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    if args.type == "maps":
        # Maps uses a path-based query; keep gl/hl/uule as query params too.
        base = "https://{d}/maps/search/{q}/".format(
            d=args.domain, q=urllib.parse.quote(args.query)
        )
        # drop the redundant "q" param for the maps path form
        params = [p for p in build_params(args, gl, hl, uule) if p[0] != "q"]
        query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        if args.lat is not None and args.lng is not None:
            base += "@{lat},{lng},14z".format(lat=args.lat, lng=args.lng)
        return base + ("?" + query if query else "")
    return "https://{d}/search?{q}".format(d=args.domain, q=query)


def resolve_uule(args):
    """Pick the uule value from --lat/--lng or --location (coords win)."""
    if args.lat is not None and args.lng is not None:
        return uule_coordinates(args.lat, args.lng, args.radius)
    if args.lat is not None or args.lng is not None:
        raise SystemExit(
            "error: --lat and --lng must be provided together. "
            "For a named place use --location instead."
        )
    if args.location:
        return uule_canonical(args.location)
    return None


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Generate Google Shopping/SERP/Local URLs to simulate a "
        "market (e.g. HU or SK) via gl/hl/udm/uule parameters.",
    )
    p.add_argument("--query", required=True, help="search query")
    p.add_argument("--gl", default="hu", help="geolocation country / market (default: hu)")
    p.add_argument("--hl", default=None, help="interface language (default: same as --gl)")
    p.add_argument(
        "--type",
        default="shopping",
        choices=sorted(TYPE_PARAMS.keys()),
        help="result surface (default: shopping -> udm=28)",
    )
    p.add_argument("--num", type=int, default=None, help="number of results")
    p.add_argument(
        "--location",
        default=None,
        help='canonical location name for uule, e.g. "Budapest,Budapest,Hungary"',
    )
    p.add_argument("--lat", type=float, default=None, help="latitude for coordinate uule")
    p.add_argument("--lng", type=float, default=None, help="longitude for coordinate uule")
    p.add_argument("--radius", type=int, default=None, help="uule radius in meters")
    p.add_argument("--pws", default="0", choices=["0", "1"], help="0 disables personalization (default: 0)")
    p.add_argument("--domain", default="www.google.com", help="Google domain (default: www.google.com)")
    p.add_argument("--compare", action="store_true", help="also print the mirror URL with gl/hl swapped (hu<->sk)")
    p.add_argument("--json", action="store_true", dest="as_json", help="emit JSON output")
    args = p.parse_args(argv)

    gl = args.gl.lower()
    hl = (args.hl or gl).lower()
    uule = resolve_uule(args)

    url = build_url(args, gl, hl, uule)

    compare_url = None
    if args.compare:
        mgl = _mirror_country(gl)
        mhl = mgl  # mirror language follows the mirror market
        compare_url = build_url(args, mgl, mhl, uule)

    applied = ["gl=%s" % gl, "hl=%s" % hl]
    surface = TYPE_PARAMS.get(args.type, {})
    for k, v in surface.items():
        applied.append("%s=%s" % (k, v))
    if args.type == "web":
        applied.append("type=web")
    applied.append("pws=%s" % args.pws)
    if args.num is not None:
        applied.append("num=%s" % args.num)
    if uule:
        applied.append("uule=%s" % ("coords" if (args.lat is not None) else "canonical"))

    if args.as_json:
        out = {
            "url": url,
            "compare_url": compare_url,
            "params": {
                "query": args.query,
                "gl": gl,
                "hl": hl,
                "type": args.type,
                "pws": args.pws,
                "num": args.num,
                "domain": args.domain,
                "uule": uule,
            },
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    print("URL: " + url)
    if compare_url:
        print("Compare (%s): %s" % (_mirror_country(gl), compare_url))
    print("Applied: " + ", ".join(applied))


if __name__ == "__main__":
    main()
