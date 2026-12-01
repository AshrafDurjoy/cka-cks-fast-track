// Table tests for the quota decision. Written before logic.go. Status: not run.
// Run: cd tools/go/gpu-quota-controller/quota && go test ./...
package quota

import (
	"reflect"
	"testing"
)

func TestDecide(t *testing.T) {
	cases := []struct {
		name      string
		quota     Quota
		pods      []Pod
		wantUsed  int
		wantAdmit []string
		wantDeny  []string
		wantState string
	}{
		{
			name:      "pending fits under quota",
			quota:     Quota{Team: "team-a", MaxGPUs: 4},
			pods:      []Pod{{"run-1", "team-a", 2, Running, 1}, {"new-1", "team-a", 2, Pending, 5}},
			wantUsed:  2,
			wantAdmit: []string{"new-1"},
			wantState: StateOK,
		},
		{
			name:  "oldest pending admitted first, the rest denied",
			quota: Quota{Team: "team-a", MaxGPUs: 4},
			pods: []Pod{
				{"run-1", "team-a", 2, Running, 1},
				{"late", "team-a", 2, Pending, 9},
				{"early", "team-a", 2, Pending, 3},
			},
			wantUsed:  2,
			wantAdmit: []string{"early"},
			wantDeny:  []string{"late"},
			wantState: StateFull,
		},
		{
			name:      "other teams and finished pods do not count",
			quota:     Quota{Team: "team-a", MaxGPUs: 1},
			pods:      []Pod{{"b", "team-b", 8, Running, 1}, {"done", "team-a", 1, Succeeded, 1}, {"p", "team-a", 1, Pending, 2}},
			wantUsed:  0,
			wantAdmit: []string{"p"},
			wantState: StateOK,
		},
		{
			name:      "running pods already over quota after the quota was lowered",
			quota:     Quota{Team: "team-a", MaxGPUs: 2},
			pods:      []Pod{{"r1", "team-a", 2, Running, 1}, {"r2", "team-a", 2, Running, 2}, {"p", "team-a", 1, Pending, 3}},
			wantUsed:  4,
			wantDeny:  []string{"p"},
			wantState: StateOver,
		},
		{
			name:      "pods with no GPU request are ignored",
			quota:     Quota{Team: "team-a", MaxGPUs: 1},
			pods:      []Pod{{"cpu-only", "team-a", 0, Pending, 1}},
			wantUsed:  0,
			wantState: StateOK,
		},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			got := Decide(c.quota, c.pods)
			if got.Used != c.wantUsed || got.State != c.wantState ||
				!reflect.DeepEqual(got.Admit, c.wantAdmit) || !reflect.DeepEqual(got.Deny, c.wantDeny) {
				t.Errorf("Decide = %+v; want used=%d admit=%v deny=%v state=%s",
					got, c.wantUsed, c.wantAdmit, c.wantDeny, c.wantState)
			}
		})
	}
}

func TestMessage(t *testing.T) {
	r := Result{Used: 3, State: StateFull, Deny: []string{"x", "y"}}
	if got := Message(Quota{Team: "team-a", MaxGPUs: 4}, r); got != "team-a: 3/4 GPUs in use, 2 pods waiting" {
		t.Errorf("Message = %q", got)
	}
}
