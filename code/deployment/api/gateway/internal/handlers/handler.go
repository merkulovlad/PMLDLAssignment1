package handlers

import (
	"github.com/gofiber/fiber/v2"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/client"
	"github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/gateway/internal/logger"
	pb "github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/proto"
	"google.golang.org/protobuf/types/known/structpb"
)

type Handler struct {
	Client client.Client
	Logger logger.InterfaceLogger
}

func NewHandler(client client.Client, logger logger.InterfaceLogger) *Handler {
	return &Handler{
		Client: client,
		Logger: logger,
	}
}

type PredictBody struct {
	Features map[string]interface{} `json:"features"`
}

func (h *Handler) getPredictHandler(c *fiber.Ctx) error {
	// Parse the JSON request body
	var body PredictBody
	if err := c.BodyParser(&body); err != nil {
		h.Logger.Error("Failed to parse request body", "error", err)
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{
			"error": "Invalid JSON format",
		})
	}

	// Convert the features map to a protobuf Struct
	featuresStruct, err := structpb.NewStruct(body.Features)
	if err != nil {
		h.Logger.Error("Failed to convert features to protobuf struct", "error", err)
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{
			"error": "Invalid features format",
		})
	}

	// Create the gRPC request
	request := &pb.PredictRequest{
		Features: featuresStruct,
	}

	// Call the model service
	response, err := h.Client.Predict(request)
	if err != nil {
		h.Logger.Error("Failed to get prediction from model service", "error", err)
		return c.Status(fiber.StatusInternalServerError).JSON(fiber.Map{
			"error": "Failed to get prediction",
		})
	}
	h.Logger.Info("Prediction successful", "price", response.Price)
	// Return the prediction
	return c.JSON(fiber.Map{
		"price": response.Price,
	})
}

func (h *Handler) healthHandler(c *fiber.Ctx) error {
	return c.Status(fiber.StatusOK).JSON(fiber.Map{"status": "ok"})
}
