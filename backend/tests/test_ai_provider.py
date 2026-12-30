from app.services.ai_provider import GeminiProvider, StubProvider, _parse_identification, get_ai_provider


def test_stub_provider_returns_a_result_with_no_network():
    result = StubProvider().identify_weed(b"fake-image-bytes")
    assert result.weed_name
    assert 0.0 <= result.confidence <= 1.0


def test_parse_identification_reads_name_and_confidence():
    result = _parse_identification("Phalaris minor\n0.87")
    assert result.weed_name == "Phalaris minor"
    assert result.confidence == 0.87


def test_parse_identification_tolerates_bad_confidence():
    result = _parse_identification("Phalaris minor\nnot-a-number")
    assert result.weed_name == "Phalaris minor"
    assert result.confidence == 0.0


def test_get_ai_provider_falls_back_to_stub_without_a_key(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    provider = get_ai_provider()
    assert isinstance(provider, StubProvider)


def test_get_ai_provider_returns_gemini_with_a_key(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-key")
    provider = get_ai_provider()
    assert isinstance(provider, GeminiProvider)
