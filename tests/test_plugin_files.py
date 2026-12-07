import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
SKILLS = ROOT / "plugins" / "toolkit" / "skills"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def frontmatter(path):
    """SKILL.md 맨 위 항목 구역(--- 사이)의 줄들."""
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "---", path
    return lines[1:lines.index("---", 1)]


def allowed_tools(path):
    """allowed-tools 값. 한 줄 꼴이면 그 글 하나, 목록 꼴(- 로 시작하는 줄)이면 줄마다 하나."""
    lines = frontmatter(path)
    for i, line in enumerate(lines):
        if not line.startswith("allowed-tools:"):
            continue
        value = line.split(":", 1)[1].strip()
        if value:
            return [value]
        tools = []
        for item in lines[i + 1:]:
            if not item.startswith((" ", "-")):
                break
            if item.strip().startswith("- "):
                tools.append(item.strip()[2:].strip())
        return tools
    return []


class PluginFilesTest(unittest.TestCase):
    def plugin_dir(self):
        plugins = read_json(MARKETPLACE)["plugins"]
        self.assertEqual(len(plugins), 1)
        return plugins[0], ROOT / plugins[0]["source"]

    def test_marketplace_points_to_existing_plugin_dir(self):
        entry, folder = self.plugin_dir()
        self.assertTrue(entry["source"].startswith("./"))
        self.assertNotIn("..", entry["source"])
        self.assertTrue((folder / ".claude-plugin" / "plugin.json").is_file())

    def test_plugin_name_matches_and_has_no_version(self):
        entry, folder = self.plugin_dir()
        plugin = read_json(folder / ".claude-plugin" / "plugin.json")
        self.assertEqual(entry["name"], "toolkit")
        self.assertEqual(plugin["name"], "toolkit")
        self.assertNotIn("version", plugin)

    def test_plugin_name_has_no_reserved_prefix(self):
        entry, folder = self.plugin_dir()
        names = [read_json(MARKETPLACE)["name"], entry["name"], read_json(folder / ".claude-plugin" / "plugin.json")["name"]]
        for name in names:
            self.assertFalse(name.startswith(("claude-", "anthropic-")), name)


class SkillFilesTest(unittest.TestCase):
    def test_setup_skill_is_user_only_and_allows_only_recommend(self):
        path = SKILLS / "setup" / "SKILL.md"
        self.assertIn("disable-model-invocation: true", frontmatter(path))
        self.assertEqual(allowed_tools(path), ['Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/setup.py" recommend *)'])

    def test_ask_skill_allows_only_read_only_commands(self):
        path = SKILLS / "ask" / "SKILL.md"
        expected = [
            f'Bash(python3 "${{CLAUDE_PLUGIN_ROOT}}/scripts/ask.py" {command} *)'
            for command in ("find", "list", "check-draft", "drafts")
        ]
        self.assertEqual(allowed_tools(path), expected)
        self.assertIn("name: ask", frontmatter(path))
        # 클로드가 알아서 부를 수 있게 둔다(계획의 "정한 값"). 막으려면 이 줄과 README를 같이 고친다.
        self.assertFalse(any(line.startswith("disable-model-invocation") for line in frontmatter(path)))


if __name__ == "__main__":
    unittest.main()
