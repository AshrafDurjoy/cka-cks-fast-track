// kgpu: GPU allocation per node and GPU pods waiting to schedule. Status: not run.
//
//	go mod tidy                     # first time, fetches client-go (versions not checked)
//	go test ./...
//	go run . --context kind-cka
package main

import (
	"context"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"text/tabwriter"
	"time"

	corev1 "k8s.io/api/core/v1"
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"k8s.io/client-go/kubernetes"
	"k8s.io/client-go/tools/clientcmd"
)

func main() {
	home, _ := os.UserHomeDir()
	kubeconfig := flag.String("kubeconfig", filepath.Join(home, ".kube", "config"), "path to kubeconfig")
	kubeContext := flag.String("context", "kind-cka", "kubeconfig context; never the implicit current one")
	timeout := flag.Duration("timeout", 15*time.Second, "API call timeout")
	flag.Parse()

	cfg, err := clientcmd.NewNonInteractiveDeferredLoadingClientConfig(
		&clientcmd.ClientConfigLoadingRules{ExplicitPath: *kubeconfig},
		&clientcmd.ConfigOverrides{CurrentContext: *kubeContext},
	).ClientConfig()
	if err != nil {
		fail(err)
	}
	client, err := kubernetes.NewForConfig(cfg)
	if err != nil {
		fail(err)
	}

	ctx, cancel := context.WithTimeout(context.Background(), *timeout)
	defer cancel()

	nodeList, err := client.CoreV1().Nodes().List(ctx, metav1.ListOptions{})
	if err != nil {
		fail(err)
	}
	podList, err := client.CoreV1().Pods("").List(ctx, metav1.ListOptions{})
	if err != nil {
		fail(err)
	}

	nodes := make([]NodeInfo, 0, len(nodeList.Items))
	for _, n := range nodeList.Items {
		q := n.Status.Allocatable[corev1.ResourceName(GPUResource)]
		nodes = append(nodes, NodeInfo{Name: n.Name, AllocatableGPUs: q.Value()})
	}
	pods := make([]PodInfo, 0, len(podList.Items))
	for _, p := range podList.Items {
		var gpus int64
		for _, c := range p.Spec.Containers {
			q := c.Resources.Limits[corev1.ResourceName(GPUResource)]
			gpus += q.Value()
		}
		pods = append(pods, PodInfo{Namespace: p.Namespace, Name: p.Name, Node: p.Spec.NodeName, Phase: string(p.Status.Phase), GPUs: gpus})
	}

	w := tabwriter.NewWriter(os.Stdout, 0, 4, 2, ' ', 0)
	fmt.Fprintln(w, "NODE\tGPUS\tREQUESTED\tFREE\tPODS")
	rows := Summarise(nodes, pods)
	for _, r := range rows {
		fmt.Fprintf(w, "%s\t%d\t%d\t%d\t%d\n", r.Node, r.Allocatable, r.Requested, r.Free, r.Pods)
	}
	w.Flush()
	if len(rows) == 0 {
		fmt.Println("no nodes advertise " + GPUResource + " (is the device plugin installed?)")
	}
	for _, p := range PendingGPUPods(pods) {
		fmt.Println("pending GPU pod: " + p)
	}
}

func fail(err error) {
	fmt.Fprintln(os.Stderr, "kgpu:", err)
	os.Exit(1)
}
