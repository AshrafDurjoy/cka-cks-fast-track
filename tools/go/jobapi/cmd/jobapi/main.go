// jobapi server: one job API over Kubernetes (with Kueue) and Slurm. Status: not run.
//
//	go run ./cmd/jobapi --listen 127.0.0.1:8090 --namespace jobs --queue gpu
//	curl -s -H 'X-Team: team-a' -d '{"name":"hello","image":"busybox:1.36.1","command":["echo","hi"]}' localhost:8090/jobs
package main

import (
	"flag"
	"log"
	"net/http"

	"github.com/AshrafDurjoy/cka-cks-fast-track/tools/go/jobapi"
)

func main() {
	listen := flag.String("listen", "127.0.0.1:8090", "address to listen on (localhost by default)")
	ns := flag.String("namespace", "jobs", "Kubernetes namespace for Jobs")
	queue := flag.String("queue", "", "Kueue LocalQueue name; empty submits plain Jobs")
	partition := flag.String("slurm-partition", "debug", "Slurm partition")
	flag.Parse()

	backends := map[string]jobapi.Backend{
		"kubernetes": &jobapi.KubernetesBackend{Namespace: *ns, Queue: *queue, Run: jobapi.ExecRun},
		"slurm":      &jobapi.SlurmBackend{Partition: *partition, Run: jobapi.ExecRun},
	}
	log.Printf("jobapi listening on %s", *listen)
	log.Fatal(http.ListenAndServe(*listen, jobapi.NewServer(backends, "kubernetes")))
}
