"""Exercise release control flow against a fake GitHub provider; no network."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/publish_release.sh"

FAKE_GH = r'''#!/usr/bin/env python3
import json
import os
import pathlib
import sys
scenario = os.environ["SCENARIO"]
sha = os.environ["GITHUB_SHA"]
tag = "v9.8.7"
digest = os.environ["ZIP_DIGEST"]
state_path = pathlib.Path(os.environ["FAKE_STATE"])
state = json.loads(state_path.read_text()) if state_path.exists() else {}
args = sys.argv[1:]
def save():
    state_path.write_text(json.dumps(state))
def emit(obj):
    print(json.dumps(obj))
def write(action):
    state.setdefault("writes", []).append(action)
    save()
if args[:2] == ["release", "upload"]:
    assert args[2] == tag and args[-1] == os.environ["GITHUB_REPOSITORY"]
    assert "--clobber" not in args
    write("upload")
    state["asset"] = True
    save()
elif args[0] == "api":
    if "--method" in args:
        method = args[args.index("--method") + 1]
        endpoint = args[args.index("--method") + 2]
        if method == "POST" and endpoint.endswith("/git/refs"):
            assert "sha=" + sha in args and "ref=refs/tags/" + tag in args
            write("tag")
            state["tag"] = True
            save()
            emit({})
        elif method == "POST" and endpoint.endswith("/releases"):
            body = json.load(sys.stdin)
            assert body["tag_name"] == tag and body["target_commitish"] == sha
            assert body["draft"] is True and state.get("tag")
            write("draft")
            state["draft"] = True
            save()
            emit({"id": 123, **body})
        elif method == "PATCH" and endpoint.endswith("/releases/123"):
            assert state.get("asset") and state.get("draft")
            assert "draft=false" in args
            write("publish")
            state["draft"] = False
            save()
            emit({})
        else:
            raise AssertionError(args)
    elif args[1] == "--paginate":
        if scenario == "release-read-error":
            sys.exit(1)
        if scenario == "existing-release":
            print(tag)
    elif args[1].endswith("/git/ref/heads/main"):
        print("0" * 40 if scenario == "main-advanced" else sha)
    elif "/actions/workflows/build.yml/runs?" in args[1]:
        run = {"head_sha": sha, "head_branch": "main", "event": "push", "run_number": 1,
               "run_attempt": 1, "status": "completed", "conclusion": "success"}
        if scenario == "build-failed":
            run["conclusion"] = "failure"
        if scenario == "build-stale":
            run["head_sha"] = "0" * 40
        if scenario == "build-rerun-failed":
            emit({"workflow_runs": [run, dict(run, run_attempt=2, conclusion="failure")]})
        else:
            emit({"workflow_runs": [] if scenario == "no-build" else [run]})
    elif "/git/matching-refs/tags/" in args[1]:
        emit([{"ref": "refs/tags/" + tag}] if scenario == "existing-tag" else [])
    elif args[1].endswith("/git/ref/tags/" + tag):
        assert state.get("tag")
        changed = scenario == "tag-changed" and state.get("asset")
        emit({"object": {"type": "commit", "sha": "0" * 40 if changed else sha}})
    elif args[1].endswith("/releases/123"):
        assert state.get("asset")
        emit({"tag_name": tag, "target_commitish": sha, "draft": state["draft"],
              "assets": [{"name": "AredeDisplay-9.8.7.zip", "state": "uploaded",
                          "digest": "sha256:" + ("0" * 64 if scenario == "bad-asset" else digest)}]})
    else:
        raise AssertionError(args)
else:
    raise AssertionError(args)
'''


class PublishReleaseTests(unittest.TestCase):
    def run_case(self, scenario="ok", mode="publish", **overrides):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            fake = root / "gh"
            fake.write_text(FAKE_GH)
            fake.chmod(0o755)
            asset = root / "AredeDisplay-9.8.7.zip"
            asset.write_bytes(b"qualified build")
            notes = root / "release-notes.md"
            notes.write_text("Release notes")
            digest = hashlib.sha256(asset.read_bytes()).hexdigest()
            state = root / "state.json"
            env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}",
                       VERSION="9.8.7", GITHUB_REPOSITORY="test/fixture",
                       GITHUB_REF="refs/heads/main",
                       GITHUB_SHA=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                       SCENARIO=scenario, FAKE_STATE=str(state), ZIP_DIGEST=digest)
            env.pop("GH_TOKEN", None)
            env.pop("GITHUB_TOKEN", None)
            env.update(overrides)
            result = subprocess.run([str(SCRIPT), mode, str(asset), str(notes),
                                     overrides.get("EXPECTED_DIGEST", digest)],
                                    cwd=ROOT, env=env, capture_output=True, text=True)
            writes = json.loads(state.read_text()).get("writes", []) if state.exists() else []
            return result, writes

    def test_preflight_read_only(self):
        r, writes = self.run_case(mode="preflight")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(writes, [])

    def test_publish_exact_asset(self):
        r, writes = self.run_case()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("RELEASE=PASS", r.stdout)
        self.assertEqual(writes, ["tag", "draft", "upload", "publish"])

    def test_existing_objects_and_unknown_provider_state(self):
        for scenario in ("existing-tag", "existing-release", "release-read-error",
                         "main-advanced", "build-failed", "build-stale", "no-build",
                         "build-rerun-failed"):
            with self.subTest(scenario=scenario):
                r, writes = self.run_case(scenario)
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(writes, [])

    def test_wrong_ref_version_and_zip(self):
        for changes in ({"GITHUB_REF": "refs/heads/other"}, {"VERSION": "9.08.7"},
                        {"VERSION": "9.8.7\nextra=value"}, {"GITHUB_SHA": "0" * 40},
                        {"EXPECTED_DIGEST": "0" * 64}):
            with self.subTest(changes=changes):
                r, writes = self.run_case(**changes)
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(writes, [])

    def test_bad_draft_asset_or_changed_tag_never_publishes(self):
        for scenario in ("bad-asset", "tag-changed"):
            with self.subTest(scenario=scenario):
                r, writes = self.run_case(scenario)
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(writes, ["tag", "draft", "upload"])


if __name__ == "__main__":
    unittest.main()
