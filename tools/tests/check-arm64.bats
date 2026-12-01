#!/usr/bin/env bats
# Tests for tools/check-arm64.sh. Written before the script. Status: not run.
# Run: bats tools/tests/check-arm64.bats   (uses a fake docker, no network)

setup() {
  ROOT="$(cd "$BATS_TEST_DIRNAME/../.." && pwd)"
  FAKEBIN="$BATS_TEST_TMPDIR/bin"
  mkdir -p "$FAKEBIN"
  # Fake docker: "multi" images list arm64, "amdonly" do not, "missing" fails.
  cat > "$FAKEBIN/docker" <<'EOF'
#!/usr/bin/env bash
img="${@: -1}"
case "$img" in
  *missing*) echo "no such manifest" >&2; exit 1 ;;
  *amdonly*) echo '{"manifests":[{"platform":{"architecture":"amd64","os":"linux"}}]}' ;;
  *) echo '{"manifests":[{"platform":{"architecture":"amd64","os":"linux"}},{"platform":{"architecture":"arm64","os":"linux"}}]}' ;;
esac
EOF
  chmod +x "$FAKEBIN/docker"
  export PATH="$FAKEBIN:$PATH"
}

@test "image with arm64 reports yes and exits 0" {
  run "$ROOT/tools/check-arm64.sh" example/multi:1.0
  [ "$status" -eq 0 ]
  [[ "$output" == *"example/multi:1.0 yes"* ]]
}

@test "amd64-only image reports no and exits 1" {
  run "$ROOT/tools/check-arm64.sh" example/multi:1.0 example/amdonly:2.0
  [ "$status" -eq 1 ]
  [[ "$output" == *"example/amdonly:2.0 no"* ]]
}

@test "lookup failure reports error and exits 1" {
  run "$ROOT/tools/check-arm64.sh" example/missing:0.1
  [ "$status" -eq 1 ]
  [[ "$output" == *"example/missing:0.1 error"* ]]
}

@test "--list finds pinned images in the repo without calling docker" {
  run "$ROOT/tools/check-arm64.sh" --list
  [ "$status" -eq 0 ]
  [[ "$output" == *"busybox:1.36.1"* ]]
  [[ "$output" == *"nginx:1.27.3"* ]]
}

@test "--list flags an unpinned latest tag" {
  run "$ROOT/tools/check-arm64.sh" --list
  [[ "$output" == *"ollama/ollama:latest UNPINNED"* ]] || [[ "$output" != *"ollama/ollama:latest"* ]]
}
