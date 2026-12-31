# prohibited-word

[![Go Reference](https://pkg.go.dev/badge/github.com/qalvinahmad/prohibited-word/packages/go.svg)](https://pkg.go.dev/github.com/qalvinahmad/prohibited-word/packages/go)
[![SPM](https://img.shields.io/github/v/tag/qalvinahmad/prohibited-word?label=SPM&logo=swift)](https://github.com/qalvinahmad/prohibited-word/tags)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Live demo](https://img.shields.io/badge/demo-Vercel-black?logo=vercel)](https://prohibited-word.vercel.app/)

Form profanity validation for JavaScript, Dart, Python, Go and Swift. One shared
dataset of about 56,000 words and phrases in 130 languages and locales, with
region, emoji, symbol, severity and confidence layers. It runs offline.
[Try the live demo](https://prohibited-word.vercel.app/).

## Install

Go modules and Swift Package Manager install straight from this repository's
tags. The JavaScript, Dart and Python packages are **not on npm, pub.dev or PyPI
yet**, so install them from GitHub:

| Language | Install |
|---|---|
| Go | `go get github.com/qalvinahmad/prohibited-word/packages/go` |
| CLI (Go) | `go install github.com/qalvinahmad/prohibited-word/packages/go/cmd/prohibited-word@latest` |
| Python | `pip install "git+https://github.com/qalvinahmad/prohibited-word#subdirectory=packages/python"` |
| JavaScript | `git clone --depth 1 https://github.com/qalvinahmad/prohibited-word` then `npm install ./prohibited-word/packages/js` |
| Swift | `.package(url: "https://github.com/qalvinahmad/prohibited-word.git", from: "0.1.0")` |

Dart and Flutter, in `pubspec.yaml`:

```yaml
dependencies:
  prohibited_word:
    git:
      url: https://github.com/qalvinahmad/prohibited-word.git
      path: packages/dart
```

## Quick start

```js
import { validate, contains, censor } from 'prohibited-word';

validate('piss off', { locale: 'en-US' });
// { isValid: false, needsReview: false, needsHelp: false, maxSeverity: 2,
//   found: [{ word: 'piss off', category: 'profanity', severity: 2, via: 'word', confidence: 0.7,
//             detector: 'profanity', type: 'profanity', action: 'block', index: 0 }] }

contains('you are sh1t');                   // true  (leet-speak)
contains('f.u.c.k you');                    // true  (separator evasion)
contains('hello how are you');              // false
contains('Scunthorpe');                     // false (no Scunthorpe false-positives)
validate('good 👍', { locale: 'en-AU' }); // flagged — clean for en-US (region-aware emoji)
validate('you are a bastard', { minSeverity: 3 });    // clean (severity threshold)
validate('shut up bitch', { minConfidence: 0.8 });    // clean (confidence threshold 0..1 per hit)
validate('meeting room 13', { locale: 'en-US' }); // needsReview (standalone symbols 4/9/13/17/666 by region)
censor('shut up bitch');                    // '**** up *****'
censor('you are sh1t');                     // 'you are ****'
```

**Pass a `locale` (or `lang`) whenever you know it.** Without one, all 130 word
lists apply at once, and a word that is harmless in one language can be flagged by
another: `contains('come')` is `true`, `contains('come', { locale: 'en-US' })` is
`false`.

## Detector layers (donation & community apps)

Default is profanity-only. Opt in per layer:

```js
validate('call +14155552671', { detectors: ['pii'] }); // phone/email/SSN/passport/bank/card
validate('contact j o h n [at] gmail [dot] com', { detectors: ['pii'] }); // obfuscation-aware
validate('transfer directly to this account', { detectors: ['scam'] }); // +crypto wallets, payment links
validate('i want to kill myself', { detectors: ['sensitive'] }); // -> needsHelp (not just block)
validate('claim your online casino bonus', { detectors: ['sensitive'] }); // gambling -> block
// { isValid, needsReview, needsHelp, maxSeverity, found: [{detector, type, action, confidence, ...}] }
```

Actions: `block` (isValid=false), `review` (needsReview, e.g. urgency/fraud language,
grooming, off-platform contact, cultural symbols), `help` (needsHelp — self-harm
triggers a help response, never just a sensor). Filter granularity with
`types: ['phone', 'self_harm']`. PII patterns use checksum validation where
possible (Luhn for cards, province+date for Indonesian NIK).

Scope for precision: `{ lang: ['en', 'es'] }` or `{ locale: 'en-US' }`.
Customize: `{ customWords: [...] }`, `{ whitelist: [...] }` (built-in lists are aggressive by design).

Flutter:

```dart
String? validator(String? v) {
  final r = validate(v, locale: 'en-US');
  if (r.isValid) return null;
  return 'Inappropriate word: ${r.found.map((f) => f.word).join(', ')}';
}
TextFormField(validator: validator);
```

## Supported languages & locales (130)

To avoid overclaiming and ensure reliability, dataset coverage is categorized into three transparent tiers:

* **Tier 1 — Curated High Coverage**: Core international languages with hundreds to thousands of verified words and phrases (e.g. English, Indonesian, Spanish, French, Arabic, Chinese, German, Russian, Japanese, Korean).
* **Tier 2 — Regional Locales & Dialects**: Regional variations (e.g. English UK/US/AU/CA/IN/SG/NZ/IE/ZA, Spanish Spain/Mexico/Latin America, Traditional Chinese HK/TW, Portuguese Brazil/Portugal, Dutch Belgium, Japanese Kansai) that inherit base vocabularies with dialect-specific terms and regional rules.
* **Tier 3 — Community Starter**: Curated starter wordlists for lower-resource and regional languages (including Javanese, Bhojpuri, Hausa, Kurdish Sorani, etc.), clearly disclosed and open for native-speaker refinement.

> [!NOTE]
> **Indonesian regional languages**: For Indonesian regional languages, this library currently **only supports Javanese (`jv`)**. Other regional drafts have been removed to ensure accuracy and prevent false confidence.

<details>
<summary><b>Click to expand full list of 130 supported languages & locales</b></summary>

| # | Language / Locale | Code | Coverage Tier | Words | Detail |
|---|---|---|---|---|---|
| 1 | Afrikaans | `af` | Tier 1 (Curated) | 256 | [Detail](https://prohibited-word.vercel.app/#words-af) |
| 2 | Albanian | `sq` | Tier 1 (Curated) | 179 | [Detail](https://prohibited-word.vercel.app/#words-sq) |
| 3 | Amharic | `am` | Tier 1 (Curated) | 50 | [Detail](https://prohibited-word.vercel.app/#words-am) |
| 4 | Arabic | `ar` | Tier 1 (Curated) | 1,271 | [Detail](https://prohibited-word.vercel.app/#words-ar) |
| 5 | Armenian | `hy` | Tier 1 (Curated) | 267 | [Detail](https://prohibited-word.vercel.app/#words-hy) |
| 6 | Assamese | `as` | Tier 3 (Starter) | 6 | [Detail](https://prohibited-word.vercel.app/#words-as) |
| 7 | Azerbaijani | `az` | Tier 1 (Curated) | 37 | [Detail](https://prohibited-word.vercel.app/#words-az) |
| 8 | Basque | `eu` | Tier 1 (Curated) | 48 | [Detail](https://prohibited-word.vercel.app/#words-eu) |
| 9 | Belarusian | `be` | Tier 1 (Curated) | 118 | [Detail](https://prohibited-word.vercel.app/#words-be) |
| 10 | Bengali | `bn` | Tier 1 (Curated) | 11 | [Detail](https://prohibited-word.vercel.app/#words-bn) |
| 11 | Bosnian | `bs` | Tier 3 (Starter) | 7 | [Detail](https://prohibited-word.vercel.app/#words-bs) |
| 12 | Breton | `br` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-br) |
| 13 | Bulgarian | `bg` | Tier 1 (Curated) | 336 | [Detail](https://prohibited-word.vercel.app/#words-bg) |
| 14 | Burmese | `my` | Tier 1 (Curated) | 81 | [Detail](https://prohibited-word.vercel.app/#words-my) |
| 15 | Catalan | `ca` | Tier 1 (Curated) | 136 | [Detail](https://prohibited-word.vercel.app/#words-ca) |
| 16 | Cebuano | `ceb` | Tier 1 (Curated) | 18 | [Detail](https://prohibited-word.vercel.app/#words-ceb) |
| 17 | Corsican | `co` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-co) |
| 18 | Croatian | `hr` | Tier 1 (Curated) | 242 | [Detail](https://prohibited-word.vercel.app/#words-hr) |
| 19 | Czech | `cs` | Tier 1 (Curated) | 224 | [Detail](https://prohibited-word.vercel.app/#words-cs) |
| 20 | Danish | `da` | Tier 1 (Curated) | 185 | [Detail](https://prohibited-word.vercel.app/#words-da) |
| 21 | Dutch | `nl` | Tier 1 (Curated) | 1,224 | [Detail](https://prohibited-word.vercel.app/#words-nl) |
| 22 | Dutch (Belgium) | `nl-be` | Tier 2 (Regional) | 1,229 (5 + 1,224 base) | [Detail](https://prohibited-word.vercel.app/#words-nl-be) |
| 23 | English (UK) | `en-gb` | Tier 2 (Regional) | 12,673 (9 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-gb) |
| 24 | English (US) | `en-us` | Tier 1 (Curated) | 12,664 | [Detail](https://prohibited-word.vercel.app/#words-en-us) |
| 25 | English (Australia) | `en-au` | Tier 2 (Regional) | 12,670 (6 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-au) |
| 26 | English (Canada) | `en-ca` | Tier 2 (Regional) | 12,668 (4 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-ca) |
| 27 | English (India) | `en-in` | Tier 2 (Regional) | 12,670 (6 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-in) |
| 28 | English (Singapore) | `en-sg` | Tier 2 (Regional) | 12,671 (7 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-sg) |
| 29 | English (New Zealand) | `en-nz` | Tier 2 (Regional) | 12,668 (4 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-nz) |
| 30 | English (Ireland) | `en-ie` | Tier 2 (Regional) | 12,670 (6 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-ie) |
| 31 | English (South Africa) | `en-za` | Tier 2 (Regional) | 12,671 (7 + 12,664 base) | [Detail](https://prohibited-word.vercel.app/#words-en-za) |
| 32 | Esperanto | `eo` | Tier 1 (Curated) | 50 | [Detail](https://prohibited-word.vercel.app/#words-eo) |
| 33 | Estonian | `et` | Tier 1 (Curated) | 174 | [Detail](https://prohibited-word.vercel.app/#words-et) |
| 34 | Faroese | `fo` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-fo) |
| 35 | Filipino | `fil` | Tier 1 (Curated) | 165 | [Detail](https://prohibited-word.vercel.app/#words-fil) |
| 36 | Finnish | `fi` | Tier 1 (Curated) | 317 | [Detail](https://prohibited-word.vercel.app/#words-fi) |
| 37 | French (Canada) | `fr-ca` | Tier 2 (Regional) | 3,716 (8 + 3,708 base) | [Detail](https://prohibited-word.vercel.app/#words-fr-ca) |
| 38 | French (France) | `fr-fr` | Tier 1 (Curated) | 3,708 | [Detail](https://prohibited-word.vercel.app/#words-fr-fr) |
| 39 | Frisian | `fy` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-fy) |
| 40 | Fula | `ff` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ff) |
| 41 | Galician | `gl` | Tier 1 (Curated) | 74 | [Detail](https://prohibited-word.vercel.app/#words-gl) |
| 42 | Georgian | `ka` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-ka) |
| 43 | German | `de` | Tier 1 (Curated) | 621 | [Detail](https://prohibited-word.vercel.app/#words-de) |
| 44 | Greek | `el` | Tier 1 (Curated) | 247 | [Detail](https://prohibited-word.vercel.app/#words-el) |
| 45 | Guarani | `gn` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-gn) |
| 46 | Gujarati | `gu` | Tier 1 (Curated) | 11 | [Detail](https://prohibited-word.vercel.app/#words-gu) |
| 47 | Haitian Creole | `ht` | Tier 3 (Starter) | 6 | [Detail](https://prohibited-word.vercel.app/#words-ht) |
| 48 | Hausa | `ha` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ha) |
| 49 | Hebrew | `he` | Tier 3 (Starter) | 6 | [Detail](https://prohibited-word.vercel.app/#words-he) |
| 50 | Hindi | `hi` | Tier 1 (Curated) | 755 | [Detail](https://prohibited-word.vercel.app/#words-hi) |
| 51 | Hungarian | `hu` | Tier 1 (Curated) | 296 | [Detail](https://prohibited-word.vercel.app/#words-hu) |
| 52 | Icelandic | `is` | Tier 1 (Curated) | 137 | [Detail](https://prohibited-word.vercel.app/#words-is) |
| 53 | Indonesian | `id` | Tier 1 (Curated) | 582 | [Detail](https://prohibited-word.vercel.app/#words-id) |
| 54 | Irish | `ga` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ga) |
| 55 | Italian | `it` | Tier 1 (Curated) | 1,749 | [Detail](https://prohibited-word.vercel.app/#words-it) |
| 56 | Japanese | `ja` | Tier 1 (Curated) | 420 | [Detail](https://prohibited-word.vercel.app/#words-ja) |
| 57 | Japanese (Kansai) | `ja-kansai` | Tier 2 (Regional) | 425 (5 + 420 base) | [Detail](https://prohibited-word.vercel.app/#words-ja-kansai) |
| 58 | Javanese | `jv` | Tier 3 (Starter) | 21 | [Detail](https://prohibited-word.vercel.app/#words-jv) |
| 59 | Kannada | `kn` | Tier 1 (Curated) | 132 | [Detail](https://prohibited-word.vercel.app/#words-kn) |
| 60 | Kazakh | `kk` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-kk) |
| 61 | Khmer | `km` | Tier 1 (Curated) | 15 | [Detail](https://prohibited-word.vercel.app/#words-km) |
| 62 | Kinyarwanda | `rw` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-rw) |
| 63 | Korean | `ko` | Tier 1 (Curated) | 3,071 | [Detail](https://prohibited-word.vercel.app/#words-ko) |
| 64 | Kurdish (Kurmanji) | `ku` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ku) |
| 65 | Kurdish (Sorani) | `ckb` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ckb) |
| 66 | Kyrgyz | `ky` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-ky) |
| 67 | Lao | `lo` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-lo) |
| 68 | Latvian | `lv` | Tier 1 (Curated) | 198 | [Detail](https://prohibited-word.vercel.app/#words-lv) |
| 69 | Lithuanian | `lt` | Tier 1 (Curated) | 158 | [Detail](https://prohibited-word.vercel.app/#words-lt) |
| 70 | Macedonian | `mk` | Tier 1 (Curated) | 192 | [Detail](https://prohibited-word.vercel.app/#words-mk) |
| 71 | Malagasy | `mg` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-mg) |
| 72 | Malay | `ms` | Tier 1 (Curated) | 201 | [Detail](https://prohibited-word.vercel.app/#words-ms) |
| 73 | Malayalam | `ml` | Tier 1 (Curated) | 388 | [Detail](https://prohibited-word.vercel.app/#words-ml) |
| 74 | Maltese | `mt` | Tier 1 (Curated) | 132 | [Detail](https://prohibited-word.vercel.app/#words-mt) |
| 75 | Marathi | `mr` | Tier 1 (Curated) | 238 | [Detail](https://prohibited-word.vercel.app/#words-mr) |
| 76 | Mongolian | `mn` | Tier 1 (Curated) | 101 | [Detail](https://prohibited-word.vercel.app/#words-mn) |
| 77 | Nepali | `ne` | Tier 3 (Starter) | 6 | [Detail](https://prohibited-word.vercel.app/#words-ne) |
| 78 | Norwegian (Bokmål) | `no` | Tier 1 (Curated) | 171 | [Detail](https://prohibited-word.vercel.app/#words-no) |
| 79 | Norwegian (Nynorsk) | `nn` | Tier 3 (Starter) | 178 (7 + 171 base) | [Detail](https://prohibited-word.vercel.app/#words-nn) |
| 80 | Odia | `or` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-or) |
| 81 | Pashto | `ps` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ps) |
| 82 | Persian | `fa` | Tier 1 (Curated) | 619 | [Detail](https://prohibited-word.vercel.app/#words-fa) |
| 83 | Polish | `pl` | Tier 1 (Curated) | 8,971 | [Detail](https://prohibited-word.vercel.app/#words-pl) |
| 84 | Portuguese (Brazil) | `pt-br` | Tier 2 (Regional) | 583 (8 + 575 base) | [Detail](https://prohibited-word.vercel.app/#words-pt-br) |
| 85 | Portuguese (Portugal) | `pt-pt` | Tier 1 (Curated) | 575 | [Detail](https://prohibited-word.vercel.app/#words-pt-pt) |
| 86 | Punjabi | `pa` | Tier 1 (Curated) | 16 | [Detail](https://prohibited-word.vercel.app/#words-pa) |
| 87 | Romanian | `ro` | Tier 1 (Curated) | 290 | [Detail](https://prohibited-word.vercel.app/#words-ro) |
| 88 | Russian | `ru` | Tier 1 (Curated) | 4,948 | [Detail](https://prohibited-word.vercel.app/#words-ru) |
| 89 | Sardinian | `sc` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-sc) |
| 90 | Serbian | `sr` | Tier 1 (Curated) | 459 | [Detail](https://prohibited-word.vercel.app/#words-sr) |
| 91 | Shona | `sn` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-sn) |
| 92 | Silesian | `szl` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-szl) |
| 93 | Simplified Chinese (China) | `zh-cn` | Tier 1 (Curated) | 1,554 | [Detail](https://prohibited-word.vercel.app/#words-zh-cn) |
| 94 | Sinhala | `si` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-si) |
| 95 | Slovak | `sk` | Tier 1 (Curated) | 586 | [Detail](https://prohibited-word.vercel.app/#words-sk) |
| 96 | Slovenian | `sl` | Tier 1 (Curated) | 167 | [Detail](https://prohibited-word.vercel.app/#words-sl) |
| 97 | Somali | `so` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-so) |
| 98 | Spanish | `es` | Tier 1 (Curated) | 1,651 | [Detail](https://prohibited-word.vercel.app/#words-es) |
| 99 | Spanish (Spain) | `es-es` | Tier 2 (Regional) | 1,658 (7 + 1,651 base) | [Detail](https://prohibited-word.vercel.app/#words-es-es) |
| 100 | Spanish (Latin America) | `es-419` | Tier 2 (Regional) | 1,658 (7 + 1,651 base) | [Detail](https://prohibited-word.vercel.app/#words-es-419) |
| 101 | Spanish (Mexico) | `es-mx` | Tier 2 (Regional) | 1,660 (9 + 1,651 base) | [Detail](https://prohibited-word.vercel.app/#words-es-mx) |
| 102 | Swahili | `sw` | Tier 1 (Curated) | 21 | [Detail](https://prohibited-word.vercel.app/#words-sw) |
| 103 | Swedish | `sv` | Tier 1 (Curated) | 245 | [Detail](https://prohibited-word.vercel.app/#words-sv) |
| 104 | Syriac | `syr` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-syr) |
| 105 | Tajik | `tg` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-tg) |
| 106 | Tamazight | `zgh` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-zgh) |
| 107 | Tamil | `ta` | Tier 1 (Curated) | 119 | [Detail](https://prohibited-word.vercel.app/#words-ta) |
| 108 | Tatar | `tt` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-tt) |
| 109 | Telugu | `te` | Tier 1 (Curated) | 317 | [Detail](https://prohibited-word.vercel.app/#words-te) |
| 110 | Tetun | `tet` | Tier 1 (Curated) | 11 | [Detail](https://prohibited-word.vercel.app/#words-tet) |
| 111 | Thai | `th` | Tier 1 (Curated) | 1,715 | [Detail](https://prohibited-word.vercel.app/#words-th) |
| 112 | Traditional Chinese (Hong Kong) | `zh-hk` | Tier 2 (Regional) | 1,563 (9 + 1,554 base) | [Detail](https://prohibited-word.vercel.app/#words-zh-hk) |
| 113 | Traditional Chinese (Taiwan) | `zh-tw` | Tier 2 (Regional) | 1,563 (9 + 1,554 base) | [Detail](https://prohibited-word.vercel.app/#words-zh-tw) |
| 114 | Turkish | `tr` | Tier 1 (Curated) | 370 | [Detail](https://prohibited-word.vercel.app/#words-tr) |
| 115 | Ukrainian | `uk` | Tier 1 (Curated) | 205 | [Detail](https://prohibited-word.vercel.app/#words-uk) |
| 116 | Urdu | `ur` | Tier 1 (Curated) | 19 | [Detail](https://prohibited-word.vercel.app/#words-ur) |
| 117 | Uzbek | `uz` | Tier 1 (Curated) | 102 | [Detail](https://prohibited-word.vercel.app/#words-uz) |
| 118 | Vietnamese | `vi` | Tier 1 (Curated) | 790 | [Detail](https://prohibited-word.vercel.app/#words-vi) |
| 119 | Welsh | `cy` | Tier 1 (Curated) | 169 | [Detail](https://prohibited-word.vercel.app/#words-cy) |
| 120 | Zaza | `zza` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-zza) |
| 121 | Ainu | `ain` | Tier 3 (Starter) | 4 | [Detail](https://prohibited-word.vercel.app/#words-ain) |
| 122 | Akan | `ak` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ak) |
| 123 | Aragonese | `an` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-an) |
| 124 | Aymara | `ay` | Tier 3 (Starter) | 3 | [Detail](https://prohibited-word.vercel.app/#words-ay) |
| 125 | Balochi | `bal` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-bal) |
| 126 | Bambara | `bm` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-bm) |
| 127 | Bhojpuri | `bho` | Tier 3 (Starter) | 6 | [Detail](https://prohibited-word.vercel.app/#words-bho) |
| 128 | Dzongkha | `dz` | Tier 1 (Curated) | 86 | [Detail](https://prohibited-word.vercel.app/#words-dz) |
| 129 | Igbo | `ig` | Tier 3 (Starter) | 5 | [Detail](https://prohibited-word.vercel.app/#words-ig) |
| 130 | Yoruba | `yo` | Tier 3 (Starter) | 6 | [Detail](https://prohibited-word.vercel.app/#words-yo) |
</details>

> Words = effective entries per locale. Regional rows show `own (+ base inherited)`,
> e.g. `en-au` ships 6 Australian terms on top of the 12,664-word `en-us` base.
> Regenerate this table with `scripts/lang_table.py` after dataset changes.

## How it works

Single source of truth: `packages/core/words.json` (v5 schema) + `words-lite.json`
(id+en-us). Every language implements the same contract in
[`packages/core/NORMALIZER.md`](packages/core/NORMALIZER.md): trie matching with
word boundaries (upstream `safe_text` semantics) plus separator-skipping, so
evasion like `f.u.c.k` is caught without flagging innocent words like `Scunthorpe`.
Every hit carries `confidence` (tier-based defaults, per-entry overrides);
standalone number/symbol tokens (`4`, `13`, `666`) only match whole tokens in
matching regions, never substrings.

Regenerate data and sync all packages:

```bash
python3 scripts/import_safe_text.py
python3 scripts/sync.py
```

## Optional remote dataset updates

Bundled data works fully offline. To self-host updates:

```js
const u = await checkForUpdates('https://example.com/words.json');
if (u.updateAvailable) loadDataset(u.remoteDb);
```

Every language has these three functions (`fetch_dataset` and so on in Python).

## Contributing

Pull requests are welcome, especially native-speaker reviews. Please read
[`docs/CONTRIBUTING-langs.md`](docs/CONTRIBUTING-langs.md) before adding words,
and keep [`NOTICE.md`](NOTICE.md) attribution intact (MIT requirement).

## Tests

```bash
(cd packages/js && npm test)
(cd packages/dart && dart test)
(cd packages/python && PYTHONPATH=src python3 -m pytest)
(cd packages/go && go test ./...)
swift test
```

## Limitations

- **Tier 3 languages** have starter vocabularies and need native-speaker contributions.
- Cultural and regional claims carry a per-entry `source` **and** `confidence`;
  unverified entries are marked "verify locally". Filter by `minConfidence`
  to tune strictness instead of trusting booleans blindly.
- `found[].index` is the first literal occurrence of the word, and `-1` for leet or separator matches.
- `censor()` exists in the JavaScript package only.
- Keycap / ZWJ emoji sequences are not fully supported yet.
- Rule-based profanity filters should be complemented by contextual review for critical moderation workflows.

## License

MIT — see [LICENSE](LICENSE). Third-party wordlist attribution in [NOTICE.md](NOTICE.md).

## Previews

| | |
|---|---|
| ![](assets/previews/preview-1.png) | ![](assets/previews/preview-2.png) |
| ![](assets/previews/preview-3.png) | ![](assets/previews/preview-4.png) |
| ![](assets/previews/preview-5.png) | ![](assets/previews/preview-6.png) |

[Watch the demo video](assets/demo.mp4)
