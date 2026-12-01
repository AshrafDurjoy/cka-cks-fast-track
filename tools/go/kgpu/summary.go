// Pure functions: no Kubernetes client here, so they are easy to test. Status: not run.
package main

import "sort"

// GPUResource is the extended resource the NVIDIA device plugin advertises.
const GPUResource = "nvidia.com/gpu"

// NodeInfo is the part of a node this tool needs.
type NodeInfo struct {
	Name            string
	AllocatableGPUs int64
}

// PodInfo is the part of a pod this tool needs. GPUs is the sum of container limits.
type PodInfo struct {
	Namespace string
	Name      string
	Node      string
	Phase     string
	GPUs      int64
}

// NodeRow is one line of the report.
type NodeRow struct {
	Node        string
	Allocatable int64
	Requested   int64
	Free        int64
	Pods        int
}

func holdsGPU(p PodInfo) bool {
	return p.GPUs > 0 && p.Phase != "Succeeded" && p.Phase != "Failed"
}

// Summarise reports GPU nodes with requested and free GPUs, most free first, then by name.
// Free can go negative; that is reported, not hidden.
func Summarise(nodes []NodeInfo, pods []PodInfo) []NodeRow {
	used := map[string]int64{}
	count := map[string]int{}
	for _, p := range pods {
		if holdsGPU(p) && p.Node != "" {
			used[p.Node] += p.GPUs
			count[p.Node]++
		}
	}
	rows := []NodeRow{}
	for _, n := range nodes {
		if n.AllocatableGPUs == 0 {
			continue
		}
		rows = append(rows, NodeRow{
			Node:        n.Name,
			Allocatable: n.AllocatableGPUs,
			Requested:   used[n.Name],
			Free:        n.AllocatableGPUs - used[n.Name],
			Pods:        count[n.Name],
		})
	}
	sort.Slice(rows, func(i, j int) bool {
		if rows[i].Free != rows[j].Free {
			return rows[i].Free > rows[j].Free
		}
		return rows[i].Node < rows[j].Node
	})
	return rows
}

// PendingGPUPods lists namespace/name of pods that want GPUs but have no node yet.
func PendingGPUPods(pods []PodInfo) []string {
	out := []string{}
	for _, p := range pods {
		if p.GPUs > 0 && p.Node == "" && p.Phase == "Pending" {
			out = append(out, p.Namespace+"/"+p.Name)
		}
	}
	return out
}
