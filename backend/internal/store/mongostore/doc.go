// Package mongostore stores the app's data in MongoDB.
//
// The implementation is in mongo.go, which is only compiled with `-tags mongo` (the Docker image
// does this). That keeps plain `go build` / `go test` working without the MongoDB driver.
package mongostore
