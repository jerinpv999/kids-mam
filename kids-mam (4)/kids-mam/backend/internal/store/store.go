// Package store defines the data the app keeps: accounts, children, classes, chat history,
// learning history, test papers and marks. Two implementations exist:
//   - memory: in-process, for development and tests (data is lost on restart)
//   - mongo:  MongoDB (internal/store/mongostore, built with -tags mongo)
package store

import (
	"context"
	"errors"
	"time"
)

var (
	ErrNotFound  = errors.New("not found")
	ErrDuplicate = errors.New("already exists")
)

const (
	RoleParent  = "parent"
	RoleTeacher = "teacher"
	RoleAdmin   = "admin"
)

type User struct {
	ID        string    `json:"id" bson:"_id"`
	Name      string    `json:"name" bson:"name"`
	Email     string    `json:"email" bson:"email"`
	Role      string    `json:"role" bson:"role"`
	PassHash  string    `json:"-" bson:"passHash"`
	CreatedAt time.Time `json:"createdAt" bson:"createdAt"`
}

type Child struct {
	ID        string    `json:"id" bson:"_id"`
	OwnerID   string    `json:"ownerId" bson:"ownerId"` // parent account
	Name      string    `json:"name" bson:"name"`
	Level     string    `json:"level" bson:"level"`         // prekg | lkg | ukg
	ClassName string    `json:"className" bson:"className"` // e.g. "LKG A"
	ClassID   string    `json:"classId,omitempty" bson:"classId,omitempty"`
	CreatedAt time.Time `json:"createdAt" bson:"createdAt"`
}

type Class struct {
	ID        string    `json:"id" bson:"_id"`
	TeacherID string    `json:"teacherId" bson:"teacherId"`
	Name      string    `json:"name" bson:"name"`
	Level     string    `json:"level" bson:"level"`
	School    string    `json:"school" bson:"school"`
	JoinCode  string    `json:"joinCode" bson:"joinCode"`
	CreatedAt time.Time `json:"createdAt" bson:"createdAt"`
}

type Conversation struct {
	ID        string    `json:"id" bson:"_id"`
	UserID    string    `json:"userId" bson:"userId"`
	ChildID   string    `json:"childId,omitempty" bson:"childId,omitempty"`
	Persona   string    `json:"persona" bson:"persona"`
	Level     string    `json:"level" bson:"level"`
	Language  string    `json:"language,omitempty" bson:"language,omitempty"`
	Voice     bool      `json:"voice" bson:"voice"`
	Title     string    `json:"title" bson:"title"`
	Messages  int       `json:"messages" bson:"messages"`
	CreatedAt time.Time `json:"createdAt" bson:"createdAt"`
	UpdatedAt time.Time `json:"updatedAt" bson:"updatedAt"`
}

type ChatMessage struct {
	ID             string    `json:"id" bson:"_id"`
	ConversationID string    `json:"conversationId" bson:"conversationId"`
	Role           string    `json:"role" bson:"role"`
	Content        string    `json:"content" bson:"content"`
	Flagged        bool      `json:"flagged,omitempty" bson:"flagged,omitempty"` // answered by the child-safety guard
	At             time.Time `json:"at" bson:"at"`
}

type LearnEvent struct {
	ID        string    `json:"id" bson:"_id"`
	ChildID   string    `json:"childId" bson:"childId"`
	Kind      string    `json:"kind" bson:"kind"` // lesson | story | card
	Level     string    `json:"level" bson:"level"`
	Subject   string    `json:"subject" bson:"subject"`
	ItemID    string    `json:"itemId" bson:"itemId"`
	Title     string    `json:"title" bson:"title"`
	Completed bool      `json:"completed" bson:"completed"`
	Seconds   int       `json:"seconds" bson:"seconds"`
	At        time.Time `json:"at" bson:"at"`
}

type Question struct {
	ID      string   `json:"id" bson:"id"`
	Prompt  string   `json:"prompt" bson:"prompt"`
	Emoji   string   `json:"emoji,omitempty" bson:"emoji,omitempty"`
	Options []string `json:"options" bson:"options"`
	Answer  string   `json:"answer,omitempty" bson:"answer"`
	Marks   int      `json:"marks" bson:"marks"`
}

