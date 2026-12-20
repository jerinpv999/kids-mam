package api

import (
	"context"
	"encoding/json"
	"errors"
	"math/rand/v2"
	"net/http"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"

	"kids-mam/backend/internal/auth"
	"kids-mam/backend/internal/prompt"
	"kids-mam/backend/internal/store"
)

type ctxKey int

const claimsKey ctxKey = 1

// authenticate reads an optional "Authorization: Bearer <token>". Requests without a token still
// work (guest mode); handlers that need an account use requireUser.
func (s *Server) authenticate(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if h := r.Header.Get("Authorization"); strings.HasPrefix(h, "Bearer ") {
			c, err := s.signer.Verify(strings.TrimPrefix(h, "Bearer "))
			if err != nil {
				writeError(w, http.StatusUnauthorized, "please sign in again")
				return
			}
			r = r.WithContext(context.WithValue(r.Context(), claimsKey, &c))
		}
		next.ServeHTTP(w, r)
	})
}

func claimsFrom(r *http.Request) *auth.Claims {
	c, _ := r.Context().Value(claimsKey).(*auth.Claims)
	return c
}

func requireUser(h func(http.ResponseWriter, *http.Request, *auth.Claims)) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		c := claimsFrom(r)
		if c == nil {
			writeError(w, http.StatusUnauthorized, "please sign in")
			return
		}
		h(w, r, c)
	}
}

func requireTeacher(h func(http.ResponseWriter, *http.Request, *auth.Claims)) http.HandlerFunc {
	return requireUser(func(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
		if c.Role != store.RoleTeacher && c.Role != store.RoleAdmin {
			writeError(w, http.StatusForbidden, "only teachers can do this")
			return
		}
		h(w, r, c)
	})
}

func decode(w http.ResponseWriter, r *http.Request, v any) bool {
	r.Body = http.MaxBytesReader(w, r.Body, maxBodyBytes)
	if err := json.NewDecoder(r.Body).Decode(v); err != nil {
		writeError(w, http.StatusBadRequest, "invalid JSON body")
		return false
	}
	return true
}

func (s *Server) dbError(w http.ResponseWriter, err error) {
	if errors.Is(err, store.ErrNotFound) {
		writeError(w, http.StatusNotFound, "not found")
		return
	}
	s.log.Error("database", "err", err)
	writeError(w, http.StatusInternalServerError, "database error, please try again")
}

func clean(s string, max int) string {
	s = strings.TrimSpace(s)
	if utf8.RuneCountInString(s) > max {
		s = string([]rune(s)[:max])
	}
	return s
}

// ---------------------------------------------------------------- accounts

type authResponse struct {
	Token string      `json:"token"`
	User  *store.User `json:"user"`
}

func (s *Server) handleRegister(w http.ResponseWriter, r *http.Request) {
	var req struct{ Name, Email, Password, Role string }
	if !decode(w, r, &req) {
		return
	}
	req.Email = strings.ToLower(strings.TrimSpace(req.Email))
	req.Name = clean(req.Name, 60)
	if req.Role == "" {
		req.Role = store.RoleParent
	}
	switch {
	case req.Name == "":
		writeError(w, http.StatusBadRequest, "please enter your name")
		return
	case !strings.Contains(req.Email, "@") || len(req.Email) > 120:
		writeError(w, http.StatusBadRequest, "please enter a valid email")
		return
	case len(req.Password) < 8 || len(req.Password) > 128:
		writeError(w, http.StatusBadRequest, "password must be 8 to 128 characters")
		return
	case req.Role != store.RoleParent && req.Role != store.RoleTeacher:
		writeError(w, http.StatusBadRequest, "role must be parent or teacher")
		return
	}
	hash, err := auth.HashPassword(req.Password)
	if err != nil {
		s.dbError(w, err)
		return
	}
	u := &store.User{ID: auth.NewID(), Name: req.Name, Email: req.Email, Role: req.Role, PassHash: hash, CreatedAt: time.Now().UTC()}
	if err := s.store.CreateUser(r.Context(), u); err != nil {
		if errors.Is(err, store.ErrDuplicate) {
			writeError(w, http.StatusConflict, "an account with this email already exists")
			return
		}
		s.dbError(w, err)
		return
	}
	s.respondWithToken(w, http.StatusCreated, u)
}

