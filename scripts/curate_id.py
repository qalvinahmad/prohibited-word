"""Kurasi kamus Indonesia dan Jawa, lalu salin hasilnya ke semua paket.

Usage: python3 scripts/curate_id.py   (aman diulang; jalankan setelah import_safe_text.py)

REMOVE: kata sehari-hari yang ikut terbawa dari daftar asal (kebanyakan hasil
terjemahan mesin), sehingga pesan biasa seperti "terima kasih" ikut ditandai.
Ejekan dan umpatan tetap ada. ADD: singkatan yang lazim di obrolan.
"""
import json
import re
import shutil
from pathlib import Path

MONO = Path(__file__).resolve().parents[1]
CORE = MONO / "packages" / "core"
DART = MONO / "packages" / "dart" / "lib" / "src" / "words.g.dart"


def split(s: str) -> list[str]:
    return [w.strip() for w in s.replace("\n", " ").split(",") if w.strip()]


REMOVE = {
    "id": split("""
        aditya tata, antek, asing, ateis, autis, bandar, bangkai, bani, beer, berdarah, biji, bikin, bisu, bola, borok,
        bot, bukit bagas, burung, buta, cabut, celah, celaka, cumi, detik, dikirim, egoisme, flens, gagah, goyang,
        grogol grogol, intip, jelaga, jimat, juan cipta, kacau, kadal, kambing, kasian, kasiann, kasihan, kayu bakar,
        keberanian, kejam, keledai, kengerian, kesal, klik, kokang, kolor, kondom, koreng, lengser, madura, mandul, mati,
        memperlambat, mendirikan, menelan, menembus, mengamuk, menggerutu, mengisap, mengutuk, menusuk, menyebalkan,
        merebut, ms, nimfa, orang kampung, orang pria, otakmu, pasukan nasi, payudara, pele, penetrasi, pengemis,
        penggemar, penyimpangan, pepet, perawan, pulsa, rahim, rejim, rezim, robot, roset, ruang, self service, sendal,
        serbet, silet, susu, tae, tanggul, taplak, tas bola, terbelakang, terima kasih, tipu, tol, tombol, tusukan,
        united, vcs, wanita miskin, x diberi peringkat, ya tuhan
    """),
    "jv": ["koen"],
}
ADD = {
    "id": split("""
        ajng, anjg, anjng, asw, bgsat, bgst, bngst, gblg, gblok, jancik, jncok, kntol, memeq, mmk, ngentd, ngentod, ngntot, ngntt, pepeq, tll
    """),
    "jv": ["cok"],
}


def curate(db: dict) -> None:
    for lang in REMOVE:
        spec = db["langs"].get(lang)
        if not spec:
            continue
        drop = set(REMOVE[lang])
        words = [e for e in spec["words"] if e["w"] not in drop]
        have = {e["w"] for e in words}
        words += [{"w": w, "s": 2} for w in ADD[lang] if w not in have]
        spec["words"] = sorted(words, key=lambda e: e["w"])


def main() -> None:
    dbs = {}
    for name in ("words.json", "words-lite.json"):
        path = CORE / name
        db = json.loads(path.read_text(encoding="utf-8"))
        curate(db)
        path.write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")
        dbs[name] = db
        for copy in MONO.glob(f"packages/*/**/{name}"):
            if copy != path and "node_modules" not in copy.parts:
                shutil.copyfile(path, copy)
    shutil.copyfile(CORE / "words.json", MONO / "docs" / "data" / "words.json")

    src = DART.read_text(encoding="utf-8")
    for lang in REMOVE:
        esc = lambda s: s.replace("\\", "\\\\").replace("'", "\\'").replace("$", "\\$")
        row = ", ".join(f"'{esc(e['w'])}'" for e in dbs["words.json"]["langs"][lang]["words"])
        src, n = re.subn(rf"(?m)^  '{lang}': <String>\[.*\],$", lambda _: f"  '{lang}': <String>[{row}],", src, count=1)
        assert n == 1, lang
    DART.write_text(src, encoding="utf-8")
    print({lang: len(dbs["words.json"]["langs"][lang]["words"]) for lang in REMOVE})


if __name__ == "__main__":
    main()
