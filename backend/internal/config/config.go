// Package config loads backend settings from environment variables.
package config

import (
	"net/url"
	"os"
	"strconv"
	"strings"
	"time"
)

type Config struct {
	Port            string
	LLMBaseURL      string        // llama.cpp server, e.g. http://llm:8080
	LLMModel        string        // model alias passed to llama-server (--alias)
	LLMTimeout      time.Duration // max time for one chat request
	MaxTokens       int           // teacher mode
	ChildMaxTokens  int           // kid mode: short answers
	VoiceMaxTokens  int           // talking macaw: even shorter
	Temperature     float64
	MaxHistory      int // how many past user/assistant messages are sent to the model
	AllowedOrigins  []string
	RateLimitPerMin int
	Store           string // memory | mongo
	MongoURI        string
	MongoDB         string
	JWTSecret       string
	TokenTTL        time.Duration
}

func Load() Config {
	return Config{
		Port:            env("PORT", "8080"),
		LLMBaseURL:      strings.TrimRight(env("LLM_BASE_URL", "http://localhost:8081"), "/"),
		LLMModel:        env("LLM_MODEL", "kidsmam"),
		LLMTimeout:      time.Duration(envInt("LLM_TIMEOUT_SECONDS", 180)) * time.Second,
		MaxTokens:       envInt("LLM_MAX_TOKENS", 512),
		ChildMaxTokens:  envInt("LLM_CHILD_MAX_TOKENS", 220),
		VoiceMaxTokens:  envInt("LLM_VOICE_MAX_TOKENS", 120),
		Temperature:     envFloat("LLM_TEMPERATURE", 0.6),
		MaxHistory:      envInt("MAX_HISTORY", 12),
		AllowedOrigins:  splitList(env("ALLOWED_ORIGINS", "*")),
		RateLimitPerMin: envInt("RATE_LIMIT_PER_MIN", 60),
		Store:           env("STORE", "memory"),
		MongoURI:        mongoURI(),
		MongoDB:         env("MONGO_DB", "kidsmam"),
		JWTSecret:       env("JWT_SECRET", ""),
		TokenTTL:        time.Duration(envInt("TOKEN_TTL_HOURS", 24*14)) * time.Hour,
	}
}

func env(k, def string) string {
	if v := strings.TrimSpace(os.Getenv(k)); v != "" {
		return v
	}
	return def
}

func envInt(k string, def int) int {
	if v, err := strconv.Atoi(os.Getenv(k)); err == nil {
		return v
	}
	return def
}

func envFloat(k string, def float64) float64 {
	if v, err := strconv.ParseFloat(os.Getenv(k), 64); err == nil {
		return v
	}
	return def
}

func splitList(s string) []string {
	var out []string
	for _, p := range strings.Split(s, ",") {
		if p = strings.TrimSpace(p); p != "" {
			out = append(out, p)
		}
	}
	return out
}

// mongoURI returns MONGO_URI if set. Otherwise it builds the URI from MONGO_HOST, MONGO_USER and
// MONGO_PASSWORD, percent-encoding the user and password so any characters (@ : / ? # %) are safe.
func mongoURI() string {
	if u := strings.TrimSpace(os.Getenv("MONGO_URI")); u != "" {
		return u
	}
	host := env("MONGO_HOST", "localhost:27017")
	user, pass := os.Getenv("MONGO_USER"), os.Getenv("MONGO_PASSWORD")
	if user == "" {
		return "mongodb://" + host + "/"
	}
	q := url.Values{"authSource": {env("MONGO_AUTH_SOURCE", "admin")}}
	return "mongodb://" + escapeUserInfo(user) + ":" + escapeUserInfo(pass) + "@" + host + "/?" + q.Encode()
}

// escapeUserInfo percent-encodes every byte except RFC 3986 unreserved characters.
func escapeUserInfo(s string) string {
	const hex = "0123456789ABCDEF"
	var b strings.Builder
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z' || c >= '0' && c <= '9' || c == '-' || c == '.' || c == '_' || c == '~' {
			b.WriteByte(c)
			continue
		}
		b.WriteByte('%')
		b.WriteByte(hex[c>>4])
		b.WriteByte(hex[c&15])
	}
	return b.String()
}
