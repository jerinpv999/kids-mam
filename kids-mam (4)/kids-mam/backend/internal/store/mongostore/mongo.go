//go:build mongo

package mongostore

import (
	"context"
	"errors"
	"strings"
	"time"

	"go.mongodb.org/mongo-driver/v2/bson"
	"go.mongodb.org/mongo-driver/v2/mongo"
	"go.mongodb.org/mongo-driver/v2/mongo/options"

	"kids-mam/backend/internal/store"
)

func init() { store.Register("mongo", Open) }

type Mongo struct {
	client *mongo.Client
	db     *mongo.Database
}

// Open connects, pings and makes sure the indexes exist. Safe to call from many replicas at once.
func Open(ctx context.Context, uri, dbName string) (store.Store, error) {
	opts := options.Client().ApplyURI(uri).
		SetMaxPoolSize(100).
		SetMinPoolSize(2).
		SetServerSelectionTimeout(10 * time.Second).
		SetRetryWrites(true)
	client, err := mongo.Connect(opts)
	if err != nil {
		return nil, err
	}
	pctx, cancel := context.WithTimeout(ctx, 15*time.Second)
	defer cancel()
	if err := client.Ping(pctx, nil); err != nil {
		return nil, err
	}
	m := &Mongo{client: client, db: client.Database(dbName)}
	if err := m.ensureIndexes(ctx); err != nil {
		return nil, err
	}
	return m, nil
}

func (m *Mongo) ensureIndexes(ctx context.Context) error {
	idx := map[string][]mongo.IndexModel{
		"users":         {{Keys: bson.D{{Key: "email", Value: 1}}, Options: options.Index().SetUnique(true)}},
		"children":      {{Keys: bson.D{{Key: "ownerId", Value: 1}}}, {Keys: bson.D{{Key: "classId", Value: 1}}}},
		"classes":       {{Keys: bson.D{{Key: "teacherId", Value: 1}}}, {Keys: bson.D{{Key: "joinCode", Value: 1}}, Options: options.Index().SetUnique(true)}},
		"conversations": {{Keys: bson.D{{Key: "childId", Value: 1}, {Key: "updatedAt", Value: -1}}}, {Keys: bson.D{{Key: "userId", Value: 1}, {Key: "updatedAt", Value: -1}}}},
		"messages":      {{Keys: bson.D{{Key: "conversationId", Value: 1}, {Key: "at", Value: 1}}}},
		"learn_events":  {{Keys: bson.D{{Key: "childId", Value: 1}, {Key: "at", Value: -1}}}},
		"tests":         {{Keys: bson.D{{Key: "level", Value: 1}, {Key: "subject", Value: 1}, {Key: "createdAt", Value: -1}}}},
		"attempts":      {{Keys: bson.D{{Key: "childId", Value: 1}, {Key: "at", Value: -1}}}, {Keys: bson.D{{Key: "classId", Value: 1}, {Key: "at", Value: -1}}}},
	}
	for coll, models := range idx {
		if _, err := m.db.Collection(coll).Indexes().CreateMany(ctx, models); err != nil {
			return err
		}
	}
	return nil
}

func (m *Mongo) Ping(ctx context.Context) error  { return m.client.Ping(ctx, nil) }
func (m *Mongo) Close(ctx context.Context) error { return m.client.Disconnect(ctx) }

func (m *Mongo) c(name string) *mongo.Collection { return m.db.Collection(name) }

func insert(ctx context.Context, c *mongo.Collection, doc any) error {
	_, err := c.InsertOne(ctx, doc)
	if mongo.IsDuplicateKeyError(err) {
		return store.ErrDuplicate
	}
	return err
}

