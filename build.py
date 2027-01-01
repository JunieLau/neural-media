#!/usr/bin/env python3
"""Build the self-contained site: data/neural-media.json + data/new-models.json + data/felstead-leung.json + data/xr.json + data/events.json + data/spatial-storytelling.json + src/* -> nine pages

Pages: index.html (identical copy: Neural-Media.html) = hero, concept, timeline, video, reading;
       who-else.html = landscape (who else works on neural media);
       bci.html = BCI x Neural Media, with the Phase Lock feature chapter;
       new-models.html = New Models / Lil Internet / Caroline Busta: overview, ideas, K link, full archive;
       felstead-leung.html = Daniel Felstead & Jenn Leung: overview, ideas, K link, full archive;
       xr.html = XR (extended reality): taxonomy, latest VR / AR / MR / AI-glasses items;
       events.html = festivals, open calls, markets and talks (XR, immersive, WebXR, world models);
       spatial-storytelling.html = company and project cards;
       devices.html = neural media hardware and wearable interfaces.

Usage:  python3 build.py            (stdlib only)
        python3 build.py --today    (also set meta.last_updated to today's date, UTC+8)

Each page's Latest list is only that page's own entries. The home page is the
Neural Media timeline and does not embed the XR, BCI, New Models, Felstead
& Leung, or Events logs. Events stay on events.html. Every entry needs
key_points: 2 or 3 bilingual lines.

Each page inlines its CSS, JS and the part of the JSON data it needs (thumbnails
as base64), so every page opens directly from disk with no server and no network.
"""
import base64, datetime, json, mimetypes, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data" / "neural-media.json"
NMDATA = HERE / "data" / "new-models.json"
FLDATA = HERE / "data" / "felstead-leung.json"
XRDATA = HERE / "data" / "xr.json"
EVDATA = HERE / "data" / "events.json"
SSDATA = HERE / "data" / "spatial-storytelling.json"
DEVDATA = HERE / "data" / "devices.json"
TZ = datetime.timezone(datetime.timedelta(hours=8))
REQUIRED = ("id", "date", "types", "date_display", "title", "summary", "url", "source")


def check_points(errs, points, where):
    """2–3 short bilingual lines, taken from the entry's own summary."""
    if not isinstance(points, list) or not (2 <= len(points) <= 3):
        errs.append(f"{where}: key_points must list 2 or 3 {{en, zh}} lines")
        return
    for i, k in enumerate(points):
        en = str((k or {}).get("en") or "").strip() if isinstance(k, dict) else ""
        zh = str((k or {}).get("zh") or "").strip() if isinstance(k, dict) else ""
        if not en or not zh:
            errs.append(f"{where}: key_points[{i}] needs both en and zh")
            continue
        words = len(en.split())
        zhlen = len(zh.replace(" ", ""))
        if words > 22:
            errs.append(f"{where}: key_points[{i}] en has {words} words; keep it to about 20")
        if zhlen > 36:
            errs.append(f"{where}: key_points[{i}] zh has {zhlen} characters; keep it to about 30")


def data_uri(rel):
    p = HERE / rel
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def validate(d):
    errs, ids = [], set()
    for n, it in enumerate(d["items"]):
        for k in REQUIRED:
            if k not in it:
                errs.append(f"item {n} ({it.get('id')}): missing '{k}'")
        for k in ("date_display", "title", "summary", "source"):
            v = it.get(k, {})
            if not (isinstance(v, dict) and v.get("en") and v.get("zh")):
                errs.append(f"item {it.get('id')}: '{k}' needs both en and zh")
        check_points(errs, it.get("key_points"), f"item {it.get('id')}")
        for t in it.get("types", []):
            if t not in d["types"]:
                errs.append(f"item {it.get('id')}: unknown type '{t}'")
        if it.get("id") in ids:
            errs.append(f"duplicate id {it.get('id')}")
        ids.add(it.get("id"))
        try:
            datetime.date.fromisoformat(it["date"])
        except Exception:
            errs.append(f"item {it.get('id')}: date must be YYYY-MM-DD")
        if not str(it.get("url", "")).startswith("https://"):
            errs.append(f"item {it.get('id')}: url must be https")
    for rid in d.get("reading", []):
        if rid not in ids:
            errs.append(f"reading list refers to unknown id {rid}")
    L = d.get("landscape")
    if L:
        for k in ("title", "lead"):
            if not (L.get(k, {}).get("en") and L.get(k, {}).get("zh")):
                errs.append(f"landscape.{k} needs both en and zh")
        for g in L.get("groups", []):
            for k in ("title",) + (("note",) if "note" in g else ()):
                if not (g.get(k, {}).get("en") and g.get(k, {}).get("zh")):
                    errs.append(f"landscape group {g.get('key')}: '{k}' needs both en and zh")
            for e in g.get("entries", []):
                nm = e.get("name", {}).get("en")
                for k in ("name", "line"):
                    if not (e.get(k, {}).get("en") and e.get(k, {}).get("zh")):
                        errs.append(f"landscape entry {nm}: '{k}' needs both en and zh")
                check_points(errs, e.get("key_points"), f"landscape entry {nm}")
                if not str(e.get("url", "")).startswith("https://"):
                    errs.append(f"landscape entry {nm}: url must be https")
                for m in e.get("marks", []):
                    if m not in L.get("markers", {}):
                        errs.append(f"landscape entry {nm}: unknown marker '{m}'")
    B = d.get("bci")
    if B:
        def bil(o, where):
            if not (isinstance(o, dict) and o.get("en") and o.get("zh")):
                errs.append(f"bci {where}: needs both en and zh")
        def https(u, where):
            if not str(u or "").startswith("https://"):
                errs.append(f"bci {where}: url must be https")
        def marks(ms, where):
            for m in ms or []:
                if m not in B.get("markers", {}):
                    errs.append(f"bci {where}: unknown marker '{m}'")
        for k in ("title", "lead") + (("note",) if "note" in B else ()):
            bil(B.get(k), k)
        for mk, mv in B.get("markers", {}).items():
            bil(mv, f"marker {mk}")
        for part in ("primer", "theory", "news"):
            if part not in B:
                errs.append(f"bci: missing '{part}'")
            else:
                bil(B[part].get("title"), f"{part}.title")
        for n, c in enumerate(B.get("primer", {}).get("cards", [])):
            bil(c.get("term"), f"primer card {n} term"); bil(c.get("text"), f"primer card {n} text")
            if "url" in c:
                https(c["url"], f"primer card {n}")
        for e in B.get("theory", {}).get("entries", []):
            nm = (e.get("name") or {}).get("en")
            for k in ("name", "source", "line"):
                bil(e.get(k), f"theory '{nm}' {k}")
            check_points(errs, e.get("key_points"), f"theory '{nm}'")
            https(e.get("url"), f"theory '{nm}'"); marks(e.get("marks"), f"theory '{nm}'")
            for l in e.get("links", []):
                https(l.get("url"), f"theory '{nm}' link"); bil(l.get("label"), f"theory '{nm}' link label")
        for e in B.get("news", {}).get("entries", []):
            nm = (e.get("title") or {}).get("en")
            for k in ("date_display", "title", "line"):
                bil(e.get(k), f"news '{nm}' {k}")
            check_points(errs, e.get("key_points"), f"news '{nm}'")
            try:
                datetime.date.fromisoformat(e.get("date", ""))
            except Exception:
                errs.append(f"bci news '{nm}': date must be YYYY-MM-DD")
            https(e.get("url"), f"news '{nm}'"); marks(e.get("marks"), f"news '{nm}'")
            for l in e.get("links") or []:
                https(l.get("url"), f"news '{nm}' link"); bil(l.get("label"), f"news '{nm}' link label")
            if e.get("beside") and e.get("beside") not in {x.get("date") for x in B["news"]["entries"]}:
                errs.append(f"bci news '{nm}': beside date matches no news entry")
    for it in d["items"]:
        for l in it.get("links", []):
            if not str(l.get("url", "")).startswith("https://"):
                errs.append(f"item {it.get('id')}: link url must be https")
    if errs:
        sys.exit("Data errors:\n  " + "\n  ".join(errs))


