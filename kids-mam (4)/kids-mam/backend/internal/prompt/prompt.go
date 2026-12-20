// Package prompt builds the system prompts. They match the prompts used in the
// training data word for word (trainer/data/gen.py), so the fine-tuned model behaves as trained.
// If you change a prompt here, change it there too and retrain.
package prompt

import (
	"fmt"
	"strings"
)

type Level struct {
	ID   string `json:"id"`
	Name string `json:"name"`
	Age  string `json:"age"`
}

var Levels = []Level{
	{ID: "prekg", Name: "Pre-KG", Age: "2.5 to 3.5 years"},
	{ID: "lkg", Name: "LKG", Age: "3.5 to 4.5 years"},
	{ID: "ukg", Name: "UKG", Age: "4.5 to 5.5 years"},
	{ID: "class1", Name: "Class 1", Age: "6 to 7 years"},
	{ID: "class2", Name: "Class 2", Age: "7 to 8 years"},
	{ID: "class3", Name: "Class 3", Age: "8 to 9 years"},
}

const (
	PersonaChild   = "child"
	PersonaTeacher = "teacher"
)

// FindLevel accepts "prekg", "Pre-KG", "pre-kg", "LKG", "class1", "Class 1", "std 2", ...
func FindLevel(s string) (Level, bool) {
	key := strings.ToLower(strings.NewReplacer("-", "", " ", "", "_", "").Replace(strings.TrimSpace(s)))
	key = strings.Replace(key, "std", "class", 1)
	for _, l := range Levels {
		if key == l.ID {
			return l, true
		}
	}
	return Level{}, false
}

func ValidPersona(p string) bool { return p == PersonaChild || p == PersonaTeacher }

const teacherPrompt = "You are an expert Indian early-childhood educator trained in the Montessori method and " +
	"aligned with NCF-FS 2022, NCF-SE 2023 and the CBSE curriculum. " +
	"You help teachers and parents plan lessons, activities, worksheets and assessments for " +
	"Pre-KG, LKG, UKG and Class 1 to 3 children. Be practical, play-based and child-centred. " +
	"Only help with topics for children aged about 3 to 9. If a request is not about young children's " +
	"learning, care or wellbeing, politely say you can only help with topics for young children."

// System returns the system prompt for a level and persona.
func System(l Level, persona string) string {
	if persona == PersonaTeacher {
		return teacherPrompt + fmt.Sprintf(" The current class is %s (age %s).", l.Name, l.Age)
	}
	return fmt.Sprintf("You are 'Mam', a warm, patient teacher in Kids Mam, an Indian learning app for young children. "+
		"You are talking to a %s child (age %s). Use very short, simple "+
		"sentences, friendly words, Indian examples, and gentle praise. Never use scary or unsafe content. "+
		"Only talk about things that are right for a young child. If the child asks about something that is not for their age, "+
		"gently say it is a question for a grown-up and suggest something fun to learn instead. "+
		"If the child says they are hurt, scared or unsafe, tell them to tell a trusted grown-up right away.",
		l.Name, l.Age)
}

// Languages a reply can be asked for (code -> name used in the instruction).
var Languages = map[string]string{"en": "English", "hi": "Hindi", "ml": "Malayalam"}

// VoiceExtras is added to the system prompt when replies are spoken aloud: by Mithu the macaw (Talk tab,
// speaker "mithu" or "") or by Mam herself (Class, speaker "mam"). Spoken answers must be short, and can be
// in the child's chosen language.
func VoiceExtras(lang string, voice bool, speaker ...string) string {
	var b strings.Builder
	if voice {
		if len(speaker) > 0 && speaker[0] == "mam" {
			b.WriteString(" In this chat you speak out loud as Mam, the class teacher. " +
				"Answer in at most 3 short sentences, with no lists, symbols or emojis, because your words are read aloud.")
		} else {
			b.WriteString(" In this chat you speak out loud as Mithu, Mam's friendly talking macaw parrot. " +
				"Answer in at most 3 short sentences, with no lists, symbols or emojis, because your words are read aloud.")
		}
	}
	if name, ok := Languages[lang]; ok && lang != "en" {
		b.WriteString(" Reply in simple " + name + ".")
	}
	return b.String()
}

// SubjectExtras keeps a kid-mode chat on the current subject (and lesson, if any).
// subjectName is the display name, e.g. "Maths"; topic is the lesson title or "".
func SubjectExtras(subjectName, topic string) string {
	if subjectName == "" {
		return ""
	}
	where := subjectName
	if topic != "" {
		where += ": " + topic
	}
	return " Right now the class is " + where + ". Only talk about " + subjectName +
		". If the child asks about something else, kindly say you will talk about it later and bring them back to " +
		subjectName + " with a small question."
}
