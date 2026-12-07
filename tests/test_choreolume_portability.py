#!/usr/bin/env python3
"""Portability, reference resolution, downstream conflict safety, rollback, and smoke tests for ChoreoLume."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import choreolume_ctl  # noqa: E402


class ChoreoLumePortabilityTests(unittest.TestCase):
    def test_discover_six_core_skills_and_generalized_art_direction(self) -> None:
        skills = choreolume_ctl.discover_skills()
        ids = [s["id"] for s in skills]
        self.assertEqual(
            ids,
            [
                "art-direction-planning",
                "blender-production-tech-art",
                "cinematography-camera",
                "creative-web-motion",
                "lighting-color-compositing",
                "visual-critic",
            ],
        )
        ad_text = (ROOT / ".agents" / "skills" / "art-direction-planning" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("approval gates", ad_text.lower())
        self.assertIn("separate explicit user approval", ad_text.lower())
        self.assertNotIn("For senior personal branding, maintain an *Editorial Executive* foundation", ad_text)

    def test_check_refs_and_doctor_no_broken_required_links(self) -> None:
        refs = choreolume_ctl.check_references()
        self.assertEqual(refs["broken_required_links"], [])
        self.assertIn("impeccable", refs["upstream_sources"])
        self.assertIn("gsap-skills", refs["upstream_sources"])
        # Verify missing upstream root reports missing_optional rather than crashing
        with tempfile.TemporaryDirectory() as missing_up:
            missing_refs = choreolume_ctl.check_references(Path(missing_up) / "absent")
            self.assertEqual(missing_refs["broken_required_links"], [])
            self.assertEqual(missing_refs["upstream_sources"]["gsap-skills"]["status"], "missing_optional")

        doc = choreolume_ctl.run_doctor()
        self.assertTrue(doc["core_toolkit_ready"])
        self.assertEqual(doc["version"], "0.1.5")
        self.assertFalse(doc["runtime_capabilities"]["wangp_external"]["inference_verified_by_doctor"])

        dry_fetch = choreolume_ctl.fetch_upstream(["gsap-skills"], dry_run=True)
        self.assertTrue(dry_fetch["dry_run"])
        self.assertEqual(dry_fetch["actions"][0]["id"], "gsap-skills")
        self.assertIn("summary", dry_fetch)

    def test_downstream_install_preserves_user_edits_unmanaged_files_and_adds_skills(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td)
            # Dry-run writes zero files
            dry = choreolume_ctl.init_downstream(
                dest, ["art-direction-planning"], include_scripts=True, include_refs=True, dry_run=True
            )
            self.assertTrue(dry["dry_run"])
            self.assertFalse((dest / ".agents").exists())

            # Real install creates skills, scripts, vendor/LICENSE, references, and dynamic 0.1.5 lockfile
            res1 = choreolume_ctl.init_downstream(
                dest, ["art-direction-planning"], include_scripts=True, include_refs=True, dry_run=False
            )
            self.assertEqual(res1["version"], "0.1.5")
            lock = json.loads((dest / ".agents" / "choreolume-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock["version"], "0.1.5")
            self.assertEqual(lock["installed_skills"], ["art-direction-planning"])
            self.assertTrue((dest / ".agents" / "choreolume" / "scripts" / "vendor" / "LICENSE").exists())
            self.assertTrue((dest / ".agents" / "choreolume" / "THIRD_PARTY_NOTICES.md").exists())
            self.assertTrue((dest / ".agents" / "choreolume" / "references" / "threshold-dolly-production-recipe.md").exists())

            # Adding an additional skill preserves management records for prior skill + scripts + refs
            res2 = choreolume_ctl.init_downstream(
                dest, ["visual-critic"], include_scripts=False, include_refs=True, dry_run=False
            )
            self.assertEqual(res2["all_managed_skills"], ["art-direction-planning", "visual-critic"])
            lock2 = json.loads((dest / ".agents" / "choreolume-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock2["installed_skills"], ["art-direction-planning", "visual-critic"])
            managed_paths = {e["path"] for e in lock2["managed_files"]}
            self.assertIn(".agents/skills/art-direction-planning/SKILL.md", managed_paths)
            self.assertIn(".agents/skills/visual-critic/SKILL.md", managed_paths)
            self.assertIn(".agents/choreolume/scripts/vendor/LICENSE", managed_paths)

            # User modifies a managed skill, script, and reference -> re-install MUST refuse overwrite cleanly
            skill_a = dest / ".agents" / "skills" / "art-direction-planning" / "SKILL.md"
            ref_file = dest / ".agents" / "choreolume" / "references" / "threshold-dolly-production-recipe.md"
            skill_a.write_text("user customized skill\n", encoding="utf-8")
            ref_file.write_text("user customized ref\n", encoding="utf-8")
            with self.assertRaises(FileExistsError) as ctx:
                choreolume_ctl.init_downstream(
                    dest, ["art-direction-planning"], include_scripts=True, include_refs=True, dry_run=False
                )
            err = json.loads(str(ctx.exception))
            conflict_paths = {c["path"]: c["reason"] for c in err["conflicts"]}
            self.assertEqual(conflict_paths[".agents/skills/art-direction-planning/SKILL.md"], "user_modified_file")
            self.assertEqual(conflict_paths[".agents/choreolume/references/threshold-dolly-production-recipe.md"], "user_modified_file")
            self.assertEqual(skill_a.read_text(encoding="utf-8"), "user customized skill\n")

            # Unmanaged file collision check on fresh skill/script/ref target
            unmanaged = dest / ".agents" / "skills" / "cinematography-camera" / "SKILL.md"
            unmanaged.parent.mkdir(parents=True, exist_ok=True)
            unmanaged.write_text("my custom local skill\n", encoding="utf-8")
            with self.assertRaises(FileExistsError) as ctx2:
                choreolume_ctl.init_downstream(dest, ["cinematography-camera"], include_scripts=False, include_refs=False, dry_run=False)
            err2 = json.loads(str(ctx2.exception))
            self.assertEqual(err2["conflicts"][0]["reason"], "unmanaged_file_exists")
            self.assertEqual(unmanaged.read_text(encoding="utf-8"), "my custom local skill\n")

            # Safe rollback preserves user-edited files and skips deleting unmanaged file
            rm_res = choreolume_ctl.remove_downstream(dest, force=False, dry_run=False)
            self.assertTrue(skill_a.exists())
            self.assertTrue(ref_file.exists())
            self.assertFalse((dest / ".agents" / "skills" / "visual-critic" / "SKILL.md").exists())
            self.assertIn(".agents/skills/art-direction-planning/SKILL.md", rm_res["skipped_modified"])
            self.assertTrue(unmanaged.exists())

            # Corrupt lockfile fails ownership validation
            (dest / ".agents" / "choreolume-lock.json").write_text('{"toolkit": "other"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                choreolume_ctl.init_downstream(dest, ["visual-critic"], include_scripts=False, include_refs=False, dry_run=False)

    def test_smoke_gate_passes(self) -> None:
        res = choreolume_ctl.run_smoke()
        self.assertTrue(res["ok"])

    @staticmethod
    def _init_git_repo(repo: Path, commits: list[tuple[str, str]]) -> list[str]:
        repo.mkdir(parents=True, exist_ok=True)
        env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "ChoreoLume Test",
            "GIT_AUTHOR_EMAIL": "test@choreolume.local",
            "GIT_COMMITTER_NAME": "ChoreoLume Test",
            "GIT_COMMITTER_EMAIL": "test@choreolume.local",
        }
        subprocess.run(["git", "init", str(repo)], check=True, capture_output=True, env=env)
        subprocess.run(["git", "-C", str(repo), "branch", "-M", "main"], check=True, capture_output=True, env=env)
        shas: list[str] = []
        for fname, content in commits:
            fpath = repo / fname
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_text(content, encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", fname], check=True, capture_output=True, env=env)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", f"commit {fname}"], check=True, capture_output=True, env=env)
            head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True, env=env).stdout.strip()
            shas.append(head)
        return shas

    def test_check_refs_rejects_incomplete_and_wrong_commit_checkouts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            origin_ok = td_path / "origin_ok"
            shas = self._init_git_repo(
                origin_ok,
                [
                    ("skills/threejs-shaders/SKILL.md", "v1"),
                    ("skills/gsap-scrolltrigger/SKILL.md", "v2"),
                ],
            )
            up_root = td_path / "upstream"
            up_root.mkdir()

            # Valid exact pin (c2)
            valid_dir = up_root / "gsap-skills"
            subprocess.run(["git", "clone", str(origin_ok), str(valid_dir)], check=True, capture_output=True)

            # Wrong commit (c1 instead of c2) — target file physically exists on disk, still MUST be rejected
            wrong_dir = up_root / "threejs-skills"
            subprocess.run(["git", "clone", str(origin_ok), str(wrong_dir)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(wrong_dir), "checkout", "--detach", shas[0]], check=True, capture_output=True)

            # Incomplete non-git dir (file physically exists, still MUST NEVER report as available)
            inc_ref = up_root / "impeccable" / ".agents" / "skills" / "impeccable" / "reference" / "animate.md"
            inc_ref.parent.mkdir(parents=True, exist_ok=True)
            inc_ref.write_text("partial", encoding="utf-8")

            # Dirty checkout at pinned commit
            dirty_dir = up_root / "blender-ai-plugin"
            subprocess.run(["git", "clone", str(origin_ok), str(dirty_dir)], check=True, capture_output=True)
            (dirty_dir / "skills" / "gsap-scrolltrigger" / "SKILL.md").write_text("user tweak", encoding="utf-8")

            fake_deps = {
                "version": "0.1.5",
                "upstream_skill_sources": [
                    {"name": "gsap-skills", "url": str(origin_ok), "commit": shas[1], "license": "MIT", "status": "reference_adapted"},
                    {"name": "threejs-skills", "url": str(origin_ok), "commit": shas[1], "license": "MIT", "status": "reference_adapted"},
                    {"name": "impeccable", "url": str(origin_ok), "commit": shas[1], "license": "Apache-2.0", "status": "reference_adapted"},
                    {"name": "blender-ai-plugin", "url": str(origin_ok), "commit": shas[1], "license": "MIT", "status": "optional_upstream_clone"},
                ],
            }
            with mock.patch.object(choreolume_ctl, "_read_deps", return_value=fake_deps):
                refs = choreolume_ctl.check_references(up_root)

            self.assertEqual(refs["upstream_sources"]["gsap-skills"]["status"], "available")
            self.assertTrue(refs["upstream_sources"]["gsap-skills"]["commit_matches"])
            self.assertEqual(refs["upstream_sources"]["threejs-skills"]["status"], "wrong_commit")
            self.assertFalse(refs["upstream_sources"]["threejs-skills"]["commit_matches"])
            self.assertEqual(refs["upstream_sources"]["impeccable"]["status"], "incomplete_or_non_git")
            self.assertEqual(refs["upstream_sources"]["blender-ai-plugin"]["status"], "available_modified")
            web_refs = {e["link"]: e for e in refs["skill_references"]["creative-web-motion"]}
            self.assertTrue(web_refs["../../../upstream/gsap-skills/skills/gsap-scrolltrigger/SKILL.md"]["available"])
            self.assertFalse(web_refs["../../../upstream/impeccable/.agents/skills/impeccable/reference/animate.md"]["available"])
            self.assertFalse(web_refs["../../../upstream/threejs-skills/skills/threejs-shaders/SKILL.md"]["available"])

    def test_fetch_upstream_pin_fidelity_partial_failure_continuation_and_preservation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            origin_a = td_path / "origin_a"
            sha_a = self._init_git_repo(origin_a, [("a.txt", "at-head")])[0]
            origin_b = td_path / "origin_b"
            shas_b = self._init_git_repo(origin_b, [("b.txt", "pinned-v1"), ("b.txt", "newer-head-v2")])
            origin_d = td_path / "origin_d"
            sha_d = self._init_git_repo(origin_d, [("d.txt", "good-repo-after-failure")])[0]

            dest_up = td_path / "upstream_dest"
            fake_deps = {
                "version": "0.1.5",
                "upstream_skill_sources": [
                    {"name": "pin-head", "url": origin_a.as_uri(), "commit": sha_a, "license": "MIT"},
                    {"name": "historical-pin", "url": origin_b.as_uri(), "commit": shas_b[0], "license": "MIT"},
                    {"name": "bad-pin", "url": origin_a.as_uri(), "commit": "deadbeef" * 5, "license": "MIT"},
                    {"name": "after-failure", "url": origin_d.as_uri(), "commit": sha_d, "license": "MIT"},
                ],
            }

            with mock.patch.object(choreolume_ctl, "_read_deps", return_value=fake_deps):
                res = choreolume_ctl.fetch_upstream(["all"], dest=dest_up, retry_backoff=0.0)

            self.assertFalse(res["ok"])
            self.assertEqual(res["summary"]["acquired_ids"], ["pin-head", "historical-pin", "after-failure"])
            self.assertEqual(res["summary"]["failed_ids"], ["bad-pin"])
            # Historical pin checked out exact commit, NOT newer HEAD
            self.assertEqual((dest_up / "historical-pin" / "b.txt").read_text(encoding="utf-8"), "pinned-v1")
            # Failed pin left NO incomplete target directory behind
            self.assertFalse((dest_up / "bad-pin").exists())
            # Independent downstream repo still acquired after bad-pin failed
            self.assertEqual((dest_up / "after-failure" / "d.txt").read_text(encoding="utf-8"), "good-repo-after-failure")

            # Re-run on clean already_at_pin + dirty preserved + non-git blocked
            (dest_up / "historical-pin" / "b.txt").write_text("user-local-edit", encoding="utf-8")
            (dest_up / "bad-pin").mkdir()
            (dest_up / "bad-pin" / "user_note.txt").write_text("keep-me", encoding="utf-8")

            with mock.patch.object(choreolume_ctl, "_read_deps", return_value=fake_deps):
                res2 = choreolume_ctl.fetch_upstream(["all"], dest=dest_up, retry_backoff=0.0)

            states2 = {a["id"]: a["state"] for a in res2["actions"]}
            self.assertEqual(states2["pin-head"], "already_at_pin")
            self.assertEqual(states2["historical-pin"], "preserved_modified")
            self.assertEqual(states2["bad-pin"], "failed")
            self.assertEqual((dest_up / "historical-pin" / "b.txt").read_text(encoding="utf-8"), "user-local-edit")
            self.assertEqual((dest_up / "bad-pin" / "user_note.txt").read_text(encoding="utf-8"), "keep-me")

            # Clean wrong-commit checkout updates cleanly to exact pinned SHA
            wrong_clean = dest_up / "wrong-clean"
            subprocess.run(["git", "clone", origin_b.as_uri(), str(wrong_clean)], check=True, capture_output=True)
            self.assertEqual((wrong_clean / "b.txt").read_text(encoding="utf-8"), "newer-head-v2")
            fake_deps_update = {
                "version": "0.1.5",
                "upstream_skill_sources": [
                    {"name": "wrong-clean", "url": origin_b.as_uri(), "commit": shas_b[0], "license": "MIT"},
                ],
            }
            with mock.patch.object(choreolume_ctl, "_read_deps", return_value=fake_deps_update):
                res3 = choreolume_ctl.fetch_upstream(["wrong-clean"], dest=dest_up, retry_backoff=0.0)
            self.assertTrue(res3["ok"])
            self.assertEqual(res3["actions"][0]["state"], "updated_to_pin")
            self.assertEqual((wrong_clean / "b.txt").read_text(encoding="utf-8"), "pinned-v1")

    def test_git_bounded_retries_transient_vs_permanent(self) -> None:
        transient_fail = subprocess.CompletedProcess(["git"], 128, "", "fatal: unable to access '...': Recv failure: Connection reset by peer")
        permanent_fail = subprocess.CompletedProcess(["git"], 128, "", "fatal: remote error: upload-pack: not our ref deadbeef")
        success = subprocess.CompletedProcess(["git"], 0, "ok\n", "")

        with mock.patch("subprocess.run", side_effect=[transient_fail, transient_fail, success]) as m_run:
            out = choreolume_ctl._run_git_with_retry(["ls-remote", "https://example.invalid/repo.git"], max_retries=2, retry_backoff=0.0)
            self.assertEqual(out.stdout, "ok\n")
            self.assertEqual(m_run.call_count, 3)

        with mock.patch("subprocess.run", side_effect=[permanent_fail, success]) as m_perm:
            with self.assertRaises(RuntimeError):
                choreolume_ctl._run_git_with_retry(["fetch", "origin", "deadbeef"], max_retries=2, retry_backoff=0.0)
            self.assertEqual(m_perm.call_count, 1)


if __name__ == "__main__":
    unittest.main()
