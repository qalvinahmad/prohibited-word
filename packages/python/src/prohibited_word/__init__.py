"""Prohibited-word form validation — 130 bahasa/lokal, offline + remote update opsional.

Data: safe_text (MIT (c) 2024 Ronit Rameja) + kurasi v3.
Mesin: trie + word-boundary + separator-skip; locale (lang+region);
emoji regional; severity; lihat packages/core/NORMALIZER.md.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

_HERE = Path(__file__).parent


def _load(name: str):
    try:
        return json.loads((_HERE / name).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return None


DB = _load("words.json") or _load("words-lite.json") or {"version": 0, "meta": {}, "langs": {}, "regions": {}, "emoji": {}}
DICT_ID = f"{DB.get('version', 0)}:{len(DB.get('langs', {}))}"

_LEET = {"@": "a", "4": "a", "8": "b", "(": "c", "3": "e", "1": "i", "!": "i",
        "0": "o", "$": "s", "5": "s", "7": "t", "+": "t", "v": "u", "#": "h"}

_DIGIT_WORDS = {"nol": "0", "kosong": "0", "satu": "1", "dua": "2", "tiga": "3",
    "empat": "4", "lima": "5", "enam": "6", "tujuh": "7", "delapan": "8", "sembilan": "9",
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "oh": "0"}

_ID_PROVINCE = {"11","12","13","14","15","16","17","18","19","21","31","32","33","34",
    "35","36","51","52","53","61","62","63","64","65","71","72","73","74","75","76","81","82","91","92","94"}


def deobfuscate(text: str | None) -> str:
    s = str(text or "").lower()
    s = re.sub(r"[{\[(]\s*at\s*[\])}]|\sat\s(?=[a-z0-9])", "@", s)
    s = re.sub(r"[{\[(]\s*dots?\s*[\])}]|\sdots?(?=\s|$)|\btitik\b", ".", s)
    s = re.sub(r"\b(nol|kosong|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|zero|one|two|three|four|five|six|seven|eight|nine|oh)\b",
               lambda m: _DIGIT_WORDS[m.group(1)], s)
    s = re.sub(r"\b[a-z0-9](?: [a-z0-9])+\b", lambda m: m.group(0).replace(" ", ""), s)
    s = re.sub(r"\s*([@.])\s*", r"\1", s)
    s = re.sub(r"(?<=\d)[\s.()\-]+(?=\d)", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _valid_nik(d: str) -> bool:
    if d[:2] not in _ID_PROVINCE:
        return False
    try:
        dd, mm = int(d[6:8]), int(d[8:10])
    except ValueError:
        return False
    return ((1 <= dd <= 31) or (41 <= dd <= 71)) and 1 <= mm <= 12


def _luhn_ok(d: str) -> bool:
    total, dbl = 0, False
    for ch in reversed(d):
        n = ord(ch) - 48
        if dbl:
            n *= 2
            if n > 9:
                n -= 9
        total += n
        dbl = not dbl
    return total % 10 == 0


_PII_RES = [
    ("email", re.compile(r"[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}"), 0.85, False),
    ("phone", re.compile(r"(?:\+?62|0)8\d{7,11}"), 0.85, False),
    ("phone", re.compile(r"\+\d{8,15}"), 0.8, False),
    ("ssn", re.compile(r"\b\d{3}[- ]\d{2}[- ]\d{4}\b"), 0.7, False),
    ("crypto_wallet", re.compile(r"\b(bc1[a-z0-9]{25,59}|[13][a-km-zA-HJ-NP-Z1-9]{25,34}|0x[a-f0-9]{40})\b", re.I), 0.85, True),
    ("payment_link", re.compile(r"\b(paypal\.me/\S+|(bit\.ly|tinyurl\.com|t\.co|s\.id|gg\.gg|lynk\.id|tiny\.cc|is\.gd|cutt\.ly)/\S+)", re.I), 0.6, True),
    ("passport", re.compile(r"\b[a-z]\d{7}\b"), 0.45, False),
]


def _scan_pii(stream: str, want_pii: bool, want_scam: bool, types, min_conf: float):
    hits = []

    def push_span(start, end, word, typ, conf, action, detector):
        if conf < min_conf or (types and typ not in types):
            return
        hits.append({"start": start, "end": end, "word": word, "type": typ,
                     "conf": conf, "action": action, "detector": detector})

    if want_pii:
        for typ, rx, conf, _ in [r for r in _PII_RES if not r[3]]:
            for m in rx.finditer(stream):
                push_span(m.start(), m.end(), m.group(0), typ, conf, "block", "pii")
        for m in re.finditer(r"\d{16}", stream):
            if _valid_nik(m.group(0)):
                push_span(m.start(), m.end(), m.group(0), "nik", 0.9, "block", "pii")
        for m in re.finditer(r"(?:\d[ \-.]*?){13,19}", stream):
            d = re.sub(r"\D", "", m.group(0))
            if not 13 <= len(d) <= 19:
                continue
            push_span(m.start(), m.end(), d, "bank_card", 0.95 if _luhn_ok(d) else 0.4, "block", "pii")
        for m in re.finditer(r"\d{16}", stream):
            if not _valid_nik(m.group(0)):
                push_span(m.start(), m.end(), m.group(0), "nik", 0.4, "block", "pii")
    if want_scam:
        for typ, rx, conf, _ in [r for r in _PII_RES if r[3]]:
            for m in rx.finditer(stream):
                push_span(m.start(), m.end(), m.group(0), typ, conf, "block", "scam")
    if want_pii and (not types or "bank_account" in types):
        for m in re.finditer(r"\b\d{10,16}\b", stream):
            s, e = m.start(), m.end()
            if any(h["detector"] == "pii" and h["start"] < e and s < h["end"] for h in hits):
                continue
            if 0.3 >= min_conf:
                hits.append({"start": s, "end": e, "word": m.group(0), "type": "bank_account",
                             "conf": 0.3, "action": "block", "detector": "pii"})
    hits.sort(key=lambda h: (h["start"], -h["end"]))
    kept = []
    for h in hits:
        if kept and kept[-1]["end"] >= h["end"]:
            continue
        kept.append(h)
    return kept

_MATURITY_CONF = {"curated": 0.7, "regional": 0.6, "starter": 0.4, "verified": 0.95}


def _conf_of_maturity(m) -> float:
    return _MATURITY_CONF.get(m or "", 0.5)


def _is_emoji(c: str) -> bool:
    return unicodedata.category(c) == "So"


# Huruf Kiril yang bentuknya sama dengan Latin; hanya dipakai pada token yang mencampur keduanya ('кontol').
_LOOKALIKE = {"а": "a", "в": "b", "е": "e", "ѕ": "s", "і": "i", "ј": "j", "к": "k", "м": "m",
              "н": "h", "о": "o", "р": "p", "с": "c", "т": "t", "у": "y", "х": "x"}


def _letter_like(c: str) -> bool:
    return c.isalnum() or c in "@($+#"


def _fold_leet(s: str) -> str:
    """Leet + huruf mirip, per token (panjang tetap). Token berangka tanpa huruf ('741') dibiarkan;
    '!' penutup ('babi!') dan '(' pembuka ('(anjing)') bukan huruf. Lihat NORMALIZER.md."""
    out = list(s)
    tokens = [m.span() for m in re.finditer(r"\S+", s)]
    word = [any(c == "@" or c.isalpha() for c in s[a:b]) for a, b in tokens]
    live = [w or not any("0" <= c <= "9" for c in s[a:b]) for w, (a, b) in zip(word, tokens)]
    # Deret token satu huruf ('4 n j 1 n g') dinilai bersama.
    i = 0
    while i < len(tokens):
        j = i
        while j < len(tokens) and tokens[j][1] - tokens[j][0] == 1:
            j += 1
        if any(word[i:j]):
            live[i:j] = [True] * (j - i)
        i = max(j, i + 1)
    for (a, b), on in zip(tokens, live):
        if not on:
            continue
        latin = any("a" <= c <= "z" for c in s[a:b])
        for k in range(a, b):
            c = s[k]
            if latin and c in _LOOKALIKE:
                out[k] = _LOOKALIKE[c]
            if c not in _LEET:
                continue
            if c == "(" and k == a:
                continue
            if "0" <= c <= "9":
                # Angka utuh 2+ digit di dalam token ('kode-741') tetap angka.
                x, y = k, k + 1
                while x > a and "0" <= s[x - 1] <= "9":
                    x -= 1
                while y < b and "0" <= s[y] <= "9":
                    y += 1
                if y - x > 1 and not (x > a and _letter_like(s[x - 1])) and not (y < b and _letter_like(s[y])):
                    continue
            if c == "!":
                nxt = k + 1
                while nxt < b and s[nxt] == "!":
                    nxt += 1
                if nxt >= b or not _letter_like(s[nxt]):
                    continue
            out[k] = _LEET[c]
    return "".join(out)


def normalize(text: str | None) -> str:
    s = str(text or "").lower()
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not 0x300 <= ord(c) <= 0x36F)
    s = "".join(f" {c} " if _is_emoji(c) else c for c in _fold_leet(s))
    return re.sub(r"\s+", " ", s).strip()


def emoji_key(e: str) -> str:
    return "".join(c for c in str(e) if unicodedata.category(c) not in ("Mn", "Mc", "Me", "Sk"))


def entry_pattern(word: str) -> str:
    return "".join(c for c in normalize(word) if c.isalnum() or _is_emoji(c))


def display_form(word: str) -> str:
    s = normalize(word)
    i, j = 0, len(s)
    while i < j and not (s[i].isalnum() or _is_emoji(s[i])):
        i += 1
    while j > i and not (s[j - 1].isalnum() or _is_emoji(s[j - 1])):
        j -= 1
    return s[i:j]


def parse_locale(locale: str | None) -> dict:
    if not locale:
        return {}
    parts = re.split(r"[-_]", str(locale))
    out = {}
    if parts and parts[0]:
        out["lang"] = parts[0].lower()
    if len(parts) > 1 and parts[1]:
        out["region"] = parts[1].upper()
    return out


def _build_trie(patterns: list[tuple[str, int]]):
    root: dict = {"next": {}, "out": [], "max": 0}
    for p, idx in patterns:
        chars = list(p)
        root["max"] = max(root["max"], len(chars))
        node = root
        for ch in chars:
            node = node["next"].setdefault(ch, {"next": {}, "out": []})
        node["out"].append(idx)
    return root


def _scan(root, runes: list[str], alnum: list[bool], free: list[bool],
          lens: list[int], hits: list):
    """Aturan penelusuran ada di NORMALIZER.md ("Matching")."""
    n = len(runes)
    # Huruf ke-2 dan seterusnya dari deret 3+ huruf yang sama ('anjiiing') boleh dilewati.
    repeat = [False] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and runes[j] == runes[i]:
            j += 1
        if j - i >= 3 and alnum[i]:
            for k in range(i + 1, j):
                repeat[k] = True
        i = j
    for i in range(n):
        start_ok = i == 0 or not alnum[i - 1]
        if alnum[i] and not start_ok:
            continue  # pola bebas-boundary tidak pernah diawali huruf/angka
        nodes = [root]
        masked: list = []  # node yang dicapai dengan menebak huruf di balik '*'
        masks = skipped = 0
        j = i

        def emit(nds, min_len):
            bounded = start_ok and (j + 1 >= n or not alnum[j + 1])
            for nd in nds:
                for idx in nd["out"]:
                    if lens[idx] < min_len or not (bounded or (free[idx] and not alnum[j])):
                        continue
                    hits.append((idx, i, j + 1))

        def step(nds):
            out = {}
            for nd in nds:
                child = nd["next"].get(runes[j])
                if child is not None:
                    out[id(child)] = child
                if repeat[j] and j > i:
                    out[id(nd)] = nd
            return list(out.values())

        while j < n and j < i + root["max"] + 10 + skipped:
            c = runes[j]
            if alnum[j]:
                nodes, masked = step(nodes), step(masked)
                if not nodes and not masked:
                    break
                skipped += repeat[j]
                emit(nodes, 0)
                emit(masked, 4)
            else:
                guess = []
                if (c == "*" and masks < 2 and i < j < n - 1 and (alnum[j - 1] or runes[j - 1] == "*")
                        and (alnum[j + 1] or runes[j + 1] == "*")):
                    masks += 1
                    guess = [ch for nd in nodes + masked for k, ch in nd["next"].items() if k.isalnum()]
                moved = [nd["next"][c] for nd in nodes if c in nd["next"]]
                nodes = [nd["next"].get(c, nd) for nd in nodes]
                masked = [nd["next"].get(c, nd) for nd in masked] + guess
                emit(moved, 0)
            j += 1


_CACHE: dict = {}


def _engine(langs, region, categories, min_sev, min_conf, detectors, types, custom, white):
    key = (DICT_ID, tuple(langs), region, tuple(categories or ()), min_sev, min_conf,
           tuple(detectors or ()), tuple(types or ()), tuple(custom), tuple(sorted(white)))
    eng = _CACHE.get(key)
    if eng is not None:
        return eng
    want_prof = "profanity" in detectors
    want_sens = "sensitive" in detectors
    want_scam_p = "scam" in detectors
    take_type = lambda ty: not types or ty in types
    entries: list[tuple[str, str, int, str, float, str, str, str]] = []
    free: list[bool] = []
    seen: set[str] = set()

    def push(word: str, cat: str, sev: int, via: str, lang: str | None, conf: float,
             detector: str, typ: str, action: str):
        w = str(word).lower()
        if not w or w in white:
            return
        pat = entry_pattern(w)
        disp = display_form(w)
        if not pat or pat in white or disp in white:
            return
        sig = f"{detector}\0{lang or ''}\0{pat}"
        if sig in seen or sev < min_sev or conf < min_conf or not take_type(typ):
            return
        seen.add(sig)
        free.append(not any(c.isalnum() for c in pat))
        entries.append((disp, cat, sev, via, conf, detector, typ, action))

    remove = set()
    reg = (DB.get("regions") or {}).get(region or "", {})
    for r in reg.get("remove", []):
        remove.add((str(r["w"]).lower(), r["lang"]))

    active_langs = []
    if langs:
        for t in langs:
            t_low = str(t).lower()
            active_langs.append(t_low)
            p = (DB.get("langs") or {}).get(t_low, {}).get("parent")
            if p:
                active_langs.append(str(p).lower())

    for lang, spec in (DB.get("langs") or {}).items():
        if active_langs:
            lang_low = str(lang).lower()
            base = lang_low.split("-")[0]
            if not (lang_low in active_langs or base in active_langs):
                continue
        for e in spec.get("words", []):
            cat = e.get("c", "profanity")
            sev = e.get("s", 2)
            conf = float(e.get("conf", _conf_of_maturity(spec.get("maturity"))))
            if (str(e["w"]).lower(), lang) in remove:
                continue
            is_hate = cat == "sara" or sev >= 3
            if is_hate and want_sens:
                push(e["w"], cat, sev, "hate-word", lang, conf, "sensitive", "hate", "review")
            elif not is_hate and want_prof:
                if categories and cat not in categories:
                    continue
                push(e["w"], cat, sev, "word", lang, conf, "profanity", "profanity", "block")
            elif is_hate and want_prof and not want_sens:
                if categories and cat not in categories:
                    continue
                push(e["w"], cat, sev, "word", lang, conf, "profanity", "profanity", "block")

    for _key, _items in (DB.get("phrases") or {}).items():
        _det = "scam" if _key.startswith("scam_") else "sensitive"
        if _det not in detectors:
            continue
        for p in _items:
            if active_langs and p["lang"] not in active_langs:
                continue
            _typ = _key.split("_", 1)[1]
            push(p["t"], "phrase", 2, "phrase", p["lang"], float(p.get("conf", 0.5)),
                 _det, _typ, p.get("action", "review"))

    for e in reg.get("add", []):
        if langs and e["lang"] not in langs:
            continue
        cat = e.get("c", "profanity")
        if categories and cat not in categories:
            continue
        push(e["w"], cat, e.get("s", 2), "regional", e["lang"], float(e.get("conf", 0.6)),
             "profanity", "profanity", "block")

    for raw, spec in (DB.get("emoji") or {}).items():
        off = spec.get("offensiveIn", [])
        if "*" not in off and (not region or region not in off):
            continue
        push(emoji_key(raw), "gesture", spec.get("severity", 2), "emoji", None,
             float(spec.get("conf", 0.6)), "profanity", "profanity", "block")

    for w in custom:
        push(w, "custom", 2, "custom", None, 1.0, "profanity", "profanity", "block")

    patterns = [(entry_pattern(w), i) for i, (w, _, _, _, _, _, _, _) in enumerate(entries)]
    eng = (entries, free, _build_trie(patterns), [len(p) for p, _ in patterns])
    if len(_CACHE) > 32:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = eng
    return eng


def validate(text, categories=None, lang=None, locale=None, region=None,
             min_severity: int = 1, min_confidence: float = 0, detectors=None,
             types=None, custom_words=None, whitelist=None) -> dict:
    original = str(text or "")
    if not original.strip():
        return {"is_valid": True, "needs_review": False, "needs_help": False,
                "max_severity": 0, "found": []}
    if detectors is None:
        detectors = ["profanity"]
    loc = parse_locale(locale)
    full_loc = str(locale).lower().replace("_", "-") if locale else ""
    if lang:
        langs = [str(l).lower() for l in lang]
    elif full_loc and full_loc in (DB.get("langs") or {}):
        langs = [full_loc]
    elif loc.get("lang"):
        langs = [loc["lang"].lower()]
    else:
        langs = []
    region = region or loc.get("region") or ""
    white = {str(w).lower() for w in (whitelist or [])}
    custom = [str(w).lower() for w in (custom_words or [])]
    entries, free, trie, lens = _engine(langs, region, categories, min_severity, min_confidence,
                                  detectors, types, custom, white)
    runes = list(normalize(original))
    alnum = [c.isalnum() for c in runes]
    hits: list = []
    _scan(trie, runes, alnum, free, lens, hits)
    hits.sort(key=lambda h: (h[1], -h[2], h[0]))
    kept = []
    for h in hits:
        if kept and kept[-1][2] >= h[2]:
            continue
        kept.append(h)
    lo = original.lower()
    found = [{"word": entries[i][0], "category": entries[i][1], "severity": entries[i][2],
              "via": entries[i][3], "confidence": entries[i][4], "detector": entries[i][5],
              "type": entries[i][6], "action": entries[i][7],
              "index": lo.find(entries[i][0])} for i, _, _ in kept]
    if ("pii" in detectors or "scam" in detectors):
        stream = deobfuscate(original)
        for h in _scan_pii(stream, "pii" in detectors, "scam" in detectors, types, min_confidence):
            if h["detector"] == "scam":
                cat = "scam"
            else:
                cat = "pii"
            found.append({"word": h["word"], "category": cat, "severity": 2, "via": h["detector"],
                          "confidence": h["conf"], "detector": h["detector"], "type": h["type"],
                          "action": h["action"], "index": lo.find(h["word"])})
    if region and DB.get("symbols") and (not types or "symbol" in types):
        tokens = [t for t in re.split(r"[^\w]", lo, flags=re.UNICODE) if t]
        seen_tok = set()
        for tok in tokens:
            spec = DB["symbols"].get(tok)
            if not spec or tok in seen_tok:
                continue
            seen_tok.add(tok)
            if region not in (spec.get("regions") or []):
                continue
            conf = float(spec.get("conf", 0.5))
            if conf < min_confidence:
                continue
            found.append({"word": tok, "category": "symbol", "severity": spec.get("severity", 1),
                          "via": "symbol", "confidence": conf, "detector": "culture",
                          "type": "symbol", "action": "review", "index": lo.find(tok)})
    found.sort(key=lambda f: f["index"])
    blocked = any(f["action"] == "block" for f in found)
    return {"is_valid": not blocked,
            "needs_review": any(f["action"] == "review" for f in found),
            "needs_help": any(f["action"] == "help" for f in found),
            "max_severity": max([f["severity"] for f in found] or [0]), "found": found}


def contains(text, **opts) -> bool:
    return not validate(text, **opts)["is_valid"]


# ---- Remote update (offline-first; panggil eksplisit bila perlu) ----
def dataset_info() -> dict:
    return {"version": DB.get("version"), "released": (DB.get("meta") or {}).get("released"),
            "langs": len(DB.get("langs", {}))}


def load_dataset(db: dict):
    global DB, DICT_ID
    DB = db
    DICT_ID = f"{DB.get('version', 0)}:{len(DB.get('langs', {}))}"
    _CACHE.clear()


def fetch_dataset(url: str) -> dict:
    import urllib.request
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def check_for_updates(url: str) -> dict:
    remote = fetch_dataset(url)
    return {"current": dataset_info(),
            "remote": {"version": remote.get("version"),
                       "released": (remote.get("meta") or {}).get("released"),
                       "langs": len(remote.get("langs", {}))},
            "update_available": (remote.get("version") or 0) > (DB.get("version") or 0),
            "remote_db": remote}