def validate_nm(N, name="new-models"):
    """Checks for an archive page's data (data/new-models.json, data/felstead-leung.json)."""
    errs = []
    def bil(o, w):
        if not (isinstance(o, dict) and str(o.get("en", "")).strip() and str(o.get("zh", "")).strip()):
            errs.append(f"{name} {w}: needs both en and zh")
    def https(u, w):
        if not str(u or "").startswith("https://"):
            errs.append(f"{name} {w}: url must be https")
    for k in ("title", "lead", "note"):
        bil(N.get(k), k)
    for n, pp in enumerate(N.get("people", [])):
        bil(pp.get("role"), f"person {n} role"); bil(pp.get("text"), f"person {n} text")
        for l in pp.get("links", []):
            https(l.get("url"), f"person {n} link"); bil(l.get("label"), f"person {n} link label")
    for n, ev in enumerate(N.get("evolution", [])):
        bil(ev.get("text"), f"evolution {n}")
    for n, idea in enumerate(N.get("ideas", [])):
        bil(idea.get("term"), f"idea {n} term"); bil(idea.get("text"), f"idea {n} text")
    R = N.get("relation", {})
    bil(R.get("summary"), "relation.summary")
    for part in ("direct", "thematic"):
        if not R.get(part):
            errs.append(f"{name} relation.{part} is empty")
        for n, r in enumerate(R.get(part, [])):
            bil(r.get("text"), f"relation {part} {n}")
            if "url" in r:
                https(r["url"], f"relation {part} {n}")
            if "when" in r:
                bil(r["when"], f"relation {part} {n} when")
    W = N.get("who")
    if W is not None:
        for k, v in W.items():
            bil(v, f"who.{k}")
    for grp in ("formats", "basis", "access"):
        for k, v in N.get(grp, {}).items():
            bil(v, f"{grp}.{k}")
    ids, prev = set(), None
    for n, e in enumerate(N.get("entries", [])):
        w = f"entry {e.get('id', n)}"
        for k in ("id", "date", "fmt", "basis", "access", "title", "summary", "url"):
            if k not in e:
                errs.append(f"{name} {w}: missing '{k}'")
        bil(e.get("title"), f"{w} title"); bil(e.get("summary"), f"{w} summary")
        check_points(errs, e.get("key_points"), f"{name} {w}")
        if "date_display" in e:
            bil(e["date_display"], f"{w} date_display")
        if e.get("nm") is not None:
            bil(e["nm"], f"{w} neural-media note")
        if e.get("fmt") not in N.get("formats", {}):
            errs.append(f"{name} {w}: unknown format '{e.get('fmt')}'")
        if e.get("basis") not in N.get("basis", {}):
            errs.append(f"{name} {w}: unknown basis '{e.get('basis')}'")
        if e.get("access") not in N.get("access", {}):
            errs.append(f"{name} {w}: unknown access '{e.get('access')}'")
        https(e.get("url"), w)
        if W is not None and e.get("who") not in W:
            errs.append(f"{name} {w}: unknown person '{e.get('who')}' (use one of {list(W)})")
        for l in e.get("internal", []):
            bil(l.get("label"), f"{w} internal label")
        for l in e.get("links", []):
            https(l.get("url"), f"{w} link"); bil(l.get("label"), f"{w} link label")
        if e.get("id") in ids:
            errs.append(f"{name} duplicate id {e.get('id')}")
        ids.add(e.get("id"))
        try:
            datetime.date.fromisoformat(e.get("date", ""))
        except Exception:
            errs.append(f"{name} {w}: date must be YYYY-MM-DD")
        if prev and e.get("date", "") > prev:
            errs.append(f"{name} {w}: entries must be ordered newest to oldest ({e.get('date')} after {prev})")
        prev = e.get("date", prev)
        zl = len(e.get("summary", {}).get("zh", ""))
        if zl < 40:
            errs.append(f"{name} {w}: Chinese summary too short ({zl} chars) - write what the episode discusses")
        if e.get("cover") and not str(e["cover"]).startswith("assets/"):
            errs.append(f"{name} {w}: cover must be under assets/")
        if e.get("featured") and not str(e["featured"]).startswith("#"):
            errs.append(f"{name} {w}: featured must be an in-page #anchor")
    # Optional featured series (Felstead & Leung "I'm So Janky")
    S = N.get("series")
    if S:
        bil(S.get("title"), "series.title"); bil(S.get("intro"), "series.intro")
        https(S.get("url"), "series.url")
        if S.get("kicker"): bil(S["kicker"], "series.kicker")
        if S.get("cover") and not str(S["cover"]).startswith("assets/"):
            errs.append(f"{name} series.cover must be under assets/")
        for n, f in enumerate(S.get("films", [])):
            w = f"series film {n}"
            if f.get("entry") not in ids:
                errs.append(f"{name} {w}: entry '{f.get('entry')}' not in archive")
            bil(f.get("title"), f"{w} title"); bil(f.get("summary"), f"{w} summary")
            check_points(errs, f.get("key_points"), f"{name} {w}")
            bil(f.get("ep"), f"{w} ep"); bil(f.get("credits"), f"{w} credits")
            bil(f.get("watch"), f"{w} watch"); https(f.get("url"), w)
            if f.get("nm") is not None: bil(f["nm"], f"{w} nm")
            if f.get("alt_url"): https(f["alt_url"], f"{w} alt_url")
            if f.get("youtube"): https(f["youtube"], f"{w} youtube")
            if f.get("cover") and not str(f["cover"]).startswith("assets/"):
                errs.append(f"{name} {w}: cover must be under assets/")
            zl = len(f.get("summary", {}).get("zh", ""))
            if zl < 40:
                errs.append(f"{name} {w}: Chinese summary too short ({zl})")
    if errs:
        sys.exit("Data errors:\n  " + "\n  ".join(errs))


