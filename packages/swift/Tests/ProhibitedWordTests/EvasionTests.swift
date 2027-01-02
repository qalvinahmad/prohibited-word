import Foundation
import Testing
@testable import ProhibitedWord

private struct Cases: Decodable { let lang: [String]; let blocked: [String]; let clean: [String] }

@Test func evasionCases() throws {
  let url = URL(fileURLWithPath: #filePath)
    .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
    .appendingPathComponent("core/evasion-cases.json")
  let cases = try JSONDecoder().decode(Cases.self, from: Data(contentsOf: url))
  for t in cases.blocked { #expect(containsProhibited(t, lang: cases.lang), "seharusnya ditandai: \(t)") }
  for t in cases.clean { #expect(!containsProhibited(t, lang: cases.lang), "seharusnya bersih: \(t)") }
  #expect(normalize("741 b4b1! (4njing)") == "741 babi! (anjing)")
}
