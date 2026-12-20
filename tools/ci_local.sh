#!/usr/bin/env bash
# Every check CI runs, run here, so a capped Actions allowance cannot stop the
# search.
#
# ## Why this exists
#
# CLAUDE.md's rule is that master is the trunk and nothing reaches it without
# CI green. When the account hits its 2,000 monthly Actions minutes, that rule
# becomes a deadlock: no CI, therefore no green, therefore nothing lands on
# master, therefore every other chat starts from stale work.
#
# The rule is right and the dependency on GitHub was never the point of it.
# Every check in .github/workflows/ci.yml is a script in this repo; the runner
# only provides the machine. So it runs here, on this computer, and a
# clean run is the same evidence.
#
# CI's second Python leg runs the floor, 3.9 (a Mac's own python3): a bare
# `import tomllib` once passed locally and failed there. That leg runs here too,
# the way CI runs it, on the system python3.9 or one uv fetches, and is reported
# SKIP only where neither exists.
#
# On a private repo this is CI: .github/workflows/ci.yml runs only on a public
# repo (the app, whose minutes are free) or on a manual dispatch. What this cannot be is a second machine; the app's own CI is that,
# for every change made there.
#
#     ./tools/ci_local.sh            everything available
#     ./tools/ci_local.sh --quick    skip the LaTeX compile, and the floor leg's second run
#                                    of the person's own tests (they ran once already); in a
#                                    person's copy, never the app's own suite (tests/)
#     ./tools/ci_local.sh --full     everything, even when only the person's own files changed
#
# In a person's repo, when every change since master is their own (contacts, tracker,
# message log, documents, profile/), the app's own suites are skipped, saying so: they
# test the app, which did not change, and a data-only change waited 2.5 minutes on them
# twice (2026-10-21). Their own tests, the state files, the guards and the leak scan run.
#
# Exit 0 clean, 1 a real failure. Optional checks whose tooling is absent are
# reported as SKIP and never silently pass.

set -uo pipefail
cd "$(dirname "$0")/.."
# MacTeX's and Bun's own directories, which a chat's non-login shell does not have.
# shellcheck source=tools/local_path.sh
. tools/local_path.sh

# Which Python: the one the person set up for this repo when there is one (an
# active virtual environment, or .venv here), else the first of python3, python and
# py -3 that runs. A Mac's own python3 is 3.9.6 and lacked PyYAML, so the first run
# said FAIL for a missing package while the person's working 3.10 sat in a venv the
# script never used. On Windows `python3` is a Store stand-in that fails, and every
# check here said FAIL ("Not green") so nothing could be saved. tools/py.sh picks,
# with a virtual environment's Scripts/python.exe on Windows too. Said first.
if ! PY="$(sh tools/py.sh --which)"; then
  echo "Not green: no Python 3.9 or newer was found on this computer. python3 tools/env_check.py says how to put it on." >&2
  exit 1
fi

QUICK=0; FULL=0
for arg in "$@"; do
  [ "$arg" = "--quick" ] && QUICK=1
  [ "$arg" = "--full" ] && FULL=1
done
DATA_ONLY=0; APP_RELEASE=0; CHANGED=""
# A person's copy: any checkout that is not the public app itself. Setup lands its first
# save before profile/ exists, and that ran the app's whole suite for six minutes to save
# nothing of the app's (the maintainer, 2026-10-29).
IS_COPY=0
case "$(git remote get-url origin 2>/dev/null)" in
  *aranculleton/last-job-search|*aranculleton/last-job-search.git) ;;
  *) IS_COPY=1 ;;
