import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
SKILLS = ROOT / "plugins" / "toolkit" / "skills"
RESEARCH_SKILL = ROOT / ".claude" / "skills" / "research" / "SKILL.md"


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
    def test_setup_skill_is_user_only_and_allows_only_read_only_commands(self):
        path = SKILLS / "setup" / "SKILL.md"
        self.assertIn("disable-model-invocation: true", frontmatter(path))
        self.assertEqual(allowed_tools(path), [
            f'Bash(python3 "${{CLAUDE_PLUGIN_ROOT}}/scripts/setup.py" {command} *)' for command in ("scan", "recommend")
        ])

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


    def ask_text(self):
        return (SKILLS / "ask" / "SKILL.md").read_text(encoding="utf-8")

    def test_ask_skill_quotes_placeholders_in_preapproved_commands(self):
        # 확인 창 없이 도는 명령에 클로드가 채우는 자리(<…>)는 작은따옴표 안에 둔다. $( ) 같은 것이 풀리지 않게.
        text = self.ask_text()
        lines = [l for l in text.splitlines() if l.strip().startswith('python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ask.py"')]
        self.assertTrue(lines)
        for line in lines:
            self.assertNotIn("<", re.sub(r"'[^']*'", "", line), line)
        step5 = text.split("## 5.")[1].split("## 6.")[0]
        self.assertIn("영어 소문자, 숫자, 하이픈", step5)

    def test_ask_skill_keeps_unconfirmed_install_text_out(self):
        text = self.ask_text()
        step4 = text.split("## 4.")[1].split("## 5.")[0]
        self.assertIn("공식 저장소의 안내와 같은지", step4)
        step6 = text.split("## 6.")[1].split("## 7.")[0]
        self.assertIn("확인하지 못했다고 보고하면", step6)
        self.assertIn("확인하는 에이전트가 공식 안내에서 옮겨 준 글로만", step6)

    def test_research_skill_is_user_only_and_allows_only_reads(self):
        lines = frontmatter(RESEARCH_SKILL)
        self.assertIn("name: research", lines)
        self.assertIn("disable-model-invocation: true", lines)
        script = "python3 plugins/toolkit/scripts/"
        self.assertEqual(allowed_tools(RESEARCH_SKILL), [
            f"Bash({script}research.py scan *)",
            f"Bash({script}research.py changelog *)",
            f"Bash({script}research.py plugins *)",
            f"Bash({script}research.py changes *)",
            f"Bash({script}ask.py find *)",
        ])

    def test_research_skill_quotes_placeholders(self):
        # 확인 창 없이 도는 명령에 클로드가 채우는 자리(<…>)는 작은따옴표 안에 둔다. $( ) 같은 것이 풀리지 않게.
        text = RESEARCH_SKILL.read_text(encoding="utf-8")
        lines = [l for l in text.splitlines() if l.strip().startswith("python3 plugins/toolkit/scripts/")]
        self.assertGreater(len(lines), 5)
        for line in lines:
            self.assertNotIn("<", re.sub(r"'[^']*'", "", line), line)

    def test_research_skill_guards(self):
        text = RESEARCH_SKILL.read_text(encoding="utf-8")
        for needed in ("git branch --no-merged main", "조사만 함", "research.py changes --base main",
                       "묻지 않는다", "research.py record", "--state-id", "⚠"):
            self.assertIn(needed, text)

if __name__ == "__main__":
    unittest.main()
