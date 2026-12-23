from types import SimpleNamespace

import pytest
import yaml
from fastapi import HTTPException
from starlette.requests import Request

import webui


def test_write_providers_discards_legacy_inline_keys(tmp_path, monkeypatch):
    target = tmp_path / "providers.yml"
    monkeypatch.setattr(webui, "R", lambda: SimpleNamespace(PROVIDERS_YML=target))
    config = {
        "providers": {
            "test": {
                "baseUrl": "https://example.invalid/v1",
                "apiKey": "legacy-test-value",
                "apiKeyEnv": "FREE_ROUTER_PROVIDER_TEST_API_KEY",
            }
        }
    }

    webui.write_providers(config)

    saved = yaml.safe_load(target.read_text())
    assert "apiKey" not in saved["providers"]["test"]
    assert saved["providers"]["test"]["apiKeyEnv"] == "FREE_ROUTER_PROVIDER_TEST_API_KEY"


def test_providers_page_displays_environment_variable_not_key(monkeypatch):
    monkeypatch.setattr(
        webui,
        "read_providers",
        lambda: {
            "providers": {
                "test": {
                    "baseUrl": "https://example.invalid/v1",
                    "apiKeyEnv": "FREE_ROUTER_PROVIDER_TEST_API_KEY",
                    "apiKey": "legacy-test-value",
                    "cooldown_minutes": 10,
                }
            },
            "groups": {},
            "route_overrides": {},
            "disabled_routes": [],
        },
    )
    request = Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/providers",
            "headers": [],
            "scheme": "http",
            "server": ("test", 80),
            "client": ("test", 1234),
            "query_string": b"",
        }
    )

    response = webui.providers_page(request)
    body = response.body.decode()

    assert "FREE_ROUTER_PROVIDER_TEST_API_KEY" in body
    assert "legacy-test-value" not in body
    assert 'name="apiKeyEnv"' in body
    assert 'name="apiKey"' not in body


def test_api_key_environment_name_validation():
    assert webui.validate_api_key_env("FREE_ROUTER_PROVIDER_TEST_API_KEY") == "FREE_ROUTER_PROVIDER_TEST_API_KEY"
    with pytest.raises(HTTPException) as exc_info:
        webui.validate_api_key_env("PATH")
    assert exc_info.value.status_code == 422
