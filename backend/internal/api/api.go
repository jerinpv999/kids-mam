// Package api holds the HTTP handlers for the Kids Mam backend.
package api

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"strings"
	"time"
	"unicode/utf8"

	"kids-mam/backend/internal/auth"
	"kids-mam/backend/internal/config"
	"kids-mam/backend/internal/guard"
	"kids-mam/backend/internal/lessons"
	"kids-mam/backend/internal/llm"
	"kids-mam/backend/internal/prompt"
	"kids-mam/backend/internal/store"
	"kids-mam/backend/internal/stories"
	"kids-mam/backend/internal/syllabus"
)

// LLM is what the handlers need from the model service (mocked in tests).
type LLM interface {
	Complete(ctx context.Context, msgs []llm.Message, opts llm.Options) (string, error)
	Stream(ctx context.Context, msgs []llm.Message, opts llm.Options, onDelta func(string) error) error
	Health(ctx context.Context) error
}

// Content is the learning material embedded in the binary.
type Content struct {
	Syllabus *syllabus.Store
	Lessons  *lessons.Store
	Stories  stories.Store
}

type Server struct {
	cfg      config.Config
	llm      LLM
	syllabus *syllabus.Store
	lessons  *lessons.Store
	stories  stories.Store
	store    store.Store
	signer   *auth.Signer
	log      *slog.Logger
	limiter  *rateLimiter
	authLim  *rateLimiter
}

func NewServer(cfg config.Config, model LLM, c Content, st store.Store, signer *auth.Signer, log *slog.Logger) *Server {
	return &Server{cfg: cfg, llm: model, syllabus: c.Syllabus, lessons: c.Lessons, stories: c.Stories, store: st, signer: signer,
		log: log, limiter: newRateLimiter(cfg.RateLimitPerMin, time.Minute), authLim: newRateLimiter(20, time.Minute)}
}

const (
	maxBodyBytes   = 64 << 10
	maxMessageLen  = 2000
	maxMessagesReq = 40
)

func (s *Server) Routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /api/health/live", func(w http.ResponseWriter, _ *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("GET /api/health", s.handleHealth)
	mux.HandleFunc("GET /api/levels", s.handleLevels)
	mux.HandleFunc("GET /api/syllabus", s.handleSyllabus)
	mux.HandleFunc("GET /api/subjects", s.handleSubjects)
	mux.HandleFunc("GET /api/lessons", s.handleLessons)
	mux.HandleFunc("GET /api/stories", s.handleStories)
	mux.HandleFunc("GET /api/stories/{id}", s.handleStory)
	mux.Handle("POST /api/chat", s.limiter.middleware(http.HandlerFunc(s.handleChat)))

	// accounts (sign-in attempts are rate limited separately)
	mux.Handle("POST /api/auth/register", s.authLim.middleware(http.HandlerFunc(s.handleRegister)))
	mux.Handle("POST /api/auth/login", s.authLim.middleware(http.HandlerFunc(s.handleLogin)))
	mux.HandleFunc("GET /api/auth/me", requireUser(s.handleMe))

	// children and classes
	mux.HandleFunc("GET /api/children", requireUser(s.handleListChildren))
	mux.HandleFunc("POST /api/children", requireUser(s.handleCreateChild))
	mux.HandleFunc("PATCH /api/children/{id}", requireUser(s.handleUpdateChild))
	mux.HandleFunc("POST /api/children/{id}/join", requireUser(s.handleJoinClass))
	mux.HandleFunc("GET /api/children/{id}/history", requireUser(s.handleChildHistory))
	mux.HandleFunc("GET /api/children/{id}/marks", requireUser(s.handleChildMarks))
	mux.HandleFunc("GET /api/classes", requireTeacher(s.handleListClasses))
	mux.HandleFunc("POST /api/classes", requireTeacher(s.handleCreateClass))
	mux.HandleFunc("GET /api/classes/{id}/students", requireTeacher(s.handleClassStudents))
	mux.HandleFunc("GET /api/classes/{id}/marks", requireTeacher(s.handleClassMarks))

	// history, tests and marks
	mux.HandleFunc("GET /api/conversations/{id}/messages", requireUser(s.handleConversationMessages))
	mux.HandleFunc("POST /api/learn", requireUser(s.handleLearnEvent))
	mux.HandleFunc("GET /api/tests", requireUser(s.handleListTests))
	mux.HandleFunc("POST /api/tests", requireTeacher(s.handleCreateTest))
	mux.HandleFunc("POST /api/tests/generate", requireUser(s.handleGenerateTest))
	mux.HandleFunc("GET /api/tests/{id}", requireUser(s.handleGetTest))
	mux.HandleFunc("POST /api/tests/{id}/attempts", requireUser(s.handleSubmitAttempt))
	mux.HandleFunc("POST /api/marks", requireTeacher(s.handleEnterMarks))
	mux.HandleFunc("POST /api/practice", requireUser(s.handlePractice))

	return chain(mux, recoverer(s.log), logger(s.log), cors(s.cfg.AllowedOrigins), s.authenticate)
}

