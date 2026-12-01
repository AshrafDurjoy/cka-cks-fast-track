// Package quota decides which pending GPU pods a team may start. It has no Kubernetes
// imports so it can be tested with the standard library alone. Status: not run.
package quota

import (
	"fmt"
	"sort"
)

// Pod phases the decision cares about.
const (
	Pending   = "Pending"
	Running   = "Running"
	Succeeded = "Succeeded"
	Failed    = "Failed"
)

// Quota states reported in the TeamQuota status.
const (
	StateOK   = "OK"        // room left
	StateFull = "Full"      // quota used up, pods waiting
	StateOver = "OverQuota" // running pods already exceed the quota
)

// Quota is the spec of one TeamQuota object.
type Quota struct {
	Team    string
	MaxGPUs int
}

// Pod is the part of a pod the decision needs.
type Pod struct {
	Name    string
	Team    string
	GPUs    int
	Phase   string
	Created int64 // unix seconds, for oldest-first admission
}

// Result is what the controller writes back and acts on.
type Result struct {
	Used  int
	Admit []string
	Deny  []string
	State string
}

// Decide counts the team's running GPUs and admits pending pods oldest first while they fit.
func Decide(q Quota, pods []Pod) Result {
	var r Result
	var pending []Pod
	for _, p := range pods {
		if p.Team != q.Team || p.GPUs <= 0 {
			continue
		}
		switch p.Phase {
		case Running:
			r.Used += p.GPUs
		case Pending:
			pending = append(pending, p)
		}
	}
	sort.Slice(pending, func(a, b int) bool { return pending[a].Created < pending[b].Created })
	room := q.MaxGPUs - r.Used
	for _, p := range pending {
		if p.GPUs <= room {
			r.Admit = append(r.Admit, p.Name)
			room -= p.GPUs
		} else {
			r.Deny = append(r.Deny, p.Name)
		}
	}
	switch {
	case r.Used > q.MaxGPUs:
		r.State = StateOver
	case len(r.Deny) > 0:
		r.State = StateFull
	default:
		r.State = StateOK
	}
	return r
}

// Message is the human line for the TeamQuota status.
func Message(q Quota, r Result) string {
	return fmt.Sprintf("%s: %d/%d GPUs in use, %d pods waiting", q.Team, r.Used, q.MaxGPUs, len(r.Deny))
}
