package llm

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestThinkFilterSplitTags(t *testing.T) {
	chunks := []string{"<thi", "nk>\nhidden rea", "soning</th", "ink>\n\n", "Hello", " child!", " <", "b>ok"}
	var f ThinkFilter
	var got strings.Builder
	for _, c := range chunks {
		got.WriteString(f.Push(c))
	}
	got.WriteString(f.Flush())
	if want := "Hello child! <b>ok"; got.String() != want {
		t.Fatalf("got %q want %q", got.String(), want)
	}
}

func TestThinkFilterNoTags(t *testing.T) {
	var f ThinkFilter
	out := f.Push("  A for Apple") + f.Push(", B for Ball") + f.Flush()
	if out != "A for Apple, B for Ball" {
		t.Fatalf("got %q", out)
	}
}

func fakeLlama(t *testing.T) *httptest.Server {
	return httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/health" {
			w.WriteHeader(200)
			return
		}
		var req chatRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			t.Errorf("decode: %v", err)
		}
		if req.ChatTemplateKwargs["enable_thinking"] != false {
			t.Errorf("thinking should be disabled")
		}
		if !req.Stream {
			fmt.Fprint(w, `{"choices":[{"message":{"role":"assistant","content":"<think>\n\n</think>\n\nA for Apple!"}}]}`)
			return
		}
		w.Header().Set("Content-Type", "text/event-stream")
		for _, d := range []string{"<think>\n\n</think>\n\n", "A for ", "Apple!"} {
			b, _ := json.Marshal(d)
			fmt.Fprintf(w, "data: {\"choices\":[{\"delta\":{\"content\":%s}}]}\n\n", b)
		}
		fmt.Fprint(w, "data: [DONE]\n\n")
	}))
}

func TestClientCompleteAndStream(t *testing.T) {
	srv := fakeLlama(t)
	defer srv.Close()
	c := NewClient(srv.URL, "kidsmam", 64, 0.5)
	ctx := context.Background()

	got, err := c.Complete(ctx, []Message{{Role: "user", Content: "A?"}}, Options{MaxTokens: 50})
	if err != nil || got != "A for Apple!" {
		t.Fatalf("complete: %q %v", got, err)
	}
	var sb strings.Builder
	if err := c.Stream(ctx, []Message{{Role: "user", Content: "A?"}}, Options{}, func(s string) error { sb.WriteString(s); return nil }); err != nil {
		t.Fatal(err)
	}
	if sb.String() != "A for Apple!" {
		t.Fatalf("stream: %q", sb.String())
	}
	if err := c.Health(ctx); err != nil {
		t.Fatal(err)
	}
}