type TestPaper struct {
	ID         string     `json:"id" bson:"_id"`
	Title      string     `json:"title" bson:"title"`
	Level      string     `json:"level" bson:"level"`
	Subject    string     `json:"subject" bson:"subject"`
	CreatedBy  string     `json:"createdBy" bson:"createdBy"`
	ClassID    string     `json:"classId,omitempty" bson:"classId,omitempty"` // empty = open to everyone at that level
	Questions  []Question `json:"questions" bson:"questions"`
	TotalMarks int        `json:"totalMarks" bson:"totalMarks"`
	CreatedAt  time.Time  `json:"createdAt" bson:"createdAt"`
}

// Attempt is one mark record: an online test the child took, or an offline exam mark a teacher entered.
type Attempt struct {
	ID        string            `json:"id" bson:"_id"`
	Kind      string            `json:"kind" bson:"kind"` // online | offline
	TestID    string            `json:"testId,omitempty" bson:"testId,omitempty"`
	ExamName  string            `json:"examName" bson:"examName"`
	ChildID   string            `json:"childId" bson:"childId"`
	ClassID   string            `json:"classId,omitempty" bson:"classId,omitempty"`
	Level     string            `json:"level" bson:"level"`
	Subject   string            `json:"subject" bson:"subject"`
	Answers   map[string]string `json:"answers,omitempty" bson:"answers,omitempty"`
	Score     int               `json:"score" bson:"score"`
	Total     int               `json:"total" bson:"total"`
	EnteredBy string            `json:"enteredBy" bson:"enteredBy"`
	At        time.Time         `json:"at" bson:"at"`
}

// Store is implemented by MemoryStore and the MongoDB store.
type Store interface {
	Ping(ctx context.Context) error
	Close(ctx context.Context) error

	CreateUser(ctx context.Context, u *User) error // ErrDuplicate if the email is taken
	UserByEmail(ctx context.Context, email string) (*User, error)
	UserByID(ctx context.Context, id string) (*User, error)

	CreateChild(ctx context.Context, c *Child) error
	UpdateChild(ctx context.Context, c *Child) error
	ChildByID(ctx context.Context, id string) (*Child, error)
	ChildrenByOwner(ctx context.Context, ownerID string) ([]Child, error)
	ChildrenByClass(ctx context.Context, classID string) ([]Child, error)

	CreateClass(ctx context.Context, c *Class) error // ErrDuplicate if the join code is taken
	ClassByID(ctx context.Context, id string) (*Class, error)
	ClassByJoinCode(ctx context.Context, code string) (*Class, error)
	ClassesByTeacher(ctx context.Context, teacherID string) ([]Class, error)

	CreateConversation(ctx context.Context, c *Conversation) error
	ConversationByID(ctx context.Context, id string) (*Conversation, error)
	AppendMessages(ctx context.Context, conversationID string, msgs []ChatMessage) error
	ConversationsByChild(ctx context.Context, childID string, limit int) ([]Conversation, error)
	ConversationsByUser(ctx context.Context, userID string, limit int) ([]Conversation, error)
	Messages(ctx context.Context, conversationID string, limit int) ([]ChatMessage, error)

	AddLearnEvent(ctx context.Context, e *LearnEvent) error
	LearnEventsByChild(ctx context.Context, childID string, limit int) ([]LearnEvent, error)

	CreateTest(ctx context.Context, t *TestPaper) error
	TestByID(ctx context.Context, id string) (*TestPaper, error)
	ListTests(ctx context.Context, level, subject, classID string, limit int) ([]TestPaper, error)

	AddAttempt(ctx context.Context, a *Attempt) error
	AttemptsByChild(ctx context.Context, childID string, limit int) ([]Attempt, error)
	AttemptsByClass(ctx context.Context, classID string, limit int) ([]Attempt, error)
}

// Open creates a store by name. "mongo" is available when the binary is built with -tags mongo.
func Open(ctx context.Context, kind, uri, db string) (Store, error) {
	switch kind {
	case "", "memory":
		return NewMemory(), nil
	default:
		f, ok := drivers[kind]
		if !ok {
			return nil, errors.New("store " + kind + " is not built into this binary (build with -tags " + kind + ")")
		}
		return f(ctx, uri, db)
	}
}

type factory func(ctx context.Context, uri, db string) (Store, error)

var drivers = map[string]factory{}

// Register is called by optional store packages (such as mongostore) from init().
func Register(name string, f func(ctx context.Context, uri, db string) (Store, error)) {
	drivers[name] = f
}
