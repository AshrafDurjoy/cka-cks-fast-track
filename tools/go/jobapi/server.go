package jobapi

import (
	"encoding/json"
	"net/http"
	"strings"
	"sync"
)

// Server is the HTTP API: POST /jobs, GET /jobs/{id}. The team comes from X-Team; in a real
// platform, take it from a verified token.
type Server struct {
	backends map[string]Backend
	def      string
	mu       sync.Mutex
	jobs     map[string]*record
}

type record struct {
	job      Job
	nativeID string
}

// NewServer wires backends by name; def is used when a spec names none.
func NewServer(backends map[string]Backend, def string) *Server {
	return &Server{backends: backends, def: def, jobs: map[string]*record{}}
}

func writeJSON(w http.ResponseWriter, code int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}

func (s *Server) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	team := r.Header.Get("X-Team")
	if team == "" {
		writeJSON(w, http.StatusUnauthorized, map[string]string{"error": "X-Team required"})
		return
	}
	switch {
	case r.Method == http.MethodPost && r.URL.Path == "/jobs":
		s.submit(w, r, team)
	case r.Method == http.MethodGet && strings.HasPrefix(r.URL.Path, "/jobs/"):
		s.get(w, strings.TrimPrefix(r.URL.Path, "/jobs/"), team)
	default:
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "not found"})
	}
}

func (s *Server) known() map[string]bool {
	k := map[string]bool{}
	for n := range s.backends {
		k[n] = true
	}
	return k
}

func (s *Server) submit(w http.ResponseWriter, r *http.Request, team string) {
	var spec JobSpec
	if err := json.NewDecoder(r.Body).Decode(&spec); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "body is not a job spec"})
		return
	}
	if err := spec.Validate(s.known()); err != nil {
		writeJSON(w, http.StatusUnprocessableEntity, map[string]string{"error": err.Error()})
		return
	}
	name := spec.Backend
	if name == "" {
		name = s.def
	}
	b := s.backends[name]
	nativeID, err := b.Submit(team, spec)
	if err != nil {
		writeJSON(w, http.StatusBadGateway, map[string]string{"error": err.Error()})
		return
	}
	job := Job{ID: nativeID, Team: team, Spec: spec, Backend: name, Phase: Pending}
	s.mu.Lock()
	s.jobs[job.ID] = &record{job: job, nativeID: nativeID}
	s.mu.Unlock()
	writeJSON(w, http.StatusAccepted, job)
}

func (s *Server) get(w http.ResponseWriter, id, team string) {
	s.mu.Lock()
	rec, ok := s.jobs[id]
	s.mu.Unlock()
	if !ok || rec.job.Team != team { // do not reveal other teams' job ids
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "no such job"})
		return
	}
	b := s.backends[rec.job.Backend]
	native, err := b.NativeStatus(rec.nativeID)
	if err != nil {
		writeJSON(w, http.StatusBadGateway, map[string]string{"error": err.Error()})
		return
	}
	job := rec.job
	job.Phase = b.MapPhase(native)
	writeJSON(w, http.StatusOK, job)
}
