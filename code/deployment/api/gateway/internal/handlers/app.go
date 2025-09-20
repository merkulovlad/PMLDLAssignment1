package handlers

import (
	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/cors"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/client"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/logger"
)

func NewApp(grpcClient client.Client, log logger.InterfaceLogger) *fiber.App {
	app := fiber.New()
	app.Use(cors.New(cors.Config{
		AllowOrigins:     "http://localhost:3001",
		AllowMethods:     "GET,OPTIONS",
		AllowHeaders:     "Origin, Content-Type, Accept",
		AllowCredentials: false,
	}))
	h := NewHandler(grpcClient, log)
	h.registerRoutes(app)
	return app
}
