# Changelog

Notable changes to Prohibited Word, newest first. Current version: 0.1.0.

## 2027-01-02

- Catches more evasions: stretched letters (`anjiiing`), masked letters (`k*ntol`), Cyrillic lookalikes (`кontol`), and words next to `!` or `(` (`babi!`, `(anjing`)
- Plain numbers are no longer read as letters, so `741` and `bab 1` are clean
- Indonesian: removed everyday words such as "terima kasih", "tombol" and "ruang"; added common chat abbreviations
- All packages now share one set of evasion test cases

## 2026-12-31

- Website moved to GitHub Pages, and language links open at their list

## 2026-12-25

- Fixed censored ranges and package metadata

## 2026-10-01

- Swift package at the repository root

## 2026-09-12

- Version 0.1.0: more than 120 languages, five packages and a docs site
- Layers for personal data, scams and sensitive content
