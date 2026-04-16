package config

import (
	"fmt"
	"os"
	"strings"
	"time"
)

type Config struct {
	AppEnv            string
	Port              string
	ReadTimeout       time.Duration
	WriteTimeout      time.Duration
	AllowedOrigins    []string
	DatabaseURL       string
	RedisURL          string
	AIServiceBaseURL  string
	JWTSecret         string
	JWTTTL            time.Duration
	DemoUserEmail     string
	DemoUserPassword  string
	DemoAdminEmail    string
	DemoAdminPassword string
}

func Load() (Config, error) {
	readTimeout, err := time.ParseDuration(env("API_READ_TIMEOUT", "10s"))
	if err != nil {
		return Config{}, fmt.Errorf("parse API_READ_TIMEOUT: %w", err)
	}

	writeTimeout, err := time.ParseDuration(env("API_WRITE_TIMEOUT", "30s"))
	if err != nil {
		return Config{}, fmt.Errorf("parse API_WRITE_TIMEOUT: %w", err)
	}

	jwtTTL, err := time.ParseDuration(env("API_JWT_TTL_HOURS", "24") + "h")
	if err != nil {
		return Config{}, fmt.Errorf("parse API_JWT_TTL_HOURS: %w", err)
	}

	return Config{
		AppEnv:            env("APP_ENV", "development"),
		Port:              env("API_PORT", "8080"),
		ReadTimeout:       readTimeout,
		WriteTimeout:      writeTimeout,
		AllowedOrigins:    splitCSV(env("API_ALLOWED_ORIGINS", "http://localhost:3000")),
		DatabaseURL:       env("API_DATABASE_URL", "postgres://postgres:postgres@localhost:5432/nexus?sslmode=disable"),
		RedisURL:          env("API_REDIS_URL", "redis://localhost:6379/0"),
		AIServiceBaseURL:  env("API_AI_SERVICE_BASE_URL", "http://localhost:8000"),
		JWTSecret:         env("API_JWT_SECRET", "change-me"),
		JWTTTL:            jwtTTL,
		DemoUserEmail:     env("DEMO_USER_EMAIL", "student@clinical-atelier.local"),
		DemoUserPassword:  env("DEMO_USER_PASSWORD", "Passw0rd!"),
		DemoAdminEmail:    env("DEMO_ADMIN_EMAIL", "admin@clinical-atelier.local"),
		DemoAdminPassword: env("DEMO_ADMIN_PASSWORD", "Passw0rd!"),
	}, nil
}

func env(key, fallback string) string {
	if value, ok := os.LookupEnv(key); ok && value != "" {
		return value
	}

	return fallback
}

func splitCSV(value string) []string {
	parts := strings.Split(value, ",")
	out := make([]string, 0, len(parts))
	for _, part := range parts {
		trimmed := strings.TrimSpace(part)
		if trimmed != "" {
			out = append(out, trimmed)
		}
	}
	return out
}

