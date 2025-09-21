FROM golang:1.21-alpine AS builder
WORKDIR /app

COPY gateway/go.mod gateway/go.sum ./gateway/
COPY proto ./proto

WORKDIR /app/gateway
RUN go mod download

COPY gateway ./
RUN CGO_ENABLED=0 GOOS=linux go build -o /bin/gateway ./main.go

FROM alpine:latest
WORKDIR /app

COPY --from=builder /bin/gateway ./gateway
COPY .env ./.env

EXPOSE 8080

ENTRYPOINT ["./gateway"]
