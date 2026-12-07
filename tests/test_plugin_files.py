import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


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


if __name__ == "__main__":
    unittest.main()