func findOne[T any](ctx context.Context, c *mongo.Collection, filter any) (*T, error) {
	var out T
	err := c.FindOne(ctx, filter).Decode(&out)
	if errors.Is(err, mongo.ErrNoDocuments) {
		return nil, store.ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	return &out, nil
}

func findMany[T any](ctx context.Context, c *mongo.Collection, filter any, sort bson.D, limit int) ([]T, error) {
	opts := options.Find()
	if len(sort) > 0 {
		opts.SetSort(sort)
	}
	if limit > 0 {
		opts.SetLimit(int64(limit))
	}
	cur, err := c.Find(ctx, filter, opts)
	if err != nil {
		return nil, err
	}
	out := []T{}
	if err := cur.All(ctx, &out); err != nil {
		return nil, err
	}
	return out, nil
}

// ---- users
func (m *Mongo) CreateUser(ctx context.Context, u *store.User) error {
	u.Email = strings.ToLower(u.Email)
	return insert(ctx, m.c("users"), u)
}
func (m *Mongo) UserByEmail(ctx context.Context, email string) (*store.User, error) {
	return findOne[store.User](ctx, m.c("users"), bson.M{"email": strings.ToLower(email)})
}
func (m *Mongo) UserByID(ctx context.Context, id string) (*store.User, error) {
	return findOne[store.User](ctx, m.c("users"), bson.M{"_id": id})
}

// ---- children
func (m *Mongo) CreateChild(ctx context.Context, c *store.Child) error {
	return insert(ctx, m.c("children"), c)
}
func (m *Mongo) UpdateChild(ctx context.Context, c *store.Child) error {
	res, err := m.c("children").ReplaceOne(ctx, bson.M{"_id": c.ID}, c)
	if err == nil && res.MatchedCount == 0 {
		return store.ErrNotFound
	}
	return err
}
func (m *Mongo) ChildByID(ctx context.Context, id string) (*store.Child, error) {
	return findOne[store.Child](ctx, m.c("children"), bson.M{"_id": id})
}
func (m *Mongo) ChildrenByOwner(ctx context.Context, ownerID string) ([]store.Child, error) {
	return findMany[store.Child](ctx, m.c("children"), bson.M{"ownerId": ownerID}, bson.D{{Key: "name", Value: 1}}, 0)
}
func (m *Mongo) ChildrenByClass(ctx context.Context, classID string) ([]store.Child, error) {
	return findMany[store.Child](ctx, m.c("children"), bson.M{"classId": classID}, bson.D{{Key: "name", Value: 1}}, 0)
}

// ---- classes
func (m *Mongo) CreateClass(ctx context.Context, c *store.Class) error {
	return insert(ctx, m.c("classes"), c)
}
func (m *Mongo) ClassByID(ctx context.Context, id string) (*store.Class, error) {
	return findOne[store.Class](ctx, m.c("classes"), bson.M{"_id": id})
}
func (m *Mongo) ClassByJoinCode(ctx context.Context, code string) (*store.Class, error) {
	return findOne[store.Class](ctx, m.c("classes"), bson.M{"joinCode": strings.ToUpper(code)})
}
func (m *Mongo) ClassesByTeacher(ctx context.Context, teacherID string) ([]store.Class, error) {
	return findMany[store.Class](ctx, m.c("classes"), bson.M{"teacherId": teacherID}, bson.D{{Key: "name", Value: 1}}, 0)
}

// ---- chat history
func (m *Mongo) CreateConversation(ctx context.Context, c *store.Conversation) error {
	return insert(ctx, m.c("conversations"), c)
}
func (m *Mongo) ConversationByID(ctx context.Context, id string) (*store.Conversation, error) {
	return findOne[store.Conversation](ctx, m.c("conversations"), bson.M{"_id": id})
}
func (m *Mongo) AppendMessages(ctx context.Context, id string, msgs []store.ChatMessage) error {
	if len(msgs) == 0 {
		return nil
	}
	docs := make([]any, len(msgs))
	for i := range msgs {
		docs[i] = msgs[i]
	}
	if _, err := m.c("messages").InsertMany(ctx, docs); err != nil {
		return err
	}
	_, err := m.c("conversations").UpdateOne(ctx, bson.M{"_id": id}, bson.M{
		"$inc": bson.M{"messages": len(msgs)},
		"$set": bson.M{"updatedAt": msgs[len(msgs)-1].At},
	})
	return err
}
func (m *Mongo) ConversationsByChild(ctx context.Context, childID string, limit int) ([]store.Conversation, error) {
	return findMany[store.Conversation](ctx, m.c("conversations"), bson.M{"childId": childID}, bson.D{{Key: "updatedAt", Value: -1}}, limit)
}
func (m *Mongo) ConversationsByUser(ctx context.Context, userID string, limit int) ([]store.Conversation, error) {
	return findMany[store.Conversation](ctx, m.c("conversations"), bson.M{"userId": userID}, bson.D{{Key: "updatedAt", Value: -1}}, limit)
}
func (m *Mongo) Messages(ctx context.Context, id string, limit int) ([]store.ChatMessage, error) {
	// newest N, returned oldest first
	out, err := findMany[store.ChatMessage](ctx, m.c("messages"), bson.M{"conversationId": id}, bson.D{{Key: "at", Value: -1}}, limit)
	if err != nil {
		return nil, err
	}
	for i, j := 0, len(out)-1; i < j; i, j = i+1, j-1 {
		out[i], out[j] = out[j], out[i]
	}
	return out, nil
}

// ---- learning history
func (m *Mongo) AddLearnEvent(ctx context.Context, e *store.LearnEvent) error {
	return insert(ctx, m.c("learn_events"), e)
}
func (m *Mongo) LearnEventsByChild(ctx context.Context, childID string, limit int) ([]store.LearnEvent, error) {
	return findMany[store.LearnEvent](ctx, m.c("learn_events"), bson.M{"childId": childID}, bson.D{{Key: "at", Value: -1}}, limit)
}

// ---- test papers
func (m *Mongo) CreateTest(ctx context.Context, t *store.TestPaper) error {
	return insert(ctx, m.c("tests"), t)
}
func (m *Mongo) TestByID(ctx context.Context, id string) (*store.TestPaper, error) {
	return findOne[store.TestPaper](ctx, m.c("tests"), bson.M{"_id": id})
}
func (m *Mongo) ListTests(ctx context.Context, level, subject, classID string, limit int) ([]store.TestPaper, error) {
	f := bson.M{"$or": bson.A{bson.M{"classId": bson.M{"$exists": false}}, bson.M{"classId": ""}, bson.M{"classId": classID}}}
	if level != "" {
		f["level"] = level
	}
	if subject != "" {
		f["subject"] = subject
	}
	return findMany[store.TestPaper](ctx, m.c("tests"), f, bson.D{{Key: "createdAt", Value: -1}}, limit)
}

// ---- marks
func (m *Mongo) AddAttempt(ctx context.Context, a *store.Attempt) error {
	return insert(ctx, m.c("attempts"), a)
}
func (m *Mongo) AttemptsByChild(ctx context.Context, childID string, limit int) ([]store.Attempt, error) {
	return findMany[store.Attempt](ctx, m.c("attempts"), bson.M{"childId": childID}, bson.D{{Key: "at", Value: -1}}, limit)
}
func (m *Mongo) AttemptsByClass(ctx context.Context, classID string, limit int) ([]store.Attempt, error) {
	return findMany[store.Attempt](ctx, m.c("attempts"), bson.M{"classId": classID}, bson.D{{Key: "at", Value: -1}}, limit)
}
