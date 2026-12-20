package store

import (
	"context"
	"sort"
	"strings"
	"sync"
)

// MemoryStore keeps everything in maps. Good for development and tests; not shared between replicas.
type MemoryStore struct {
	mu       sync.RWMutex
	users    map[string]User
	children map[string]Child
	classes  map[string]Class
	convs    map[string]Conversation
	msgs     map[string][]ChatMessage
	learn    []LearnEvent
	tests    map[string]TestPaper
	attempts []Attempt
}

func NewMemory() *MemoryStore {
	return &MemoryStore{users: map[string]User{}, children: map[string]Child{}, classes: map[string]Class{},
		convs: map[string]Conversation{}, msgs: map[string][]ChatMessage{}, tests: map[string]TestPaper{}}
}

func (m *MemoryStore) Ping(context.Context) error  { return nil }
func (m *MemoryStore) Close(context.Context) error { return nil }

func (m *MemoryStore) CreateUser(_ context.Context, u *User) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, x := range m.users {
		if strings.EqualFold(x.Email, u.Email) {
			return ErrDuplicate
		}
	}
	m.users[u.ID] = *u
	return nil
}

func (m *MemoryStore) UserByEmail(_ context.Context, email string) (*User, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	for _, u := range m.users {
		if strings.EqualFold(u.Email, email) {
			return &u, nil
		}
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) UserByID(_ context.Context, id string) (*User, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	if u, ok := m.users[id]; ok {
		return &u, nil
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) CreateChild(_ context.Context, c *Child) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.children[c.ID] = *c
	return nil
}

func (m *MemoryStore) UpdateChild(_ context.Context, c *Child) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	if _, ok := m.children[c.ID]; !ok {
		return ErrNotFound
	}
	m.children[c.ID] = *c
	return nil
}

func (m *MemoryStore) ChildByID(_ context.Context, id string) (*Child, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	if c, ok := m.children[id]; ok {
		return &c, nil
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) ChildrenByOwner(_ context.Context, ownerID string) ([]Child, error) {
	return m.filterChildren(func(c Child) bool { return c.OwnerID == ownerID }), nil
}

func (m *MemoryStore) ChildrenByClass(_ context.Context, classID string) ([]Child, error) {
	return m.filterChildren(func(c Child) bool { return c.ClassID == classID }), nil
}

func (m *MemoryStore) filterChildren(keep func(Child) bool) []Child {
	m.mu.RLock()
	defer m.mu.RUnlock()
	out := []Child{}
	for _, c := range m.children {
		if keep(c) {
			out = append(out, c)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Name < out[j].Name })
	return out
}

func (m *MemoryStore) CreateClass(_ context.Context, c *Class) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, x := range m.classes {
		if x.JoinCode == c.JoinCode {
			return ErrDuplicate
		}
	}
	m.classes[c.ID] = *c
	return nil
}

func (m *MemoryStore) ClassByID(_ context.Context, id string) (*Class, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	if c, ok := m.classes[id]; ok {
		return &c, nil
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) ClassByJoinCode(_ context.Context, code string) (*Class, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	for _, c := range m.classes {
		if strings.EqualFold(c.JoinCode, code) {
			return &c, nil
		}
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) ClassesByTeacher(_ context.Context, teacherID string) ([]Class, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	out := []Class{}
	for _, c := range m.classes {
		if c.TeacherID == teacherID {
			out = append(out, c)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Name < out[j].Name })
	return out, nil
}

func (m *MemoryStore) CreateConversation(_ context.Context, c *Conversation) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.convs[c.ID] = *c
	return nil
}

func (m *MemoryStore) ConversationByID(_ context.Context, id string) (*Conversation, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	if c, ok := m.convs[id]; ok {
		return &c, nil
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) AppendMessages(_ context.Context, id string, msgs []ChatMessage) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	c, ok := m.convs[id]
	if !ok {
		return ErrNotFound
	}
	m.msgs[id] = append(m.msgs[id], msgs...)
	c.Messages += len(msgs)
	if len(msgs) > 0 {
		c.UpdatedAt = msgs[len(msgs)-1].At
	}
	m.convs[id] = c
	return nil
}

func (m *MemoryStore) ConversationsByChild(_ context.Context, childID string, limit int) ([]Conversation, error) {
	return m.filterConvs(func(c Conversation) bool { return c.ChildID == childID }, limit), nil
}

func (m *MemoryStore) ConversationsByUser(_ context.Context, userID string, limit int) ([]Conversation, error) {
	return m.filterConvs(func(c Conversation) bool { return c.UserID == userID }, limit), nil
}

func (m *MemoryStore) filterConvs(keep func(Conversation) bool, limit int) []Conversation {
	m.mu.RLock()
	defer m.mu.RUnlock()
	out := []Conversation{}
	for _, c := range m.convs {
		if keep(c) {
			out = append(out, c)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].UpdatedAt.After(out[j].UpdatedAt) })
	return clip(out, limit)
}

func (m *MemoryStore) Messages(_ context.Context, id string, limit int) ([]ChatMessage, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	all := m.msgs[id]
	if limit > 0 && len(all) > limit {
		all = all[len(all)-limit:]
	}
	return append([]ChatMessage{}, all...), nil
}

func (m *MemoryStore) AddLearnEvent(_ context.Context, e *LearnEvent) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.learn = append(m.learn, *e)
	return nil
}

func (m *MemoryStore) LearnEventsByChild(_ context.Context, childID string, limit int) ([]LearnEvent, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	out := []LearnEvent{}
	for i := len(m.learn) - 1; i >= 0; i-- {
		if m.learn[i].ChildID == childID {
			out = append(out, m.learn[i])
		}
	}
	return clip(out, limit), nil
}

func (m *MemoryStore) CreateTest(_ context.Context, t *TestPaper) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.tests[t.ID] = *t
	return nil
}

func (m *MemoryStore) TestByID(_ context.Context, id string) (*TestPaper, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	if t, ok := m.tests[id]; ok {
		return &t, nil
	}
	return nil, ErrNotFound
}

func (m *MemoryStore) ListTests(_ context.Context, level, subject, classID string, limit int) ([]TestPaper, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	out := []TestPaper{}
	for _, t := range m.tests {
		if (level == "" || t.Level == level) && (subject == "" || t.Subject == subject) && (t.ClassID == "" || t.ClassID == classID) {
			out = append(out, t)
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].CreatedAt.After(out[j].CreatedAt) })
	return clip(out, limit), nil
}

func (m *MemoryStore) AddAttempt(_ context.Context, a *Attempt) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.attempts = append(m.attempts, *a)
	return nil
}

func (m *MemoryStore) AttemptsByChild(_ context.Context, childID string, limit int) ([]Attempt, error) {
	return m.filterAttempts(func(a Attempt) bool { return a.ChildID == childID }, limit), nil
}

func (m *MemoryStore) AttemptsByClass(_ context.Context, classID string, limit int) ([]Attempt, error) {
	return m.filterAttempts(func(a Attempt) bool { return a.ClassID == classID }, limit), nil
}

func (m *MemoryStore) filterAttempts(keep func(Attempt) bool, limit int) []Attempt {
	m.mu.RLock()
	defer m.mu.RUnlock()
	out := []Attempt{}
	for i := len(m.attempts) - 1; i >= 0; i-- {
		if keep(m.attempts[i]) {
			out = append(out, m.attempts[i])
		}
	}
	return clip(out, limit)
}

func clip[T any](s []T, limit int) []T {
	if limit > 0 && len(s) > limit {
		return s[:limit]
	}
	return s
}
