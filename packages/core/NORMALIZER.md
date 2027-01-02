# Normalizer spec v6 (Wajib sama di semua bahasa)

Semantik inti mengikuti upstream `safe_text` (trie + word-boundary),
ditambah separator-skip, lapisan locale/region/emoji, dan severity.

## Normalisasi teks (kedua sisi: teks & kata)

1. `lowercase`
2. `fold`: NFKD + buang mark Latin U+0300–U+036F saja (aman untuk
   Arab/CJK/Thai/dll). Dart (tanpa NFKD std): fold aksen Latin umum.
3. `leet` (persis upstream): `@,4→a` `8→b` `(→c` `3→e` `1,!→i` `0→o`
   `$,5→s` `7,+→t` `v→u` `#→h`. TIDAK ada `l→i` (demi presisi).
   Dinilai per token (dipisah spasi), panjang teks tidak berubah:
   - Token berisi angka tanpa satu pun huruf atau `@` dibiarkan: `741` bukan
     `tai`, `bab 1` bukan `babi`. Deret token satu karakter dinilai bersama,
     jadi `4 n j 1 n g` tetap terbaca.
   - Angka utuh 2+ digit di dalam token yang dibatasi tanda baca juga dibiarkan:
     `kode-741` tetap `kode-741`, sedangkan `4.n.j.1.n.g` tetap terbaca.
   - `!` di akhir token adalah tanda baca: `babi!!` → `babi!!`, `sh!t` → `shit`.
   - `(` di awal token adalah kurung: `(anjing` → `(anjing`, `fu(k` → `fuck`.
   - Huruf mirip (Kiril): `а в е ѕ і ј к м н о р с т у х` →
     `a b e s i j k m h o p c t y x`, HANYA di token yang juga memuat `a-z`
     (`кontol` → `kontol`; `привет` tidak berubah).
4. `emoji-wrap`: karakter emoji diapit spasi agar jadi token sendiri.
   Deteksi: Extended_Pictographic (JS/Go-unicode/Dart-range/Swift),
   Python: kategori `So`. Keycap/ZWJ-sequence TIDAK didukung penuh.
5. Collapse spasi. Separator lain (titik, `_`, `*`) DIBIARKAN untuk
   boundary check — di-skip saat walk, bukan dihapus.

## Pola entri

`entryPattern = normalize(kata)` lalu buang semua kecuali huruf/angka/emoji:
`*fuck*`→`fuck`, `anak haram`→`anakharam`, `👍🏻`→`👍` (FE0F & skin-tone dibuang).
`displayForm` = potong simbol dekoratif tepi saja (untuk pesan error form).

## Matching (trie)

- Scan tiap posisi `i`: karakter alnum WAJIB melangkah di trie (gagal→stop);
  karakter non-alnum boleh di-skip ATAU dilangkahi bila child cocok
  (mendukung frasa, emoji, dan evasion `a.n.j.i.n.g`).
- Hit valid bila boundary kiri & kanan (tetangga bukan huruf/angka).
  Pola murni-emoji bebas boundary (tidak ada risiko Scunthorpe).
- Contoh: `kamu anjing` ✔, `4nj1ng` ✔, `a.n.j.i.n.g` ✔,
  `anak haram` ✔, `halo apa kabar` ✘, `banget` ✘, `kamuAnjing` ✘.
- Huruf yang diulang 3+ kali boleh dihitung satu kali atau lebih:
  `anjiiing` ✔, `babiii` ✔. Deret 2 huruf tidak disentuh (`bangeet`).
- `*` di antara huruf (atau `*` lain) boleh mewakili SATU huruf apa saja,
  maksimal dua kali per kata, dan hanya untuk pola minimal 4 karakter:
  `k*ntol` ✔, `k**tol` ✔, `b*i` ✘, `2*3=6` ✘.
- Hit diurutkan: awal naik, panjang turun, lalu urutan entri.
- Match yang sepenuhnya di dalam span lebih panjang dibuang.

Contoh wajib ada di `evasion-cases.json`; tes kelima paket membacanya.

## Locale / region / emoji / severity

- `locale: 'ar-SA'` → `lang=['ar']`, `region='SA'`
  (eksplisit `lang`/`region` menimpa locale).
- `regions[CC].remove` membuang pasangan kata-bahasa dari base;
  `.add` menambah (dibatasi scope `lang` bila ada).
- Emoji `offensiveIn:['*']` selalu aktif; regional hanya bila
  `region` cocok dengan locale.
- Tiap entri punya severity (default 2, slur berat 3);
  `minSeverity` memfilter, hasil membawa `maxSeverity` + `via`
  (`word`|`regional`|`emoji`|`custom`).

## Hasil & error handling

`validate()` → `{ isValid, maxSeverity, found[{word,category,severity,via,index}] }`.
`index` best-effort via `indexOf` (`-1` untuk leet/evasion).
Tidak pernah throw untuk input aneh. Cache trie per kombinasi opts (maks 32).

## v4: confidence + symbols + parent locales

- Tiap hit membawa `confidence` (0..1). Kata: default dari maturitas
  bahasanya (`curated` 0.7, `regional` 0.6, `starter` 0.4, `verified` 0.95)
  kecuali override `conf` eksplisit. Regional/emoji/simbol: `conf` wajib
  di data. `minConfidence` memfilter; `customWords` selalu 1.0.
- Simbol/angka (`symbols`): cocok HANYA sebagai token utuh pra-leet
  (`floor 13` ✔ di region cocok, `136` ✘). Tidak pernah substring,
  agar tidak merusak peta leet (`4→a`).
- Locale penuh diutamakan: `en-AU` → kode `en-au` + parent `en-us`;
  regional (`en-au`) membawa kata spesifik + mewarisi base.
- Format remote = words.json v4.

## v5: detector layers (pii / scam / sensitive)

`opts.detectors` default `['profanity']` (kompatibel mundur).
`opts.types` memfilter tipe di dalam layer aktif.

| Detector | Sumber | Action |
|---|---|---|
| `profanity` | word engine (semua bahasa) | `block` |
| `pii` | regex: phone (ID+intl), email, NIK+wilayah, kartu+Luhn, SSN, paspor, rekening | `block` |
| `scam` | crypto wallet, payment/short link (regex) + direct_transfer/urgency (frasa) | `block`, kecuali urgency `review` |
| `sensitive` | self_harm→`help`; gambling→`block`; hate(=sara/sev3)→`review`; grooming/offplatform/spam→`review` | lihat kolom |

- `deobfuscate()`: `[at]`→@, `[dot]`/`titik`→`.`, kata-angka (ID+EN)→digit,
  token 1-huruf digabung, separator antar-digit dibuang. Stream ini HANYA
  untuk regex PII/scam (tidak memengaruhi profanity normalize).
- Simbol standalone tetap di luar detectors (data `culture`, action `review`).
- Hasil: `isValid` (tanpa block), `needsReview`, `needsHelp`,
  `found[].{detector,type,action,confidence}`.
- `censor()` hanya menyensor hit `block`.

## Remote update (offline-first)

Dataset bawaan selalu offline. `fetchDataset(url)` + `checkForUpdates(url)` +
`loadDataset(db)` tersedia di 5 bahasa.
