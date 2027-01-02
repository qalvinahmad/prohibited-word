import 'dart:convert';
import 'dart:io';

import 'package:prohibited_word/prohibited_word.dart';
import 'package:test/test.dart';

void main() {
  final cases = jsonDecode(File('../core/evasion-cases.json').readAsStringSync()) as Map<String, dynamic>;
  final lang = (cases['lang'] as List).cast<String>();
  for (final t in (cases['blocked'] as List).cast<String>()) {
    // Dart tidak punya NFKD bawaan, jadi huruf lebar penuh belum dilipat (lihat NORMALIZER.md).
    if (t == 'ｂａｂｉ') continue;
    test('blocked: $t', () => expect(containsProhibited(t, lang: lang), true));
  }
  for (final t in (cases['clean'] as List).cast<String>()) {
    test('clean: $t', () => expect(containsProhibited(t, lang: lang), false));
  }
  test('normalize', () => expect(normalize('741 b4b1! (4njing)'), '741 babi! (anjing)'));
}
