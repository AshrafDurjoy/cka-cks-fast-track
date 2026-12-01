# Acceptance for B93 (DNS autoscaling)

Tick each line after you run it on your own Mac.

- [ ] `python3 cka/networking/14-dns-autoscaling/tests/test_dns_scale.py` ends with OK.
- [ ] `dns_scale.py fake/aks-ladder.yaml --nodes 1,10,100 --cores-per-node 4` prints 2, 3 and 5 replicas.
- [ ] `dns_scale.py fake/bad.yaml` shows 1 error and 1 warning and exits 1.
- [ ] You can write the linear formula from memory and say what `min` is for.
- [ ] You can say why the autoscaler cannot see a DNS traffic spike.
- [ ] On a cluster with the ConfigMap: `bash tests/e2e.sh` compares the tool with the real replica count (not run here).
