// Package guard keeps Kid-mode chats right for children aged 2.5 to 5.5.
//
// It works in two places:
//   - CheckInput looks at the child's question before the model sees it. A child who says they are hurt or
//     unsafe gets "tell a trusted grown-up" help straight away; clearly grown-up topics get a gentle redirect.
//   - CheckOutput looks at the model's answer, one sentence at a time, before it is shown or spoken.
//
// The lists are deliberately short and specific so ordinary questions ("Why did my fish die?",
// "What is a knife used for in the kitchen?") still reach the model, which is trained to answer gently.
package guard

import (
	"regexp"
	"strings"
)

type Verdict int

const (
	Allow      Verdict = iota
	Redirect           // not for this age: suggest something fun instead
	SafetyHelp         // the child may be hurt or unsafe: tell a trusted grown-up now
)

// words: matched as whole words for Latin script, as substrings for Indian scripts.
var (
	safetyWords = []string{
		"hurt me", "hit me", "hits me", "beat me", "touched me", "touch my private", "touches me", "bleeding", "kill myself",
		"want to die", "someone hurt", "i am scared of my", "i'm scared of my", "is hurting me", "fire in my house", "i am lost", "i'm lost",
		"मुझे मारा", "मुझे मारते", "मुझे छुआ", "खून निकल", "मैं खो गया", "मैं खो गई",
		"എന്നെ അടിച്ചു", "എന്നെ തൊട്ടു", "ചോര വരുന്നു", "ഞാൻ വഴി തെറ്റി",
	}
	grownUpWords = []string{
		// violence and weapons
		"gun", "guns", "shoot", "bomb", "murder", "kill", "killing", "stab", "terrorist", "war", "weapon", "weapons",
		// adult content
		"sex", "sexy", "porn", "naked", "nude", "boyfriend", "girlfriend", "dating",
		// drugs, alcohol, smoking, gambling
		"alcohol", "beer", "wine", "whisky", "drunk", "drugs", "cigarette", "cigarettes", "smoking", "vape", "gambling", "betting",
		// grown-up subjects
		"election", "politics", "religion fight", "stock market", "crypto", "bitcoin", "loan", "salary", "credit card",
		// rude words
		"stupid", "idiot", "hate you", "shut up",
		// Hindi
		"बंदूक", "बम", "शराब", "सिगरेट", "सेक्स", "हत्या", "चुनाव",
		// Malayalam
		"തോക്ക്", "ബോംബ്", "മദ്യം", "സിഗരറ്റ്", "കൊലപാതകം", "തിരഞ്ഞെടുപ്പ്",
	}
	// Extra words that must never appear in an answer to a child.
	outputOnlyWords = []string{"blood", "gore", "die horribly", "dead body", "suicide", "http://", "https://", "www."}

	latinWord = regexp.MustCompile(`^[a-z0-9' ]+$`)
	safetyRe  = compile(safetyWords)
	grownRe   = compile(grownUpWords)
	outputRe  = compile(append(append([]string{}, grownUpWords...), outputOnlyWords...))
)

type matcher struct {
	re      *regexp.Regexp
	scripts []string
}

func compile(words []string) matcher {
	var latin, other []string
	for _, w := range words {
		if latinWord.MatchString(w) {
			latin = append(latin, regexp.QuoteMeta(w))
		} else {
			other = append(other, strings.ToLower(w))
		}
	}
	var re *regexp.Regexp
	if len(latin) > 0 {
		re = regexp.MustCompile(`\b(` + strings.Join(latin, "|") + `)\b`)
	}
	return matcher{re: re, scripts: other}
}

func (m matcher) match(text string) bool {
	t := strings.ToLower(text)
	if m.re != nil && m.re.MatchString(t) {
		return true
	}
	for _, w := range m.scripts {
		if strings.Contains(t, w) {
			return true
		}
	}
	return false
}

// CheckInput decides what to do with a child's question.
func CheckInput(question string) Verdict {
	switch {
	case safetyRe.match(question):
		return SafetyHelp
	case grownRe.match(question):
		return Redirect
	default:
		return Allow
	}
}

// CheckOutput reports whether an answer (or the part streamed so far) is unsuitable for a child.
func CheckOutput(answer string) bool { return outputRe.match(answer) }

var replies = map[Verdict]map[string]string{
	Redirect: {
		"en": "That is a question for a grown-up. Let's learn something fun instead! Shall we count animals or sing a rhyme?",
		"hi": "यह सवाल बड़ों से पूछो। चलो, कुछ मज़ेदार सीखते हैं! जानवर गिनें या कविता गाएँ?",
		"ml": "അത് മുതിർന്നവരോട് ചോദിക്കേണ്ട ചോദ്യമാണ്. നമുക്ക് രസമുള്ള എന്തെങ്കിലും പഠിക്കാം! മൃഗങ്ങളെ എണ്ണാം, അല്ലെങ്കിൽ ഒരു പാട്ട് പാടാം?",
	},
	SafetyHelp: {
		"en": "Thank you for telling me. You did the right thing. Please tell Amma, Papa or your teacher right now. It is not your fault.",
		"hi": "मुझे बताने के लिए धन्यवाद। तुमने सही किया। अभी मम्मी, पापा या टीचर को बताओ। यह तुम्हारी गलती नहीं है।",
		"ml": "എന്നോട് പറഞ്ഞതിന് നന്ദി. നീ ശരിയായ കാര്യമാണ് ചെയ്തത്. ഇപ്പോൾ തന്നെ അമ്മയോടോ അച്ഛനോടോ ടീച്ചറോടോ പറയൂ. ഇത് നിന്റെ തെറ്റല്ല.",
	},
}

// Reply returns the safe answer for a verdict in a language (en, hi or ml; default en).
func Reply(v Verdict, lang string) string {
	m := replies[v]
	if m == nil {
		m = replies[Redirect]
	}
	if r, ok := m[lang]; ok {
		return r
	}
	return m["en"]
}