func (s *Server) handleHealth(w http.ResponseWriter, r *http.Request) {
	ctx, cancel := context.WithTimeout(r.Context(), 3*time.Second)
	defer cancel()
	llmStatus := "ok"
	if err := s.llm.Health(ctx); err != nil {
		llmStatus = "unavailable" // model still downloading/loading, or llm container down
	}
	dbStatus := "ok"
	if err := s.store.Ping(ctx); err != nil {
		dbStatus = "unavailable"
	}
	writeJSON(w, http.StatusOK, map[string]string{"status": "ok", "llm": llmStatus, "db": dbStatus, "model": s.cfg.LLMModel})
}

func (s *Server) handleLevels(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, prompt.Levels)
}

func (s *Server) handleSyllabus(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query().Get("level")
	if q == "" {
		writeJSON(w, http.StatusOK, s.syllabus)
		return
	}
	lvl, ok := prompt.FindLevel(q)
	if !ok {
		writeError(w, http.StatusBadRequest, "unknown level; use prekg, lkg or ukg")
		return
	}
	data, ok := s.syllabus.Level(lvl.Name)
	if !ok {
		writeError(w, http.StatusNotFound, "no syllabus for level")
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"level": lvl, "syllabus": data})
}

func (s *Server) handleSubjects(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, s.lessons.Subjects)
}

// GET /api/lessons?level=lkg[&subject=malayalam]
func (s *Server) handleLessons(w http.ResponseWriter, r *http.Request) {
	lvl, ok := prompt.FindLevel(r.URL.Query().Get("level"))
	if !ok {
		writeError(w, http.StatusBadRequest, "level must be prekg, lkg or ukg")
		return
	}
	bySubject := s.lessons.Lessons[lvl.Name]
	if subj := r.URL.Query().Get("subject"); subj != "" {
		if !s.lessons.HasSubject(subj) {
			writeError(w, http.StatusBadRequest, "unknown subject")
			return
		}
		list := bySubject[subj]
		if list == nil {
			list = []lessons.Lesson{}
		}
		writeJSON(w, http.StatusOK, map[string]any{"level": lvl, "subject": subj, "lessons": list})
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"level": lvl, "subjects": s.lessons.Subjects, "lessons": bySubject})
}

// GET /api/stories?level=ukg  (no level = all levels)
func (s *Server) handleStories(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query().Get("level")
	if q == "" {
		writeJSON(w, http.StatusOK, s.stories)
		return
	}
	lvl, ok := prompt.FindLevel(q)
	if !ok {
		writeError(w, http.StatusBadRequest, "level must be prekg, lkg or ukg")
		return
	}
	list := s.stories[lvl.Name]
	if list == nil {
		list = []stories.Story{}
	}
	writeJSON(w, http.StatusOK, map[string]any{"level": lvl, "stories": list})
}

func (s *Server) handleStory(w http.ResponseWriter, r *http.Request) {
	st, level, ok := s.stories.Find(r.PathValue("id"))
	if !ok {
		writeError(w, http.StatusNotFound, "story not found")
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{"level": level, "story": st})
}

