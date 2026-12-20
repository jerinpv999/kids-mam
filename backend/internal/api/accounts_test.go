package api

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

type client struct {
	t     *testing.T
	h     http.Handler
	token string
}

func (c *client) call(method, path string, body any, wantStatus int) map[string]any {
	c.t.Helper()
	var rd *strings.Reader
	if body != nil {
		b, _ := json.Marshal(body)
		rd = strings.NewReader(string(b))
	} else {
		rd = strings.NewReader("")
	}
	req := httptest.NewRequest(method, path, rd)
	req.Header.Set("Content-Type", "application/json")
	if c.token != "" {
		req.Header.Set("Authorization", "Bearer "+c.token)
	}
	rec := httptest.NewRecorder()
	c.h.ServeHTTP(rec, req)
	if rec.Code != wantStatus {
		c.t.Fatalf("%s %s: status %d, want %d: %s", method, path, rec.Code, wantStatus, rec.Body)
	}
	out := map[string]any{}
	if strings.HasPrefix(strings.TrimSpace(rec.Body.String()), "[") {
		var list []any
		json.Unmarshal(rec.Body.Bytes(), &list)
		out["list"] = list
	} else if rec.Header().Get("Content-Type") == "text/event-stream" {
		out["raw"] = rec.Body.String()
	} else {
		json.Unmarshal(rec.Body.Bytes(), &out)
	}
	return out
}

func (c *client) register(name, email, role string) {
	res := c.call("POST", "/api/auth/register", map[string]string{"name": name, "email": email, "password": "secret123", "role": role}, 201)
	c.token = res["token"].(string)
}

