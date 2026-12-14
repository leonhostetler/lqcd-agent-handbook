"""The work-mode list is stated in three places that must agree, and its rule in one.

Canonical `AGENTS.md` (and its mirror) names the modes, `playbooks/start-session.md` names them
again, and `modes/` holds one document per mode. A mode added to one place and not the others
is silent: the session either never infers it or announces one it cannot load.

Work modes are inferred and announced, never asked for. `conventions/work-modes.md` owns that
rule and the three crossings that need operator confirmation, and every surface that used to
require a declaration must route to it instead.
"""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HANDBOOK_MODES = {"user", "developer"}


def mode_list(text: str, lead: str) -> set:
    normalized = " ".join(text.split())
    match = re.search(re.escape(lead) + r" ([a-z, ]+?)[.?]", normalized)
    if match is None:
        raise AssertionError(f"no mode list after {lead!r}")
    return {word for word in re.split(r",\s*(?:(?:or|and)\s+)?|\s+(?:or|and)\s+", match.group(1)) if word}


class WorkModeListTests(unittest.TestCase):
    def test_entrypoint_playbook_and_mode_documents_agree(self):
        entrypoint = mode_list((ROOT / "AGENTS.md").read_text(), "Work modes:")
        playbook = mode_list(
            (ROOT / "playbooks/start-session.md").read_text(),
            "The work modes are",
        )
        documents = {path.stem for path in (ROOT / "modes").glob("*.md")} - HANDBOOK_MODES
        self.assertEqual(entrypoint, playbook)
        self.assertEqual(entrypoint, documents)

    def test_list_parser_is_not_vacuous(self):
        self.assertEqual(
            mode_list("Work modes: a, b, or c.", "Work modes:"),
            {"a", "b", "c"},
        )
        self.assertEqual(mode_list("The work modes are a, b, and c.", "The work modes are"), {"a", "b", "c"})
        with self.assertRaises(AssertionError):
            mode_list("no list here", "Work modes:")

    def test_work_mode_names_do_not_echo_the_handbook_modes(self):
        # A work mode whose name shares a stem with a handbook mode lets a stated work
        # mode be read as a grant of handbook write access.
        documents = {path.stem for path in (ROOT / "modes").glob("*.md")} - HANDBOOK_MODES
        for work_mode in documents:
            for handbook_mode in HANDBOOK_MODES:
                self.assertNotEqual(work_mode[:5], handbook_mode[:5], work_mode)

    def test_every_work_mode_routes_to_batch_scripts_and_repeated_work(self):
        documents = {path.stem for path in (ROOT / "modes").glob("*.md")} - HANDBOOK_MODES
        for mode in documents:
            text = (ROOT / "modes" / f"{mode}.md").read_text()
            self.assertIn("conventions/batch-scripts.md", text, mode)
            self.assertIn("conventions/repeated-work.md", text, mode)


class WorkModeInferenceTests(unittest.TestCase):
    LEAF = "conventions/work-modes.md"
    RETIRED = (
        "explicitly declares a different work mode",
        "requires another explicit operator declaration",
        "until the operator explicitly declares",
        "ask only for the current work mode",
        "which current work mode applies",
        "Exactly one work mode is current",
    )

    def surfaces(self) -> dict:
        paths = [
            "AGENTS.md",
            "CLAUDE.md",
            "README.md",
            "playbooks/start-session.md",
            ".claude/skills/lqcd-start-session/SKILL.md",
            ".agents/skills/lqcd-start-session/SKILL.md",
        ]
        paths += [str(path.relative_to(ROOT)) for path in (ROOT / "modes").glob("*.md")]
        return {path: " ".join((ROOT / path).read_text().split()) for path in paths}

    def test_no_surface_still_requires_a_declared_work_mode(self):
        for path, text in self.surfaces().items():
            for phrase in self.RETIRED:
                self.assertNotIn(phrase, text, path)

    def test_retired_phrases_are_not_vacuous(self):
        # Each phrase was the live rule; one that never matched would guard nothing.
        old = "Exactly one work mode is current: a. It changes only when the operator explicitly declares a different work mode."
        self.assertTrue(any(phrase in old for phrase in self.RETIRED))

    def test_entrypoint_playbook_and_work_modes_route_to_the_leaf(self):
        documents = {path.stem for path in (ROOT / "modes").glob("*.md")} - HANDBOOK_MODES
        for path in ["AGENTS.md", "playbooks/start-session.md"] + [f"modes/{mode}.md" for mode in sorted(documents)]:
            self.assertIn(self.LEAF, (ROOT / path).read_text(), path)

    def test_startup_asks_about_the_work_and_never_the_mode(self):
        playbook = " ".join((ROOT / "playbooks/start-session.md").read_text().split())
        self.assertIn("Do not ask for a work mode", playbook)
        self.assertIn("name that action and ask whether the operator wants to do it", playbook)
        self.assertIn("ask what the operator wants to work on", playbook)
        self.assertIn("Do not begin the action before the operator answers", playbook)
        self.assertIn("ask what to work on", " ".join((ROOT / "AGENTS.md").read_text().split()))

    def test_leaf_names_the_three_confirmed_crossings(self):
        leaf = " ".join((ROOT / self.LEAF).read_text().split())
        for crossing in (
            "Changing a frozen benchmark contract",
            "Changing a settled production candidate",
            "Moving from analysis-only to hands-on",
        ):
            self.assertIn(crossing, leaf)
        self.assertIn("no work mode", leaf)
        self.assertIn("An operator statement of the mode wins", leaf)


if __name__ == "__main__":
    unittest.main()
