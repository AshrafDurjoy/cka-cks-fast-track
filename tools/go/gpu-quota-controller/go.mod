module github.com/AshrafDurjoy/cka-cks-fast-track/tools/go/gpu-quota-controller

go 1.22

// Versions not checked. On the M1 run: go mod tidy (writes go.sum), then go build ./...
require (
	github.com/AshrafDurjoy/cka-cks-fast-track/tools/go/gpu-quota-controller/quota v0.0.0
	k8s.io/api v0.31.0
	k8s.io/apimachinery v0.31.0
	k8s.io/client-go v0.31.0
	sigs.k8s.io/controller-runtime v0.19.0
)

replace github.com/AshrafDurjoy/cka-cks-fast-track/tools/go/gpu-quota-controller/quota => ./quota