esac
[ -f profile/person.json ] && IS_COPY=1
# --quick in a person's copy (the check before every save) never runs the app's own suite,
# whatever changed: it tests the app, which its own CI tests where it is made. Whether a change
# was "only theirs" was the one gate, and it failed open: on the master channel the app moves
# several times a day, so an app file a landing brought in matched neither master nor the
# app's newest master, and every save ran the whole suite twice (once more on Python 3.9),
# over ten minutes each, side by side (the maintainer's copy, 2026-11-06). ./tools/ci_local.sh
# without --quick still runs it there when the app's files changed.
NO_APP_SUITE=0
[ "$QUICK" = "1" ] && [ "$IS_COPY" = "1" ] && [ "$FULL" = "0" ] && NO_APP_SUITE=1
if [ "$FULL" = "0" ] && [ "$IS_COPY" = "1" ]; then
  CHANGED="$("$PY" tools/personal_paths.py --only-personal-changed 2>/dev/null)"
  case $? in
    0) DATA_ONLY=1 ;;
    # The app files that changed are exactly the app's release (an update being landed):
    # its own CI tested them on Linux, a Mac and Windows, so they are not tested again here.
    2) DATA_ONLY=1; APP_RELEASE=1 ;;
    # Nothing changed since master: in a copy there is nothing of the app's to test.
    3) DATA_ONLY=1 ;;
  esac
fi
# Run the app's own check, unless only the person's own files changed.
app_check() {                  # app_check <runner> <name> <args...>
  local runner="$1" name="$2"; shift 2
  if [ "$APP_RELEASE" = "1" ]; then
    skip "$name" "the app's own release, tested before it shipped; --full runs it"
  elif [ "$NO_APP_SUITE" = "1" ]; then
    skip "$name" "$QUICK_SKIP"
  elif [ "$DATA_ONLY" = "1" ]; then
    skip "$name" "only your own files changed; --full runs it"
  else
    "$runner" "$name" "$@"
  fi
}

QUICK_SKIP="--quick in your copy: the app's own checks run where the app is made; ./tools/ci_local.sh runs them"
PASS=0; FAIL=0; SKIP=0
failed_names=""

run() {                       # run <name> <command...>
  local name="$1"; shift
  printf '  %-42s' "$name"
  if out=$("$@" 2>&1); then
    printf 'PASS\n'; PASS=$((PASS + 1))
  else
    printf 'FAIL\n'; FAIL=$((FAIL + 1)); failed_names="$failed_names\n    - $name"
    printf '%s\n' "$out" | tail -25 | sed 's/^/      /'
  fi
}

skip() {
  printf '  %-42s SKIP  (%s)\n' "$1" "$2"; SKIP=$((SKIP + 1))
}

# A check whose tooling is absent is not a failure, and the header above has
# promised SKIP for that since this file was written. It did not do it: `run`
# cannot tell "ruff found bugs" from "ruff is not installed", because both are a
# non-zero exit. With ruff missing from a fresh container the summary said
# "Not green. Do not push to master." with nothing wrong in the code. That is the worst possible failure for the one script standing in for CI:
# it either blocks a correct push or teaches the reader to ignore a red line.
run_py_module() {             # run_py_module <module> <name> <command...>
  local mod="$1" name="$2"; shift 2
  if ! "$PY" -c "import $mod" >/dev/null 2>&1; then
    skip "$name" "$PY -m $mod is not installed here"
    return
  fi
  run "$name" "$@"
}

echo
echo "ci_local: the checks .github/workflows/ci.yml runs"
echo "  python: $("$PY" -c 'import sys; print(sys.executable, "%d.%d.%d" % sys.version_info[:3])' 2>/dev/null || echo "$PY: not found")"
if ! "$PY" -c 'import sys; sys.path.insert(0, "tools"); import python_floor; raise SystemExit(0 if python_floor.ok() else 1)' 2>/dev/null; then
  echo "  this Python is older than the app supports: $("$PY" -c 'import sys; sys.path.insert(0, "tools"); import python_floor; print(python_floor.how_to_install())' 2>/dev/null)"
fi
missing_mods=""
for pair in yaml:pyyaml pytest:pytest pypdf:pypdf; do
  "$PY" -c "import ${pair%%:*}" >/dev/null 2>&1 || missing_mods="$missing_mods ${pair##*:}"
done
if [ -n "$missing_mods" ]; then
  echo "  missing for this Python:$missing_mods (python3 tools/env_check.py says how to install them;"
  echo "  the checks that need them say SKIP or FAIL below for that reason, not the code's)"
