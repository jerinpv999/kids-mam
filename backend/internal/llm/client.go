// Package llm talks to the llama.cpp server through its OpenAI-compatible API.
package llm

import (
	"bufio"
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

type Message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

// Options change one request. Zero values use the client's defaults.
type Options struct {
	MaxTokens int
}

type Client struct {
	baseURL     string
	model       string
	maxTokens   int
	temperature float64
	http        *http.Client
}

func NewClient(baseURL, model string, maxTokens int, temperature float64) *Client {
	// No client-wide timeout: streams can run long. Callers pass a context deadline.
	return &Client{baseURL: baseURL, model: model, maxTokens: maxTokens, temperature: temperature,
		http: &http.Client{Transport: &http.Transport{MaxIdleConnsPerHost: 16, IdleConnTimeout: 90 * time.Second}}}
}

type chatRequest struct {
	Model              string         `json:"model"`
	Messages           []Message      `json:"messages"`
	Stream             bool           `json:"stream"`
	Temperature        float64        `json:"temperature"`
	MaxTokens          int            `json:"max_tokens"`
	ChatTemplateKwargs map[string]any `json:"chat_template_kwargs,omitempty"`
}

type chatResponse struct {
	Choices []struct {
		Message Message `json:"message"`
		Delta   Message `json:"delta"`
	} `json:"choices"`
}

func (c *Client) post(ctx context.Context, msgs []Message, stream bool, opts Options) (*http.Response, error) {
	maxTokens := c.maxTokens
	if opts.MaxTokens > 0 {
		maxTokens = opts.MaxTokens
	}
	body, _ := json.Marshal(chatRequest{
		Model: c.model, Messages: msgs, Stream: stream, Temperature: c.temperature, MaxTokens: maxTokens,
		// Qwen3 hybrid models: turn off "thinking" so children get a direct answer.
		ChatTemplateKwargs: map[string]any{"enable_thinking": false},
	})
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, c.baseURL+"/v1/chat/completions", bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	resp, err := c.http.Do(req)
	if err != nil {
		return nil, fmt.Errorf("llm unreachable: %w", err)
	}
	if resp.StatusCode != http.StatusOK {
		b, _ := io.ReadAll(io.LimitReader(resp.Body, 2048))
		resp.Body.Close()
		return nil, fmt.Errorf("llm returned %d: %s", resp.StatusCode, strings.TrimSpace(string(b)))
	}
	return resp, nil
}

// Complete returns the whole reply at once.
func (c *Client) Complete(ctx context.Context, msgs []Message, opts Options) (string, error) {
	resp, err := c.post(ctx, msgs, false, opts)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()
	var cr chatResponse
	if err := json.NewDecoder(resp.Body).Decode(&cr); err != nil {
		return "", fmt.Errorf("decode llm response: %w", err)
	}
	if len(cr.Choices) == 0 {
		return "", errors.New("llm returned no choices")
	}
	var f ThinkFilter
	return strings.TrimSpace(f.Push(cr.Choices[0].Message.Content) + f.Flush()), nil
}

// Stream calls onDelta for each piece of visible text as it is generated.
func (c *Client) Stream(ctx context.Context, msgs []Message, opts Options, onDelta func(string) error) error {
	resp, err := c.post(ctx, msgs, true, opts)
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	var f ThinkFilter
	sc := bufio.NewScanner(resp.Body)
	sc.Buffer(make([]byte, 64*1024), 1024*1024)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if !strings.HasPrefix(line, "data:") {
			continue
		}
		data := strings.TrimSpace(strings.TrimPrefix(line, "data:"))
		if data == "[DONE]" {
			break
		}
		var cr chatResponse
		if err := json.Unmarshal([]byte(data), &cr); err != nil || len(cr.Choices) == 0 {
			continue
		}
		if out := f.Push(cr.Choices[0].Delta.Content); out != "" {
			if err := onDelta(out); err != nil {
				return err
			}
		}
	}
	if err := sc.Err(); err != nil {
		return fmt.Errorf("read llm stream: %w", err)
	}
	if out := f.Flush(); out != "" {
		return onDelta(out)
	}
	return nil
}

// Health checks llama-server's /health endpoint (200 once the model is loaded).
func (c *Client) Health(ctx context.Context) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, c.baseURL+"/health", nil)
	if err != nil {
		return err
	}
	resp, err := c.http.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("llm health %d", resp.StatusCode)
	}
	return nil
}
