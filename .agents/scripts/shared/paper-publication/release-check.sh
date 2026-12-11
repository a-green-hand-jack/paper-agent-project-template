#!/usr/bin/env bash
# make release-check: build blind and submission and fail when the blind build
# shows an author identity (PDF text, PDF metadata or any source it reads) or
# paper/authors.tex still declares the template's placeholder identity, when
# submission still has \PaperTODO, \PaperNote or an author comment, when the main text of
# blind is over PAGE_BUDGET or no budget is set, when the references do not
# pass the release profile, or when the full online metadata audit of every
# bibliography entry does not pass (it needs uv and the network; a provider
# failure is an infrastructure outcome). Run make check first; this adds
# release gates.
set -uo pipefail

root=$(git rev-parse --show-toplevel)
cd "$root"
build=${BUILD_DIR:-$root/.project/build}
mkdir -p "$build/logs"
export PYTHONPYCACHEPREFIX="$build/cache"
if [[ -z ${AGENTS_PYTHON:-} ]]; then
  if [[ -x $root/.project/venv/bin/python3 ]]; then
    export PATH="$root/.project/venv/bin:$PATH"
  elif [[ -x $root/.venv/bin/python3 ]]; then
    export PATH="$root/.venv/bin:$PATH"
  fi
fi
python=${AGENTS_PYTHON:-python3}
failed=()

step() { printf '\n== %s\n' "$1"; }
run() {
  local name=$1
  shift
  "$@" || failed+=("$name")
}
check() { "$python" .agents/scripts/shared/paper-build/check_paper_build.py --build-dir "$build" "$@"; }

for job in blind submission; do
  step "build $job"
  if make -C paper "$job" BUILD_DIR="$build" TEXBIN="${TEXBIN:-}" >"$build/logs/$job.log" 2>&1; then
    echo "OK $job: .project/build/$job.pdf"
  else
    echo "ERROR $job: the build failed; the full output is in .project/build/logs/$job.log"
    failed+=("build $job")
    continue
  fi
  run "log $job" check log "$job"
done

step 'anonymity (blind)'
run 'identity' check identity blind

step 'leftovers (submission)'
run 'leftovers' check leftovers submission

step 'page budget (blind)'
run 'pages' check pages blind --budget "${PAGE_BUDGET:-}" --require-budget --fail-over

step 'reference integrity (release)'
run 'references' "$python" .agents/scripts/shared/paper-references/check_reference_integrity.py --profile release

step 'reference metadata (full online audit)'
run 'metadata' "$python" .agents/scripts/shared/paper-references/check_reference_metadata.py

echo
if ((${#failed[@]})); then
  printf 'FAILED make release-check: %s\n' "$(IFS=,; echo "${failed[*]}" | sed 's/,/, /g')"
  exit 1
fi
echo 'OK make release-check'