func (s *Server) handleLogin(w http.ResponseWriter, r *http.Request) {
	var req struct{ Email, Password string }
	if !decode(w, r, &req) {
		return
	}
	u, err := s.store.UserByEmail(r.Context(), strings.ToLower(strings.TrimSpace(req.Email)))
	if err != nil && !errors.Is(err, store.ErrNotFound) {
		s.dbError(w, err)
		return
	}
	if u == nil || !auth.CheckPassword(req.Password, u.PassHash) {
		writeError(w, http.StatusUnauthorized, "wrong email or password")
		return
	}
	s.respondWithToken(w, http.StatusOK, u)
}

func (s *Server) respondWithToken(w http.ResponseWriter, status int, u *store.User) {
	tok, err := s.signer.Issue(u.ID, u.Role, u.Name)
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, status, authResponse{Token: tok, User: u})
}

func (s *Server) handleMe(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	u, err := s.store.UserByID(r.Context(), c.Sub)
	if err != nil {
		s.dbError(w, err)
		return
	}
	out := map[string]any{"user": u}
	if u.Role == store.RoleTeacher {
		cls, err := s.store.ClassesByTeacher(r.Context(), u.ID)
		if err != nil {
			s.dbError(w, err)
			return
		}
		out["classes"] = cls
	} else {
		kids, err := s.store.ChildrenByOwner(r.Context(), u.ID)
		if err != nil {
			s.dbError(w, err)
			return
		}
		out["children"] = kids
	}
	writeJSON(w, http.StatusOK, out)
}

// ---------------------------------------------------------------- children

// childAccess returns the child if the signed-in user is its parent, its class teacher, or an admin.
func (s *Server) childAccess(ctx context.Context, c *auth.Claims, childID string) (*store.Child, int) {
	ch, err := s.store.ChildByID(ctx, childID)
	if err != nil {
		if errors.Is(err, store.ErrNotFound) {
			return nil, http.StatusNotFound
		}
		return nil, http.StatusInternalServerError
	}
	if c.Role == store.RoleAdmin || ch.OwnerID == c.Sub {
		return ch, 0
	}
	if c.Role == store.RoleTeacher && ch.ClassID != "" {
		if cl, err := s.store.ClassByID(ctx, ch.ClassID); err == nil && cl.TeacherID == c.Sub {
			return ch, 0
		}
	}
	return nil, http.StatusForbidden
}

func (s *Server) loadChild(w http.ResponseWriter, r *http.Request, c *auth.Claims, id string) *store.Child {
	ch, status := s.childAccess(r.Context(), c, id)
	if status != 0 {
		writeError(w, status, map[int]string{404: "child not found", 403: "this is not your child or class", 500: "database error"}[status])
		return nil
	}
	return ch
}

type childInput struct {
	Name      string `json:"name"`
	Level     string `json:"level"`
	ClassName string `json:"className"`
	JoinCode  string `json:"joinCode"`
}

func (s *Server) handleCreateChild(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in childInput
	if !decode(w, r, &in) {
		return
	}
	lvl, ok := prompt.FindLevel(in.Level)
	if clean(in.Name, 40) == "" || !ok {
		writeError(w, http.StatusBadRequest, "please give the child's name and class (Pre-KG, LKG or UKG)")
		return
	}
	ch := &store.Child{ID: auth.NewID(), OwnerID: c.Sub, Name: clean(in.Name, 40), Level: lvl.ID,
		ClassName: clean(in.ClassName, 40), CreatedAt: time.Now().UTC()}
	if code := strings.TrimSpace(in.JoinCode); code != "" {
		cl, err := s.store.ClassByJoinCode(r.Context(), strings.ToUpper(code))
		if err != nil {
			writeError(w, http.StatusBadRequest, "class code not found")
			return
		}
		ch.ClassID, ch.ClassName, ch.Level = cl.ID, cl.Name, cl.Level
	}
	if err := s.store.CreateChild(r.Context(), ch); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, ch)
}

func (s *Server) handleListChildren(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var out []store.Child
	var err error
	if c.Role == store.RoleTeacher {
		out = []store.Child{}
		cls, e := s.store.ClassesByTeacher(r.Context(), c.Sub)
		err = e
		for _, cl := range cls {
			kids, e := s.store.ChildrenByClass(r.Context(), cl.ID)
			if e != nil {
				err = e
				break
			}
			out = append(out, kids...)
		}
	} else {
		out, err = s.store.ChildrenByOwner(r.Context(), c.Sub)
	}
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, out)
}

