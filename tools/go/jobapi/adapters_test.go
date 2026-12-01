// Unit tests for the Kubernetes and Slurm adapters with a fake command runner, written before the
// adapters. Status: not run. Run: cd tools/go/jobapi && go test ./...
package jobapi

import (
	"strings"
	"testing"
	"time"
)

type fakeRunner struct {
	calls  [][]string
	stdin  []string
	output string
}

func (f *fakeRunner) Run(stdin string, name string, args ...string) (string, error) {
	f.calls = append(f.calls, append([]string{name}, args...))
	f.stdin = append(f.stdin, stdin)
	return f.output, nil
}

func TestKubernetesSubmitBuildsAJob(t *testing.T) {
	r := &fakeRunner{output: "job.batch/train-1 created"}
	b := &KubernetesBackend{Namespace: "jobs", Queue: "gpu", Run: r.Run}
	id, err := b.Submit("team-a", JobSpec{Name: "train-1", Image: "busybox:1.36.1", Command: []string{"true"}, GPUs: 2})
	if err != nil || id != "jobs/train-1" {
		t.Fatalf("id=%q err=%v", id, err)
	}
	m := r.stdin[0]
	for _, want := range []string{
		"kind: Job", "name: train-1", "namespace: jobs", "team: team-a",
		"kueue.x-k8s.io/queue-name: gpu", "suspend: true", "nvidia.com/gpu: 2", "image: busybox:1.36.1",
	} {
		if !strings.Contains(m, want) {
			t.Errorf("manifest missing %q:\n%s", want, m)
		}
	}
	if got := strings.Join(r.calls[0], " "); got != "kubectl apply -f -" {
		t.Errorf("ran %q", got)
	}
}

func TestKubernetesStatusReadsConditions(t *testing.T) {
	r := &fakeRunner{output: "Complete"}
	b := &KubernetesBackend{Namespace: "jobs", Run: r.Run}
	s, _ := b.NativeStatus("jobs/train-1")
	if b.MapPhase(s) != Succeeded {
		t.Errorf("status %q", s)
	}
	if !strings.Contains(strings.Join(r.calls[0], " "), "get job train-1 -n jobs") {
		t.Errorf("ran %v", r.calls[0])
	}
}

func TestSlurmSubmitBuildsAnSbatchScript(t *testing.T) {
	r := &fakeRunner{output: "Submitted batch job 4242"}
	b := &SlurmBackend{Partition: "gpu", Run: r.Run}
	id, err := b.Submit("team-a", JobSpec{Name: "train-1", Image: "busybox:1.36.1", Command: []string{"python", "train.py"}, GPUs: 8})
	if err != nil || id != "4242" {
		t.Fatalf("id=%q err=%v", id, err)
	}
	s := r.stdin[0]
	for _, want := range []string{"#SBATCH --job-name=train-1", "#SBATCH --partition=gpu", "#SBATCH --gres=gpu:8",
		"#SBATCH --account=team-a", "'python' 'train.py'"} {
		if !strings.Contains(s, want) {
			t.Errorf("script missing %q:\n%s", want, s)
		}
	}
}

func TestSlurmPhases(t *testing.T) {
	for native, want := range map[string]Phase{"PENDING": Pending, "RUNNING": Running, "COMPLETED": Succeeded, "TIMEOUT": Failed} {
		if got := SlurmPhase(native); got != want {
			t.Errorf("%s -> %s, want %s", native, got, want)
		}
	}
}

func TestCommandIsQuotedNotInterpreted(t *testing.T) {
	r := &fakeRunner{output: "Submitted batch job 1"}
	b := &SlurmBackend{Partition: "cpu", Run: r.Run}
	_, _ = b.Submit("team-a", JobSpec{Name: "x", Image: "busybox:1.36.1", Command: []string{"echo", "$(rm -rf /)"}})
	if !strings.Contains(r.stdin[0], "'$(rm -rf /)'") {
		t.Errorf("argument not single-quoted:\n%s", r.stdin[0])
	}
}

// Performance: 1,000 submits through the HTTP handler with a fake backend in under 1 s.
func TestThousandSubmitsUnderOneSecond(t *testing.T) {
	s, _, _ := newTestServer()
	start := time.Now()
	for i := 0; i < 1000; i++ {
		if rec := post(t, s, `{"name":"a","image":"busybox:1.36.1"}`, "team-a"); rec.Code != 202 {
			t.Fatalf("code %d", rec.Code)
		}
	}
	if d := time.Since(start); d > time.Second {
		t.Errorf("1000 submits took %s", d)
	}
}
