"""Regression tests for the network configuration."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_config.py"
SPEC = importlib.util.spec_from_file_location("validate_config", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ConfigValidationTests(unittest.TestCase):
    def test_current_configuration_is_valid(self):
        self.assertEqual(MODULE.validate(), [])

    def test_network_is_unbounded(self):
        config = MODULE.load_json("config/network.json")
        self.assertIsNone(config["network"]["siteLimit"])
        self.assertIsNone(config["network"]["localeLimit"])

    def test_all_enabled_site_locales_are_registered(self):
        locales = MODULE.load_json("config/locales.json")
        registry = MODULE.load_json("sites/registry.json")
        known = {item["code"] for item in locales["locales"]}
        for site in registry["sites"]:
            self.assertIn(site["primaryLocale"], known)
            self.assertTrue(set(site["enabledLocales"]).issubset(known))

    def test_live_site_requires_domain(self):
        registry = MODULE.load_json("sites/registry.json")
        for site in registry["sites"]:
            if site["status"] == "live":
                self.assertTrue(site.get("domain"))


if __name__ == "__main__":
    unittest.main()