func (s *Server) handleUpdateChild(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	ch := s.loadChild(w, r, c, r.PathValue("id"))
	if ch == nil {
		return
	}
	if ch.OwnerID != c.Sub && c.Role != store.RoleAdmin {
		writeError(w, http.StatusForbidden, "only the parent can change this profile")
		return
	}
	var in childInput
	if !decode(w, r, &in) {
		return
	}
	if n := clean(in.Name, 40); n != "" {
		ch.Name = n
	}
	if lvl, ok := prompt.FindLevel(in.Level); ok {
		ch.Level = lvl.ID
	}
	if in.ClassName != "" {
		ch.ClassName = clean(in.ClassName, 40)
	}
	if err := s.store.UpdateChild(r.Context(), ch); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, ch)
}

func (s *Server) handleJoinClass(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	ch := s.loadChild(w, r, c, r.PathValue("id"))
	if ch == nil {
		return
	}
	var in struct{ Code string }
	if !decode(w, r, &in) {
		return
	}
	cl, err := s.store.ClassByJoinCode(r.Context(), strings.ToUpper(strings.TrimSpace(in.Code)))
	if err != nil {
		writeError(w, http.StatusBadRequest, "class code not found")
		return
	}
	ch.ClassID, ch.ClassName, ch.Level = cl.ID, cl.Name, cl.Level
	if err := s.store.UpdateChild(r.Context(), ch); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, ch)
}

// ---------------------------------------------------------------- classes (teachers)

func (s *Server) handleCreateClass(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in struct{ Name, Level, School string }
	if !decode(w, r, &in) {
		return
	}
	lvl, ok := prompt.FindLevel(in.Level)
	if clean(in.Name, 40) == "" || !ok {
		writeError(w, http.StatusBadRequest, "please give a class name and level (Pre-KG, LKG or UKG)")
		return
	}
	for try := 0; try < 5; try++ {
		cl := &store.Class{ID: auth.NewID(), TeacherID: c.Sub, Name: clean(in.Name, 40), Level: lvl.ID,
			School: clean(in.School, 80), JoinCode: auth.JoinCode(), CreatedAt: time.Now().UTC()}
		err := s.store.CreateClass(r.Context(), cl)
		if err == nil {
			writeJSON(w, http.StatusCreated, cl)
			return
		}
		if !errors.Is(err, store.ErrDuplicate) {
			s.dbError(w, err)
			return
		}
	}
	writeError(w, http.StatusInternalServerError, "could not make a class code, please try again")
}

func (s *Server) handleListClasses(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	cls, err := s.store.ClassesByTeacher(r.Context(), c.Sub)
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, cls)
}

func (s *Server) ownClass(w http.ResponseWriter, r *http.Request, c *auth.Claims) *store.Class {
	cl, err := s.store.ClassByID(r.Context(), r.PathValue("id"))
	if err != nil {
		s.dbError(w, err)
		return nil
	}
	if cl.TeacherID != c.Sub && c.Role != store.RoleAdmin {
		writeError(w, http.StatusForbidden, "this is not your class")
		return nil
	}
	return cl
}

func (s *Server) handleClassStudents(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	cl := s.ownClass(w, r, c)
	if cl == nil {
		return
	}
	kids, err := s.store.ChildrenByClass(r.Context(), cl.ID)
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"class": cl, "students": kids})
}

func (s *Server) handleClassMarks(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	cl := s.ownClass(w, r, c)
	if cl == nil {
		return
	}
	marks, err := s.store.AttemptsByClass(r.Context(), cl.ID, 500)
	if err != nil {
		s.dbError(w, err)
		return
	}
	kids, err := s.store.ChildrenByClass(r.Context(), cl.ID)
	if err != nil {
		s.dbError(w, err)
		return
	}
	names := map[string]string{}
	for _, k := range kids {
		names[k.ID] = k.Name
	}
	writeJSON(w, http.StatusOK, map[string]any{"class": cl, "marks": marks, "names": names})
}

// ---------------------------------------------------------------- history