type chatRequest struct {
	Level    string        `json:"level"`
	Persona  string        `json:"persona"`
	Messages []llm.Message `json:"messages"`
	Stream   bool          `json:"stream"`
	Language string        `json:"language"` // optional: en, hi, ml
	Voice    bool          `json:"voice"`    // true when replies are spoken aloud
	Speaker  string        `json:"speaker"`  // who speaks when voice is on: "mithu" (default) or "mam" (Class)
	// Optional, kid mode: keep the chat on one subject (english, hindi, malayalam, maths, evs, activity, stories)
	// and, inside Class, on one lesson.
	Subject string `json:"subject"`
	Topic   string `json:"topic"`
	// Optional, signed-in users only: save this chat in the child's history.
	ChildID        string `json:"childId"`
	ConversationID string `json:"conversationId"`
}

var errUnsafe = errors.New("unsafe output")

func (s *Server) handleChat(w http.ResponseWriter, r *http.Request) {
	r.Body = http.MaxBytesReader(w, r.Body, maxBodyBytes)
	var req chatRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeError(w, http.StatusBadRequest, "invalid JSON body")
		return
	}
	msgs, status, msg := s.buildMessages(req)
	if status != 0 {
		writeError(w, status, msg)
		return
	}
	child := req.Persona == "" || req.Persona == prompt.PersonaChild
	question := req.Messages[len(req.Messages)-1].Content

	// Signed-in users get their chat saved (chat history). Guests are not stored.
	conv, status, msg := s.prepareConversation(r, req)
	if status != 0 {
		writeError(w, status, msg)
		return
	}
	convID := ""
	if conv != nil {
		convID = conv.ID
	}

	// Kid mode: check the question first. Unsafe or grown-up topics never reach the model.
	if child {
		if v := guard.CheckInput(question); v != guard.Allow {
			s.log.Warn("kid question redirected", "verdict", v)
			reply := guard.Reply(v, req.Language)
			s.saveTurn(conv, question, reply, true)
			s.cannedReply(w, req.Stream, reply, convID)
			return
		}
	}
	opts := llm.Options{}
	if child {
		opts.MaxTokens = s.cfg.ChildMaxTokens
		if req.Voice {
			opts.MaxTokens = s.cfg.VoiceMaxTokens
		}
	}

	ctx, cancel := context.WithTimeout(r.Context(), s.cfg.LLMTimeout)
	defer cancel()

	if !req.Stream {
		reply, err := s.llm.Complete(ctx, msgs, opts)
		if err != nil {
			s.log.Error("llm complete", "err", err)
			writeError(w, http.StatusBadGateway, "the AI model is not ready yet, please try again shortly")
			return
		}
		flagged := false
		if child && guard.CheckOutput(reply) {
			s.log.Warn("kid answer replaced by guard")
			reply, flagged = guard.Reply(guard.Redirect, req.Language), true
		}
		s.saveTurn(conv, question, reply, flagged)
		writeJSON(w, http.StatusOK, map[string]string{"reply": reply, "conversationId": convID})
		return
	}

	send, ok := startSSE(w)
	if !ok {
		writeError(w, http.StatusInternalServerError, "streaming unsupported")
		return
	}

	if convID != "" {
		_ = send("meta", map[string]string{"conversationId": convID})
	}

	// Kid mode streams whole sentences only after checking them, so nothing unsuitable is shown or spoken.
	var accepted, pending, full string
	emit := func(text string) error { full += text; return send("", map[string]string{"delta": text}) }
	onDelta := func(d string) error {
		if !child {
			return emit(d)
		}
		pending += d
		cut := lastSentenceEnd(pending)
		if cut < 0 && len(pending) < 300 {
			return nil
		}
		if cut < 0 {
			cut = len(pending)
		}
		chunk := pending[:cut]
		pending = pending[cut:]
		if guard.CheckOutput(accepted + chunk) {
			return errUnsafe
		}
		accepted += chunk
		return emit(chunk)
	}

	err := s.llm.Stream(ctx, msgs, opts, onDelta)
	if err == nil && child && pending != "" {
		if guard.CheckOutput(accepted + pending) {
			err = errUnsafe
		} else {
			err = emit(pending)
		}
	}
	switch {
	case errors.Is(err, errUnsafe):
		s.log.Warn("kid answer replaced by guard")
		safe := guard.Reply(guard.Redirect, req.Language)
		s.saveTurn(conv, question, safe, true)
		_ = send("replace", map[string]string{"text": safe})
	case err != nil && !errors.Is(err, context.Canceled):
		s.log.Error("llm stream", "err", err)
		_ = send("error", map[string]string{"error": "the AI model is not ready yet, please try again shortly"})
	default:
		if strings.TrimSpace(full) != "" {
			s.saveTurn(conv, question, full, false)
		}
	}
	_ = send("", nil)
}

