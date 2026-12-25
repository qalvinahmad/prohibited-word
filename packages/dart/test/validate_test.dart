import 'package:prohibited_word/prohibited_word.dart';
import 'package:test/test.dart';

void main() {
  test(r'containsProhibited(kamu anjing)', () => expect(containsProhibited('kamu anjing'), true));
  test(r'containsProhibited(kamu 4nj1ng)', () => expect(containsProhibited('kamu 4nj1ng'), true));
  test(r'containsProhibited(a.n.j.i.n.g)', () => expect(containsProhibited('a.n.j.i.n.g'), true));
  test(r'containsProhibited(halo apa kabar)', () => expect(containsProhibited('halo apa kabar'), false));
  test(r'containsProhibited(banget)', () => expect(containsProhibited('banget'), false));
  test(r'containsProhibited(kamu jancok, locale: jv)', () => expect(containsProhibited('kamu jancok', locale: 'jv'), true));
  test(r'containsProhibited(anak yatim piatu, locale: id-ID)', () => expect(containsProhibited('anak yatim piatu', locale: 'id-ID'), false));
  test(r'containsProhibited(anak yatim piatu, lang: [id])', () => expect(containsProhibited('anak yatim piatu', lang: ['id']), true));
  test(r'containsProhibited(good 👍, locale: en-AU)', () => expect(containsProhibited('good 👍', locale: 'en-AU'), true));
  test(r'containsProhibited(good 👍, locale: en-US)', () => expect(containsProhibited('good 👍', locale: 'en-US'), false));
  test(r'validate(kamu anjing, minSeverity: 3).isValid', () => expect(validate('kamu anjing', minSeverity: 3).isValid, true));
  test(r'validate(kamu anjing).maxSeverity', () => expect(validate('kamu anjing').maxSeverity, 2));
  test(r'validate(floor 13, locale: en-US).needsReview', () => expect(validate('floor 13', locale: 'en-US').needsReview, true));
  test(r'validate(floor 13, locale: en-US).found.first.type', () => expect(validate('floor 13', locale: 'en-US').found.first.type, 'symbol'));
  test(r'containsProhibited(room 136, locale: en-US)', () => expect(containsProhibited('room 136', locale: 'en-US'), false));
  test(r'validate(nomor 4, locale: zh-CN).needsReview', () => expect(validate('nomor 4', locale: 'zh-CN').needsReview, true));
  test(r'containsProhibited(nomor 4, locale: id-ID)', () => expect(containsProhibited('nomor 4', locale: 'id-ID'), false));
  test(r'validate(kamu anjing, minConfidence: 0.8).isValid', () => expect(validate('kamu anjing', minConfidence: 0.8).isValid, true));
  test(r'validate(kamu anjing).found.first.confidence', () => expect(validate('kamu anjing').found.first.confidence, 0.7));
  test(r'containsProhibited(hubungi 081234567890, detectors: [pii])', () => expect(containsProhibited('hubungi 081234567890', detectors: ['pii']), true));
  test(r'containsProhibited(hubungi 081234567890)', () => expect(containsProhibited('hubungi 081234567890'), false));
  test(r'validate(transfer langsung ke rekening ini ya, detectors: [scam]).found.first.type', () => expect(validate('transfer langsung ke rekening ini ya', detectors: ['scam']).found.first.type, 'direct_transfer'));
  test(r'validate(aku mau bunuh diri, detectors: [sensitive]).needsHelp', () => expect(validate('aku mau bunuh diri', detectors: ['sensitive']).needsHelp, true));
  test(r'containsProhibited(main slot gacor, detectors: [sensitive])', () => expect(containsProhibited('main slot gacor', detectors: ['sensitive']), true));
  test('everyday word fine', () => expect(containsProhibited('i am fine', locale: 'en-US'), false));
}
