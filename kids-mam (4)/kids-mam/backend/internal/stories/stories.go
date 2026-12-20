// Package stories serves original moral stories for Pre-KG, LKG and UKG, embedded in the binary.
package stories

import (
	_ "embed"
	"encoding/json"
	"fmt"
)

//go:embed stories.json
var raw []byte

type Story struct {
	ID        string   `json:"id"`
	Title     string   `json:"title"`
	Emoji     string   `json:"emoji"`
	Theme     string   `json:"theme"`
	Minutes   int      `json:"minutes"`
	Pages     []string `json:"pages"`
	Moral     string   `json:"moral"`
	Questions []string `json:"questions"`
}

// Store maps a level name ("Pre-KG", "LKG", "UKG") to its stories.
type Store map[string][]Story

func Load() (Store, error) {
	var s Store
	if err := json.Unmarshal(raw, &s); err != nil {
		return nil, fmt.Errorf("parse stories: %w", err)
	}
	return s, nil
}

// Find returns one story by ID from any level.
func (s Store) Find(id string) (Story, string, bool) {
	for level, list := range s {
		for _, st := range list {
			if st.ID == id {
				return st, level, true
			}
		}
	}
	return Story{}, "", false
}
