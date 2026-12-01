# One image for controller and compute nodes, built locally on the M1 (arm64 native). Status: not run.
# Package names from Ubuntu 24.04 (not checked).
FROM ubuntu:24.04
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      slurm-wlm munge bc \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /var/spool/slurmctld /var/spool/slurmd /var/log/slurm /shared \
 && chown -R slurm:slurm /var/spool/slurmctld /var/spool/slurmd /var/log/slurm
COPY slurm.conf /etc/slurm/slurm.conf
COPY entrypoint.sh /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