fi
echo

echo "lint"
run "skills, commands and settings" "$PY" tools/lint_skills.py
if [ "$DATA_ONLY" = "1" ]; then
  skip "ruff (bugs only, see .ruff.toml)" "only your own files changed; --full runs it"
else
  run_py_module ruff "ruff (bugs only, see .ruff.toml)" \
      "$PY" -m ruff check --no-cache tools/ templates/ tests/ salary_lookup.py
fi
# The scoring baseline is a person's own (their screened postings, in
# profile/tests/fixtures), so the app has none to check, and that is not a skip.
if [ -f profile/tests/fixtures/score_baseline.json ]; then
  run "scoring baseline" "$PY" tools/score_eval.py
else
  printf '  %-42s n/a   (a person'"'"'s own, in profile/tests/fixtures)\n' "scoring baseline"
fi
run "framework version guard" "$PY" tools/check_framework_version.py
# A name a person's own tests may use is never taken away without saying so.
run "public names stay, or are listed as gone" "$PY" tools/public_names.py check
# A person's scheduled tasks: a missing prompt file, a mistyped id or a cron
# with no CRON_TZ fails here rather than at seven in the morning. The app's
# own tests check the example's registry.
if [ -f profile/routines.json ]; then
  run "scheduled-task registry" "$PY" tools/routines.py check profile/routines.json
else
  printf '  %-42s n/a   (a person'"'"'s own, in profile/routines.json)\n' "scheduled-task registry"
fi

echo
echo "security"
run "permissions, gitignore, manifests" "$PY" tools/security_guards.py
# The leak scan. In the app it reads the tree itself; in a person's repo it
# builds the app's tree from HEAD and scans that with the person's own
# denylist, so their data reaching an app-owned file fails here, long before
# anything could carry it to the app. Commit first: it reads HEAD.
if [ -f profile/person.json ]; then
  # Only the maintainer's repo builds the app, so only there can a person's data reach it.
  # Anyone else's repo holds the released app's files unchanged, and the scan could only
  # match their own ordinary words in them (a first name an example shares, an employer
  # that is an English word) and block every merge (2026-10-22).
  if "$PY" -c "import sys; sys.path.insert(0, 'tools'); import sync_app; sys.exit(0 if sync_app.maintainers() else 1)" 2>/dev/null; then
    if [ "$DATA_ONLY" = "1" ]; then
      # The app tree built from HEAD is master's own when none of the app's files changed (or
      # they are exactly the app's release): scanned when it landed, and their own files never
      # reach it. Building it took two of the five minutes a data-only save waited (engine
      # audit, 2026-11-03).
      skip "leak scan (app tree built from HEAD)" "none of the app's files changed; --full runs it"
    else
      LEAK_OUT="$(mktemp -d)"
      run "leak scan (app tree built from HEAD)" "$PY" tools/build_app.py "$LEAK_OUT/app"
      rm -rf "$LEAK_OUT"
    fi
  else
    printf '  %-42s n/a   (only the maintainer'"'"'s repo builds the app)\n' "leak scan (app tree built from HEAD)"
  fi
elif [ "$IS_COPY" = "1" ]; then
  # A copy before setup has written its profile: private, and nothing in it reaches the app.
  # Scanned as if it were the app, the page's own address failed the first save (2026-10-29).
  printf '  %-42s n/a   (a private copy: nothing here reaches the app)\n' "leak scan"
else
  run "leak scan (what git would commit)" "$PY" tools/leak_scan.py . --git
  # A stranger from a real search is on no denylist: a full name the app has never
  # carried, in what this branch adds, is reported (tools/name_guard.py).
  if git rev-parse -q --verify origin/master >/dev/null; then
    run "new names are invented ones" "$PY" tools/name_guard.py diff origin/master
  else
    skip "new names are invented ones" "no origin/master to compare with"
  fi
fi