func (s *Server) handleChildHistory(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	ch := s.loadChild(w, r, c, r.PathValue("id"))
	if ch == nil {
		return
	}
	ctx := r.Context()
	convs, err1 := s.store.ConversationsByChild(ctx, ch.ID, 30)
	learn, err2 := s.store.LearnEventsByChild(ctx, ch.ID, 100)
	marks, err3 := s.store.AttemptsByChild(ctx, ch.ID, 100)
	if err := errors.Join(err1, err2, err3); err != nil {
		s.dbError(w, err)
		return
	}
	sum := map[string]any{"lessons": 0, "stories": 0, "chats": len(convs), "tests": len(marks), "averagePercent": 0}
	done := map[string]bool{}
	for _, e := range learn {
		if done[e.Kind+e.ItemID] {
			continue
		}
		done[e.Kind+e.ItemID] = true
		if e.Kind == "story" {
			sum["stories"] = sum["stories"].(int) + 1
		} else if e.Kind == "lesson" {
			sum["lessons"] = sum["lessons"].(int) + 1
		}
	}
	if len(marks) > 0 {
		var pct float64
		for _, m := range marks {
			if m.Total > 0 {
				pct += float64(m.Score) / float64(m.Total) * 100
			}
		}
		sum["averagePercent"] = int(pct/float64(len(marks)) + 0.5)
	}
	writeJSON(w, http.StatusOK, map[string]any{"child": ch, "summary": sum, "conversations": convs, "learn": learn, "marks": marks})
}

func (s *Server) handleConversationMessages(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	conv, err := s.store.ConversationByID(r.Context(), r.PathValue("id"))
	if err != nil {
		s.dbError(w, err)
		return
	}
	if conv.UserID != c.Sub && c.Role != store.RoleAdmin {
		if conv.ChildID == "" {
			writeError(w, http.StatusForbidden, "not your conversation")
			return
		}
		if _, status := s.childAccess(r.Context(), c, conv.ChildID); status != 0 {
			writeError(w, http.StatusForbidden, "not your conversation")
			return
		}
	}
	msgs, err := s.store.Messages(r.Context(), conv.ID, 200)
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"conversation": conv, "messages": msgs})
}

func (s *Server) handleLearnEvent(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in struct {
		ChildID, Kind, Subject, ItemID, Title string
		Completed                             bool
		Seconds                               int
	}
	if !decode(w, r, &in) {
		return
	}
	if in.Kind != "lesson" && in.Kind != "story" && in.Kind != "card" {
		writeError(w, http.StatusBadRequest, "kind must be lesson, story or card")
		return
	}
	ch := s.loadChild(w, r, c, in.ChildID)
	if ch == nil {
		return
	}
	e := &store.LearnEvent{ID: auth.NewID(), ChildID: ch.ID, Kind: in.Kind, Level: ch.Level, Subject: clean(in.Subject, 30),
		ItemID: clean(in.ItemID, 60), Title: clean(in.Title, 120), Completed: in.Completed, Seconds: min(max(in.Seconds, 0), 7200),
		At: time.Now().UTC()}
	if err := s.store.AddLearnEvent(r.Context(), e); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, e)
}

// ---------------------------------------------------------------- test papers and marks

// publicTest hides the answers from children and parents.
func publicTest(t *store.TestPaper, c *auth.Claims) *store.TestPaper {
	if c != nil && (c.Sub == t.CreatedBy || c.Role == store.RoleAdmin) {
		return t
	}
	cp := *t
	cp.Questions = make([]store.Question, len(t.Questions))
	for i, q := range t.Questions {
		q.Answer = ""
		cp.Questions[i] = q
	}
	return &cp
}

func (s *Server) handleListTests(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	q := r.URL.Query()
	level, subject, classID := q.Get("level"), q.Get("subject"), ""
	if id := q.Get("childId"); id != "" {
		ch := s.loadChild(w, r, c, id)
		if ch == nil {
			return
		}
		level, classID = ch.Level, ch.ClassID
	}
	if lvl, ok := prompt.FindLevel(level); ok {
		level = lvl.ID
	}
	tests, err := s.store.ListTests(r.Context(), level, subject, classID, 50)
	if err != nil {
		s.dbError(w, err)
		return
	}
	out := make([]*store.TestPaper, len(tests))
	for i := range tests {
		out[i] = publicTest(&tests[i], c)
	}
	writeJSON(w, http.StatusOK, out)
}

func (s *Server) handleGetTest(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	t, err := s.store.TestByID(r.Context(), r.PathValue("id"))
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, publicTest(t, c))
}