def validate_xr(X):
    """Checks for data/xr.json. Tags are device/capability labels, not three peer media."""
    errs = []
    def bil(o, w):
        if not (isinstance(o, dict) and str(o.get("en", "")).strip() and str(o.get("zh", "")).strip()):
            errs.append(f"xr {w}: needs both en and zh")
    def https(u, w):
        if not str(u or "").startswith("https://"):
            errs.append(f"xr {w}: url must be https")
    cats = X.get("categories") or {}
    if not cats:
        errs.append("xr: categories missing")
    for k, v in cats.items():
        bil(v, f"category {k}")
    for k in ("title", "lead", "note"):
        bil(X.get(k), k)
    T = X.get("taxonomy") or {}
    bil(T.get("title"), "taxonomy.title")
    bil(T.get("lead"), "taxonomy.lead")
    M = T.get("map") or {}
    for k in ("umbrella", "family_label", "aside", "products_label"):
        bil(M.get(k), f"taxonomy.map.{k}")
    if len(M.get("family") or []) < 3:
        errs.append("xr taxonomy.map.family needs VR, AR, and MR")
    for n, item in enumerate(M.get("family") or []):
        bil(item, f"taxonomy.map.family {n}")
    if len(M.get("products") or []) < 3:
        errs.append("xr taxonomy.map.products needs camera, display, and spatial AR")
    for n, item in enumerate(M.get("products") or []):
        bil(item, f"taxonomy.map.products {n}")
    cols = T.get("columns") or {}
    for k in ("term", "means", "not"):
        bil(cols.get(k), f"taxonomy.columns.{k}")
    if len(T.get("rows") or []) < 5:
        errs.append("xr taxonomy.rows needs XR, VR, AR, MR, and AI glasses")
    for n, row in enumerate(T.get("rows") or []):
        for k in ("term", "means", "not"):
            bil(row.get(k), f"taxonomy.row {n} {k}")
    if not T.get("sources"):
        errs.append("xr taxonomy.sources is empty")
    for n, s in enumerate(T.get("sources") or []):
        https(s.get("url"), f"taxonomy.source {n}")
        bil(s.get("label"), f"taxonomy.source {n}")
    B = X.get("beside") or {}
    bil(B.get("title"), "beside.title")
    bil(B.get("text"), "beside.text")
    for n, l in enumerate(B.get("links") or []):
        bil(l.get("label"), f"beside link {n}")
        if l.get("url"):
            https(l.get("url"), f"beside link {n}")
        elif not str(l.get("href") or "").endswith(".html") and "#" not in str(l.get("href") or ""):
            errs.append(f"xr beside link {n}: needs an https url or an internal href")
    ids, prev = set(), None
    for n, e in enumerate(X.get("entries") or []):
        w = f"entry {e.get('id', n)}"
        for k in ("id", "date", "title", "summary", "url", "source", "tags"):
            if k not in e:
                errs.append(f"xr {w}: missing '{k}'")
        bil(e.get("title"), f"{w} title")
        bil(e.get("summary"), f"{w} summary")
        check_points(errs, e.get("key_points"), f"xr {w}")
        bil(e.get("source"), f"{w} source")
        if "date_display" in e:
            bil(e["date_display"], f"{w} date_display")
        if e.get("nm") is not None:
            bil(e["nm"], f"{w} nm")
        https(e.get("url"), w)
        tags = e.get("tags") or []
        if not tags:
            errs.append(f"xr {w}: needs at least one tag")
        for t in tags:
            if t not in cats:
                errs.append(f"xr {w}: unknown tag '{t}'")
        if e.get("id") in ids:
            errs.append(f"xr duplicate id {e.get('id')}")
        ids.add(e.get("id"))
        try:
            datetime.date.fromisoformat(e.get("date", ""))
        except Exception:
            errs.append(f"xr {w}: date must be YYYY-MM-DD")
        if prev and e.get("date", "") > prev:
            errs.append(f"xr {w}: entries must be ordered newest to oldest ({e.get('date')} after {prev})")
        prev = e.get("date", prev)
        zl = len(e.get("summary", {}).get("zh", ""))
        if zl < 40:
            errs.append(f"xr {w}: Chinese summary too short ({zl} chars)")
        for key in ("cover", "yt_poster"):
            if e.get(key):
                rel = str(e[key])
                if not rel.startswith("assets/xr/"):
                    errs.append(f"xr {w}: {key} must be under assets/xr/")
                elif not (HERE / rel).is_file():
                    errs.append(f"xr {w}: {key} file missing ({rel})")
        if e.get("cover"):
            bil(e.get("cover_alt"), f"{w} cover_alt")
            bil(e.get("cover_credit"), f"{w} cover_credit")
        if e.get("youtube"):
            https(e.get("youtube"), f"{w} youtube")
        for l in e.get("links") or []:
            https(l.get("url"), f"{w} link")
            bil(l.get("label"), f"{w} link label")
        for l in e.get("internal") or []:
            bil(l.get("label"), f"{w} internal label")
    feat = X.get("featured")
    if feat not in ids:
        errs.append(f"xr featured '{feat}' is not an entry id")
    if errs:
        sys.exit("Data errors:\n  " + "\n  ".join(errs))


