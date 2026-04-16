from app.models.schemas import (
    AgentExecutionRequest,
    AudioInput,
    ResponseModality,
    SpeechToTextRequest,
    TextToSpeechRequest,
)

from tests.runtime_helpers import build_test_runtime


def test_stt_and_tts_mock_contracts_are_stable() -> None:
    runtime = build_test_runtime()

    stt = runtime.speech_to_text(SpeechToTextRequest(mock_transcript="Focused transcript"))
    tts = runtime.text_to_speech(TextToSpeechRequest(text="Educational response", voice="calm-clinical"))

    assert stt.transcript == "Focused transcript"
    assert stt.provider == "mock-stt"
    assert tts.audio_text == "Educational response"
    assert tts.provider == "mock-tts"


def test_agent_execution_supports_audio_in_and_audio_out() -> None:
    runtime = build_test_runtime()

    response = runtime.execute_agent(
        AgentExecutionRequest(
            audio_input=AudioInput(audio_base64="ZmFrZS1hdWRpbw=="),
            response_modalities=[ResponseModality.TEXT, ResponseModality.AUDIO],
            auto_route=True,
        )
    )

    assert response.content
    assert response.audio is not None
    assert response.audio.audio_text == response.content