func (s *Server) handleCreateTest(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in store.TestPaper
	if !decode(w, r, &in) {
		return
	}
	lvl, ok := prompt.FindLevel(in.Level)
	if clean(in.Title, 80) == "" || !ok || len(in.Questions) == 0 || len(in.Questions) > 50 {
		writeError(w, http.StatusBadRequest, "a test needs a title, a level and 1 to 50 questions")
		return
	}
	if in.ClassID != "" {
		cl, err := s.store.ClassByID(r.Context(), in.ClassID)
		if err != nil || cl.TeacherID != c.Sub {
			writeError(w, http.StatusForbidden, "this is not your class")
			return
		}
	}
	t := &store.TestPaper{ID: auth.NewID(), Title: clean(in.Title, 80), Level: lvl.ID, Subject: clean(in.Subject, 30),
		CreatedBy: c.Sub, ClassID: in.ClassID, CreatedAt: time.Now().UTC()}
	for i, q := range in.Questions {
		if clean(q.Prompt, 300) == "" || len(q.Options) < 2 || len(q.Options) > 6 || q.Answer == "" {
			writeError(w, http.StatusBadRequest, "question "+strconv.Itoa(i+1)+" needs a prompt, 2 to 6 options and an answer")
			return
		}
		if q.Marks <= 0 {
			q.Marks = 1
		}
		q.ID = "q" + strconv.Itoa(i+1)
		t.Questions = append(t.Questions, q)
		t.TotalMarks += q.Marks
	}
	if err := s.store.CreateTest(r.Context(), t); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, t)
}

// handleGenerateTest builds a multiple-choice test from the Learn lessons of a class level and subject.
func (s *Server) handleGenerateTest(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in struct {
		Level, Subject, Title, ClassID string
		Count                          int
	}
	if !decode(w, r, &in) {
		return
	}
	lvl, ok := prompt.FindLevel(in.Level)
	if !ok || !s.lessons.HasSubject(in.Subject) {
		writeError(w, http.StatusBadRequest, "choose a level and a subject")
		return
	}
	if in.ClassID != "" {
		cl, err := s.store.ClassByID(r.Context(), in.ClassID)
		if err != nil || cl.TeacherID != c.Sub {
			writeError(w, http.StatusForbidden, "this is not your class")
			return
		}
	}
	count := min(max(in.Count, 3), 20)
	// Each question comes from one lesson card; wrong answers come from the same lesson when it has
	// enough cards (so options look alike), otherwise from the whole subject.
	type pair struct {
		prompt, emoji, answer string
		lesson                int
	}
	var pool []pair
	var all []string
	byLesson := map[int][]string{}
	for li, l := range s.lessons.Lessons[lvl.Name][in.Subject] {
		for _, card := range l.Items {
			if card.Label == "" || card.Front == "" || strings.Contains(card.Label, "answer:") || len([]rune(card.Label)) > 40 {
				continue
			}
			pool = append(pool, pair{card.Front, card.Emoji, card.Label, li})
			all = append(all, card.Label)
			byLesson[li] = append(byLesson[li], card.Label)
		}
	}
	if len(pool) < 4 {
		writeError(w, http.StatusBadRequest, "not enough lesson cards to make a test for this subject and level")
		return
	}
	rand.Shuffle(len(pool), func(i, j int) { pool[i], pool[j] = pool[j], pool[i] })
	title := clean(in.Title, 80)
	if title == "" {
		title = lvl.Name + " " + strings.ToUpper(in.Subject[:1]) + in.Subject[1:] + " test"
	}
	t := &store.TestPaper{ID: auth.NewID(), Title: title, Level: lvl.ID, Subject: in.Subject, CreatedBy: c.Sub,
		ClassID: in.ClassID, CreatedAt: time.Now().UTC()}
	for i := 0; i < len(pool) && len(t.Questions) < count; i++ {
		p := pool[i]
		opts := []string{p.answer}
		for _, src := range [][]string{byLesson[p.lesson], all} {
			for _, idx := range rand.Perm(len(src)) {
				if len(opts) == 4 {
					break
				}
				if l := src[idx]; !contains(opts, l) {
					opts = append(opts, l)
				}
			}
		}
		rand.Shuffle(len(opts), func(a, b int) { opts[a], opts[b] = opts[b], opts[a] })
		t.Questions = append(t.Questions, store.Question{ID: "q" + strconv.Itoa(len(t.Questions)+1),
			Prompt: "Which one goes with " + p.prompt + "?", Emoji: p.emoji, Options: opts, Answer: p.answer, Marks: 1})
	}
	t.TotalMarks = len(t.Questions)
	if err := s.store.CreateTest(r.Context(), t); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, t)
}

func contains(list []string, s string) bool {
	for _, x := range list {
		if x == s {
			return true
		}
	}
	return false
}