def validate_events(E):
    """Checks for data/events.json. Fees, venues and clocks that were not published stay 'not listed'."""
    errs = []
    def bil(o, w):
        if not (isinstance(o, dict) and str(o.get("en", "")).strip() and str(o.get("zh", "")).strip()):
            errs.append(f"events {w}: needs both en and zh")
    def https(u, w):
        if not str(u or "").startswith("https://"):
            errs.append(f"events {w}: url must be https")
    formats = E.get("formats") or {}
    statuses = E.get("statuses") or {}
    for key, zh in (("online", "线上"), ("in-person", "线下"), ("hybrid", "线下为主，也可线上参加")):
        if key not in formats:
            errs.append(f"events formats missing '{key}'")
        else:
            bil(formats[key], f"format {key}")
            if formats[key].get("zh") != zh:
                errs.append(f"events format {key} zh must be {zh}")
    for key in ("ongoing", "open-call", "upcoming"):
        if key not in statuses:
            errs.append(f"events statuses missing '{key}'")
        else:
            bil(statuses[key], f"status {key}")
    for k in ("title", "kicker", "lead", "note"):
        bil(E.get(k), k)
    try:
        datetime.date.fromisoformat(E.get("checked", ""))
    except Exception:
        errs.append("events checked must be YYYY-MM-DD")
    ids = set()
    rank = {"ongoing": 0, "open-call": 1, "upcoming": 2}
    prev = None
    for n, e in enumerate(E.get("entries") or []):
        w = f"entry {e.get('id', n)}"
        for k in ("id", "start", "end", "status", "format", "format_en", "format_zh",
                  "format_notes", "title", "summary", "blurb", "face_when", "face_place", "face_fee",
                  "key_points", "location", "fee",
                  "official_url", "links", "times_published", "display_times", "source_timezone", "tags"):
            if k not in e:
                errs.append(f"events {w}: missing '{k}'")
        for k in ("title", "summary", "blurb", "face_when", "face_place", "face_fee",
                  "format_notes", "location", "fee", "times_published", "display_times", "source_timezone"):
            bil(e.get(k), f"{w} {k}")
        blurb_en = str((e.get("blurb") or {}).get("en") or "")
        blurb_words = len(blurb_en.split())
        if blurb_words > 40:
            errs.append(f"events {w}: blurb en has {blurb_words} words; keep it to one or two sentences")
        blurb_zh = len(str((e.get("blurb") or {}).get("zh") or "").replace(" ", ""))
        if blurb_zh > 100:
            errs.append(f"events {w}: blurb zh has {blurb_zh} characters; keep it to one or two sentences")
        points = e.get("key_points")
        if not isinstance(points, list) or not (2 <= len(points) <= 3):
            errs.append(f"events {w}: key_points must list 2 or 3 {{en, zh}} lines")
        else:
            for i, kp in enumerate(points):
                bil(kp, f"{w} key_points[{i}]")
        if e.get("format") not in formats:
            errs.append(f"events {w}: unknown format '{e.get('format')}'")
        elif formats.get(e["format"], {}).get("en") != e.get("format_en") or formats.get(e["format"], {}).get("zh") != e.get("format_zh"):
            errs.append(f"events {w}: format_en/format_zh must match formats.{e.get('format')}")
        if e.get("status") not in statuses:
            errs.append(f"events {w}: unknown status '{e.get('status')}'")
        https(e.get("official_url"), w)
        if e.get("id") in ids:
            errs.append(f"events duplicate id {e.get('id')}")
        ids.add(e.get("id"))
        for key in ("start", "end"):
            try:
                datetime.date.fromisoformat(e.get(key, ""))
            except Exception:
                errs.append(f"events {w}: {key} must be YYYY-MM-DD")
        if e.get("start") and e.get("end") and e["end"] < e["start"]:
            errs.append(f"events {w}: end is before start")
        zl = len((e.get("summary") or {}).get("zh", ""))
        if zl < 40:
            errs.append(f"events {w}: Chinese summary too short ({zl} chars)")
        tags = e.get("tags") or []
        if not tags or not all(isinstance(t, str) and t.strip() for t in tags):
            errs.append(f"events {w}: tags must be a non-empty list of strings")
        roles = set()
        for li, link in enumerate(e.get("links") or []):
            https(link.get("url"), f"{w} link {li}")
            bil(link.get("label"), f"{w} link {li} label")
            if link.get("role") not in ("official", "register", "apply", "info"):
                errs.append(f"events {w} link {li}: role must be official, register, apply, or info")
            roles.add(link.get("role"))
        if "official" not in roles:
            errs.append(f"events {w}: needs an official link")
        if e.get("dates_note") is not None:
            bil(e["dates_note"], f"{w} dates_note")
        if e.get("curator_notes") is not None:
            bil(e["curator_notes"], f"{w} curator_notes")
        img = e.get("image")
        if img:
            rel = str(img.get("file") or "")
            if not rel.startswith("assets/events/"):
                errs.append(f"events {w}: image must be under assets/events/")
            elif not (HERE / rel).is_file():
                errs.append(f"events {w}: image file missing ({rel})")
            bil(img.get("alt"), f"{w} image alt")
            bil(img.get("credit"), f"{w} image credit")
            if img.get("kind") not in ("photo", "logo", "banner"):
                errs.append(f"events {w}: image.kind must be photo, logo, or banner")
            if img.get("source_url"):
                https(img.get("source_url"), f"{w} image source")
        order_key = (rank.get(e.get("status"), 9), e.get("start") or "", e.get("id") or "")
        if prev and order_key < prev:
            errs.append(f"events {w}: entries must be ongoing, then open-call, then upcoming by start date")
        prev = order_key
    # 10 Dec 2026: the MSF volumetric media town hall (24 Nov 2026) has ended and was removed from
    # data/events.json; its card checks below still run only if the entry is ever put back.
    # 30 Dec 2026: the NewImages 2027 open calls closed on 22 Dec 2026 and the card was removed.
    # The earlier requirement that the card stay, with its curator note, no longer applies.
    for required in ():
        hit = next((e for e in E.get("entries") or [] if e.get("id") == required), None)
        if not hit or not (hit.get("curator_notes") or {}).get("en"):
            errs.append(f"events {required}: curator_notes must be shown on this card")
    msf = next((e for e in E.get("entries") or [] if e.get("id") == "msf-volumetric-media-town-hall-2026-11-24"), None)
    if msf:
        fee_en = (msf.get("fee") or {}).get("en", "")
        fee_zh = (msf.get("fee") or {}).get("zh", "")
        if "not listed" not in fee_en.lower() or "未公布" not in fee_zh:
            errs.append("events MSF fee must stay not listed / 未公布 until a price is published")
        if "free" in fee_en.lower() or "免费" in fee_zh:
            errs.append("events MSF fee must not be described as free")
        shown = (msf.get("display_times") or {}).get("zh", "") + (msf.get("display_times") or {}).get("en", "")
        if "23:00" not in shown or "01:00" not in shown:
            errs.append("events MSF card must keep 23:00 on 24 Nov to 01:00 on 25 Nov (UTC+8)")
        local = (msf.get("times_published") or {}).get("en", "")
        if "7:00" not in local and "07:00" not in local:
            errs.append("events MSF card must keep the published 7:00–9:00 PST window")
    if errs:
        sys.exit("Data errors:\n  " + "\n  ".join(errs))