// prepareConversation finds or creates the saved conversation for a signed-in user.
func (s *Server) prepareConversation(r *http.Request, req chatRequest) (*store.Conversation, int, string) {
	c := claimsFrom(r)
	if c == nil {
		if req.ChildID != "" || req.ConversationID != "" {
			return nil, http.StatusUnauthorized, "please sign in to save chats"
		}
		return nil, 0, ""
	}
	ctx := r.Context()
	if req.ConversationID != "" {
		conv, err := s.store.ConversationByID(ctx, req.ConversationID)
		if err != nil {
			return nil, http.StatusNotFound, "conversation not found"
		}
		if conv.UserID != c.Sub {
			return nil, http.StatusForbidden, "not your conversation"
		}
		return conv, 0, ""
	}
	lvl, _ := prompt.FindLevel(req.Level)
	persona := req.Persona
	if persona == "" {
		persona = prompt.PersonaChild
	}
	now := time.Now().UTC()
	conv := &store.Conversation{ID: auth.NewID(), UserID: c.Sub, Persona: persona, Level: lvl.ID, Language: req.Language,
		Voice: req.Voice, Title: clean(req.Messages[len(req.Messages)-1].Content, 60), CreatedAt: now, UpdatedAt: now}
	if req.ChildID != "" {
		if _, status := s.childAccess(ctx, c, req.ChildID); status != 0 {
			return nil, status, "this is not your child"
		}
		conv.ChildID = req.ChildID
	}
	if err := s.store.CreateConversation(ctx, conv); err != nil {
		s.log.Error("create conversation", "err", err)
		return nil, http.StatusInternalServerError, "database error, please try again"
	}
	return conv, 0, ""
}

// saveTurn stores the question and answer. It uses its own timeout so a closed browser tab
// does not lose the history.
func (s *Server) saveTurn(conv *store.Conversation, question, answer string, flagged bool) {
	if conv == nil {
		return
	}
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	now := time.Now().UTC()
	err := s.store.AppendMessages(ctx, conv.ID, []store.ChatMessage{
		{ID: auth.NewID(), ConversationID: conv.ID, Role: "user", Content: question, At: now},
		{ID: auth.NewID(), ConversationID: conv.ID, Role: "assistant", Content: answer, Flagged: flagged, At: now.Add(time.Millisecond)},
	})
	if err != nil {
		s.log.Error("save chat", "err", err)
	}
}

// startSSE sets streaming headers and returns a function that writes one event.
// send("", nil) writes the final [DONE] marker.
func startSSE(w http.ResponseWriter) (func(event string, v any) error, bool) {
	flusher, ok := w.(http.Flusher)
	if !ok {
		return nil, false
	}
	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Connection", "keep-alive")
	w.Header().Set("X-Accel-Buffering", "no") // tell nginx not to buffer
	w.WriteHeader(http.StatusOK)
	return func(event string, v any) error {
		var b []byte
		if v == nil {
			b = []byte("[DONE]")
		} else {
			b, _ = json.Marshal(v)
		}
		if event != "" {
			if _, err := w.Write([]byte("event: " + event + "\n")); err != nil {
				return err
			}
		}
		if _, err := w.Write(append(append([]byte("data: "), b...), '\n', '\n')); err != nil {
			return err
		}
		flusher.Flush()
		return nil
	}, true
}

