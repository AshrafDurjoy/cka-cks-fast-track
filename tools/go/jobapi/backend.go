package jobapi

import (
	"fmt"
	"sync"
)

// Backend is the one interface every scheduler adapter implements.
// Submit returns the backend's own id; NativeStatus returns the backend's own status word,
// which MapPhase turns into a Phase.
type Backend interface {
	Name() string
	Submit(team string, spec JobSpec) (string, error)
	NativeStatus(nativeID string) (string, error)
	MapPhase(native string) Phase
}

// FakeBackend records submissions and lets tests set statuses. It maps statuses the way the
// Kubernetes Job adapter does, so tests exercise that mapping too.
type FakeBackend struct {
	name      string
	mu        sync.Mutex
	Submitted []submitted
	status    map[string]string
	next      int
}

type submitted struct {
	Team string
	Spec JobSpec
}

// NewFakeBackend returns an empty fake.
func NewFakeBackend(name string) *FakeBackend {
	return &FakeBackend{name: name, status: map[string]string{}}
}

func (f *FakeBackend) Name() string { return f.name }

func (f *FakeBackend) Submit(team string, spec JobSpec) (string, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.next++
	id := fmt.Sprintf("%s-%d", f.name, f.next)
	f.Submitted = append(f.Submitted, submitted{team, spec})
	f.status[id] = ""
	return id, nil
}

func (f *FakeBackend) NativeStatus(id string) (string, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	s, ok := f.status[id]
	if !ok {
		return "", fmt.Errorf("no job %s", id)
	}
	return s, nil
}

// SetNative is for tests: set the backend's own status word for a job.
func (f *FakeBackend) SetNative(apiID, native string) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.status[apiID] = native
}

// MapPhase uses Kubernetes Job condition words.
func (f *FakeBackend) MapPhase(native string) Phase { return KubernetesPhase(native) }

// KubernetesPhase maps Job conditions (Complete, Failed with reasons) and Active pods.
func KubernetesPhase(native string) Phase {
	switch native {
	case "Active":
		return Running
	case "Complete", "SuccessCriteriaMet":
		return Succeeded
	case "Failed", "BackoffLimitExceeded", "DeadlineExceeded":
		return Failed
	default:
		return Pending
	}
}

// SlurmPhase maps squeue and sacct state names (from memory, not checked).
func SlurmPhase(native string) Phase {
	switch native {
	case "RUNNING", "COMPLETING":
		return Running
	case "COMPLETED":
		return Succeeded
	case "FAILED", "CANCELLED", "TIMEOUT", "NODE_FAIL", "OUT_OF_MEMORY":
		return Failed
	default:
		return Pending
	}
}
