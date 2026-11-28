"""Tests for Stage 2 application settings."""

import unittest

from app.core.settings import ConfigurationError, load_settings


class SettingsTests(unittest.TestCase):
    def test_defaults_are_safe_for_local_development(self):
        settings = load_settings({})

        self.assertEqual(settings.app_env, "development")
        self.assertEqual(settings.app_log_level, "INFO")
        self.assertEqual(settings.ollama_base_url, "http://127.0.0.1:11434")
        self.assertEqual(settings.ollama_model, "")

    def test_environment_values_are_normalized(self):
        settings = load_settings({"APP_ENV": "TEST", "APP_LOG_LEVEL": "debug"})

        self.assertEqual(settings.app_env, "test")
        self.assertEqual(settings.app_log_level, "DEBUG")

    def test_invalid_environment_is_rejected(self):
        with self.assertRaisesRegex(ConfigurationError, "APP_ENV"):
            load_settings({"APP_ENV": "production-ish"})

    def test_invalid_log_level_is_rejected(self):
        with self.assertRaisesRegex(ConfigurationError, "APP_LOG_LEVEL"):
            load_settings({"APP_LOG_LEVEL": "TRACE"})

    def test_database_name_cannot_be_changed(self):
        with self.assertRaisesRegex(ConfigurationError, "MYSQL_DATABASE"):
            load_settings({"MYSQL_DATABASE": "another_database"})

    def test_invalid_mysql_port_is_rejected(self):
        with self.assertRaisesRegex(ConfigurationError, "MYSQL_PORT"):
            load_settings({"MYSQL_PORT": "not-a-port"})

    def test_password_is_not_shown_in_settings_repr(self):
        settings = load_settings({"MYSQL_PASSWORD": "example-secret"})

        self.assertNotIn("example-secret", repr(settings))

    def test_invalid_ollama_timeout_is_rejected(self):
        with self.assertRaisesRegex(ConfigurationError, "OLLAMA_TIMEOUT_SECONDS"):
            load_settings({"OLLAMA_TIMEOUT_SECONDS": "0"})


if __name__ == "__main__":
    unittest.main()
