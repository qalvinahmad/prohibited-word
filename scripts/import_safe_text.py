"""Import wordlist -> packages/core/words.json (v3) + words-lite.json + Dart words.g.dart.

Sumber base: safe_text (MIT (c) 2024 Ronit Rameja) + scripts/v3_data.py
(130 bahasa & regional locales, Jawa sebagai satu-satunya bahasa daerah Indonesia).
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

MONO = Path(__file__).resolve().parents[1]
SRC_DIR = Path("/Users/alvinahmad/Downloads/safe_text-develop/lib/data")
CORE = MONO / "packages" / "core"
CURATED_PATH = CORE / "words.json"

sys.path.insert(0, str(MONO / "scripts"))
from v3_data import (  # noqa: E402
    LANGUAGES_130,
    EXTRA_LANGS,
    REGIONS,
    EMOJI,
    SEVERITY_OVERRIDES,
    CURATED_CATEGORIES,
)
from v4_data import REGIONS_EXTRA, EMOJI_EXTRA, SYMBOLS, MATURITY_CONF  # noqa: E402
from v5_data import PHRASES, ACTIONS, SRC as V5_SRC  # noqa: E402

TOKEN_RE = re.compile(r"'((?:[^'\\]|\\.)*)'")
EMOJI_STRIP_RE = re.compile("[\uFE0F\U0001F3FB-\U0001F3FF]")

UPSTREAM_MAP = {
    "en": "en-us",
    "fr": "fr-fr",
    "pt": "pt-pt",
    "zh": "zh-cn",
    "kh": "km",
}

TARGET_CODES = {c: (num, name, tier) for num, name, c, tier in LANGUAGES_130}


def unescape(s: str) -> str:
    s = s.replace("\\\\", "\x00")
    s = s.replace("\\'", "'").replace('\\"', '"').replace("\\n", "\n").replace("\\t", "\t")
    return s.replace("\x00", "\\")


def parse_dart_file(path: Path):
    src = path.read_text(encoding="utf-8")
    return [unescape(m.group(1)) for m in TOKEN_RE.finditer(src)]


def dart_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("$", "\\$").replace("\n", "\\n")


# Upstream entries that collapse to an everyday word once separators are stripped.
EXCLUDED = {("f.i.n.e.", "en-us")}


def main():
    curated: dict[tuple[str, str], str] = {}
    for lang, word, cat in CURATED_CATEGORIES:
        curated[(word.casefold(), lang)] = cat

    base: dict[tuple[str, str], dict] = {}
    if SRC_DIR.exists():
        for f in sorted(SRC_DIR.glob("*.dart")):
            if f.name == "all.dart":
                continue
            stem = f.stem
            target_code = UPSTREAM_MAP.get(stem, stem)
            if target_code not in TARGET_CODES:
                continue
            for raw in parse_dart_file(f):
                w = raw.strip()
                if not w or (w.casefold(), target_code) in base or (w.casefold(), target_code) in EXCLUDED:
                    continue
                base[(w.casefold(), target_code)] = {"w": w, "s": 2}
                if (w.casefold(), target_code) in curated:
                    base[(w.casefold(), target_code)]["c"] = curated[(w.casefold(), target_code)]

    for code, spec in EXTRA_LANGS.items():
        if code not in TARGET_CODES:
            continue
        for w in spec.get("words", []):
            w = w.strip()
            if not w or (w.casefold(), code) in base:
                continue
            base[(w.casefold(), code)] = {"w": w, "s": 2}
            if (w.casefold(), code) in curated:
                base[(w.casefold(), code)]["c"] = curated[(w.casefold(), code)]

    sev_applied = 0
    for lang, word, sev in SEVERITY_OVERRIDES:
        if (word.casefold(), lang) in base:
            base[(word.casefold(), lang)]["s"] = sev
            sev_applied += 1
        else:
            print(f"WARN severity override tak cocok: {lang}:{word}")

    langs: dict[str, dict] = {}
    for (cf, lang), e in base.items():
        langs.setdefault(lang, {"words": []})["words"].append(e)

    for code, (num, name, tier) in TARGET_CODES.items():
        if code not in langs:
            langs[code] = {"words": []}
        langs[code]["name"] = name
        langs[code]["order"] = num
        langs[code]["maturity"] = tier
        if code in EXTRA_LANGS:
            langs[code]["source"] = EXTRA_LANGS[code].get("source", "curated list")
            if "parent" in EXTRA_LANGS[code]:
                langs[code]["parent"] = EXTRA_LANGS[code]["parent"]
        else:
            langs[code]["source"] = "safe_text (MIT (c) 2024 Ronit Rameja)"
        langs[code]["words"].sort(key=lambda e: e["w"].casefold())

    # Urutkan langs sesuai urutan nomor 1-130
    langs = dict(sorted(langs.items(), key=lambda x: x[1].get("order", 999)))

    regions = {}
    for code, spec in list(REGIONS.items()) + list(REGIONS_EXTRA.items()):
        if not spec.get("source"):
            print(f"WARN region tanpa source, dibuang: {code}")
            continue
        ok_remove = []
        for r in spec.get("remove", []):
            if (str(r["w"]).casefold(), r["lang"]) in base:
                ok_remove.append(r)
            else:
                print(f"WARN region remove tak cocok, dibuang: {code}:{r['lang']}:{r['w']}")
        regions[code] = {
            "note": spec.get("note", ""),
            "source": spec.get("source", ""),
            "add": spec.get("add", []),
            "remove": ok_remove,
        }

    emoji = {}
    for raw, spec in list(EMOJI.items()) + list(EMOJI_EXTRA.items()):
        if "conf" not in spec or "source" not in spec:
            print(f"WARN emoji tanpa conf/source, dibuang: {raw!r}")
            continue
        key = EMOJI_STRIP_RE.sub("", raw)
        emoji[key] = spec

    symbols = {}
    for token, spec in SYMBOLS.items():
        if "conf" not in spec or "source" not in spec or "regions" not in spec:
            print(f"WARN symbol tanpa conf/source/regions, dibuang: {token!r}")
            continue
        symbols[token] = spec

    phrases = {}
    for key, items in PHRASES.items():
        if key not in ACTIONS:
            print(f"WARN phrase key tanpa action, dibuang: {key}")
            continue
        det, act = ACTIONS[key]
        clean = []
        seen_ph = set()
        for t, lang, conf in items:
            t = str(t).strip()
            if not t or lang not in langs or not (0 < conf <= 1):
                print(f"WARN phrase tak valid, dibuang: {key}:{lang}:{t!r}")
                continue
            sig = (t.casefold(), lang)
            if sig in seen_ph:
                continue
            seen_ph.add(sig)
            clean.append({"t": t, "lang": lang, "conf": conf, "src": V5_SRC,
                          "detector": det, "type": key.split("_", 1)[1], "action": act})
        phrases[key] = clean

    full = {
        "version": 5,
        "meta": {
            "source": "safe_text (MIT (c) 2024 Ronit Rameja) + v3_data.py + v4_data.py",
            "released": date.today().isoformat(),
            "langs": len(langs),
        },
        "langs": langs,
        "regions": regions,
        "emoji": emoji,
        "symbols": symbols,
        "phrases": phrases,
    }
    CORE.mkdir(parents=True, exist_ok=True)
    (CORE / "words.json").write_text(json.dumps(full, ensure_ascii=False, indent=None), encoding="utf-8")

    lite_langs = {"id", "en-us"}
    lite = {
        "version": 5,
        "meta": full["meta"],
        "langs": {k: v for k, v in langs.items() if k in lite_langs},
        "regions": {},
        "emoji": {k: v for k, v in emoji.items() if "*" in v["offensiveIn"]},
        "symbols": {},
        "phrases": {k: [p for p in v if p["lang"] in ("id", "en")] for k, v in phrases.items()},
    }
    (CORE / "words-lite.json").write_text(json.dumps(lite, ensure_ascii=False, indent=None), encoding="utf-8")

    lines = [
        "// GENERATED by scripts/import_safe_text.py — do not edit.",
        "const kWordsByLang = <String, List<String>>{",
    ]
    for lang in sorted(langs):
        items = ", ".join("'" + dart_escape(e["w"]) + "'" for e in langs[lang]["words"])
        lines.append(f"  '{lang}': <String>[{items}],")
    lines.append("};")

    lines.append("const kLangMaturity = <String, String>{")
    for lang in sorted(langs):
        lines.append(f"  '{lang}': '{langs[lang]['maturity']}',")
    lines.append("};")

    lines.append("const kLangNames = <String, String>{")
    for lang in sorted(langs):
        lines.append(f"  '{lang}': '{dart_escape(langs[lang]['name'])}',")
    lines.append("};")

    lines.append("const kLangParents = <String, String>{")
    for lang in sorted(langs):
        if "parent" in langs[lang]:
            lines.append(f"  '{lang}': '{langs[lang]['parent']}',")
    lines.append("};")

    lines.append("const kCategoryOverride = <String, String>{")
    cat_lines, sev_lines = [], []
    for lang in sorted(langs):
        for e in langs[lang]["words"]:
            key = f"'{lang}\\x00{dart_escape(e['w'])}'"
            if "c" in e:
                cat_lines.append(f"  {key}: '{e['c']}',")
            if e.get("s", 2) != 2:
                sev_lines.append(f"  {key}: {e['s']},")
    lines.extend(cat_lines)
    lines.append("};")

    lines.append("const kSeverityOverride = <String, int>{")
    lines.extend(sev_lines)
    lines.append("};")

    lines.append("const kRegionAdd = <String, List<String>>{")
    for c in sorted(regions):
        items = ", ".join(f"'{r['lang']}\\x00{dart_escape(r['w'])}'" for r in regions[c]["add"])
        lines.append(f"  '{c}': <String>[{items}],")
    lines.append("};")

    lines.append("const kRegionRemove = <String, List<String>>{")
    for c in sorted(regions):
        items = ", ".join(f"'{r['lang']}\\x00{dart_escape(r['w'])}'" for r in regions[c]["remove"])
        lines.append(f"  '{c}': <String>[{items}],")
    lines.append("};")

    lines.append("const kEmojiUniversal = <String>[")
    lines.extend(f"  '{dart_escape(k)}'," for k, v in emoji.items() if "*" in v["offensiveIn"])
    lines.append("];")

    lines.append("const kEmojiRegional = <String, List<String>>{")
    for k, v in emoji.items():
        regs = [r for r in v["offensiveIn"] if r != "*"]
        if regs:
            lines.append(f"  '{dart_escape(k)}': <String>[{', '.join(repr(r) for r in regs)}],")
    lines.append("};")

    lines.append("const kEmojiConf = <String, double>{")
    for k, v in emoji.items():
        lines.append(f"  '{dart_escape(k)}': {float(v.get('conf', 0.6))},")
    lines.append("};")

    lines.append("const kSymbols = <String, Map<String, Object>>{")
    for token in sorted(symbols):
        v = symbols[token]
        regs = ", ".join(repr(r) for r in v["regions"])
        lines.append(f"  '{dart_escape(token)}': {{'regions': <String>[{regs}], 'severity': {v.get('severity', 1)}, 'conf': {float(v.get('conf', 0.5))}}},")
    lines.append("};")

    lines.append("const kMaturityConf = <String, double>{")
    for m, c in MATURITY_CONF.items():
        lines.append(f"  '{m}': {float(c)},")
    lines.append("};")

    lines.append("const kPhrases = <String, List<Map<String, Object>>>{")
    for key in sorted(phrases):
        lines.append(f"  '{key}': [")
        for p in phrases[key]:
            lines.append(f"    {{'t': '{dart_escape(p['t'])}', 'lang': '{p['lang']}', 'conf': {float(p['conf'])}}},")
        lines.append("  ],")
    lines.append("};")

    g_path = MONO / "packages" / "dart" / "lib" / "src" / "words.g.dart"
    g_path.parent.mkdir(parents=True, exist_ok=True)
    out = "\n".join(lines) + "\n"
    g_path.write_text(out, encoding="utf-8")

    total = sum(len(v["words"]) for v in langs.values())
    drafts = sum(1 for v in langs.values() if v["maturity"] != "curated")
    print(f"langs: {len(langs)} (regional/starter: {drafts})  total words: {total}  severity3: {sev_applied}  phrases: {sum(len(v) for v in phrases.values())}")
    print(
        f"full: {(CORE/'words.json').stat().st_size/1024:.0f} KB  lite: {(CORE/'words-lite.json').stat().st_size/1024:.0f} KB  g.dart: {g_path.stat().st_size/1024:.0f} KB"
    )


if __name__ == "__main__":
    main()