func (s *Server) handleSubmitAttempt(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	t, err := s.store.TestByID(r.Context(), r.PathValue("id"))
	if err != nil {
		s.dbError(w, err)
		return
	}
	var in struct {
		ChildID string            `json:"childId"`
		Answers map[string]string `json:"answers"`
	}
	if !decode(w, r, &in) {
		return
	}
	ch := s.loadChild(w, r, c, in.ChildID)
	if ch == nil {
		return
	}
	if t.ClassID != "" && t.ClassID != ch.ClassID {
		writeError(w, http.StatusForbidden, "this test is for another class")
		return
	}
	type result struct {
		ID      string `json:"id"`
		Correct bool   `json:"correct"`
		Answer  string `json:"answer"`
	}
	var results []result
	score := 0
	for _, q := range t.Questions {
		ok := in.Answers[q.ID] == q.Answer
		if ok {
			score += q.Marks
		}
		results = append(results, result{q.ID, ok, q.Answer})
	}
	a := &store.Attempt{ID: auth.NewID(), Kind: "online", TestID: t.ID, ExamName: t.Title, ChildID: ch.ID, ClassID: ch.ClassID,
		Level: t.Level, Subject: t.Subject, Answers: in.Answers, Score: score, Total: t.TotalMarks, EnteredBy: c.Sub, At: time.Now().UTC()}
	if err := s.store.AddAttempt(r.Context(), a); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, map[string]any{"attempt": a, "results": results})
}

func (s *Server) handleChildMarks(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	ch := s.loadChild(w, r, c, r.PathValue("id"))
	if ch == nil {
		return
	}
	marks, err := s.store.AttemptsByChild(r.Context(), ch.ID, 200)
	if err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusOK, marks)
}

// handleEnterMarks lets a teacher record marks from a paper or classroom exam.
func (s *Server) handleEnterMarks(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in struct {
		ChildID, ExamName, Subject string
		Score, Total               int
	}
	if !decode(w, r, &in) {
		return
	}
	ch := s.loadChild(w, r, c, in.ChildID)
	if ch == nil {
		return
	}
	if clean(in.ExamName, 80) == "" || in.Total <= 0 || in.Score < 0 || in.Score > in.Total {
		writeError(w, http.StatusBadRequest, "give an exam name and a score between 0 and the total")
		return
	}
	a := &store.Attempt{ID: auth.NewID(), Kind: "offline", ExamName: clean(in.ExamName, 80), ChildID: ch.ID, ClassID: ch.ClassID,
		Level: ch.Level, Subject: clean(in.Subject, 30), Score: in.Score, Total: in.Total, EnteredBy: c.Sub, At: time.Now().UTC()}
	if err := s.store.AddAttempt(r.Context(), a); err != nil {
		s.dbError(w, err)
		return
	}
	writeJSON(w, http.StatusCreated, a)
}

// handlePractice saves the score of a Class session where Mam taught a lesson and asked questions.
func (s *Server) handlePractice(w http.ResponseWriter, r *http.Request, c *auth.Claims) {
	var in struct {
		ChildID, Subject, LessonID, Title string
		Score, Total, Seconds             int
	}
	if !decode(w, r, &in) {
		return
	}
	ch := s.loadChild(w, r, c, in.ChildID)
	if ch == nil {
		return
	}
	if in.Total <= 0 || in.Total > 50 || in.Score < 0 || in.Score > in.Total || clean(in.Title, 80) == "" {
		writeError(w, http.StatusBadRequest, "give a lesson title and a score between 0 and the total")
		return
	}
	now := time.Now().UTC()
	a := &store.Attempt{ID: auth.NewID(), Kind: "practice", ExamName: "Class: " + clean(in.Title, 80), ChildID: ch.ID, ClassID: ch.ClassID,
		Level: ch.Level, Subject: clean(in.Subject, 30), Score: in.Score, Total: in.Total, EnteredBy: c.Sub, At: now}
	if err := s.store.AddAttempt(r.Context(), a); err != nil {
		s.dbError(w, err)
		return
	}
	_ = s.store.AddLearnEvent(r.Context(), &store.LearnEvent{ID: auth.NewID(), ChildID: ch.ID, Kind: "lesson", Level: ch.Level,
		Subject: a.Subject, ItemID: clean(in.LessonID, 60), Title: clean(in.Title, 120), Completed: true,
		Seconds: min(max(in.Seconds, 0), 7200), At: now})
	writeJSON(w, http.StatusCreated, a)
}
