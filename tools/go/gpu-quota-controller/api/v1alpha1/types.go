// Package v1alpha1 holds the TeamQuota type. DeepCopy is written by hand to avoid code
// generation in this small example. Status: not run, not compiled (deps not downloaded).
package v1alpha1

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"k8s.io/apimachinery/pkg/runtime"
	"k8s.io/apimachinery/pkg/runtime/schema"
)

// GroupVersion is the API group of TeamQuota.
var GroupVersion = schema.GroupVersion{Group: "gpu-quota.example", Version: "v1alpha1"}

// TeamQuotaSpec says how many GPUs one team may hold.
type TeamQuotaSpec struct {
	Team    string `json:"team"`
	MaxGPUs int    `json:"maxGPUs"`
}

// TeamQuotaStatus is written by the controller.
type TeamQuotaStatus struct {
	UsedGPUs int    `json:"usedGPUs"`
	Waiting  int    `json:"waiting"`
	State    string `json:"state,omitempty"`
	Message  string `json:"message,omitempty"`
}

// TeamQuota is cluster-scoped and named after the team.
type TeamQuota struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`
	Spec              TeamQuotaSpec   `json:"spec"`
	Status            TeamQuotaStatus `json:"status,omitempty"`
}

// TeamQuotaList is a list of TeamQuota.
type TeamQuotaList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []TeamQuota `json:"items"`
}

// DeepCopyObject implements runtime.Object.
func (in *TeamQuota) DeepCopyObject() runtime.Object {
	out := *in
	in.ObjectMeta.DeepCopyInto(&out.ObjectMeta)
	return &out
}

// DeepCopyObject implements runtime.Object.
func (in *TeamQuotaList) DeepCopyObject() runtime.Object {
	out := *in
	in.ListMeta.DeepCopyInto(&out.ListMeta)
	out.Items = make([]TeamQuota, len(in.Items))
	for i := range in.Items {
		out.Items[i] = *in.Items[i].DeepCopyObject().(*TeamQuota)
	}
	return &out
}

// AddToScheme registers the types.
func AddToScheme(s *runtime.Scheme) error {
	s.AddKnownTypes(GroupVersion, &TeamQuota{}, &TeamQuotaList{})
	metav1.AddToGroupVersion(s, GroupVersion)
	return nil
}
