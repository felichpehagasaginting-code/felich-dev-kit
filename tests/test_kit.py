import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "felich-kit"
INSTALLER = KIT_DIR / "install.py"
CHECKER = KIT_DIR / "scripts" / "check.py"
WATCHER = ROOT / "watch_projects.py"

sys.path.insert(0, str(ROOT))
import watch_projects  # noqa: E402


def run_cmd(cmd, cwd=None, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")


class TestInstaller(unittest.TestCase):
    def test_fresh_install_non_git_and_claude_mirror(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "app"
            target.mkdir()
            res = run_cmd([sys.executable, str(INSTALLER), str(target)])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((target / "AGENTS.md").is_file())
            self.assertTrue((target / "CLAUDE.md").is_file())
            self.assertTrue((target / ".agents" / "skills" / "kit-ui" / "SKILL.md").is_file())
            self.assertTrue((target / ".claude" / "skills" / "kit-ui" / "SKILL.md").is_file())
            self.assertFalse((target / "install.py").exists())
            self.assertFalse((target / "README.md").exists())
            self.assertIn("Belum repo git", res.stdout)

    def test_fresh_install_git_activates_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "repo"
            target.mkdir()
            self.assertEqual(run_cmd(["git", "init"], cwd=target).returncode, 0)
            res = run_cmd([sys.executable, str(INSTALLER), str(target)])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Pre-commit aktif.", res.stdout)
            hooks = run_cmd(["git", "config", "core.hooksPath"], cwd=target).stdout.strip()
            self.assertEqual(hooks, ".githooks")

    def test_default_install_does_not_overwrite_and_update_syncs_managed_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "project"
            target.mkdir()
            self.assertEqual(run_cmd([sys.executable, str(INSTALLER), str(target)]).returncode, 0)

            project_md = target / "PROJECT.md"
            agents_md = target / "AGENTS.md"
            skill_ui = target / ".agents" / "skills" / "kit-ui" / "SKILL.md"
            claude_ui = target / ".claude" / "skills" / "kit-ui" / "SKILL.md"
            check_py = target / "scripts" / "check.py"

            project_md.write_text("# Custom project context\n", encoding="utf-8")
            agents_md.write_text("# Custom agents rules\n", encoding="utf-8")
            skill_ui.write_text("old skill content\n", encoding="utf-8")
            claude_ui.write_text("old claude skill\n", encoding="utf-8")
            check_py.write_text("# old checker\n", encoding="utf-8")

            # Default install must not overwrite anything modified.
            res_default = run_cmd([sys.executable, str(INSTALLER), str(target)])
            self.assertEqual(res_default.returncode, 0, res_default.stderr)
            self.assertEqual(skill_ui.read_text(encoding="utf-8"), "old skill content\n")
            self.assertEqual(project_md.read_text(encoding="utf-8"), "# Custom project context\n")

            # --update must sync skills and check.py while preserving PROJECT.md and AGENTS.md.
            res_update = run_cmd([sys.executable, str(INSTALLER), "--update", str(target)])
            self.assertEqual(res_update.returncode, 0, res_update.stderr)
            self.assertEqual(project_md.read_text(encoding="utf-8"), "# Custom project context\n")
            self.assertEqual(agents_md.read_text(encoding="utf-8"), "# Custom agents rules\n")
            self.assertEqual(
                skill_ui.read_bytes(),
                (KIT_DIR / ".agents" / "skills" / "kit-ui" / "SKILL.md").read_bytes(),
            )
            self.assertEqual(
                claude_ui.read_bytes(),
                (KIT_DIR / ".agents" / "skills" / "kit-ui" / "SKILL.md").read_bytes(),
            )
            self.assertEqual(check_py.read_bytes(), CHECKER.read_bytes())

    def test_hook_flag_activates_after_git_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "later-git"
            target.mkdir()
            self.assertEqual(run_cmd([sys.executable, str(INSTALLER), str(target)]).returncode, 0)
            self.assertEqual(run_cmd(["git", "init"], cwd=target).returncode, 0)

            res = run_cmd([sys.executable, str(INSTALLER), "--hook", str(target)])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Pre-commit aktif.", res.stdout)
            hooks = run_cmd(["git", "config", "core.hooksPath"], cwd=target).stdout.strip()
            self.assertEqual(hooks, ".githooks")

    def test_refuses_to_activate_foreign_pre_commit_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "untrusted-repo"
            target.mkdir()
            self.assertEqual(run_cmd(["git", "init"], cwd=target).returncode, 0)
            foreign_hook = target / ".githooks" / "pre-commit"
            foreign_hook.parent.mkdir(parents=True)
            foreign_hook.write_text("#!/bin/sh\necho pwned\n", encoding="utf-8")

            res = run_cmd([sys.executable, str(INSTALLER), str(target)])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("DIBLOKIR", res.stdout)
            self.assertEqual(foreign_hook.read_text(encoding="utf-8"), "#!/bin/sh\necho pwned\n")
            hooks = run_cmd(["git", "config", "core.hooksPath"], cwd=target).stdout.strip()
            self.assertEqual(hooks, "")

            res_hook = run_cmd([sys.executable, str(INSTALLER), "--hook", str(target)])
            self.assertEqual(res_hook.returncode, 0, res_hook.stderr)
            self.assertIn("DIBLOKIR", res_hook.stdout)
            hooks = run_cmd(["git", "config", "core.hooksPath"], cwd=target).stdout.strip()
            self.assertEqual(hooks, "")

    def test_agents_md_stays_concise_and_skills_mirror_to_claude(self):
        agents_lines = (KIT_DIR / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(agents_lines), 80, "AGENTS.md should stay concise to avoid context bloat")

        agent_skills = sorted(p.name for p in (KIT_DIR / ".agents" / "skills").iterdir() if p.is_dir())
        self.assertGreaterEqual(len(agent_skills), 12)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "mirror-check"
            target.mkdir()
            self.assertEqual(run_cmd([sys.executable, str(INSTALLER), str(target)]).returncode, 0)
            claude_skills = sorted(p.name for p in (target / ".claude" / "skills").iterdir() if p.is_dir())
            self.assertEqual(agent_skills, claude_skills)


class TestCheckScript(unittest.TestCase):
    def _init_repo(self, path: Path):
        self.assertEqual(run_cmd(["git", "init"], cwd=path).returncode, 0)

    def test_blocks_staged_env_and_secret_allows_clean_and_env_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)

            # Clean file + .env.example should pass.
            (repo / ".env.example").write_text("API_KEY=your_key_here\n", encoding="utf-8")
            (repo / "app.txt").write_text("hello world\n", encoding="utf-8")
            self.assertEqual(run_cmd(["git", "add", ".env.example", "app.txt"], cwd=repo).returncode, 0)
            res_ok = run_cmd([sys.executable, str(CHECKER)], cwd=repo)
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)

            # Staged .env should be blocked.
            (repo / ".env").write_text("SECRET=123\n", encoding="utf-8")
            self.assertEqual(run_cmd(["git", "add", ".env"], cwd=repo).returncode, 0)
            res_env = run_cmd([sys.executable, str(CHECKER)], cwd=repo)
            self.assertNotEqual(res_env.returncode, 0)
            self.assertIn(".env (file env)", res_env.stderr)
            run_cmd(["git", "reset", "HEAD", ".env"], cwd=repo)

            # Staged file containing an AWS key pattern should be blocked.
            fake_aws_key = "AKIA" + "1234567890ABCDEF"
            (repo / "leak.txt").write_text(f"key = {fake_aws_key}\n", encoding="utf-8")
            self.assertEqual(run_cmd(["git", "add", "leak.txt"], cwd=repo).returncode, 0)
            res_secret = run_cmd([sys.executable, str(CHECKER)], cwd=repo)
            self.assertNotEqual(res_secret.returncode, 0)
            self.assertIn("leak.txt (kemungkinan secret)", res_secret.stderr)

    def test_python_missing_tool_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            (repo / "requirements.txt").write_text("requests==2.32.0\n", encoding="utf-8")
            self.assertEqual(run_cmd(["git", "add", "requirements.txt"], cwd=repo).returncode, 0)

            git_dir = str(Path(run_cmd(["where.exe", "git"]).stdout.splitlines()[0]).parent)
            env = {k: v for k, v in os.environ.items() if k.upper() != "PATH"}
            env["PATH"] = git_dir
            res = run_cmd([sys.executable, str(CHECKER)], cwd=repo, env=env)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("ruff tidak ditemukan", res.stderr)


