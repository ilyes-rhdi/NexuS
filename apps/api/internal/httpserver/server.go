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
	cfg              config.Config
	store            *repository.Store
	authService      *service.AuthService
	dashboardService *service.DashboardService
	chatService      *service.ChatService
	libraryService   *service.LibraryService
	notesService     *service.NotesService
	simulationService *service.SimulationService
	voiceService     *service.VoiceService
	tokenMgr         *auth.TokenManager
}

func New(
	cfg config.Config,
	store *repository.Store,
	authService *service.AuthService,
	dashboardService *service.DashboardService,
	chatService *service.ChatService,
	libraryService *service.LibraryService,
	notesService *service.NotesService,
	simulationService *service.SimulationService,
	voiceService *service.VoiceService,
	tokenMgr *auth.TokenManager,
) *Server {
	return &Server{
		cfg:               cfg,
		store:             store,
		authService:       authService,
		dashboardService:  dashboardService,
		chatService:       chatService,
		libraryService:    libraryService,
		notesService:      notesService,
		simulationService: simulationService,
		voiceService:      voiceService,
		tokenMgr:          tokenMgr,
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
	dashboardHandler := handlers.NewDashboardHandler(s.dashboardService)
	chatHandler := handlers.NewChatHandler(s.chatService)
	libraryHandler := handlers.NewLibraryHandler(s.libraryService, s.notesService)
	simulationHandler := handlers.NewSimulationHandler(s.simulationService)
	voiceHandler := handlers.NewVoiceHandler(s.voiceService.AIClient)

	r.Get("/healthz", healthHandler.Get)
	r.Get("/v1/healthz", healthHandler.Get)

	r.Route("/v1/auth", func(r chi.Router) {
		r.Post("/login", authHandler.Login)
		r.Post("/logout", authHandler.Logout)
		r.With(authmiddleware.RequireAuth(s.tokenMgr)).Get("/me", authHandler.Me)
	})

	r.Group(func(r chi.Router) {
		r.Use(authmiddleware.RequireAuth(s.tokenMgr))

		r.Get("/v1/agents", chatHandler.ListAgents)
		r.Get("/v1/dashboard/summary", dashboardHandler.Summary)

		r.Route("/v1/conversations", func(r chi.Router) {
			r.Get("/", chatHandler.ListConversations)
			r.Post("/", chatHandler.CreateConversation)
			r.Route("/{conversationId}", func(r chi.Router) {
				r.Get("/messages", chatHandler.ListMessages)
				r.Post("/messages", chatHandler.CreateMessage)
				r.Get("/stream", chatHandler.StreamAssistant)
			})
		})

		r.Route("/v1/documents", func(r chi.Router) {
			r.Get("/", libraryHandler.ListDocuments)
			r.Get("/{documentId}", libraryHandler.GetDocument)
		})

		r.Route("/v1/notes", func(r chi.Router) {
			r.Get("/", libraryHandler.ListNotes)
			r.Post("/", libraryHandler.CreateNote)
			r.Route("/{noteId}", func(r chi.Router) {
				r.Patch("/", libraryHandler.UpdateNote)
				r.Post("/transform", libraryHandler.TransformNote)
			})
		})

		r.Route("/v1/simulation", func(r chi.Router) {
			r.Get("/cases", simulationHandler.ListCases)
			r.Post("/sessions", simulationHandler.CreateSession)
			r.Route("/sessions/{sessionId}", func(r chi.Router) {
				r.Get("/", simulationHandler.GetSession)
				r.Post("/turns", simulationHandler.CreateTurn)
				r.Post("/finalize", simulationHandler.Finalize)
			})
		})

		r.Route("/v1/voice", func(r chi.Router) {
			r.Post("/stt", voiceHandler.SpeechToText)
			r.Post("/tts", voiceHandler.TextToSpeech)
		})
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
