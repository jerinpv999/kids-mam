// Command server runs the Kids Mam backend API.
package main

import (
	"context"
	"errors"
	"flag"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"kids-mam/backend/internal/api"
	"kids-mam/backend/internal/auth"
	"kids-mam/backend/internal/config"
	"kids-mam/backend/internal/lessons"
	"kids-mam/backend/internal/llm"
	"kids-mam/backend/internal/store"
	_ "kids-mam/backend/internal/store/mongostore" // registers "mongo" when built with -tags mongo
	"kids-mam/backend/internal/stories"
	"kids-mam/backend/internal/syllabus"
)

func main() {
	healthcheck := flag.Bool("healthcheck", false, "check the local server and exit (for Docker HEALTHCHECK)")
	flag.Parse()
	cfg := config.Load()

	if *healthcheck {
		c := http.Client{Timeout: 3 * time.Second}
		resp, err := c.Get("http://127.0.0.1:" + cfg.Port + "/api/health/live")
		if err != nil || resp.StatusCode != http.StatusOK {
			os.Exit(1)
		}
		os.Exit(0)
	}

	log := slog.New(slog.NewJSONHandler(os.Stdout, nil))
	syl, err := syllabus.Load()
	if err != nil {
		log.Error("load syllabus", "err", err)
		os.Exit(1)
	}
	les, err := lessons.Load()
	if err != nil {
		log.Error("load lessons", "err", err)
		os.Exit(1)
	}
	sto, err := stories.Load()
	if err != nil {
		log.Error("load stories", "err", err)
		os.Exit(1)
	}
	if cfg.JWTSecret == "" {
		if cfg.Store != "memory" {
			log.Error("JWT_SECRET must be set (use a long random string; all replicas need the same value)")
			os.Exit(1)
		}
		cfg.JWTSecret = auth.NewID() + auth.NewID() // dev only: tokens stop working on restart
		log.Warn("JWT_SECRET not set: using a temporary secret (development only)")
	}
	st, err := store.Open(context.Background(), cfg.Store, cfg.MongoURI, cfg.MongoDB)
	if err != nil {
		log.Error("open store", "store", cfg.Store, "err", err)
		os.Exit(1)
	}
	defer st.Close(context.Background())
	if cfg.Store == "memory" {
		log.Warn("STORE=memory: accounts and history are kept in memory only and lost on restart")
	}
	model := llm.NewClient(cfg.LLMBaseURL, cfg.LLMModel, cfg.MaxTokens, cfg.Temperature)
	srv := &http.Server{
		Addr:              ":" + cfg.Port,
		Handler:           api.NewServer(cfg, model, api.Content{Syllabus: syl, Lessons: les, Stories: sto}, st, auth.NewSigner(cfg.JWTSecret, cfg.TokenTTL), log).Routes(),
		ReadHeaderTimeout: 10 * time.Second,
		ReadTimeout:       30 * time.Second,
		WriteTimeout:      cfg.LLMTimeout + 30*time.Second,
		IdleTimeout:       120 * time.Second,
	}

	go func() {
		log.Info("backend listening", "port", cfg.Port, "llm", cfg.LLMBaseURL, "model", cfg.LLMModel, "store", cfg.Store)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Error("server", "err", err)
			os.Exit(1)
		}
	}()

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGINT, syscall.SIGTERM)
	<-stop
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	log.Info("shutting down")
	_ = srv.Shutdown(ctx)
}