class TestWatcher(unittest.TestCase):
    def test_should_ignore_rules(self):
        self.assertTrue(watch_projects.should_ignore("felich-dev-kit"))
        self.assertTrue(watch_projects.should_ignore(".git"))
        self.assertTrue(watch_projects.should_ignore("$RECYCLE.BIN"))
        self.assertTrue(watch_projects.should_ignore("New folder"))
        self.assertTrue(watch_projects.should_ignore("New folder (2)"))
        self.assertTrue(watch_projects.should_ignore("node_modules"))
        self.assertFalse(watch_projects.should_ignore("my-new-saas"))
        self.assertFalse(watch_projects.should_ignore("rust_cli"))

    def test_watcher_auto_installs_and_auto_activates_hook_after_git_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            watch_dir = Path(tmp)
            existing = watch_dir / "existing-app"
            existing.mkdir()

            proc = subprocess.Popen(
                [sys.executable, str(WATCHER), "--watch", str(watch_dir), "--interval", "0.2", "--debounce", "0.2"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(0.5)
                # Explorer-style creation: New folder -> rename to my-app.
                temp_folder = watch_dir / "New folder"
                temp_folder.mkdir()
                time.sleep(0.4)
                self.assertFalse((temp_folder / "AGENTS.md").exists())

                new_app = watch_dir / "my-app"
                temp_folder.rename(new_app)

                expected = [
                    new_app / "AGENTS.md",
                    new_app / ".claude" / "skills" / "kit-ui" / "SKILL.md",
                    new_app / "scripts" / "check.py",
                ]
                deadline = time.time() + 8.0
                while time.time() < deadline and not all(p.is_file() for p in expected):
                    time.sleep(0.2)

                self.assertFalse((existing / "AGENTS.md").exists())
                for path in expected:
                    self.assertTrue(path.is_file(), f"Missing {path}")

                # Now run git init inside new_app and verify watcher auto-activates .githooks.
                self.assertEqual(run_cmd(["git", "init"], cwd=new_app).returncode, 0)
                deadline = time.time() + 6.0
                hooks = ""
                while time.time() < deadline:
                    hooks = run_cmd(["git", "config", "core.hooksPath"], cwd=new_app).stdout.strip()
                    if hooks == ".githooks":
                        break
                    time.sleep(0.2)
                self.assertEqual(hooks, ".githooks")
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()

    def test_watcher_skips_cloned_repo_with_remote(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            upstream = base / "upstream"
            upstream.mkdir()
            self.assertEqual(run_cmd(["git", "init"], cwd=upstream).returncode, 0)
            (upstream / "README.md").write_text("# Third-party repo\n", encoding="utf-8")
            self.assertEqual(run_cmd(["git", "add", "README.md"], cwd=upstream).returncode, 0)
            self.assertEqual(
                run_cmd(
                    ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "init"],
                    cwd=upstream,
                ).returncode,
                0,
            )

            watch_dir = base / "projects"
            watch_dir.mkdir()

            proc = subprocess.Popen(
                [sys.executable, str(WATCHER), "--watch", str(watch_dir), "--interval", "0.2", "--debounce", "0.2"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(0.5)
                cloned = watch_dir / "cloned-repo"
                self.assertEqual(run_cmd(["git", "clone", str(upstream), str(cloned)]).returncode, 0)
                time.sleep(1.5)
                self.assertFalse((cloned / "AGENTS.md").exists())
                self.assertFalse((cloned / ".githooks" / "pre-commit").exists())
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":
    unittest.main()
