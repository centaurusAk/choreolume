#!/usr/bin/env python3
"""Portability, downstream skill installation, rollback, and smoke tests for ChoreoLume."""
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
    def test_discover_six_core_skills(self) -> None:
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

    def test_doctor_and_manifest_valid(self) -> None:
        doc = choreolume_ctl.run_doctor()
        self.assertTrue(doc["core_toolkit_ready"])
        self.assertTrue(doc["dependencies_manifest_valid"])
        deps = json.loads((ROOT / "DEPENDENCIES.json").read_text(encoding="utf-8"))
        self.assertEqual(deps["name"], "choreolume")
        self.assertEqual(len(deps["core_skills"]), 6)

    def test_downstream_selective_install_and_safe_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td)
            res = choreolume_ctl.init_downstream(
                dest,
                ["art-direction-planning", "visual-critic"],
                include_scripts=True,
                dry_run=False,
            )
            self.assertEqual(res["skills"], ["art-direction-planning", "visual-critic"])
            skill_a = dest / ".agents" / "skills" / "art-direction-planning" / "SKILL.md"
            skill_v = dest / ".agents" / "skills" / "visual-critic" / "SKILL.md"
            script = dest / ".agents" / "choreolume" / "scripts" / "image_sanity_check.py"
            self.assertTrue(skill_a.exists())
            self.assertTrue(skill_v.exists())
            self.assertTrue(script.exists())
            self.assertFalse((dest / ".agents" / "skills" / "blender-production-tech-art").exists())

            # Simulate user customization: rollback must preserve user-modified file
            skill_a.write_text("custom user edit\n", encoding="utf-8")
            rm_res = choreolume_ctl.remove_downstream(dest, force=False, dry_run=False)
            self.assertTrue(skill_a.exists())
            self.assertFalse(skill_v.exists())
            self.assertIn(".agents/skills/art-direction-planning/SKILL.md", rm_res["skipped_modified"])

            # Forced rollback removes remainder cleanly
            choreolume_ctl.remove_downstream(dest, force=True, dry_run=False)
            self.assertFalse(skill_a.exists())
            self.assertFalse((dest / ".agents" / "choreolume-lock.json").exists())

    def test_smoke_gate_passes(self) -> None:
        res = choreolume_ctl.run_smoke()
        self.assertTrue(res["ok"])


if __name__ == "__main__":
    unittest.main()
