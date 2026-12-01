# Acceptance: B46 platform job API

Status: not run. Ashraf ticks each line on the M1.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | the API with fake backends | specs with a bad name, `:latest` image or 65 GPUs are posted | each is refused with 422 and a reason | `cd tools/go/jobapi && go test ./...` | |
| 2 | two teams | team-b asks for team-a's job | it gets 404, not the job | `go test -run TestTeamsCannotRead ./...` | |
| 3 | the API on kind | a job is submitted | a Kubernetes Job runs and the API reports Succeeded | `tools/go/jobapi/tests/integration.sh` | |
| 4 | the API with `--queue gpu` and Kueue | a job is submitted | it is created suspended, admitted by Kueue, then completes | `tools/go/jobapi/tests/functional.sh` | |
| 5 | the Slurm adapter | a command with shell characters is submitted | the sbatch script single-quotes every argument | `go test -run TestCommandIsQuoted ./...` | |
| 6 | 1,000 submits | they go through the HTTP handler | it takes under 1 second | `go test -run TestThousandSubmits ./...` | |
