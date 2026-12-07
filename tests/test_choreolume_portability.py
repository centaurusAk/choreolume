#!/usr/bin/env python3
"""Portability, reference resolution, downstream conflict safety, rollback, and smoke tests for ChoreoLume."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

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
        self.assertEqual(doc["version"], "0.1.4")
        self.assertFalse(doc["runtime_capabilities"]["wangp_external"]["inference_verified_by_doctor"])

        dry_fetch = choreolume_ctl.fetch_upstream(["gsap-skills"], dry_run=True)
        self.assertTrue(dry_fetch["dry_run"])
        self.assertEqual(dry_fetch["actions"][0]["id"], "gsap-skills")

    def test_downstream_install_preserves_user_edits_unmanaged_files_and_adds_skills(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td)
            # Dry-run writes zero files
            dry = choreolume_ctl.init_downstream(
                dest, ["art-direction-planning"], include_scripts=True, include_refs=True, dry_run=True
            )
            self.assertTrue(dry["dry_run"])
            self.assertFalse((dest / ".agents").exists())

            # Real install creates skills, scripts, vendor/LICENSE, references, and dynamic 0.1.4 lockfile
            res1 = choreolume_ctl.init_downstream(
                dest, ["art-direction-planning"], include_scripts=True, include_refs=True, dry_run=False
            )
            self.assertEqual(res1["version"], "0.1.4")
            lock = json.loads((dest / ".agents" / "choreolume-lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock["version"], "0.1.4")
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


if __name__ == "__main__":
    unittest.main()
