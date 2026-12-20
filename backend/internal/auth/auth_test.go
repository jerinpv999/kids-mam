package auth

import (
	"strings"
	"testing"
	"time"
)

func TestPasswordAndToken(t *testing.T) {
	h, err := HashPassword("secret123")
	if err != nil || !CheckPassword("secret123", h) || CheckPassword("secret124", h) {
		t.Fatal("password hashing broken")
	}
	s := NewSigner("k1", time.Hour)
	tok, _ := s.Issue("u1", "parent", "Anu")
	if c, err := s.Verify(tok); err != nil || c.Sub != "u1" || c.Role != "parent" {
		t.Fatalf("verify: %v %v", c, err)
	}
	if _, err := NewSigner("k2", time.Hour).Verify(tok); err == nil {
		t.Fatal("token signed with another secret accepted")
	}
	parts := strings.Split(tok, ".")
	if _, err := s.Verify(parts[0] + "." + parts[1] + "x." + parts[2]); err == nil {
		t.Fatal("tampered token accepted")
	}
	expired, _ := NewSigner("k1", -time.Minute).Issue("u1", "parent", "Anu")
	if _, err := s.Verify(expired); err == nil {
		t.Fatal("expired token accepted")
	}
	if len(JoinCode()) != 6 || len(NewID()) != 24 {
		t.Fatal("id formats")
	}
}