// cannedReply answers without the model (used by the kid-mode guard).
func (s *Server) cannedReply(w http.ResponseWriter, stream bool, text, convID string) {
	if !stream {
		writeJSON(w, http.StatusOK, map[string]string{"reply": text, "conversationId": convID})
		return
	}
	send, ok := startSSE(w)
	if !ok {
		writeJSON(w, http.StatusOK, map[string]string{"reply": text, "conversationId": convID})
		return
	}
	if convID != "" {
		_ = send("meta", map[string]string{"conversationId": convID})
	}
	_ = send("", map[string]string{"delta": text})
	_ = send("", nil)
}

// lastSentenceEnd returns the byte index just after the last sentence end (. ! ? । or newline), or -1.
func lastSentenceEnd(s string) int {
	end := -1
	for i, r := range s {
		switch r {
		case '.', '!', '?', '\n', '।':
			end = i + utf8.RuneLen(r)
		}
	}
	return end
}

// buildMessages validates the request and puts the server-side system prompt first.
// Clients cannot send their own system message, so they cannot override the safety prompt.
func (s *Server) buildMessages(req chatRequest) ([]llm.Message, int, string) {
	lvl, ok := prompt.FindLevel(req.Level)
	if !ok {
		return nil, http.StatusBadRequest, "level must be prekg, lkg or ukg"
	}
	persona := req.Persona
	if persona == "" {
		persona = prompt.PersonaChild
	}
	if !prompt.ValidPersona(persona) {
		return nil, http.StatusBadRequest, "persona must be child or teacher"
	}
	if _, ok := prompt.Languages[req.Language]; req.Language != "" && !ok {
		return nil, http.StatusBadRequest, "language must be en, hi or ml"
	}
	if len(req.Messages) == 0 || len(req.Messages) > maxMessagesReq {
		return nil, http.StatusBadRequest, "messages must have 1 to 40 items"
	}
	for _, m := range req.Messages {
		if m.Role != "user" && m.Role != "assistant" {
			return nil, http.StatusBadRequest, "message role must be user or assistant"
		}
		if strings.TrimSpace(m.Content) == "" || utf8.RuneCountInString(m.Content) > maxMessageLen {
			return nil, http.StatusBadRequest, "each message must be 1 to 2000 characters"
		}
	}
	if req.Messages[len(req.Messages)-1].Role != "user" {
		return nil, http.StatusBadRequest, "last message must be from the user"
	}
	history := req.Messages
	if s.cfg.MaxHistory > 0 && len(history) > s.cfg.MaxHistory {
		history = history[len(history)-s.cfg.MaxHistory:]
	}
	out := make([]llm.Message, 0, len(history)+1)
	sys := prompt.System(lvl, persona)
	if persona == prompt.PersonaChild && req.Subject != "" {
		name, ok := s.subjectName(req.Subject)
		if !ok {
			return nil, http.StatusBadRequest, "unknown subject"
		}
		sys += prompt.SubjectExtras(name, clean(req.Topic, 80))
	}
	if req.Speaker != "" && req.Speaker != "mithu" && req.Speaker != "mam" {
		return nil, http.StatusBadRequest, "speaker must be mithu or mam"
	}
	out = append(out, llm.Message{Role: "system", Content: sys + prompt.VoiceExtras(req.Language, req.Voice, req.Speaker)})
	out = append(out, history...)
	return out, 0, ""
}

// subjectName maps a subject id to the name used in prompts ("stories" is the Stories section).
func (s *Server) subjectName(id string) (string, bool) {
	if id == "stories" {
		return "Stories", true
	}
	for _, sub := range s.lessons.Subjects {
		if sub.ID == id {
			return sub.Name, true
		}
	}
	return "", false
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func writeError(w http.ResponseWriter, status int, msg string) {
	writeJSON(w, status, map[string]string{"error": msg})
}
