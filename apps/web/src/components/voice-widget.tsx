"use client";

import { useRef, useState } from "react";
import { speechToText, textToSpeech } from "@/lib/workspace-api";

export function VoiceWidget() {
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const audioPlaybackRef = useRef<HTMLAudioElement | null>(null);

  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [transcriptionError, setTranscriptionError] = useState("");

  const [audioBase64, setAudioBase64] = useState("");
  const [isSynthesizing, setIsSynthesizing] = useState(false);
  const [synthesisError, setSynthesisError] = useState("");

  // STT: Start recording
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, {
          type: "audio/wav",
        });
        const reader = new FileReader();
        reader.onload = () => {
          const base64 = reader.result as string;
          const parts = base64.split(",");
          if (parts.length === 2) {
            performTranscription(parts[1]);
          }
        };
        reader.readAsDataURL(audioBlob);
      };

      mediaRecorder.start();
      setIsRecording(true);
      setTranscript("");
      setTranscriptionError("");
    } catch (error) {
      setTranscriptionError(
        error instanceof Error
          ? error.message
          : "Failed to access microphone",
      );
    }
  };

  // STT: Stop recording
  const stopRecording = () => {
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach((track) => {
        track.stop();
      });
      setIsRecording(false);
    }
  };

  // STT: Send audio to server
  const performTranscription = async (audioBase64: string) => {
    setIsTranscribing(true);
    setTranscriptionError("");

    try {
      const result = await speechToText({
        audio_base64: audioBase64,
        mime_type: "audio/wav",
      });
      setTranscript(result.transcript || "");
    } catch (error) {
      setTranscriptionError(
        error instanceof Error
          ? error.message
          : "Failed to transcribe audio",
      );
    } finally {
      setIsTranscribing(false);
    }
  };

  // TTS: Convert text to speech
  const synthesizeAudio = async (text: string) => {
    if (!text.trim()) {
      setSynthesisError("No text to synthesize");
      return;
    }

    setIsSynthesizing(true);
    setSynthesisError("");

    try {
      const result = await textToSpeech({
        text: text.trim(),
      });
      setAudioBase64(result.audio_base64 || "");

      // Play audio immediately
      if (result.audio_base64) {
        const audioElement = new Audio(
          `data:audio/wav;base64,${result.audio_base64}`,
        );
        audioElement.play().catch((e) => {
          console.error("Failed to play audio:", e);
        });
      }
    } catch (error) {
      setSynthesisError(
        error instanceof Error ? error.message : "Failed to synthesize audio",
      );
    } finally {
      setIsSynthesizing(false);
    }
  };

  // Play stored audio
  const playStoredAudio = () => {
    if (!audioBase64) {
      return;
    }

    const audioElement = new Audio(
      `data:audio/wav;base64,${audioBase64}`,
    );
    audioElement.play().catch((e) => {
      console.error("Failed to play audio:", e);
    });
  };

  return (
    <div className="space-y-4 p-4 border rounded-lg bg-gray-50">
      <h3 className="text-sm font-semibold text-gray-700">Voice Testing</h3>

      {/* STT Section */}
      <div className="space-y-2">
        <h4 className="text-xs font-medium text-gray-600">
          Speech-to-Text (STT)
        </h4>
        <div className="flex gap-2">
          <button
            onClick={isRecording ? stopRecording : startRecording}
            disabled={isTranscribing}
            className={`px-3 py-2 rounded text-xs font-medium transition ${
              isRecording
                ? "bg-red-500 text-white hover:bg-red-600 disabled:opacity-50"
                : "bg-blue-500 text-white hover:bg-blue-600 disabled:opacity-50"
            }`}
          >
            {isRecording ? "Stop" : "Start Recording"}
          </button>
          {isTranscribing && <span className="text-xs text-gray-500">Transcribing...</span>}
        </div>
        {transcript && (
          <div className="p-2 bg-white border border-gray-200 rounded text-xs">
            <strong>Transcript:</strong> {transcript}
          </div>
        )}
        {transcriptionError && (
          <div className="p-2 bg-red-50 border border-red-200 rounded text-xs text-red-700">
            {transcriptionError}
          </div>
        )}
      </div>

      {/* TTS Section */}
      <div className="space-y-2">
        <h4 className="text-xs font-medium text-gray-600">
          Text-to-Speech (TTS)
        </h4>
        <textarea
          placeholder="Enter text to synthesize..."
          className="w-full p-2 text-xs border border-gray-300 rounded"
          rows={3}
          onKeyUp={(e) => {
            if (e.currentTarget.value) {
              // Just store the text, button will trigger synthesis
            }
          }}
          id="tts-input"
        />
        <div className="flex gap-2">
          <button
            onClick={() => {
              const input = document.getElementById("tts-input") as HTMLTextAreaElement;
              if (input?.value) {
                synthesizeAudio(input.value);
              }
            }}
            disabled={isSynthesizing}
            className="px-3 py-2 rounded text-xs font-medium bg-green-500 text-white hover:bg-green-600 disabled:opacity-50 transition"
          >
            {isSynthesizing ? "Synthesizing..." : "Synthesize & Play"}
          </button>
          {audioBase64 && (
            <button
              onClick={playStoredAudio}
              className="px-3 py-2 rounded text-xs font-medium bg-purple-500 text-white hover:bg-purple-600 transition"
            >
              Replay
            </button>
          )}
        </div>
        {synthesisError && (
          <div className="p-2 bg-red-50 border border-red-200 rounded text-xs text-red-700">
            {synthesisError}
          </div>
        )}
      </div>

      <audio
        ref={audioPlaybackRef}
        controls
        className="w-full h-8 text-xs"
        style={{ display: audioBase64 ? "block" : "none" }}
      />
    </div>
  );
}
