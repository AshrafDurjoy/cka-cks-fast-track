// Package jobapi is one HTTP API for batch jobs over several backends (Kubernetes Job, Kueue,
// RayJob, Slurm). Users learn one spec and one set of phases. Status: unit tested.
package jobapi

import (
	"errors"
	"fmt"
	"regexp"
	"strings"
)

// Phase is the one status vocabulary every backend is mapped to.
type Phase string

const (
	Pending   Phase = "Pending"
	Running   Phase = "Running"
	Succeeded Phase = "Succeeded"
	Failed    Phase = "Failed"
)

// JobSpec is what a user submits.
type JobSpec struct {
	Name    string   `json:"name"`
	Image   string   `json:"image"`
	Command []string `json:"command,omitempty"`
	GPUs    int      `json:"gpus,omitempty"`
	Backend string   `json:"backend,omitempty"`
}

// Job is what the API returns.
type Job struct {
	ID      string  `json:"id"`
	Team    string  `json:"team"`
	Spec    JobSpec `json:"spec"`
	Backend string  `json:"backend"`
	Phase   Phase   `json:"phase"`
}

var nameRE = regexp.MustCompile(`^[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?$`)

// MaxGPUs caps one job (one 8-node block of 8 GPUs); larger runs go through a review.
const MaxGPUs = 64

// Validate checks a spec before any backend sees it.
func (s JobSpec) Validate(known map[string]bool) error {
	var errs []string
	if !nameRE.MatchString(s.Name) {
		errs = append(errs, "name must be a DNS label (lowercase letters, digits, dashes)")
	}
	if s.Image == "" || !strings.Contains(s.Image, ":") && !strings.Contains(s.Image, "@sha256:") {
		errs = append(errs, "image must be pinned with a tag or digest")
	} else if strings.HasSuffix(s.Image, ":latest") {
		errs = append(errs, "image tag latest is not allowed")
	}
	if s.GPUs < 0 || s.GPUs > MaxGPUs {
		errs = append(errs, fmt.Sprintf("gpus must be 0 to %d", MaxGPUs))
	}
	if s.Backend != "" && !known[s.Backend] {
		errs = append(errs, "unknown backend "+s.Backend)
	}
	if len(errs) > 0 {
		return errors.New(strings.Join(errs, "; "))
	}
	return nil
}