echo
echo "tests"
# Parallel workers where pytest-xdist is installed: the suite in about a third of the time,
# each file kept together. A cloud chat puts it in for itself, in seconds, once a container:
# the person's own tests alone took nearly five minutes in one process at every save, and the
# person waited on them (2026-11-03). GitHub's runners too: the computer check runs this in a
# copy's own .venv, and on Windows the suite in one process took 41 minutes and ran the
# release's step out of time (2026-11-04).
if { [ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || [ "${GITHUB_ACTIONS:-}" = "true" ]; } \
    && ! "$PY" -c "import xdist" > /dev/null 2>&1; then
  "$PY" -m pip install --quiet pytest-xdist > /dev/null 2>&1 \
    || echo "  pytest-xdist could not be installed here, so the tests run in one process, more slowly"
fi
# At most four test processes: "-n auto" started about 25 on a large computer (CS-1).
PAR=""
"$PY" -c "import xdist" > /dev/null 2>&1 && \
  PAR="-n $("$PY" -c 'import os; print(max(1, min(4, os.cpu_count() or 1)))') --dist loadfile"
if [ "$DATA_ONLY" = "1" ] && [ "${APP_RELEASE:-0}" = "1" ]; then
  echo "  the app's files that changed are exactly its release, which its own checks passed on"
  echo "  Linux, a Mac and Windows before it shipped, so its suites are skipped (--full runs them)"
  skip "pytest (the app's suite, on the example person)" "the app's own release, tested before it shipped"
elif [ "$DATA_ONLY" = "1" ]; then
  echo "  only your own files changed since master ($(printf '%s\n' "$CHANGED" | grep -c .)): the app's"
  echo "  own suites test the app, which did not change, so they are skipped (--full runs them)"
  skip "pytest (the app's suite, on the example person)" "only your own files changed"
elif [ "$NO_APP_SUITE" = "1" ]; then
  skip "pytest (the app's suite, on the example person)" "$QUICK_SKIP"
else
  # shellcheck disable=SC2086
  run_py_module pytest "pytest (the app's suite, on the example person)" "$PY" -m pytest tests -q $PAR
fi
# The person's own files, read the way the tools read them: every state file (no merge
# markers, every row parses) and every profile file (each module loads, person.json parses).
# The app's suites never read these; they run on the example person.
if [ -f profile/person.json ]; then
  PYTHONDONTWRITEBYTECODE=1 run "your state and profile files read cleanly" "$PY" -c '
import glob, json, os, sys
sys.path[:0] = ["tools", "tools/network"]
import csv_store, person
for f in ("job_search_tracker.csv", "network_contacts.csv", "network_threads.csv",
          "documents/interview/question_bank.csv"):
    if os.path.exists(f):
        csv_store.read_rows(f)
for f in ("job_scraper/seen_jobs.json", "job_scraper/do_not_target.json"):
    if os.path.exists(f):
        csv_store.refuse_conflicts(f)
        json.load(open(f, encoding="utf-8"))
person.data("person")
for f in sorted(glob.glob(person.path("*.py"))):
    person.module(os.path.basename(f)[:-3])
'
  # An employer or a kind of employer turned down that a list still searches or lifts: a
  # missed edit went on spending a round's requests on it (issue 307). Each is named with its
  # line; `python3 tools/wants.py tidy` takes the plain ones off.
  PYTHONDONTWRITEBYTECODE=1 run "nothing you turned down is still searched" \
    "$PY" tools/wants.py check
  # Loading is not enough: a profile with a setting missing (an empty search.py, a
  # person.json with no identity) loaded, landed, and then broke every page update and the
  # brief (the stranger audit, 2026-11-03, X-39). The page is built from them here, in full.
  PYTHONDONTWRITEBYTECODE=1 run "your page can be built from your files" \
    "$PY" tools/app.py model --out "${TMPDIR:-/tmp}/ljs-ci-model-$$.json"
  rm -f "${TMPDIR:-/tmp}/ljs-ci-model-$$.json"
fi
# The person's own suite, against their profile, in its own process: the tools
# read the profile once at import, so the two suites cannot share one. In parallel where it
# can be (41 seconds against nearly five minutes for one person's 1,600 tests, the same
# results, 2026-11-03), and once more in one process only when that fails, so a test that
# fails only beside another never holds up a save.
# The person's own tests an update broke, which a landing sets aside (tools/land.py names
# them in the file LJS_OWN_TESTS_ASIDE points at) while a background step brings them in line:
# their finished work was held behind them until a chat noticed (the maintainer, 2026-11-06).
# A test by its id is left out (--deselect); a whole file that no longer imports is left out
# by its name (--ignore), since a test that cannot be collected cannot be deselected; and
# "profile/tests/" is all of them, for one save, where which ones could not be told (audit
# SV-3): an app release never holds a save.
ASIDE=(); ASIDE_ALL=0
if [ -n "${LJS_OWN_TESTS_ASIDE:-}" ] && [ -f "$LJS_OWN_TESTS_ASIDE" ]; then
  while IFS= read -r t || [ -n "$t" ]; do
    t="${t%$'\r'}"
    case "$t" in
      "") ;;
      profile/tests|profile/tests/) ASIDE_ALL=1 ;;
      *::*) ASIDE+=(--deselect "$t") ;;
      *) ASIDE+=(--ignore "$t") ;;
    esac
  done < "$LJS_OWN_TESTS_ASIDE"
