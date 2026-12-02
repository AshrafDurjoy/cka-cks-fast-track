package jobapi

import (
	"fmt"
	"os/exec"
	"regexp"
	"strings"
)

// RunFunc runs a command with stdin and returns combined output. Injected so tests need no cluster.
type RunFunc func(stdin string, name string, args ...string) (string, error)

// ExecRun is the real runner.
func ExecRun(stdin string, name string, args ...string) (string, error) {
	cmd := exec.Command(name, args...)
	cmd.Stdin = strings.NewReader(stdin)
	out, err := cmd.CombinedOutput()
	return strings.TrimSpace(string(out)), err
}

// shQuote wraps an argument in single quotes so the shell never interprets it.
func shQuote(s string) string { return "'" + strings.ReplaceAll(s, "'", `'\''`) + "'" }

// KubernetesBackend submits a batch/v1 Job with kubectl. With Queue set, the Job is suspended and
// labelled for Kueue, which admits it against the team's quota (gpu/kueue).
type KubernetesBackend struct {
	Namespace string
	Queue     string
	Run       RunFunc
}

func (k *KubernetesBackend) Name() string { return "kubernetes" }

func (k *KubernetesBackend) manifest(team string, s JobSpec) string {
	var b strings.Builder
	fmt.Fprintf(&b, "apiVersion: batch/v1\nkind: Job\nmetadata:\n  name: %s\n  namespace: %s\n  labels:\n    team: %s\n", s.Name, k.Namespace, team)
	if k.Queue != "" {
		fmt.Fprintf(&b, "    kueue.x-k8s.io/queue-name: %s\n", k.Queue)
	}
	b.WriteString("spec:\n")
	if k.Queue != "" {
		b.WriteString("  suspend: true\n")
	}
	b.WriteString("  backoffLimit: 2\n  template:\n    spec:\n      restartPolicy: Never\n      containers:\n        - name: main\n")
	fmt.Fprintf(&b, "          image: %s\n", s.Image)
	if len(s.Command) > 0 {
		quoted := make([]string, len(s.Command))
		for i, c := range s.Command {
			quoted[i] = fmt.Sprintf("%q", c) // JSON-style strings are valid YAML
		}
		fmt.Fprintf(&b, "          command: [%s]\n", strings.Join(quoted, ", "))
	}
	if s.GPUs > 0 {
		fmt.Fprintf(&b, "          resources:\n            limits:\n              nvidia.com/gpu: %d\n", s.GPUs)
	}
	return b.String()
}

func (k *KubernetesBackend) Submit(team string, s JobSpec) (string, error) {
	if out, err := k.Run(k.manifest(team, s), "kubectl", "apply", "-f", "-"); err != nil {
		return "", fmt.Errorf("kubectl apply: %v: %s", err, out)
	}
	return k.Namespace + "/" + s.Name, nil
}

func (k *KubernetesBackend) NativeStatus(id string) (string, error) {
	ns, name, ok := strings.Cut(id, "/")
	if !ok {
		return "", fmt.Errorf("bad id %q", id)
	}
	// First true condition type, else "Active" when pods run, else empty (pending).
	tmpl := `{range .status.conditions[?(@.status=="True")]}{.type}{"\n"}{end}{.status.active}`
	out, err := k.Run("", "kubectl", "get", "job", name, "-n", ns, "-o", "jsonpath="+tmpl)
	if err != nil {
		return "", fmt.Errorf("kubectl get: %v: %s", err, out)
	}
	first := strings.TrimSpace(strings.SplitN(out, "\n", 2)[0])
	if first == "" || regexp.MustCompile(`^\d+$`).MatchString(first) {
		if first != "" && first != "0" {
			return "Active", nil
		}
		return "", nil
	}
	return first, nil
}

func (k *KubernetesBackend) MapPhase(native string) Phase { return KubernetesPhase(native) }

// SlurmBackend submits with sbatch on a login node (run locally or over ssh by the runner).
type SlurmBackend struct {
	Partition string
	Run       RunFunc
}

func (s *SlurmBackend) Name() string { return "slurm" }

var sbatchID = regexp.MustCompile(`Submitted batch job (\d+)`)

func (s *SlurmBackend) script(team string, j JobSpec) string {
	var b strings.Builder
	b.WriteString("#!/bin/bash\n")
	fmt.Fprintf(&b, "#SBATCH --job-name=%s\n#SBATCH --partition=%s\n#SBATCH --account=%s\n", j.Name, s.Partition, team)
	if j.GPUs > 0 {
		fmt.Fprintf(&b, "#SBATCH --gres=gpu:%d\n", j.GPUs)
	}
	b.WriteString("set -euo pipefail\n")
	quoted := make([]string, len(j.Command))
	for i, c := range j.Command {
		quoted[i] = shQuote(c)
	}
	// The image is recorded for parity; running it needs a container runtime on the nodes (Pyxis or Apptainer, not checked).
	fmt.Fprintf(&b, "# image: %s\n%s\n", j.Image, strings.Join(quoted, " "))
	return b.String()
}

func (s *SlurmBackend) Submit(team string, j JobSpec) (string, error) {
	out, err := s.Run(s.script(team, j), "sbatch")
	if err != nil {
		return "", fmt.Errorf("sbatch: %v: %s", err, out)
	}
	m := sbatchID.FindStringSubmatch(out)
	if m == nil {
		return "", fmt.Errorf("unexpected sbatch output %q", out)
	}
	return m[1], nil
}

func (s *SlurmBackend) NativeStatus(id string) (string, error) {
	out, err := s.Run("", "sacct", "-j", id, "-n", "-X", "-o", "State")
	if err != nil {
		return "", fmt.Errorf("sacct: %v: %s", err, out)
	}
	return strings.Fields(out + " PENDING")[0], nil
}

func (s *SlurmBackend) MapPhase(native string) Phase { return SlurmPhase(native) }
