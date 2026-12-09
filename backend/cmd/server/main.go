// Perintah server menjalankan API Parkirin.
package main

import (
	"log"
	"net/http"
	"time"

	"github.com/Rizky28eka/parkirin/backend/internal/config"
	"github.com/Rizky28eka/parkirin/backend/internal/httpapi"
)

func main() {
	cfg := config.FromEnv()
	srv := &http.Server{
		Addr:              cfg.HTTPAddr,
		Handler:           httpapi.NewRouter(),
		ReadHeaderTimeout: 5 * time.Second,
	}
	log.Printf("parkirin api mendengarkan di %s", cfg.HTTPAddr)
	log.Fatal(srv.ListenAndServe())
}
