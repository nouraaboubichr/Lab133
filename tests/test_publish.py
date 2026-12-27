import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from publish import reference, plan

class RegistryTests(unittest.TestCase):
    def test_docker_hub(self):
        self.assertEqual(reference("hub", "demo-user", "1.0"), "docker.io/demo-user/mon-app-devops:1.0")
    def test_ghcr(self):
        self.assertEqual(reference("ghcr", "demo-user", "1.1"), "ghcr.io/demo-user/mon-app-devops:1.1")
    def test_latest_explicit(self):
        self.assertNotIn("latest", str(plan("hub", "demo-user", "1.0")))
        self.assertEqual(plan("hub", "demo-user", "1.1", True)[-1][-1], "docker.io/demo-user/mon-app-devops:latest")
    def test_invalid_owner(self):
        with self.assertRaises(ValueError):
            reference("hub", "Bad OWNER", "1.0")
    def test_invalid_version(self):
        with self.assertRaises(ValueError):
            reference("ghcr", "demo-user", "latest")

if __name__ == "__main__":
    unittest.main()
