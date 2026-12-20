// Command dataprep checks, de-duplicates and splits chat training data.
//
// Input: JSONL files where each line has {"messages":[{role,content},...]}.
// Output: train.jsonl, eval.jsonl and train/eval shards as JSON arrays of at most -max-mb MB.
//
//	go run ./cmd/dataprep -in ../trainer/data/raw/kids_mam_chat.jsonl -out ../trainer/data
package main

import (
	"bufio"
	"crypto/sha256"
	"encoding/json"
	"flag"
	"fmt"
	"math/rand"
	"os"
	"path/filepath"
	"strings"
)

type message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type record struct {
	Messages []message `json:"messages"`
}

func main() {
	in := flag.String("in", "", "comma-separated input JSONL files or globs")
	out := flag.String("out", "data", "output directory")
	evalRatio := flag.Float64("eval-ratio", 0.05, "share of records kept for evaluation")
	maxMB := flag.Float64("max-mb", 5, "maximum size of each shard file in MB")
	seed := flag.Int64("seed", 42, "shuffle seed")
	flag.Parse()
	if *in == "" {
		fmt.Fprintln(os.Stderr, "usage: dataprep -in file.jsonl[,more.jsonl] -out dir")
		os.Exit(2)
	}

	var files []string
	for _, p := range strings.Split(*in, ",") {
		m, err := filepath.Glob(strings.TrimSpace(p))
		must(err)
		files = append(files, m...)
	}
	if len(files) == 0 {
		fail("no input files matched")
	}

	seen := map[[32]byte]bool{}
	var recs []record
	var bad, dup int
	for _, f := range files {
		fh, err := os.Open(f)
		must(err)
		sc := bufio.NewScanner(fh)
		sc.Buffer(make([]byte, 1024*1024), 16*1024*1024)
		line := 0
		for sc.Scan() {
			line++
			txt := strings.TrimSpace(sc.Text())
			if txt == "" {
				continue
			}
			var r record
			if err := json.Unmarshal([]byte(txt), &r); err != nil {
				bad++
				fmt.Fprintf(os.Stderr, "%s:%d invalid JSON: %v\n", f, line, err)
				continue
			}
			if msg := validate(r); msg != "" {
				bad++
				fmt.Fprintf(os.Stderr, "%s:%d %s\n", f, line, msg)
				continue
			}
			h := sha256.Sum256([]byte(key(r)))
			if seen[h] {
				dup++
				continue
			}
			seen[h] = true
			recs = append(recs, r)
		}
		must(sc.Err())
		fh.Close()
	}
	if len(recs) == 0 {
		fail("no valid records")
	}

	rand.New(rand.NewSource(*seed)).Shuffle(len(recs), func(i, j int) { recs[i], recs[j] = recs[j], recs[i] })
	nEval := int(float64(len(recs)) * *evalRatio)
	if nEval < 1 && len(recs) > 10 {
		nEval = 1
	}
	evalSet, trainSet := recs[:nEval], recs[nEval:]

	must(os.MkdirAll(filepath.Join(*out, "shards"), 0o755))
	writeJSONL(filepath.Join(*out, "train.jsonl"), trainSet)
	writeJSONL(filepath.Join(*out, "eval.jsonl"), evalSet)
	maxBytes := int(*maxMB * 1024 * 1024)
	nt := writeShards(filepath.Join(*out, "shards", "train"), trainSet, maxBytes)
	ne := writeShards(filepath.Join(*out, "shards", "eval"), evalSet, maxBytes)

	fmt.Printf("files=%d valid=%d duplicates=%d invalid=%d train=%d eval=%d shards(train=%d eval=%d, max %.1f MB)\n",
		len(files), len(recs), dup, bad, len(trainSet), len(evalSet), nt, ne, *maxMB)
}

func validate(r record) string {
	if len(r.Messages) < 2 {
		return "needs at least a user and an assistant message"
	}
	for i, m := range r.Messages {
		switch m.Role {
		case "system":
			if i != 0 {
				return "system message must be first"
			}
		case "user", "assistant":
		default:
			return "unknown role " + m.Role
		}
		if strings.TrimSpace(m.Content) == "" {
			return "empty content"
		}
	}
	if r.Messages[len(r.Messages)-1].Role != "assistant" {
		return "last message must be from the assistant"
	}
	return ""
}

func key(r record) string {
	var b strings.Builder
	for _, m := range r.Messages {
		b.WriteString(m.Role + "\x00" + strings.TrimSpace(m.Content) + "\x01")
	}
	return b.String()
}

func writeJSONL(path string, recs []record) {
	f, err := os.Create(path)
	must(err)
	defer f.Close()
	w := bufio.NewWriter(f)
	for _, r := range recs {
		b, _ := json.Marshal(r)
		w.Write(b)
		w.WriteByte('\n')
	}
	must(w.Flush())
}

// writeShards writes JSON-array files no larger than maxBytes. Returns the number of files.
func writeShards(prefix string, recs []record, maxBytes int) int {
	if len(recs) == 0 {
		return 0
	}
	part, size := 0, 0
	var cur [][]byte
	flush := func() {
		if len(cur) == 0 {
			return
		}
		part++
		path := fmt.Sprintf("%s_part%02d.json", prefix, part)
		data := "[\n" + string(joinBytes(cur, []byte(",\n"))) + "\n]\n"
		must(os.WriteFile(path, []byte(data), 0o644))
		cur, size = nil, 0
	}
	for _, r := range recs {
		b, _ := json.Marshal(r)
		if len(cur) > 0 && size+len(b)+2+4 > maxBytes {
			flush()
		}
		cur = append(cur, b)
		size += len(b) + 2
	}
	flush()
	return part
}

func joinBytes(parts [][]byte, sep []byte) []byte {
	var out []byte
	for i, p := range parts {
		if i > 0 {
			out = append(out, sep...)
		}
		out = append(out, p...)
	}
	return out
}

func must(err error) {
	if err != nil {
		fail(err.Error())
	}
}

func fail(msg string) {
	fmt.Fprintln(os.Stderr, "dataprep:", msg)
	os.Exit(1)
}
