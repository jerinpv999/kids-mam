package llm

import "strings"

const (
	openTag  = "<think>"
	closeTag = "</think>"
)

// ThinkFilter removes <think>...</think> blocks from streamed text, even when a
// tag is split across chunks. It also trims whitespace right after a block.
type ThinkFilter struct {
	pending  string
	inThink  bool
	trimNext bool
	started  bool
}

func (f *ThinkFilter) Push(s string) string {
	f.pending += s
	var out strings.Builder
	for {
		if !f.inThink {
			if i := strings.Index(f.pending, openTag); i >= 0 {
				f.emit(&out, f.pending[:i])
				f.pending = f.pending[i+len(openTag):]
				f.inThink = true
				continue
			}
			k := partialSuffix(f.pending, openTag)
			f.emit(&out, f.pending[:len(f.pending)-k])
			f.pending = f.pending[len(f.pending)-k:]
			return out.String()
		}
		if i := strings.Index(f.pending, closeTag); i >= 0 {
			f.pending = f.pending[i+len(closeTag):]
			f.inThink = false
			f.trimNext = true
			continue
		}
		k := partialSuffix(f.pending, closeTag)
		f.pending = f.pending[len(f.pending)-k:]
		return out.String()
	}
}

func (f *ThinkFilter) Flush() string {
	if f.inThink {
		f.pending = ""
		return ""
	}
	var out strings.Builder
	f.emit(&out, f.pending)
	f.pending = ""
	return out.String()
}

func (f *ThinkFilter) emit(b *strings.Builder, s string) {
	if f.trimNext || !f.started {
		s = strings.TrimLeft(s, " \t\r\n")
		if s == "" {
			return
		}
		f.trimNext = false
	}
	f.started = true
	b.WriteString(s)
}

// partialSuffix returns the length of the longest suffix of s that is a proper prefix of tag.
func partialSuffix(s, tag string) int {
	for k := len(tag) - 1; k > 0; k-- {
		if len(s) >= k && strings.HasSuffix(s, tag[:k]) {
			return k
		}
	}
	return 0
}
