# ---- build ----
FROM golang:1.25-alpine AS build
WORKDIR /src
COPY go.mod go.sum* ./
COPY . .
# The MongoDB store is compiled in with -tags mongo. The official driver is pinned here
# (v2.11.0 needs Go 1.25+); commit the resulting go.mod/go.sum after your first build if you like.
ARG MONGO_DRIVER_VERSION=v2.11.0
RUN go get go.mongodb.org/mongo-driver/v2@${MONGO_DRIVER_VERSION} \
 && go mod tidy \
 && CGO_ENABLED=0 GOOS=linux go build -tags mongo -trimpath -ldflags="-s -w" -o /out/server ./cmd/server \
 && CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w" -o /out/dataprep ./cmd/dataprep

# ---- run (small, no shell, non-root) ----
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/server /server
COPY --from=build /out/dataprep /dataprep
ENV PORT=8080
EXPOSE 8080
USER nonroot:nonroot
HEALTHCHECK --interval=15s --timeout=5s --retries=3 CMD ["/server", "-healthcheck"]
ENTRYPOINT ["/server"]
