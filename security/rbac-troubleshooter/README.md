# RBAC Troubleshooter (B108)

Diagnoses Kubernetes RBAC 403 Forbidden errors.

## Understanding 403 Forbidden

| Error | Meaning |
|-------|---------|
| 401 Unauthorized | Authentication failed (who are you?) |
| 403 Forbidden | Authorization failed (you can't do that) |

## Usage

```bash
# Check if user can perform action
python3 rbac_analyzer.py --subject User:alice --verb get --resource pods roles.yaml

# Check ServiceAccount
python3 rbac_analyzer.py --subject ServiceAccount:default:myapp --verb list --resource secrets

# JSON output
python3 rbac_analyzer.py --json --subject User:alice --verb delete --resource pods
```

## Common Issues

### No Binding Found
```
Subject has no RoleBinding or ClusterRoleBinding

Fix:
kubectl create rolebinding <name> --role=<role> --user=<user>
# or for ServiceAccount
kubectl create rolebinding <name> --role=<role> \
  --serviceaccount=<namespace>:<name>
```

### Verb Not Allowed
```
Subject has binding but role doesn't include the verb

Fix: Edit the Role to add the verb, or create a new binding
kubectl edit role <name>
# Add the missing verb to the verbs list
```

### Wrong Namespace
```
RoleBinding only works in its namespace
ClusterRoleBinding works cluster-wide

Fix: Create binding in the correct namespace
kubectl create rolebinding <name> -n <namespace> --role=<role>
```

## RBAC Components

```
Role/ClusterRole  -->  RoleBinding/ClusterRoleBinding  -->  Subject
   (what)                     (grants)                    (who)
```

### Role vs ClusterRole
- **Role**: Namespace-scoped permissions
- **ClusterRole**: Cluster-wide or reusable across namespaces

### RoleBinding vs ClusterRoleBinding
- **RoleBinding**: Grants in one namespace (can ref ClusterRole)
- **ClusterRoleBinding**: Grants cluster-wide

## ServiceAccount Format

```
system:serviceaccount:<namespace>:<name>
```

Example:
```
system:serviceaccount:default:myapp
```

## Debugging Commands

```bash
# Check if you can do something
kubectl auth can-i get pods
kubectl auth can-i delete pods --as=alice
kubectl auth can-i list secrets --as=system:serviceaccount:default:myapp

# List your permissions
kubectl auth can-i --list

# Find bindings for a subject
kubectl get rolebindings,clusterrolebindings -A -o wide | grep <subject>

# Describe a role
kubectl describe role <name>
kubectl describe clusterrole <name>
```

## CKA Exam Relevance

RBAC is core CKA material:
- Creating Roles and RoleBindings
- ServiceAccount permissions
- Troubleshooting 403 errors
- Least privilege principle

## Tests

```bash
# Unit tests (15)
python3 tests/test_rbac_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported YAML, does not connect to cluster.
