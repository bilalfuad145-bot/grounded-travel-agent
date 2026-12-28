"""Offline project-structure and policy tests (no API calls required)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProjectStructureTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = [
            ROOT / "README.md",
            ROOT / "requirements.txt",
            ROOT / ".env.example",
            ROOT / ".gitignore",
            ROOT / "travel_planner_agent" / "__init__.py",
            ROOT / "travel_planner_agent" / "agent.py",
            ROOT / "travel_planner_agent" / "config.py",
            ROOT / "travel_planner_agent" / "demo_tools.py",
            ROOT / "travel_planner_agent" / "skills" / "travel-concierge" / "SKILL.md",
        ]
        for path in required:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())

    def test_agent_exports_root_agent_and_uses_mcp(self) -> None:
        source = (ROOT / "travel_planner_agent" / "agent.py").read_text(encoding="utf-8")
        self.assertRegex(source, r"(?m)^root_agent\s*=\s*Agent\(")
        self.assertIn("McpToolset", source)
        self.assertIn("StreamableHTTPConnectionParams", source)
        self.assertIn("search_places", source)
        self.assertIn("lookup_weather", source)
        self.assertIn("compute_routes", source)
        self.assertIn("additional_tools=[search_places, lookup_weather, compute_routes]", source)

    def test_demo_tools_are_explicitly_synthetic(self) -> None:
        tools = (ROOT / "travel_planner_agent" / "demo_tools.py").read_text(encoding="utf-8")
        self.assertEqual(tools.count('"status": "demo_only"'), 3)
        self.assertIn("not Google Maps data", tools)
        self.assertIn("not a weather service", tools)
        self.assertIn("not Google Maps route data", tools)

    def test_skill_has_frontmatter_and_verification_rules(self) -> None:
        skill = (
            ROOT / "travel_planner_agent" / "skills" / "travel-concierge" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\n"))
        self.assertIn("name: travel-concierge", skill)
        self.assertRegex(skill, r"(?m)^---\s*$")
        self.assertIn("Never invent a link", skill)
        self.assertIn("compute_routes", skill)

    def test_secrets_are_ignored_but_example_is_trackable(self) -> None:
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".env", gitignore)
        self.assertIn("!.env.example", gitignore)

    def test_example_does_not_contain_real_keys(self) -> None:
        env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
        self.assertRegex(env_example, r"GOOGLE_API_KEY=PASTE_YOUR_")
        self.assertRegex(env_example, r"GOOGLE_MAPS_API_KEY=PASTE_YOUR_")
        self.assertIn("TRAVEL_AGENT_MODE=demo", env_example)
        self.assertIn("GEMINI_PAID_SERVICE_CONFIRMED=false", env_example)
        self.assertNotRegex(env_example, r"(?m)^(GOOGLE_API_KEY|GOOGLE_MAPS_API_KEY)=(?!PASTE_YOUR_)[A-Za-z0-9_\-]{25,}$")


if __name__ == "__main__":
    unittest.main(verbosity=2)
