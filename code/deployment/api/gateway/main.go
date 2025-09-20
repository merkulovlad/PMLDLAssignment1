package main

import (
	"fmt"
	"log"
	"os"
	"os/signal"
	"syscall"

	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/client"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/config"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/handlers"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/logger"
)

func main() {
	// Load configuration
	cfg := config.MustLoad()

	// Initialize logger
	logger, err := logger.NewLogger(&cfg.Log)
	if err != nil {
		log.Fatalf("Failed to initialize logger: %v", err)
	}
	defer logger.Sync()

	logger.Info("Starting gateway server",
		"host", cfg.Server.Host,
		"port", cfg.Server.Port,
		"grpc_host", cfg.GRPC.Host,
		"grpc_port", cfg.GRPC.Port)

	// Initialize gRPC client
	grpcAddress := fmt.Sprintf("%s:%d", cfg.GRPC.Host, cfg.GRPC.Port)
	grpcClient, err := client.NewClient(grpcAddress)
	if err != nil {
		logger.Fatal("Failed to create gRPC client", "error", err)
	}
	defer grpcClient.Close()

	// Initialize handlers and create app
	app := handlers.NewApp(grpcClient, logger)

	// Start server in a goroutine
	go func() {
		address := fmt.Sprintf("%s:%d", cfg.Server.Host, cfg.Server.Port)
		logger.Info("Server starting", "address", address)
		if err := app.Listen(address); err != nil {
			logger.Fatal("Failed to start server", "error", err)
		}
	}()

	// Wait for interrupt signal to gracefully shutdown the server
	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit

	logger.Info("Shutting down server...")
	if err := app.Shutdown(); err != nil {
		logger.Error("Server forced to shutdown", "error", err)
	}
	logger.Info("Server exited")
}