def nm_years(N):
    return sorted({e["date"][:4] for e in N.get("entries", [])}, reverse=True)


SUBNAV = {  # in-page section bar (sticky under the header) for each page
    "home": [("concept", "Concept", "概念"), ("updates", "Latest", "最新"), ("video", "Video", "视频"), ("reading", "Reading", "阅读")],
    "who-else": [("who-latest", "Latest", "最新"), ("g-people", "Scholars & artists", "学者与艺术家"), ("g-institutions", "Institutions", "机构与项目"),
                 ("g-meanings", "Different meanings", "同名异义")],
    "bci": [("bci-latest", "Latest", "最新"), ("phase-lock", "Phase Lock", "《Phase Lock》专题"), ("primer", "Primer", "入门"), ("theory", "Theory", "理论"),
            ("news", "News", "新闻")],
    "devices": [("devices-overview", "Overview", "概览"), ("devices-catalog", "Collection", "装置目录"), ("devices-signals", "Signals", "信号原理")],
    # "new-models": filled in main(): overview sections + one link per year of the archive
}
PAGES = {  # key -> (output files, sections in <main>, data keys kept, title)
    "home": (["Neural-Media.html", "index.html"],
             '  <section class="hero wrap" id="hero"></section>\n' + "".join(
                 f'  <section class="wrap block" id="{s}"></section>\n' for s in ("concept", "updates", "video", "reading")),
             ("meta", "types", "hero", "concept", "featured", "items", "reading"),
             "Neural Media · 神经媒体 | K Allado-McDowell tracker"),
    "who-else": (["who-else.html"], '  <section class="wrap block page-first" id="landscape"></section>\n',
                 ("meta", "types", "landscape"),
                 "Who else works on neural media · 其他研究者与机构 | Neural Media"),
    "bci": (["bci.html"], '  <section class="wrap block page-first" id="bci"></section>\n',
            ("meta", "types", "bci"),
            "BCI × Neural Media · 脑机接口与神经媒体 | Neural Media"),
    "devices": (["devices.html"], '  <section class="wrap block page-first" id="devices"></section>\n',
                ("meta", "devices"), "Devices · 神经媒体装置 | Neural Media"),
    "new-models": (["new-models.html"], '  <section class="wrap block page-first" id="newmodels"></section>\n',
                   ("meta", "types", "newmodels"),
                   "New Models & Lil Internet · New Models 与 Lil Internet | Neural Media"),
    "felstead-leung": (["felstead-leung.html"], '  <section class="wrap block page-first" id="felsteadleung"></section>\n',
                       ("meta", "types", "felsteadleung"),
                       "Daniel Felstead & Jenn Leung · Felstead 与 Leung | Neural Media"),
    "xr": (["xr.html"], '  <section class="wrap block page-first" id="xr"></section>\n',
           ("meta", "types", "xr"),
           "XR · 扩展现实 | Neural Media"),
    "events": (["events.html"], '  <section class="wrap block page-first" id="events"></section>\n',
               ("meta", "events"),
               "Events · 活动 | Neural Media"),
    "spatial-storytelling": (["spatial-storytelling.html"], '  <section class="wrap block page-first" id="spatial-storytelling"></section>\n',
                             ("meta", "spatial"),
                             "Spatial Storytelling · 空间叙事 | Neural Media"),
}


def validate_pages(d):
    errs = []
    keys = [p.get("key") for p in d.get("pages", [])]
    if keys != list(PAGES):
        errs.append(f"pages must list {list(PAGES)} in order, got {keys}")
    files = {p["file"] for p in d.get("pages", [])} | {"Neural-Media.html"}
    for p in d.get("pages", []):
        if not (p.get("label", {}).get("en") and p.get("label", {}).get("zh")):
            errs.append(f"page {p.get('key')}: label needs both en and zh")
    def chk(href, where):
        f = href.split("#")[0]
        if f and f not in files:
            errs.append(f"{where}: internal link to unknown page '{href}'")
        anchor = href.split("#")[1] if "#" in href else ""
        known = ({a for v in SUBNAV.values() for a, _, _ in v} | {"landscape", "bci", "top", "newmodels", "felsteadleung", "xr", "events"}
                 | {"e-" + e["id"] for k in ("newmodels", "felsteadleung") for e in d.get(k, {}).get("entries", [])}
                 | {"e-" + e["id"] for e in d.get("xr", {}).get("entries", [])}
                 | {"e-" + e["id"] for e in d.get("events", {}).get("entries", [])}
                 | {"lx-" + e["id"] for e in d.get("events", {}).get("entries", [])}
                 | {"janky-" + f["entry"] for f in d.get("felsteadleung", {}).get("series", {}).get("films", [])}
                 | {"i-" + it["id"] for it in d["items"]})
        if anchor and anchor not in known:
            errs.append(f"{where}: unknown anchor '#{anchor}'")
    for it in d["items"]:
        if "internal" in it:
            chk(it["internal"].get("href", ""), f"item {it['id']}")
            if not (it["internal"].get("label", {}).get("en") and it["internal"].get("label", {}).get("zh")):
                errs.append(f"item {it['id']}: internal label needs both en and zh")
    for e in d.get("bci", {}).get("theory", {}).get("entries", []):
        if "internal" in e:
            chk(e["internal"].get("href", ""), f"theory {e['name']['en']}")
    for g in d.get("landscape", {}).get("groups", []):
        for e in g.get("entries", []):
            if "internal" in e:
                chk(e["internal"].get("href", ""), f"landscape {e['name']['en']}")
                if not (e["internal"].get("label", {}).get("en") and e["internal"].get("label", {}).get("zh")):
                    errs.append(f"landscape {e['name']['en']}: internal label needs both en and zh")
    for k in ("newmodels", "felsteadleung"):
        for e in d.get(k, {}).get("entries", []):
            for l in e.get("internal", []):
                chk(l.get("href", ""), f"{k} entry {e['id']}")
        for part in ("direct", "thematic"):
            for r in d.get(k, {}).get("relation", {}).get(part, []):
                if "internal" in r:
                    chk(r["internal"], f"{k} relation")
    for e in d.get("xr", {}).get("entries", []):
        for l in e.get("internal") or []:
            chk(l.get("href", ""), f"xr entry {e.get('id')}")
    for l in d.get("xr", {}).get("beside", {}).get("links") or []:
        if l.get("href"):
            chk(l.get("href"), "xr beside")
    F = d.get("bci", {}).get("feature")
    if F:
        def bil(o, w):
            if not (isinstance(o, dict) and o.get("en") and o.get("zh")):
                errs.append(f"feature {w}: needs both en and zh")
        def https(u, w):
            if not str(u or "").startswith("https://"):
                errs.append(f"feature {w}: url must be https")
        for k in ("kicker", "subtitle", "byline", "note"):
            bil(F.get(k), k)
        bil(F["definition"].get("quote"), "definition.quote"); bil(F["definition"].get("note"), "definition.note")
        for n, c in enumerate(F.get("cta", [])):
            https(c.get("url"), f"cta {n}"); bil(c.get("label"), f"cta {n} label")
        bil(F["author"].get("title"), "author.title"); bil(F["author"].get("text"), "author.text")
        for l in F["author"].get("links", []):
            https(l.get("url"), "author link"); bil(l.get("label"), "author link label")
        bil(F["argument"].get("title"), "argument.title")
        for n, pt in enumerate(F["argument"].get("points", [])):
            bil(pt.get("term"), f"point {n} term"); bil(pt.get("text"), f"point {n} text")
            if "quote" in pt:
                bil(pt["quote"], f"point {n} quote")
        bil(F["structure"].get("title"), "structure.title"); bil(F["structure"].get("intro"), "structure.intro")
        for pt in F["structure"].get("parts", []):
            for k in ("name", "question", "text"):
                bil(pt.get(k), f"part {pt.get('num')} {k}")
            https(pt.get("url"), f"part {pt.get('num')}")
            for s in pt.get("sections", []):
                bil(s, f"part {pt.get('num')} section")
        bil(F["versions"].get("title"), "versions.title")
        for v in F["versions"].get("entries", []):
            try:
                datetime.date.fromisoformat(v.get("date", ""))
            except Exception:
                errs.append(f"feature version {v.get('label')}: date must be YYYY-MM-DD")
            bil(v.get("text"), f"version {v.get('label')}")
            if not isinstance(v.get("label"), str):
                bil(v.get("label"), "version label")
        https(F["versions"]["source"].get("url"), "versions.source")
        bil(F["chain"].get("title"), "chain.title"); bil(F["chain"].get("note"), "chain.note")
        for s in F["chain"].get("steps", []):
            bil(s.get("date"), f"chain {s.get('who')} date"); bil(s.get("what"), f"chain {s.get('who')} what")
            https(s.get("url"), f"chain {s.get('who')}")
    if errs:
        sys.exit("Data errors:\n  " + "\n  ".join(errs))


