# Acceptance: B47 Dynamic Resource Allocation

Status: not run. Ashraf ticks each line on the M1.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | the manifests | they are checked | they use resource.k8s.io/v1, CEL selectors, and pods reference claims, not `nvidia.com/gpu` | `python3 gpu/dra/tests/test_manifests.py` | |
| 2 | kind v1.37 with the example driver | the driver starts | DeviceClasses and ResourceSlices appear | `gpu/dra/install.sh` | |
| 3 | the trainer pod | it is created | a claim is generated from the template, allocated, and the pod runs within 30 s | `gpu/dra/tests/integration.sh` | |
| 4 | the shared claim | the two-container pod runs | both containers use the one allocated device | `gpu/dra/verify.sh` | |
| 5 | an interviewer asks how DRA differs from the device plugin | you answer | you cover counts vs properties, ResourceSlices, claims and templates, sharing, and where MIG and time-slicing fit | Record yourself | |
