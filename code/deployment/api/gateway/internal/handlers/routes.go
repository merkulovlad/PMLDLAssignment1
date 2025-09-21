package handlers

import "github.com/gofiber/fiber/v2"

func (h *Handler) registerRoutes(app *fiber.App) {
	app.Post("/predict", h.getPredictHandler)
	app.Get("/healthz", h.healthHandler)
}
