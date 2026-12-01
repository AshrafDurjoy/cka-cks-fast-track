// Tests for the pure summary functions. Written before summary.go. Status: not run.
package main

import (
	"reflect"
	"testing"
)

func TestSummariseCountsLiveGPUPods(t *testing.T) {
	nodes := []NodeInfo{{Name: "gpu-a", AllocatableGPUs: 4}, {Name: "cpu-a", AllocatableGPUs: 0}}
	pods := []PodInfo{
		{Namespace: "ml", Name: "m1", Node: "gpu-a", Phase: "Running", GPUs: 1},
		{Namespace: "ml", Name: "m2", Node: "gpu-a", Phase: "Pending", GPUs: 2},
		{Namespace: "ml", Name: "done", Node: "gpu-a", Phase: "Succeeded", GPUs: 1},
		{Namespace: "web", Name: "w1", Node: "cpu-a", Phase: "Running", GPUs: 0},
	}
	got := Summarise(nodes, pods)
	want := []NodeRow{{Node: "gpu-a", Allocatable: 4, Requested: 3, Free: 1, Pods: 2}}
	if !reflect.DeepEqual(got, want) {
		t.Fatalf("Summarise() = %+v, want %+v", got, want)
	}
}

func TestSummariseSortsByFreeThenName(t *testing.T) {
	nodes := []NodeInfo{{Name: "b", AllocatableGPUs: 2}, {Name: "a", AllocatableGPUs: 2}, {Name: "c", AllocatableGPUs: 8}}
	got := Summarise(nodes, nil)
	order := []string{got[0].Node, got[1].Node, got[2].Node}
	if !reflect.DeepEqual(order, []string{"c", "a", "b"}) {
		t.Fatalf("order = %v, want [c a b]", order)
	}
}

func TestOverCommitIsReportedNotHidden(t *testing.T) {
	nodes := []NodeInfo{{Name: "gpu-a", AllocatableGPUs: 1}}
	pods := []PodInfo{
		{Name: "x", Node: "gpu-a", Phase: "Running", GPUs: 1},
		{Name: "y", Node: "gpu-a", Phase: "Running", GPUs: 1},
	}
	got := Summarise(nodes, pods)
	if got[0].Free != -1 {
		t.Fatalf("Free = %d, want -1 so the problem is visible", got[0].Free)
	}
}

func TestPendingGPUPodsAreListed(t *testing.T) {
	pods := []PodInfo{
		{Namespace: "ml", Name: "waiting", Phase: "Pending", GPUs: 1},
		{Namespace: "ml", Name: "cpu-only", Phase: "Pending", GPUs: 0},
		{Namespace: "ml", Name: "ok", Node: "gpu-a", Phase: "Running", GPUs: 1},
	}
	got := PendingGPUPods(pods)
	if !reflect.DeepEqual(got, []string{"ml/waiting"}) {
		t.Fatalf("PendingGPUPods() = %v", got)
	}
}
