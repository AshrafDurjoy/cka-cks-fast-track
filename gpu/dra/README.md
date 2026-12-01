# Dynamic Resource Allocation (DRA) for GPUs (backlog B47)

Lab: kind-cka v1.37 on the M1 with a hardware-free example DRA driver. Free if the driver images run on arm64 (not checked). Namespace `gpu-dra-01`.
Status: manifest unit tests pass on the build laptop; the driver, cluster and other tests are not run.

## Scenario

The device plugin model asks for `nvidia.com/gpu: 1`: a count, with no say in which GPU or how it is shared. Kubernetes v1.37 graduates more of DRA (extended resources to GA, per the release blog snippet in `docs/sweep-log.md`). Request a GPU by its properties, share one device between two containers, and compare with the old model.

## Solution

```bash
python3 gpu/dra/tests/test_manifests.py
VERSION=<chart version from the Kubernetes DRA tutorial> gpu/dra/install.sh
kubectl apply -f gpu/dra/deviceclass.yaml -f gpu/dra/whole-gpu.yaml -f gpu/dra/shared-gpu.yaml
gpu/dra/verify.sh
kubectl get resourceslices,resourceclaims -A
```

## Explanation

| Object | Who writes it | Job |
| --- | --- | --- |
| ResourceSlice | The driver, per node | Lists the devices and their attributes and capacities |
| DeviceClass | Driver or admin | A named set of devices (`device.driver == "..."`), plus defaults |
| ResourceClaim | User | "Give me one device from this class matching this CEL expression" |
| ResourceClaimTemplate | User | One new claim per pod, like a PVC template |
| Pod `resourceClaims` and container `resources.claims` | User | Which claims the pod uses and which container sees them |

| | Device plugin (`nvidia.com/gpu`) | DRA |
| --- | --- | --- |
| Request | A whole-number count | Properties in CEL (memory, model, driver version) |
| Sharing | Time-slicing or MIG set up per node | A claim shared by containers or pods |
| Topology | Not expressed | Constraints, for example a GPU and NIC on the same PCIe root (DRANET, B55) |
| Scheduling | Count fits or not | Scheduler matches claims to slices |
| Maturity | Everywhere today | Core APIs at v1; drivers still maturing (NVIDIA, AMD, Intel, TPU drivers exist) |

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `tests/test_manifests.py` (5) | Build laptop | Pass |
| Integration | `tests/integration.sh` | M1 | Not run |
| Functional | `verify.sh` | M1 | Not run |
| End to end | `tests/e2e.sh` | M1 | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `tests/integration.sh` claim to Running under 30 s | M1 | Not measured |

## Break it and redo

1. Raise the selector to 1000Gi and read the scheduling failure.
2. Run two trainer pods when the driver publishes one device: one waits.
3. Write a claim that asks for two devices with a constraint that they share an attribute.

## Cloud Foundation tie-back

Same move as from instance-type names to attribute-based instance selection: describe what you need, let the platform match it, and keep the policy (which classes a team may use) in one place.

## Sources

- Kubernetes docs "Dynamic Resource Allocation", "Allocate Devices to Workloads with DRA" and tutorial "Install Drivers and Allocate Devices with DRA"; Kubernetes v1.37 DRA blog; dranet docs (v1 example shapes): seen as snippets in sweep cycles 5, 12 and 13, not opened, not checked.
