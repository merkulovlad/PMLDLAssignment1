package client

import (
	"context"

	pb "github.com/merkulovlad/PMLDLAssignment1/code/deployment/api/proto"

	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
)

type Client interface {
	Predict(request *pb.PredictRequest) (*pb.PredictResponse, error)
	Close() error
}

type grpcClient struct {
	conn   *grpc.ClientConn
	client pb.ModelServiceClient
}

func NewClient(address string) (Client, error) {
	conn, err := grpc.Dial(address, grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		return nil, err
	}
	return &grpcClient{
		conn:   conn,
		client: pb.NewModelServiceClient(conn),
	}, nil
}

func (c *grpcClient) Close() error {
	return c.conn.Close()
}

func (c *grpcClient) Predict(request *pb.PredictRequest) (*pb.PredictResponse, error) {
	return c.client.Predict(context.Background(), request)
}
