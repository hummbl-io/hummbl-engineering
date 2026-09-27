#!/usr/bin/env python3
"""
Unit tests for hummbl-engineering static SPA build and CDN endpoints.
"""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"


class TestEngineeringSiteBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Run build_site.py to ensure fresh outputs
        build_script = REPO_ROOT / "tools" / "build_site.py"
        res = subprocess.run([sys.executable, str(build_script)], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"build_site.py failed: {res.stderr}")

    def test_index_html_exists_and_valid(self):
        index_file = PUBLIC_DIR / "index.html"
        self.assertTrue(index_file.exists(), "public/index.html must exist")
        content = index_file.read_text(encoding="utf-8")
        self.assertIn("<!DOCTYPE html>", content)
        self.assertIn("engineering.hummbl.dev", content)
        self.assertIn("HUMMBL Engineering", content)
        self.assertIn("Machine-Learning Engineering", content)
        self.assertGreater(len(content), 1000)

    def test_json_cdn_endpoints_valid(self):
        endpoints = ["data.json", "disciplines.json", "standards.json"]
        for endpoint in endpoints:
            json_file = API_DIR / endpoint
            self.assertTrue(json_file.exists(), f"public/api/{endpoint} must exist")
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIsInstance(data, (dict, list))
            if endpoint == "disciplines.json":
                self.assertEqual(len(data), 10)
                self.assertIn("name", data[0])
            elif endpoint == "standards.json":
                self.assertGreater(len(data), 0)
                self.assertIn("code", data[0])

    def test_headers_and_manifest(self):
        headers_file = PUBLIC_DIR / "_headers"
        manifest_file = PUBLIC_DIR / "manifest.json"
        self.assertTrue(headers_file.exists(), "public/_headers must exist")
        self.assertTrue(manifest_file.exists(), "public/manifest.json must exist")
        
        headers_content = headers_file.read_text(encoding="utf-8")
        self.assertIn("/*", headers_content)
        self.assertIn("/api/*", headers_content)
        self.assertIn("Access-Control-Allow-Origin: *", headers_content)

        with open(manifest_file, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)
        self.assertEqual(manifest_data.get("name"), "HUMMBL Engineering")


if __name__ == "__main__":
    unittest.main()
