package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/nexus-edu/nexus/apps/api/internal/auth"
	"github.com/nexus-edu/nexus/apps/api/internal/clients"
	"github.com/nexus-edu/nexus/apps/api/internal/config"
	"github.com/nexus-edu/nexus/apps/api/internal/httpserver"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

func main() {
	cfg, err := config.Load()
	if err != nil {
		log.Fatalf("load config: %v", err)
	}

	ctx := context.Background()
	store, err := repository.NewStore(ctx, cfg.DatabaseURL)
	if err != nil {
		log.Fatalf("connect database: %v", err)
	}
	defer store.Close()

	if err := store.ApplyMigrations(ctx); err != nil {
		log.Fatalf("apply migrations: %v", err)
	}

	seedService := service.NewSeedService(store, cfg)
	if len(os.Args) > 1 && os.Args[1] == "seed" {
		if err := seedService.SeedDemoData(ctx); err != nil {
			log.Fatalf("seed demo data: %v", err)
		}
		log.Println("seed completed")
		return
	}

	tokenManager := auth.NewTokenManager(cfg.JWTSecret, cfg.JWTTTL)
	aiClient := clients.NewAIServiceClient(cfg.AIServiceBaseURL)
	authService := service.NewAuthService(store, tokenManager)
	dashboardService := service.NewDashboardService(store)
	chatService := service.NewChatService(store, aiClient)
	libraryService := service.NewLibraryService(store)
	notesService := service.NewNotesService(store, aiClient)
	simulationService := service.NewSimulationService(store, aiClient)
	voiceService := service.NewVoiceService(aiClient)

	server := httpserver.New(
		cfg,
		store,
		authService,
		dashboardService,
		chatService,
		libraryService,
		notesService,
		simulationService,
		voiceService,
		tokenManager,
	)

	httpServer := &http.Server{
		Addr:              ":" + cfg.Port,
		Handler:           server.Router(),
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       cfg.ReadTimeout,
		WriteTimeout:      cfg.WriteTimeout,
	}

	go func() {
		log.Printf("api listening on :%s", cfg.Port)
		if err := httpServer.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGINT, syscall.SIGTERM)
	<-stop

	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	if err := httpServer.Shutdown(shutdownCtx); err != nil {
		log.Printf("shutdown: %v", err)
	}
}
