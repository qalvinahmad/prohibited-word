package prohibitedword

import (
	"encoding/json"
	"os"
	"testing"
)

func TestEvasionCases(t *testing.T) {
	b, err := os.ReadFile("../core/evasion-cases.json")
	if err != nil {
		t.Fatal(err)
	}
	var cases struct{ Lang, Blocked, Clean []string }
	if err := json.Unmarshal(b, &cases); err != nil {
		t.Fatal(err)
	}
	for _, s := range cases.Blocked {
		if !Contains(s, Options{Lang: cases.Lang}) {
			t.Errorf("seharusnya ditandai: %q", s)
		}
	}
	for _, s := range cases.Clean {
		if Contains(s, Options{Lang: cases.Lang}) {
			t.Errorf("seharusnya bersih: %q", s)
		}
	}
	if got := Normalize("741 b4b1! (4njing)"); got != "741 babi! (anjing)" {
		t.Errorf("normalize: %q", got)
	}
}