def nav_html(d, key):
    out = []
    for p in d["pages"]:
        href = "#top" if p["key"] == key else p["file"]
        cur = ' aria-current="page"' if p["key"] == key else ""
        out.append(f'<a href="{href}" data-internal{cur}><span class="t en">{p["label"]["en"]}</span>'
                   f'<span class="t zh">{p["label"]["zh"]}</span></a>')
    return "".join(out)


def subnav_html(key):
    links = "".join(f'<a href="#{a}" data-spy="{a}"><span class="t en">{en}</span><span class="t zh">{zh}</span></a>'
                    for a, en, zh in SUBNAV[key])
    return ('<nav class="subnav" aria-label="On this page · 本页导航"><div class="wrap subnav-in">'
            '<span class="sublabel"><span class="t en">On this page</span><span class="t zh">本页</span></span>' + links + '</div></nav>')


def validate_spatial(data):
    """The reference board keeps one credited image and direct links per company."""
    import re
    from urllib.parse import urlsplit
    errors, seen = [], set()
    def bilingual(entry, key, where):
        obj = entry.get(key)
        if not isinstance(obj, dict) or not all(isinstance(obj.get(lang), str) and obj[lang].strip() for lang in ("en", "zh")):
            errors.append(f"{where}: {key} needs both languages")
    try:
        datetime.date.fromisoformat(data.get("checked", ""))
    except (ValueError, TypeError):
        errors.append("spatial: invalid checked date")
    if not data.get("entries"):
        errors.append("spatial: empty card board")
    for entry in data.get("entries", []):
        key = entry.get("id", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in seen:
            errors.append(f"spatial: invalid or duplicate id {key}")
        seen.add(key)
        if entry.get("category") not in ("studio", "venue", "tools", "historical", "screen"):
            errors.append(f"spatial {key}: unknown category")
        for field in ("title", "place", "focus", "blurb", "advantage", "strength", "limit", "funding"):
            bilingual(entry, field, key)
        ref = entry.get("referenceDate", {})
        if ref.get("role") not in ("release", "showcase", "announcement", "documented", "checked") or not ref.get("case") or not re.fullmatch(r"\d{4}(?:-\d{2}){0,2}", ref.get("value", "")):
            errors.append(f"spatial {key}: invalid or missing reference date")
        image = entry.get("image", {})
        bilingual(image, "alt", key)
        rel = image.get("file", "")
        if rel != f"assets/spatial/{key}.webp" or not (HERE / rel).is_file() or not image.get("credit"):
            errors.append(f"spatial {key}: missing local cover or credit")
        if urlsplit(image.get("source", "")).scheme != "https":
            errors.append(f"spatial {key}: missing image attribution link")
        links = entry.get("links", [])
        urls = set()
        if len(links) < 2 or not any(link.get("role") == "work" for link in links):
            errors.append(f"spatial {key}: at least two links and one work needed")
        for link in links:
            bilingual(link, "label", key)
            url = link.get("url", "")
            parts = urlsplit(url)
            if parts.scheme != "https" or not parts.netloc or url in urls or link.get("role") not in ("work", "interview", "source", "funding"):
                errors.append(f"spatial {key}: invalid or duplicate source {url}")
            urls.add(url)
    market = data.get("market", [])
    if {item.get("kind") for item in market} != {"trade", "report", "paper"}:
        errors.append("spatial: market panel needs industry news, reports and research")
    market_urls = set()
    for item in market:
        for field in ("title", "source", "summary"):
            bilingual(item, field, "spatial market")
        url = item.get("url", "")
        if urlsplit(url).scheme != "https" or not urlsplit(url).netloc or url in market_urls:
            errors.append(f"spatial market: invalid or duplicate source {url}")
        if not re.fullmatch(r"\d{4}(?:-\d{2}){0,2}", item.get("date", "")):
            errors.append(f"spatial market: invalid date for {url}")
        visual = item.get("visual", {})
        bilingual(visual, "caption", "spatial market visual")
        visual_ok = visual.get("entry") in seen if "entry" in visual else (
            visual.get("file", "").startswith("assets/") and (HERE / visual.get("file", "")).is_file()
            and visual.get("credit") and urlsplit(visual.get("source", "")).scheme == "https")
        if not visual_ok:
            errors.append(f"spatial market: missing image or attribution for {url}")
        market_urls.add(url)
    if errors:
        sys.exit("Data errors:\n  " + "\n  ".join(errors))


def validate_devices(board):
    """Require primary-linked, bilingual, classified and illustrated devices."""
    datetime.date.fromisoformat(board["checked"])
    seen = set()
    for e in board["entries"]:
        if e["id"] in seen:
            sys.exit("Duplicate device: " + e["id"])
        seen.add(e["id"])
        assert e["category"] in {"physiology", "neural", "speech", "control", "memory"}
        assert e["status"] in {"commercial", "research", "preorder"}
        for field in ("name", "reference", "signal", "wear", "summary", "limit", "relevance"):
            assert e[field]["en"].strip() and e[field]["zh"].strip(), (e["id"], field)
        assert (HERE / e["image"]["file"]).is_file(), e["id"]
        assert e["image"]["credit"].strip()
        for url in [e["url"], e["image"]["source"]] + [l["url"] for l in e["links"]]:
            assert url.startswith("https://"), url
        for link in e["links"]:
            assert link["label"]["en"].strip() and link["label"]["zh"].strip()


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    if "--today" in sys.argv:
        d["meta"]["last_updated"] = datetime.datetime.now(TZ).date().isoformat()
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    d["newmodels"] = json.loads(NMDATA.read_text(encoding="utf-8"))
    d["felsteadleung"] = json.loads(FLDATA.read_text(encoding="utf-8"))
    d["xr"] = json.loads(XRDATA.read_text(encoding="utf-8"))
    d["events"] = json.loads(EVDATA.read_text(encoding="utf-8"))
    d["spatial"] = json.loads(SSDATA.read_text(encoding="utf-8"))
    validate(d)
    validate_nm(d["newmodels"])
    validate_nm(d["felsteadleung"], "felstead-leung")
    validate_xr(d["xr"])
    validate_events(d["events"])
    validate_spatial(d["spatial"])
    d["devices"] = json.loads(DEVDATA.read_text(encoding="utf-8"))
    validate_devices(d["devices"])
    # Slim "latest" feed for who-else (no thumbnails): recent context / cross-linked items.
    def _slim_latest(items, last_updated, days=30, min_n=6, max_n=8):
        import datetime as _dt
        asof = _dt.date.fromisoformat(last_updated)
        cut = (asof - _dt.timedelta(days=days)).isoformat()
        def score(it):
            types = it.get("types") or []
            href = (it.get("internal") or {}).get("href") or ""
            return ("context" in types) or any(k in href for k in ("who-else", "felstead", "new-models", "bci", "xr"))
        pool = [i for i in items if score(i)] or list(items)
        pool = sorted(pool, key=lambda i: i["date"], reverse=True)
        recent = [i for i in pool if i["date"] >= cut]
        chosen = recent if len(recent) >= min_n else pool[:max(min_n, len(recent))]
        out = []
        for i in chosen[:max_n]:
            out.append({
                "id": i["id"], "date": i["date"], "date_display": i["date_display"],
                "title": i["title"], "summary": i["summary"], "key_points": i.get("key_points") or [], "url": i["url"],
                "types": i.get("types", []),
                "internal": i.get("internal"),
            })
        return out
    d["landscape"]["latest"] = _slim_latest(d["items"], d["meta"]["last_updated"])
    SUBNAV["new-models"] = ([("nm-latest", "Latest", "最新"), ("nm-about", "Who", "是谁"), ("nm-ideas", "Ideas", "核心观点"), ("nm-k", "K & neural media", "与 K 的关系"),
                             ("nm-archive", "Archive", "全部节目")]
                            + [(f"y{y}", y, y) for y in nm_years(d["newmodels"])])
    SUBNAV["felstead-leung"] = ([("fl-latest", "Latest", "最新"), ("fl-about", "Who", "是谁"), ("fl-ideas", "Ideas", "核心观点"), ("fl-k", "K & neural media", "与 K 的关系"),
                                 ("fl-janky", "I'm So Janky", "影像随笔"),
                                 ("fl-archive", "Archive", "全部作品")]
                                + [(f"y{y}", y, y) for y in nm_years(d["felsteadleung"])])
    SUBNAV["xr"] = [("xr-latest", "Latest", "最新"), ("xr-taxonomy", "Taxonomy", "概念"),
                    ("xr-feature", "VR Glasses", "VR 眼镜"), ("xr-log", "Log", "动态"),
                    ("xr-beside", "Neural media", "与神经媒体")]
    SUBNAV["events"] = [("ev-latest", "Latest", "最新"), ("ev-ongoing", "Ongoing", "进行中"),
                        ("ev-calls", "Open calls", "公开征集"), ("ev-upcoming", "Upcoming", "即将举行")]
    # Each page's Latest list is only that page's own entries. Home gets the
    # Neural Media timeline (items) and must not embed the XR, BCI, New Models,
    # Felstead & Leung, or Events logs. The XR page does not receive events either.
    for foreign in ("xr", "xr_latest", "xr_tags", "newmodels", "felsteadleung", "bci", "landscape", "events", "spatial"):
        if foreign in PAGES["home"][2]:
            sys.exit(f"Data errors:\n  home page must not include {foreign}")
    if "events" in PAGES["xr"][2]:
        sys.exit("Data errors:\n  XR page must not include events")
    validate_pages(d)
    keys = [g["key"] for g in d.get("landscape", {}).get("groups", [])]
    for a, _, _ in SUBNAV["who-else"]:
        if not a.startswith("g-"):
            continue
        if a[2:] not in keys:
            sys.exit(f"Data errors:\n  who-else in-page bar points to missing landscape group '{a[2:]}'")
    d["items"].sort(key=lambda i: i["date"], reverse=True)
    # inline images
    d["featured"]["thumbnail"] = data_uri(d["featured"]["thumbnail"])
    for it in d["items"]:
        if it.get("thumbnail"):
            it["thumbnail"] = data_uri(it["thumbnail"])
    # Felstead & Leung film / series covers (DIS posters)
    FL = d["felsteadleung"]
    for e in FL.get("entries", []):
        if e.get("cover"):
            e["cover"] = data_uri(e["cover"])
    if FL.get("series"):
        if FL["series"].get("cover"):
            FL["series"]["cover"] = data_uri(FL["series"]["cover"])
        for f in FL["series"].get("films", []):
            if f.get("cover"):
                f["cover"] = data_uri(f["cover"])
    # XR stills and YouTube poster fallbacks. Paths were checked in validate_xr.
    for e in d["xr"].get("entries", []):
        for key in ("cover", "yt_poster"):
            if e.get(key):
                e[key] = data_uri(e[key])
    for e in d["events"].get("entries", []):
        img = e.get("image") or {}
        if img.get("file"):
            img["file"] = data_uri(img["file"])
    tpl = (HERE / "src" / "template.html").read_text(encoding="utf-8")
    css = (HERE / "src" / "styles.css").read_text(encoding="utf-8")
    js = (HERE / "src" / "app.js").read_text(encoding="utf-8")
    if "xr_latest" in js or "xr_tags" in js:
        sys.exit("Data errors:\n  renderer must not embed another page's latest feed on the home page")
    spatial_css = (HERE / "src" / "spatial.css").read_text(encoding="utf-8")
    spatial_js = (HERE / "src" / "spatial.js").read_text(encoding="utf-8")
    dev_css = (HERE / "src" / "devices.css").read_text(encoding="utf-8")
    dev_js = (HERE / "src" / "devices.js").read_text(encoding="utf-8")
    for entry in d["devices"]["entries"]:
        entry["image"]["file"] = data_uri(entry["image"]["file"])
    for entry in d["spatial"]["entries"]:
        entry["image"]["file"] = data_uri(entry["image"]["file"])
    report = []
    for key, (files, main_html, keep, title) in PAGES.items():
        sub = {k: d[k] for k in keep if k in d}
        sub["pages"] = d["pages"]
        blob = json.dumps(sub, ensure_ascii=False).replace("</", "<\\/")
        html = (tpl.replace("<!--__TITLE__-->", title)
                   .replace("<!--__PAGE__-->", key)
                   .replace("<!--__HOME__-->", "#top" if key == "home" else "index.html")
                   .replace("<!--__NAV__-->", nav_html(d, key))
                   .replace("<!--__SUBNAV__-->", subnav_html(key) if SUBNAV.get(key) else "")
                   .replace("<!--__MAIN__-->", main_html.rstrip("\n"))
                   .replace("/*__CSS__*/", css + ("\n" + spatial_css if key == "spatial-storytelling" else "\n" + dev_css if key == "devices" else ""))
                   .replace("/*__DATA__*/null", blob)
                   .replace("/*__JS__*/", js + ("\n" + spatial_js if key == "spatial-storytelling" else "\n" + dev_js if key == "devices" else "")))
        for f in files:
            (HERE / f).write_text(html, encoding="utf-8")
        report.append(f"{' = '.join(files)} ({len(html)//1024} KB)")
    counts = {}
    for it in d["items"]:
        for t in it["types"]:
            counts[t] = counts.get(t, 0) + 1
    print("Built " + "; ".join(report))
    print(f"{len(d['items'])} items; by type: {counts}; last_updated {d['meta']['last_updated']} (UTC+8)")
    E = d["newmodels"]["entries"]
    by_year, by_fmt, by_basis = {}, {}, {}
    for e in E:
        by_year[e["date"][:4]] = by_year.get(e["date"][:4], 0) + 1
        by_fmt[e["fmt"]] = by_fmt.get(e["fmt"], 0) + 1
        by_basis[e["basis"]] = by_basis.get(e["basis"], 0) + 1
    print(f"new-models: {len(E)} entries; flagged neural media/future media: {sum(1 for e in E if e.get('nm'))}")
    print(f"  by year: {dict(sorted(by_year.items(), reverse=True))}")
    print(f"  by format: {by_fmt}")
    print(f"  by basis: {by_basis}")
    F = d["felsteadleung"]["entries"]
    cnt = lambda key: dict(sorted(((k, sum(1 for e in F if key(e) == k)) for k in {key(e) for e in F}), key=lambda x: -x[1]))
    print(f"felstead-leung: {len(F)} entries; flagged neural media/future media: {sum(1 for e in F if e.get('nm'))}")
    print(f"  by person: {cnt(lambda e: e['who'])}")
    print(f"  by year: {dict(sorted(cnt(lambda e: e['date'][:4]).items(), reverse=True))}")
    print(f"  by format: {cnt(lambda e: e['fmt'])}")
    print(f"  by basis: {cnt(lambda e: e['basis'])}")
    XR = d["xr"]["entries"]
    tag_counts = {}
    for e in XR:
        for t in e.get("tags") or []:
            tag_counts[t] = tag_counts.get(t, 0) + 1
    print(f"xr: {len(XR)} entries; featured {d['xr'].get('featured')}; tags {tag_counts}")
    EV = d["events"]["entries"]
    ev_status = {}
    for e in EV:
        ev_status[e["status"]] = ev_status.get(e["status"], 0) + 1
    print(f"events: {len(EV)} entries; status {ev_status}; with image {sum(1 for e in EV if e.get('image'))}")
    # Events stay on events.html. The nav link is on every page.
    home_html = (HERE / "index.html").read_text(encoding="utf-8")
    xr_html = (HERE / "xr.html").read_text(encoding="utf-8")
    ev_html = (HERE / "events.html").read_text(encoding="utf-8")
    for needle in ("idfa-doclab-2026", "msf-volumetric-media-town-hall"):
        if needle in home_html:
            sys.exit(f"Data errors:\n  home page embeds events ({needle})")
        if needle in xr_html:
            sys.exit(f"Data errors:\n  XR page embeds events ({needle})")
    pages = ["index.html", "Neural-Media.html", "who-else.html", "bci.html", "devices.html", "new-models.html", "felstead-leung.html", "xr.html", "events.html", "spatial-storytelling.html"]
    for name in pages:
        text = (HERE / name).read_text(encoding="utf-8")
        nav = text.split('<nav class="nav"', 1)[1].split("</nav>", 1)[0]
        if not nav.endswith('<span class="t zh">空间叙事</span></a>'):
            sys.exit(f"Data errors:\n  {name} lacks the rightmost Spatial Storytelling link")
        if name != "devices.html" and 'href="devices.html"' not in nav:
            sys.exit(f"Data errors:\n  {name} lacks the Devices link")
        if name == "events.html":
            if 'aria-current="page"' not in text or ">Events<" not in text or ">活动<" not in text:
                sys.exit("Data errors:\n  events.html nav is missing Events / 活动")
            if "ev-grid" not in text:
                sys.exit("Data errors:\n  events page renderer is missing the card grid")
        elif 'href="events.html"' not in text or ">Events<" not in text or ">活动<" not in text:
            sys.exit(f"Data errors:\n  {name} nav is missing Events / 活动")
    missing = [e["id"] for e in EV if e["id"] not in ev_html]
    if missing:
        sys.exit("Data errors:\n  events.html is missing cards: " + ", ".join(missing))


if __name__ == "__main__":
    main()