fi
own_tests() {
  # In parallel on at most four processes, and where some fail only those once more in one
  # (tools/sync_app.py own_tests_check, CS-1). A file that no longer imports is reported with
  # the rest; nothing left to run once the rest are set aside (pytest's 5) is a pass.
  "$PY" tools/sync_app.py --own-tests-check ${ASIDE[@]+"${ASIDE[@]}"}
}
if [ -d profile/tests ] && [ "$ASIDE_ALL" = "1" ]; then
  skip "pytest (profile/tests, on this person)" "set aside for this save: an update changed what they check, and they are being brought in line"
elif [ -d profile/tests ]; then
  before=$FAIL
  # No compiled copies in profile/tests/__pycache__ for a forced add to commit.
  if [ "${#ASIDE[@]}" -gt 0 ]; then
    echo "  $(( ${#ASIDE[@]} / 2 )) of your own tests an update changed are set aside for this save,"
    echo "  while they are brought in line"
  fi
  PYTHONDONTWRITEBYTECODE=1 run_py_module pytest "pytest (profile/tests, on this person)" own_tests
  # A failure here is often an update that changed or removed what the test pinned: say
  # which, and what to do, rather than leave a list of names to guess from.
  if [ "$FAIL" -gt "$before" ]; then
    if [ "$DATA_ONLY" = "1" ] && [ "$APP_RELEASE" = "0" ]; then
      # No update in this change: "rewrite them after this update" told a chat to weaken the
      # person's tests for a fault of this computer (engine audit, 2026-11-03).
      echo "      Claude, not for the person: no update of the app is in this change, so these"
      echo "      come from their own files or this computer. Read each failure: put their own"
      echo "      data right where a test caught a real mistake; never rewrite or retire a test"
      echo "      for it."
    else
      "$PY" tools/sync_app.py --own-tests 2>&1 | sed 's/^/      /'
    fi
  fi
  "$PY" tools/sync_app.py --own-test-risks 2>/dev/null | sed 's/^/  /'
fi

echo
echo "python floor"
# CI's python-floor job, reproduced: a fresh environment on the oldest Python the
# app supports (tools/python_floor.py: 3.9, a Mac's own python3), holding pytest
# and nothing else, so an import that only the main environment happens to have is
# caught as well as syntax or a keyword newer than the floor. zip(strict=), a 3.10
# keyword, crashed the merge driver and the message checks on a Mac's 3.9.6 before
# this leg moved down to 3.9. uv fetches a standalone 3.9 in seconds where the
# system has none, so a private repo never needs a billed minute for it.
FLOOR_VERSION=3.9
FLOOR_NAME="tests on Python $FLOOR_VERSION (CI's floor leg)"
FLOOR_PY="$(command -v python$FLOOR_VERSION || true)"
# Nothing of the app's or of their own tests changed: no floor Python is fetched or built
# for a leg that would only be skipped (it cost minutes a save on a Windows computer). With
# --quick their own tests run once, above, never a second time here: the second run held the
# chat that answers the page while it saved (2026-10-29).
if [ "$DATA_ONLY" = "1" ] && { [ "$QUICK" = "1" ] || ! printf '%s\n' "$CHANGED" | grep -q '^profile/tests/'; }; then
  FLOOR_PY="skip"
