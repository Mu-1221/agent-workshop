"""Portable CLI smoke tests. Run from the repository root with unittest discover."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "agent-workshop/scripts/workshop.py"


class Workshop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "中文 project"
        self.root.mkdir()
        self.home = self.root / ".agent-workshop"

    def command(self, action, expected, message, cli=CLI):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(cli), action, "--root", str(self.root)],
            capture_output=True, encoding="utf8", timeout=20)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, output)
        self.assertIn(message, output)

    def deploy(self):
        self.command("apply", 0, "新增")
        self.assertTrue((self.home / "START.md").is_file())

    def test_plan_and_deploy(self):
        self.command("plan", 0, "缺项")
        self.assertEqual(list(self.root.iterdir()), [])
        self.deploy()
        self.command("check", 0, "结构检查通过", self.home / "workshop.py")

    def test_preserve_records(self):
        self.deploy()
        index = self.home / "library/index.md"
        index.write_text("已有记录", encoding="utf8")
        self.command("apply", 0, "已有文件保留")
        self.assertEqual(index.read_text(encoding="utf8"), "已有记录")

    def test_conflict(self):
        self.home.mkdir()
        keep = self.home / "keep"
        keep.write_bytes(b"keep")
        self.command("apply", 1, "同名目录非本版本")
        self.assertEqual(list(self.home.iterdir()), [keep])
        self.assertEqual(keep.read_bytes(), b"keep")

    def test_native_partial(self):
        target = self.root / "work/orders/orders.json"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"[]")
        self.command("apply", 1, "部分原生结构")
        self.assertFalse(self.home.exists())

    def test_duplicate_id(self):
        self.deploy()
        (self.home / "orders/orders.json").write_text(
            json.dumps([{"id": "abc"}] * 2), encoding="utf8")
        self.command("check", 1, "重复 ID abc")

    def test_evidence(self):
        self.deploy()
        order = dict(id="a", goal="draft", status="open", next="review",
                     acceptance="approval", stop="do not send")
        proof = dict(order="a", path="draft.txt", claim="draft",
                     sha256=hashlib.sha256(b"one").hexdigest())
        for file, item in [("orders/orders.json", order), ("ledger/evidence.json", proof)]:
            (self.home / file).write_text(json.dumps([item]), encoding="utf8")
        draft = self.root / "draft.txt"
        self.command("check", 2, "draft.txt 缺失")
        draft.write_bytes(b"one")
        self.command("check", 0, "draft.txt 摘要匹配")
        draft.write_bytes(b"two")
        self.command("check", 2, "draft.txt 内容变化")

    def test_accepted_without_digest(self):
        self.deploy()
        order = dict(id="a", goal="draft", status="accepted", next="archive",
                     acceptance="review", stop="hold", confirmation="reviewed")
        (self.home / "orders/orders.json").write_text(json.dumps([order]), encoding="utf8")
        self.command("check", 2, "缺少可复核摘要")
        (self.root / "draft.txt").write_bytes(b"ok")
        evidence = dict(order="a", path="draft.txt", claim="draft")
        path = self.home / "ledger/evidence.json"
        path.write_text(json.dumps([evidence]), encoding="utf8")
        self.command("check", 2, "缺少可复核摘要")
        evidence["sha256"] = hashlib.sha256(b"ok").hexdigest()
        path.write_text(json.dumps([evidence]), encoding="utf8")
        self.command("check", 0, "摘要匹配")