func TestAccountsClassesHistoryTestsMarks(t *testing.T) {
	_, h := newTestServer(t)
	teacher := &client{t: t, h: h}
	parent := &client{t: t, h: h}
	stranger := &client{t: t, h: h}
	guest := &client{t: t, h: h}

	teacher.register("Mrs Nair", "nair@school.in", "teacher")
	parent.register("Anu", "anu@home.in", "parent")
	stranger.register("Other", "other@home.in", "parent")

	// duplicate email, wrong password, bad token
	guest.call("POST", "/api/auth/register", map[string]string{"name": "X", "email": "ANU@home.in", "password": "secret123"}, 409)
	guest.call("POST", "/api/auth/login", map[string]string{"email": "anu@home.in", "password": "nope"}, 401)
	ok := guest.call("POST", "/api/auth/login", map[string]string{"email": "anu@home.in", "password": "secret123"}, 200)
	if ok["token"] == "" {
		t.Fatal("login gave no token")
	}
	(&client{t: t, h: h, token: "bad.token.here"}).call("GET", "/api/auth/me", nil, 401)
	guest.call("GET", "/api/children", nil, 401)

	// teacher makes a class; parent cannot
	cls := teacher.call("POST", "/api/classes", map[string]string{"name": "LKG A", "level": "LKG", "school": "Sunrise"}, 201)
	parent.call("POST", "/api/classes", map[string]string{"name": "X", "level": "lkg"}, 403)
	classID, code := cls["id"].(string), cls["joinCode"].(string)

	// parent adds a child with the class code
	child := parent.call("POST", "/api/children", map[string]string{"name": "Meenu", "level": "ukg", "joinCode": strings.ToLower(code)}, 201)
	childID := child["id"].(string)
	if child["classId"] != classID || child["level"] != "lkg" || child["className"] != "LKG A" {
		t.Fatalf("join code not applied: %v", child)
	}
	me := parent.call("GET", "/api/auth/me", nil, 200)
	if len(me["children"].([]any)) != 1 {
		t.Fatalf("me children: %v", me)
	}

	// chat is saved to the child's history
	res := parent.call("POST", "/api/chat", map[string]any{"level": "lkg", "childId": childID, "stream": true,
		"messages": []map[string]string{{"role": "user", "content": "What starts with B?"}}}, 200)
	raw := res["raw"].(string)
	if !strings.Contains(raw, "event: meta") {
		t.Fatalf("no conversation id sent: %s", raw)
	}
	stranger.call("POST", "/api/chat", map[string]any{"level": "lkg", "childId": childID,
		"messages": []map[string]string{{"role": "user", "content": "hi"}}}, 403)
	guest.call("POST", "/api/chat", map[string]any{"level": "lkg",
		"messages": []map[string]string{{"role": "user", "content": "hi"}}}, 200) // guests can chat, nothing saved

	// learning history
	parent.call("POST", "/api/learn", map[string]any{"childId": childID, "kind": "lesson", "subject": "malayalam", "itemId": "ml-swar", "title": "Vowels"}, 201)
	parent.call("POST", "/api/learn", map[string]any{"childId": childID, "kind": "story", "itemId": "lkg-pookalam", "title": "Ammu's Pookalam", "completed": true}, 201)
	stranger.call("POST", "/api/learn", map[string]any{"childId": childID, "kind": "lesson", "itemId": "x"}, 403)

	// teacher makes a test from the lessons, for this class only
	test := teacher.call("POST", "/api/tests/generate", map[string]any{"level": "lkg", "subject": "evs", "count": 5, "classId": classID}, 201)
	testID := test["id"].(string)
	qs := test["questions"].([]any)
	if len(qs) != 5 || qs[0].(map[string]any)["answer"] == "" {
		t.Fatalf("generated test wrong: %v", test)
	}
	// parent sees it without answers
	list := parent.call("GET", "/api/tests?childId="+childID, nil, 200)["list"].([]any)
	if len(list) != 1 {
		t.Fatalf("parent should see 1 test, got %d", len(list))
	}
	if a, _ := list[0].(map[string]any)["questions"].([]any)[0].(map[string]any)["answer"]; a != nil && a != "" {
		t.Fatal("answers leaked to parent")
	}
	// child answers: first two right, rest wrong
	answers := map[string]string{}
	for i, q := range qs {
		qm := q.(map[string]any)
		if i < 2 {
			answers[qm["id"].(string)] = qm["answer"].(string)
		} else {
			answers[qm["id"].(string)] = "wrong"
		}
	}
	att := parent.call("POST", "/api/tests/"+testID+"/attempts", map[string]any{"childId": childID, "answers": answers}, 201)
	if a := att["attempt"].(map[string]any); a["score"].(float64) != 2 || a["total"].(float64) != 5 {
		t.Fatalf("grading wrong: %v", a)
	}
	stranger.call("POST", "/api/tests/"+testID+"/attempts", map[string]any{"childId": childID, "answers": answers}, 403)

	// teacher enters a paper exam mark; stranger teacher cannot
	teacher.call("POST", "/api/marks", map[string]any{"childId": childID, "examName": "Term 1", "subject": "maths", "score": 18, "total": 20}, 201)
	teacher.call("POST", "/api/marks", map[string]any{"childId": childID, "examName": "Bad", "score": 30, "total": 20}, 400)
	other := &client{t: t, h: h}
	other.register("Other Teacher", "t2@school.in", "teacher")
	other.call("POST", "/api/marks", map[string]any{"childId": childID, "examName": "X", "score": 1, "total": 2}, 403)
	other.call("GET", "/api/classes/"+classID+"/marks", nil, 403)

	// a Class session with Mam (practice score + lesson completed)
	parent.call("POST", "/api/practice", map[string]any{"childId": childID, "subject": "english", "lessonId": "en-phonics", "title": "Letter Sounds", "score": 4, "total": 5}, 201)
	parent.call("POST", "/api/practice", map[string]any{"childId": childID, "title": "X", "score": 9, "total": 5}, 400)
	stranger.call("POST", "/api/practice", map[string]any{"childId": childID, "title": "X", "score": 1, "total": 5}, 403)

	// history summary for the parent
	hist := parent.call("GET", "/api/children/"+childID+"/history", nil, 200)
	sum := hist["summary"].(map[string]any)
	if sum["lessons"].(float64) != 2 || sum["stories"].(float64) != 1 || sum["chats"].(float64) != 1 || sum["tests"].(float64) != 3 || sum["averagePercent"].(float64) != 70 {
		t.Fatalf("summary wrong: %v", sum)
	}
	convID := hist["conversations"].([]any)[0].(map[string]any)["id"].(string)
	msgs := parent.call("GET", "/api/conversations/"+convID+"/messages", nil, 200)["messages"].([]any)
	if len(msgs) != 2 || msgs[1].(map[string]any)["content"] != "B for Ball!" {
		t.Fatalf("saved chat wrong: %v", msgs)
	}
	teacher.call("GET", "/api/conversations/"+convID+"/messages", nil, 200) // class teacher may read
	stranger.call("GET", "/api/conversations/"+convID+"/messages", nil, 403)
	stranger.call("GET", "/api/children/"+childID+"/history", nil, 403)

	// class report for the teacher
	report := teacher.call("GET", "/api/classes/"+classID+"/marks", nil, 200)
	if len(report["marks"].([]any)) != 3 || report["names"].(map[string]any)[childID] != "Meenu" {
		t.Fatalf("class marks wrong: %v", report)
	}
	students := teacher.call("GET", "/api/classes/"+classID+"/students", nil, 200)
	if len(students["students"].([]any)) != 1 {
		t.Fatalf("students wrong: %v", students)
	}
}
