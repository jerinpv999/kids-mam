// Package syllabus serves the Pre-KG / LKG / UKG curriculum embedded in the binary.
package syllabus

import (
	_ "embed"
	"encoding/json"
	"fmt"
)

//go:embed curriculum.json
var raw []byte

type Store struct {
	Framework string                     `json:"framework"`
	Levels    map[string]json.RawMessage `json:"levels"`
}

func Load() (*Store, error) {
	var s Store
	if err := json.Unmarshal(raw, &s); err != nil {
		return nil, fmt.Errorf("parse curriculum: %w", err)
	}
	return &s, nil
}

// Level returns the syllabus for a level name such as "LKG".
func (s *Store) Level(name string) (json.RawMessage, bool) {
	v, ok := s.Levels[name]
	return v, ok
}
