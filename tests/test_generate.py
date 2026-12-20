import tempfile
import tomllib
import unittest
from pathlib import Path

from rattle_boot import cli, templates


class GenerateTests(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def test_files_and_manifest(self):
        files = cli.generate("my-app", self.tmp / "my-app")
        self.assertEqual(sorted(p.name for p in files), [".gitignore", "README.md", "Rattle.toml", "application.toml", "main.rs"])
        m = tomllib.loads((self.tmp / "my-app/Rattle.toml").read_text())
        self.assertEqual(m["package"]["name"], "my-app")
        self.assertEqual(m["package"]["kind"], "bin")
        self.assertEqual(sorted(m["dependencies"]), ["rattle-core", "rattle-http", "rattle-log", "rattle-web"])
        self.assertEqual(m["registries"]["default"], templates.REGISTRY)

    def test_no_placeholders_left(self):
        cli.generate("x1", self.tmp / "x1")
        for p in (self.tmp / "x1").rglob("*"):
            if p.is_file():
                self.assertNotIn("@NAME@", p.read_text())
                self.assertNotIn("@REGISTRY@", p.read_text())

    def test_default_config_parses_and_has_documented_keys(self):
        cli.generate("x1", self.tmp / "x1")
        c = tomllib.loads((self.tmp / "x1/config/application.toml").read_text())
        self.assertEqual(c["server"]["port"], 8080)
        self.assertEqual(c["log"]["format"], "logfmt")

    def test_every_setting_in_the_code_exists_in_the_config(self):
        cli.generate("x1", self.tmp / "x1")
        c = tomllib.loads((self.tmp / "x1/config/application.toml").read_text())
        main = (self.tmp / "x1/src/main.rs").read_text()
        for key in ("server.host", "server.port", "server.max_requests", "server.read_timeout_secs", "log.level", "log.format"):
            sec, name = key.split(".")
            self.assertIn(name, c[sec], key)
            self.assertIn(f'"{key}"', main, key)

    def test_invalid_names(self):
        for bad in ["", "A", "1a", "a b", "a/b", "../x", "a--", "-a", "a\n"]:
            with self.assertRaises(ValueError, msg=bad):
                cli.generate(bad, self.tmp / "d")

    def test_existing_directory_is_never_overwritten(self):
        (self.tmp / "taken").mkdir()
        (self.tmp / "taken" / "keep.txt").write_text("mine")
        with self.assertRaises(FileExistsError):
            cli.generate("taken", self.tmp / "taken")
        self.assertEqual((self.tmp / "taken" / "keep.txt").read_text(), "mine")

    def test_registry_value_cannot_break_the_manifest(self):
        for bad in ['x"\n[evil]', "a\nb", 'q"', "back\\slash"]:
            with self.assertRaises(ValueError, msg=bad):
                cli.generate("x1", self.tmp / "x1", registry=bad)
        cli.generate("x2", self.tmp / "x2", registry="git+https://example.invalid/reg")
        self.assertEqual(tomllib.loads((self.tmp / "x2/Rattle.toml").read_text())["registries"]["default"], "git+https://example.invalid/reg")

    def test_cli_exit_codes(self):
        self.assertEqual(cli.main(["new", "ok-app", "--dir", str(self.tmp / "ok-app")]), 0)
        self.assertEqual(cli.main(["new", "ok-app", "--dir", str(self.tmp / "ok-app")]), 2)
        self.assertEqual(cli.main(["new", "Bad Name", "--dir", str(self.tmp / "b")]), 2)


if __name__ == "__main__":
    unittest.main()
