// Unit tests for the job API, written before the code. Status: not run.
// Run: cd tools/go/jobapi && go test ./...
package jobapi

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func newTestServer() (*Server, *FakeBackend, *FakeBackend) {
	k8s := NewFakeBackend("kubernetes")
	slurm := NewFakeBackend("slurm")
	return NewServer(map[string]Backend{"kubernetes": k8s, "slurm": slurm}, "kubernetes"), k8s, slurm
}

func post(t *testing.T, s *Server, body string, team string) *httptest.ResponseRecorder {
	t.Helper()
	req := httptest.NewRequest(http.MethodPost, "/jobs", bytes.NewBufferString(body))
	if team != "" {
		req.Header.Set("X-Team", team)
	}
	rec := httptest.NewRecorder()
	s.ServeHTTP(rec, req)
	return rec
}

func TestValidate(t *testing.T) {
	cases := []struct {
		name string
		spec JobSpec
		ok   bool
	}{
		{"good", JobSpec{Name: "train-1", Image: "busybox:1.36.1", Command: []string{"true"}, GPUs: 1}, true},
		{"no image", JobSpec{Name: "x", Command: []string{"true"}}, false},
		{"latest tag", JobSpec{Name: "x", Image: "busybox:latest", Command: []string{"true"}}, false},
		{"bad name", JobSpec{Name: "Bad_Name", Image: "busybox:1.36.1"}, false},
		{"too many gpus", JobSpec{Name: "x", Image: "busybox:1.36.1", GPUs: 65}, false},
		{"unknown backend", JobSpec{Name: "x", Image: "busybox:1.36.1", Backend: "mainframe"}, false},
	}
	known := map[string]bool{"kubernetes": true, "slurm": true}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if err := c.spec.Validate(known); (err == nil) != c.ok {
				t.Errorf("Validate(%+v) err=%v, want ok=%v", c.spec, err, c.ok)
			}
		})
	}
}

func TestSubmitRoutesToDefaultAndNamedBackend(t *testing.T) {
	s, k8s, slurm := newTestServer()
	rec := post(t, s, `{"name":"a","image":"busybox:1.36.1","command":["true"]}`, "team-a")
	if rec.Code != http.StatusAccepted {
		t.Fatalf("code %d body %s", rec.Code, rec.Body)
	}
	if len(k8s.Submitted) != 1 || k8s.Submitted[0].Team != "team-a" {
		t.Fatalf("default backend got %+v", k8s.Submitted)
	}
	post(t, s, `{"name":"b","image":"busybox:1.36.1","backend":"slurm"}`, "team-a")
	if len(slurm.Submitted) != 1 {
		t.Fatalf("slurm got %d jobs", len(slurm.Submitted))
	}
}

func TestErrors(t *testing.T) {
	s, _, _ := newTestServer()
	cases := []struct {
		name, body, team string
		want             int
	}{
		{"no team", `{"name":"a","image":"busybox:1.36.1"}`, "", http.StatusUnauthorized},
		{"bad json", `{`, "team-a", http.StatusBadRequest},
		{"invalid spec", `{"name":"a","image":"busybox:latest"}`, "team-a", http.StatusUnprocessableEntity},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := post(t, s, c.body, c.team).Code; got != c.want {
				t.Errorf("got %d, want %d", got, c.want)
			}
		})
	}
}

func TestStatusIsMappedToOneVocabulary(t *testing.T) {
	s, k8s, _ := newTestServer()
	rec := post(t, s, `{"name":"a","image":"busybox:1.36.1"}`, "team-a")
	var created Job
	if err := json.Unmarshal(rec.Body.Bytes(), &created); err != nil {
		t.Fatal(err)
	}
	for native, want := range map[string]Phase{"Active": Running, "Complete": Succeeded, "BackoffLimitExceeded": Failed, "": Pending} {
		k8s.SetNative(created.ID, native)
		req := httptest.NewRequest(http.MethodGet, "/jobs/"+created.ID, nil)
		req.Header.Set("X-Team", "team-a")
		r := httptest.NewRecorder()
		s.ServeHTTP(r, req)
		var got Job
		_ = json.Unmarshal(r.Body.Bytes(), &got)
		if got.Phase != want {
			t.Errorf("native %q mapped to %q, want %q", native, got.Phase, want)
		}
	}
}

func TestTeamsCannotReadEachOthersJobs(t *testing.T) {
	s, _, _ := newTestServer()
	rec := post(t, s, `{"name":"a","image":"busybox:1.36.1"}`, "team-a")
	var created Job
	_ = json.Unmarshal(rec.Body.Bytes(), &created)
	req := httptest.NewRequest(http.MethodGet, "/jobs/"+created.ID, nil)
	req.Header.Set("X-Team", "team-b")
	r := httptest.NewRecorder()
	s.ServeHTTP(r, req)
	if r.Code != http.StatusNotFound {
		t.Errorf("team-b read team-a's job: code %d", r.Code)
	}
}
