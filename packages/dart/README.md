# prohibited_word (Dart and Flutter)

Form profanity validation for Dart & Flutter — 130 languages & locales, offline-first.
Part of the [prohibited-word monorepo](https://github.com/qalvinahmad/prohibited-word).

Not on pub.dev yet. Install from GitHub:

```yaml
dependencies:
  prohibited_word:
    git:
      url: https://github.com/qalvinahmad/prohibited-word.git
      path: packages/dart
```

```dart
import 'package:prohibited_word/prohibited_word.dart';

validate('piss off').isValid;                 // false
containsProhibited('you are sh1t');           // true (leet)
containsProhibited('f.u.c.k you');            // true (separator evasion)
validate('good 👍', locale: 'en-AU');         // region-aware emoji
validate('call +14155552671', detectors: ['pii']); // PII layer

String? validator(String? v) {
  final r = validate(v, locale: 'en-US');
  if (r.isValid) return null;
  return 'Inappropriate word: ${r.found.map((f) => f.word).join(', ')}';
}

TextFormField(validator: validator);
```

See the [full README](https://github.com/qalvinahmad/prohibited-word#readme)
and [live demo](https://qalvinahmad.github.io/prohibited-word/).
