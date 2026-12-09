package config

import "testing"

func TestFromEnvDefaults(t *testing.T) {
	t.Setenv("HTTP_ADDR", "")
	c := FromEnv()
	if c.HTTPAddr != ":8080" {
		t.Fatalf("HTTPAddr = %q, want :8080", c.HTTPAddr)
	}
}

func TestFromEnvOverride(t *testing.T) {
	t.Setenv("HTTP_ADDR", ":9000")
	if got := FromEnv().HTTPAddr; got != ":9000" {
		t.Fatalf("HTTPAddr = %q, want :9000", got)
	}
}
