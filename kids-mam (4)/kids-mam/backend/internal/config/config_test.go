package config

import (
	"net/url"
	"testing"
)

func TestMongoURIEscapesPassword(t *testing.T) {
	t.Setenv("MONGO_URI", "")
	t.Setenv("MONGO_HOST", "mongo:27017")
	t.Setenv("MONGO_USER", "kidsmam")
	for _, pass := range []string{"p@ss", "a:b/c?d#e%f", "Kids@Mam#2026!", "plainhex123", "ஸ்பேஸ் space"} {
		t.Setenv("MONGO_PASSWORD", pass)
		raw := mongoURI()
		u, err := url.Parse(raw)
		if err != nil {
			t.Fatalf("%q: %v", raw, err)
		}
		got, _ := u.User.Password()
		if got != pass || u.User.Username() != "kidsmam" || u.Host != "mongo:27017" || u.Query().Get("authSource") != "admin" {
			t.Fatalf("%q -> user=%q pass=%q host=%q", raw, u.User.Username(), got, u.Host)
		}
	}
	t.Setenv("MONGO_URI", "mongodb://custom/")
	if mongoURI() != "mongodb://custom/" {
		t.Fatal("MONGO_URI should win")
	}
}