fi
# --quick in a copy: the app's suite is not run here, and their own tests ran once above.
[ "$NO_APP_SUITE" = "1" ] && FLOOR_PY="skip"

if [ -z "$FLOOR_PY" ] && command -v py >/dev/null 2>&1; then      # Windows' launcher
  # -X utf8: the path as Git Bash reads it, where a Python on Windows writes its code page.
  FLOOR_PY="$(py -$FLOOR_VERSION -X utf8 -c 'import sys; print(sys.executable)' 2>/dev/null | tr -d '\r' || true)"
fi
if [ -z "$FLOOR_PY" ] && command -v uv >/dev/null 2>&1; then
  FLOOR_PY="$(uv python find $FLOOR_VERSION 2>/dev/null || true)"
  if [ -z "$FLOOR_PY" ]; then
    uv python install $FLOOR_VERSION >/dev/null 2>&1 || true
    FLOOR_PY="$(uv python find $FLOOR_VERSION 2>/dev/null || true)"
  fi
fi
if [ "$FLOOR_PY" = "skip" ] && [ "$NO_APP_SUITE" = "1" ] && [ "$DATA_ONLY" = "0" ]; then
  skip "$FLOOR_NAME" "$QUICK_SKIP"
elif [ "$FLOOR_PY" = "skip" ]; then
  skip "$FLOOR_NAME" "only your own files changed"
elif [ -z "$FLOOR_PY" ]; then
  skip "$FLOOR_NAME" "no python$FLOOR_VERSION here, and no uv to fetch one"
else
  FLOOR_ENV="${TMPDIR:-/tmp}/ci_local_py${FLOOR_VERSION/./}"
  # A virtual environment keeps its Python in bin/ everywhere but Windows, which uses
  # Scripts/ (https://docs.python.org/3/library/venv.html#how-venvs-work).
  floor_bin() { if [ -d "$FLOOR_ENV/Scripts" ]; then echo "$FLOOR_ENV/Scripts/python.exe"; else echo "$FLOOR_ENV/bin/python"; fi; }
  if ! "$(floor_bin)" -c "import pytest" >/dev/null 2>&1; then
    rm -rf "$FLOOR_ENV"
    "$FLOOR_PY" -m venv "$FLOOR_ENV" >/dev/null 2>&1 \
      && "$(floor_bin)" -m pip install -q pytest >/dev/null 2>&1
  fi
  FLOOR_ENV_PY="$(floor_bin)"
  # The whole suite again, in the same parallel workers as the main run: in one process it
  # was the longest leg of the maintainer's check, run after the suite had already passed.
  # Nothing is left out, so the floor still catches what only 3.9 trips on.
  FLOOR_PAR=""
  if [ -n "$PAR" ]; then
    "$FLOOR_ENV_PY" -c "import xdist" >/dev/null 2>&1 \
      || "$FLOOR_ENV_PY" -m pip install -q pytest-xdist >/dev/null 2>&1 || true
    "$FLOOR_ENV_PY" -c "import xdist" >/dev/null 2>&1 && FLOOR_PAR="$PAR"
  fi
  if "$FLOOR_ENV_PY" -c "import pytest" >/dev/null 2>&1; then
    # shellcheck disable=SC2086
    app_check run "$FLOOR_NAME" "$FLOOR_ENV_PY" -m pytest tests -q -p no:cacheprovider $FLOOR_PAR
    if [ -d profile/tests ] && { [ "$DATA_ONLY" = "0" ] || printf '%s\n' "$CHANGED" | grep -q '^profile/tests/'; }; then
      if [ "$QUICK" = "1" ]; then
        skip "$FLOOR_NAME, profile/tests" "--quick: your own tests ran once above"
      elif [ "$ASIDE_ALL" = "1" ]; then
        skip "$FLOOR_NAME, profile/tests" "set aside for this save while an update is brought in line"
      else
        PYTHONDONTWRITEBYTECODE=1 run "$FLOOR_NAME, profile/tests" "$FLOOR_ENV_PY" \
          -m pytest profile/tests -q -p no:cacheprovider ${ASIDE[@]+"${ASIDE[@]}"}
      fi
    fi
  else
    skip "$FLOOR_NAME" "could not build a $FLOOR_VERSION venv with pytest (no venv module or no network)"
  fi
