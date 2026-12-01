// gpu-quota-controller: holds GPU pods behind a scheduling gate until their team's
// TeamQuota has room, then removes the gate. Status: not run, not compiled here
// (controller-runtime cannot be downloaded on this laptop); API names are from memory.
package main

import (
	"context"
	"os"

	corev1 "k8s.io/api/core/v1"
	"k8s.io/apimachinery/pkg/runtime"
	"k8s.io/apimachinery/pkg/types"
	clientgoscheme "k8s.io/client-go/kubernetes/scheme"
	ctrl "sigs.k8s.io/controller-runtime"
	"sigs.k8s.io/controller-runtime/pkg/client"
	"sigs.k8s.io/controller-runtime/pkg/handler"
	"sigs.k8s.io/controller-runtime/pkg/log/zap"
	"sigs.k8s.io/controller-runtime/pkg/reconcile"

	v1alpha1 "github.com/AshrafDurjoy/cka-cks-fast-track/tools/go/gpu-quota-controller/api/v1alpha1"
	"github.com/AshrafDurjoy/cka-cks-fast-track/tools/go/gpu-quota-controller/quota"
)

const (
	gateName = "gpu-quota.example/admit"
	teamKey  = "team"
	gpuName  = corev1.ResourceName("nvidia.com/gpu")
)

type reconciler struct{ client.Client }

func (r *reconciler) Reconcile(ctx context.Context, req ctrl.Request) (ctrl.Result, error) {
	log := ctrl.LoggerFrom(ctx)
	var tq v1alpha1.TeamQuota
	if err := r.Get(ctx, req.NamespacedName, &tq); err != nil {
		return ctrl.Result{}, client.IgnoreNotFound(err)
	}
	var pods corev1.PodList
	if err := r.List(ctx, &pods, client.MatchingLabels{teamKey: tq.Spec.Team}); err != nil {
		return ctrl.Result{}, err
	}

	byName := map[string]*corev1.Pod{}
	var in []quota.Pod
	for i := range pods.Items {
		p := &pods.Items[i]
		key := p.Namespace + "/" + p.Name
		byName[key] = p
		phase := string(p.Status.Phase)
		// An ungated Pending pod is already admitted, so it counts as used.
		if phase == quota.Pending && !hasGate(p) {
			phase = quota.Running
		}
		in = append(in, quota.Pod{Name: key, Team: tq.Spec.Team, GPUs: gpus(p), Phase: phase, Created: p.CreationTimestamp.Unix()})
	}
	res := quota.Decide(quota.Quota{Team: tq.Spec.Team, MaxGPUs: tq.Spec.MaxGPUs}, in)

	for _, key := range res.Admit {
		p := byName[key]
		patch := client.MergeFrom(p.DeepCopy())
		p.Spec.SchedulingGates = removeGate(p.Spec.SchedulingGates)
		if err := r.Patch(ctx, p, patch); err != nil {
			return ctrl.Result{}, err
		}
		log.Info("admitted", "pod", key)
	}

	tq.Status = v1alpha1.TeamQuotaStatus{
		UsedGPUs: res.Used + admittedGPUs(res.Admit, byName),
		Waiting:  len(res.Deny),
		State:    res.State,
		Message:  quota.Message(quota.Quota{Team: tq.Spec.Team, MaxGPUs: tq.Spec.MaxGPUs}, res),
	}
	return ctrl.Result{}, r.Status().Update(ctx, &tq)
}

func hasGate(p *corev1.Pod) bool {
	for _, g := range p.Spec.SchedulingGates {
		if g.Name == gateName {
			return true
		}
	}
	return false
}

func removeGate(gs []corev1.PodSchedulingGate) []corev1.PodSchedulingGate {
	out := gs[:0]
	for _, g := range gs {
		if g.Name != gateName {
			out = append(out, g)
		}
	}
	return out
}

func gpus(p *corev1.Pod) int {
	n := 0
	for _, c := range p.Spec.Containers {
		if q, ok := c.Resources.Limits[gpuName]; ok {
			n += int(q.Value())
		}
	}
	return n
}

func admittedGPUs(keys []string, byName map[string]*corev1.Pod) int {
	n := 0
	for _, k := range keys {
		n += gpus(byName[k])
	}
	return n
}

// podToQuota sends a pod event to the TeamQuota named after its team label.
func podToQuota(_ context.Context, obj client.Object) []reconcile.Request {
	team := obj.GetLabels()[teamKey]
	if team == "" {
		return nil
	}
	return []reconcile.Request{{NamespacedName: types.NamespacedName{Name: team}}}
}

func main() {
	ctrl.SetLogger(zap.New())
	scheme := runtime.NewScheme()
	_ = clientgoscheme.AddToScheme(scheme)
	_ = v1alpha1.AddToScheme(scheme)

	mgr, err := ctrl.NewManager(ctrl.GetConfigOrDie(), ctrl.Options{Scheme: scheme})
	if err != nil {
		os.Exit(1)
	}
	err = ctrl.NewControllerManagedBy(mgr).
		For(&v1alpha1.TeamQuota{}).
		Watches(&corev1.Pod{}, handler.EnqueueRequestsFromMapFunc(podToQuota)).
		Complete(&reconciler{mgr.GetClient()})
	if err != nil {
		os.Exit(1)
	}
	if err := mgr.Start(ctrl.SetupSignalHandler()); err != nil {
		os.Exit(1)
	}
}
