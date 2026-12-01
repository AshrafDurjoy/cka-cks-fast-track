#!/usr/bin/env bats
# Offline tests for the deny-test classifier. Written before deny-tests.sh. Status: not run.
# Run: bats terraform/modules/ai-guardrails/tests/deny-tests.bats

setup() {
  # shellcheck disable=SC1091
  DENY_TESTS_LIB=1 source "$BATS_TEST_DIRNAME/deny-tests.sh"
}

@test "AccessDenied is DENIED" {
  run classify "An error occurred (AccessDeniedException) when calling the Converse operation: ... with an explicit deny in a service control policy"
  [ "$output" = "DENIED" ]
}

@test "EC2 UnauthorizedOperation is DENIED" {
  run classify "An error occurred (UnauthorizedOperation) when calling the RunInstances operation"
  [ "$output" = "DENIED" ]
}

@test "EC2 DryRunOperation is ALLOWED" {
  run classify "An error occurred (DryRunOperation) when calling the RunInstances operation: Request would have succeeded, but DryRun flag is set."
  [ "$output" = "ALLOWED" ]
}

@test "ValidationException after authorisation is ALLOWED" {
  run classify "An error occurred (ValidationException) when calling the CreateProcessingJob operation: Could not assume role"
  [ "$output" = "ALLOWED" ]
}

@test "anything else is UNKNOWN" {
  run classify "Could not connect to the endpoint URL"
  [ "$output" = "UNKNOWN" ]
}

@test "verdict PASS when expected matches" {
  run verdict DENIED DENIED
  [ "$output" = "PASS" ]
  run verdict ALLOWED DENIED
  [ "$output" = "FAIL" ]
}