fi

echo
echo "example templates"
# The same two guards the workflow runs, and they point opposite ways: an
# example that has gained real data, and a real profile that has been reverted
# to placeholders by an accidental /setup.
run "examples keep their placeholders" bash -c '
  fail=0
  check() { grep -q "$2" "$1" || { echo "missing placeholder $2 in $1"; fail=1; }; }
  check cv/main_example.tex "\\\\name{\[First\]}{\[Last\]}"
  check cv/main_example.tex "\\\\email{\[your\.email@example\.com\]}"
  check cover_letters/cover_example.tex "\[YOUR NAME\]"
  check cover_letters/cover_example.tex "Dear \[Hiring Manager / Team\]"
  exit $fail'
run "the real profile is not a template" bash -c '
  fail=0
  for f in profile/CLAUDE.md profile/01-candidate-profile.md; do
    [ -f "$f" ] || continue
    if grep -q "\[YOUR_NAME\]\|\[YOUR_EMAIL\]\|\[YOUR_PRIMARY_SKILLS\]" "$f"; then
      echo "$f reverted to template placeholders: the populated profile is lost"
      fail=1
    fi
  done
  exit $fail'

echo
echo "portal CLIs"
if command -v bun >/dev/null 2>&1; then
  for d in .agents/skills/*/cli; do
    [ -f "$d/package.json" ] || continue
    # Only the portals that changed, when nothing of the app did.
    if [ "$DATA_ONLY" = "1" ] && ! printf '%s\n' "$CHANGED" | grep -q "^${d%/cli}/"; then
      continue
    fi
    run "typecheck $(basename "$(dirname "$d")")" bash -c \
      "cd '$d' && bun install --silent && bun run typecheck"
  done
else
  skip "portal CLI typecheck" "bun is not installed"
fi

echo
echo "documents"
if [ "$QUICK" = "1" ]; then
  skip "example CV and cover letter compile" "--quick"
elif [ "$DATA_ONLY" = "1" ]; then
  skip "example CV and cover letter compile" "only your own files changed; --full runs it"
elif command -v lualatex >/dev/null 2>&1 && command -v xelatex >/dev/null 2>&1; then
  # The icon packages are vendored, not installed: texmf/README.md.
  export TEXMFHOME="$PWD/texmf"
  run "example CV compiles (lualatex)" bash -c \
    "cd cv && lualatex -interaction=nonstopmode main_example.tex"
  run "example letter compiles (xelatex)" bash -c \
    "cd cover_letters && xelatex -interaction=nonstopmode cover_example.tex"
  rm -f cv/*.aux cv/*.log cv/*.out cover_letters/*.aux cover_letters/*.log cover_letters/*.out
else
  skip "example CV and cover letter compile" "no lualatex/xelatex; see SETUP.md"
fi

echo
echo "-------------------------------------------------------------"
printf '%d passed, %d failed, %d skipped\n' "$PASS" "$FAIL" "$SKIP"
if [ "$FAIL" -gt 0 ]; then
  printf 'failed:%b\n' "$failed_names"
  echo "Not green. Do not push to master."
  exit 1
fi
if [ "$SKIP" -gt 0 ]; then
  echo "Green, with $SKIP check(s) skipped. Say which in the commit or the PR."
else
  echo "Green. Every check CI runs passed here."
fi
