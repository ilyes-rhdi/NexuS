FROM golang:1.22-alpine AS builder

WORKDIR /app

COPY apps/api/go.mod apps/api/go.sum* ./apps/api/
RUN cd apps/api && go mod download

COPY apps/api ./apps/api
WORKDIR /app/apps/api
RUN go build -o /bin/api ./cmd/api

FROM alpine:3.20

WORKDIR /app
COPY --from=builder /bin/api ./api
EXPOSE 8080
CMD ["./api"]

