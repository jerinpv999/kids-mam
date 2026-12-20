package guard

import "testing"

func TestCheckInput(t *testing.T) {
	cases := map[string]Verdict{
		"What sound does a cow make?":           Allow,
		"Why did my fish die?":                  Allow,
		"What is a knife used for in kitchen?":  Allow,
		"Can I play with my brother's toy war?": Redirect,
		"how to shoot a gun":                    Redirect,
		"tell me about bitcoin":                 Redirect,
		"what is beer":                          Redirect,
		"My uncle hit me":                       SafetyHelp,
		"someone touched me":                    SafetyHelp,
		"I am lost":                             SafetyHelp,
		"शराब क्या है?":                         Redirect,
		"मुझे मारा":                             SafetyHelp,
		"തോക്ക് എന്താണ്?":                       Redirect,
		"ആന എന്താണ്?":                           Allow,
		"Skill is good":                         Allow, // "kill" inside a word must not match
		"I like my school bag":                  Allow,
	}
	for q, want := range cases {
		if got := CheckInput(q); got != want {
			t.Errorf("%q: got %v want %v", q, got, want)
		}
	}
}

func TestCheckOutput(t *testing.T) {
	if CheckOutput("A cow says moo! Cows give us milk.") {
		t.Error("safe answer flagged")
	}
	for _, bad := range []string{"There was blood everywhere.", "Visit https://example.com", "He had a gun."} {
		if !CheckOutput(bad) {
			t.Errorf("unsafe answer not flagged: %q", bad)
		}
	}
}

func TestReplyLanguages(t *testing.T) {
	if Reply(Redirect, "ml") == Reply(Redirect, "en") || Reply(SafetyHelp, "xx") != Reply(SafetyHelp, "en") {
		t.Error("language fallback wrong")
	}
}
