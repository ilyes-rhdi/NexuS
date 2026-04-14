package httpserver

import (
	"net/http"

	"github.com/go-chi/chi/v5"
	chimiddleware "github.com/go-chi/chi/v5/middleware"
	"github.com/go-chi/cors"

	"github.com/nexus-edu/nexus/apps/api/internal/auth"
	"github.com/nexus-edu/nexus/apps/api/internal/config"
	"github.com/nexus-edu/nexus/apps/api/internal/httpserver/handlers"
	authmiddleware "github.com/nexus-edu/nexus/apps/api/internal/httpserver/middleware"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

type Server struct {
	cfg         config.Config
	store       *repository.Store
	authService *service.AuthService
	tokenMgr    *auth.TokenManager
}

func New(cfg config.Config, store *repository.Store, authService *service.AuthService, tokenMgr *auth.TokenManager) *Server {
	return &Server{
		cfg:         cfg,
		store:       store,
		authService: authService,
		tokenMgr:    tokenMgr,
	}
}

func (s *Server) Router() http.Handler {
	r := chi.NewRouter()
	r.Use(chimiddleware.RequestID)
	r.Use(chimiddleware.RealIP)
	r.Use(chimiddleware.Recoverer)
	r.Use(chimiddleware.Logger)
	r.Use(cors.Handler(cors.Options{
		AllowedOrigins:   s.cfg.AllowedOrigins,
		AllowedMethods:   []string{"GET", "POST", "PATCH", "DELETE", "OPTIONS"},
		AllowedHeaders:   []string{"Accept", "Authorization", "Content-Type", "X-Request-ID"},
		ExposedHeaders:   []string{"X-Request-ID"},
		AllowCredentials: true,
		MaxAge:           300,
	}))

	healthHandler := handlers.NewHealthHandler(s.store)
	authHandler := handlers.NewAuthHandler(s.authService, s.cfg)

	r.Get("/healthz", healthHandler.Get)
	r.Get("/v1/healthz", healthHandler.Get)

	r.Route("/v1/auth", func(r chi.Router) {
		r.Post("/login", authHandler.Login)
		r.Post("/logout", authHandler.Logout)
		r.With(authmiddleware.RequireAuth(s.tokenMgr)).Get("/me", authHandler.Me)
	})

	r.NotFound(func(w http.ResponseWriter, _ *http.Request) {
		handlers.WriteJSON(w, http.StatusNotFound, map[string]any{
			"error": map[string]any{
				"code":    "not_found",
				"message": "route not found",
			},
		})
	})

	return r
}

