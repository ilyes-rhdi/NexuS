import pytest

from app.core.errors import ProviderConfigError
from app.providers.factory import build_provider_bundle
from tests.runtime_helpers import build_test_settings


def test_missing_http_provider_config_raises_when_fallback_is_disabled() -> None:
    settings = build_test_settings(
        llm_provider="http",
        llm_base_url=None,
        llm_model=None,
        provider_fallback="error",
    )

    with pytest.raises(ProviderConfigError):
        build_provider_bundle(settings)


def test_missing_cloud_provider_api_key_falls_back_to_mock_when_enabled() -> None:
    settings = build_test_settings(
        llm_provider="openai",
        llm_api_key=None,
        provider_fallback="mock",
    )

    providers = build_provider_bundle(settings)
    assert providers.llm.name == "mock-llm"


def test_missing_cloud_provider_api_key_raises_when_fallback_is_disabled() -> None:
    settings = build_test_settings(
        llm_provider="openai",
        llm_api_key=None,
        provider_fallback="error",
    )

    with pytest.raises(ProviderConfigError):
        build_provider_bundle(settings)


def test_local_voice_providers_are_selectable() -> None:
    settings = build_test_settings(
        stt_provider="local",
        tts_provider="local",
        provider_fallback="mock",
    )

    providers = build_provider_bundle(settings)
    assert providers.stt.name == "local-stt"
    assert providers.tts.name == "local-tts"


def test_google_provider_uses_free_tier_default_model() -> None:
    settings = build_test_settings(
        llm_provider="google",
        llm_api_key="test-key",
        llm_model=None,
        llm_chat_path="",
        provider_fallback="error",
    )

    providers = build_provider_bundle(settings)
    assert providers.llm.name == "google"
    assert getattr(providers.llm, "model", None) == "gemini-2.5-flash"


def test_gemini_alias_is_supported() -> None:
    settings = build_test_settings(
        llm_provider="gemini",
        llm_api_key="test-key",
        llm_model="gemini-2.5-flash",
        llm_chat_path="",
        provider_fallback="error",
    )

    providers = build_provider_bundle(settings)
    assert providers.llm.name == "google"


def test_missing_google_api_key_falls_back_to_mock_when_enabled() -> None:
    settings = build_test_settings(
        llm_provider="google",
        llm_api_key=None,
        llm_chat_path="",
        provider_fallback="mock",
    )

    providers = build_provider_bundle(settings)
    assert providers.llm.name == "mock-llm"
