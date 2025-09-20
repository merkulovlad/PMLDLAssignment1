package config

import (
	"log"
	"os"
	"strconv"

	"github.com/joho/godotenv"
)

type Config struct {
	Server ServerConfig
	Log    LogConfig
	GRPC   gRPCConfig
}

type ServerConfig struct {
	Host string
	Port int
}

type LogConfig struct {
	Filename  string
	Level     string
	ToConsole bool
}

type gRPCConfig struct {
	Host string
	Port int
}

func mustGetEnv(key string) string {
	v := os.Getenv(key)
	if v == "" {
		log.Fatalf("missing required env var %s", key)
	}
	return v
}

func mustGetEnvInt(key string) int {
	s := mustGetEnv(key)
	i, err := strconv.Atoi(s)
	if err != nil {
		log.Fatalf("invalid integer for %s: %v", key, err)
	}
	return i
}
func mustGetEnvBool(key string) bool {
	s := mustGetEnv(key)
	b, err := strconv.ParseBool(s)
	if err != nil {
		log.Fatalf("invalid boolean for %s: %v", key, err)
	}
	return b
}

func MustLoad() *Config {
	if err := godotenv.Load(); err != nil {
		log.Printf("error loading .env file: %v", err)
	}
	return &Config{
		Server: ServerConfig{
			Host: mustGetEnv("SERVER_HOST"),
			Port: mustGetEnvInt("SERVER_PORT"),
		},
		Log: LogConfig{
			Filename:  mustGetEnv("LOG_FILENAME"),
			Level:     mustGetEnv("LOG_LEVEL"),
			ToConsole: mustGetEnvBool("LOG_TO_CONSOLE"),
		},
		GRPC: gRPCConfig{
			Host: mustGetEnv("GRPC_HOST"),
			Port: mustGetEnvInt("GRPC_PORT"),
		},
	}
}

