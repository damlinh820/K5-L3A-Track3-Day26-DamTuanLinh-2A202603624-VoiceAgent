from __future__ import annotations

import re

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.bot import LatencyProcessor
from voice_agent.transcript import TranscriptLogger, latency_metrics, read_transcript

from .conftest import ROOT

SECRET_PATTERNS = [
    re.compile(r"sk-(?!replace_me)[A-Za-z0-9_-]{20,}"),  # OpenAI / Anthropic
    re.compile(r"\b[0-9a-f]{40}\b"),  # Deepgram
]


def test_env_example_has_no_real_key():
    content = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "OPENAI_API_KEY=sk-replace_me" in content
    for pattern in SECRET_PATTERNS:
        assert not pattern.search(content)


def test_gitignore_protects_secrets_and_logs():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in ignored
    assert "logs/*" in ignored


def test_no_secret_in_tracked_sources():
    for path in [*ROOT.glob("src/**/*.py"), *ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md")]:
        text = path.read_text(encoding="utf-8")
        for pattern in SECRET_PATTERNS:
            assert not pattern.search(text), f"Có thể lộ secret trong {path}"


def test_transcript_logger_writes_jsonl(tmp_path):
    log = TranscriptLogger("abc123", log_dir=tmp_path)
    log.write("user", "xin chào")
    log.write("assistant", "")  # bỏ qua câu rỗng
    log.write("assistant", "chào bạn", interrupted=False)
    rows = read_transcript(log.path)
    assert [r["role"] for r in rows] == ["user", "assistant"]
    assert rows[0]["text"] == "xin chào" and rows[1]["interrupted"] is False


def test_latency_metrics_mean_and_p90(tmp_path):
    log = TranscriptLogger("latency-test", log_dir=tmp_path)
    log.write("latency", "Bot bắt đầu phát giọng", latency=1.0)
    log.write("latency", "Bot bắt đầu phát giọng", latency=2.0)
    log.write("latency", "Bot bắt đầu phát giọng", latency=3.0)
    metrics = latency_metrics([log.path])
    assert metrics["count"] == 3
    assert metrics["mean"] == 2.0
    assert metrics["p90"] == 3.0


async def test_latency_processor_records_turn_latency(tmp_path, monkeypatch):
    log = TranscriptLogger("proc-test", log_dir=tmp_path)
    processor = LatencyProcessor(log)
    pushed = []

    async def fake_push_frame(frame, direction):
        pushed.append((frame, direction))

    monkeypatch.setattr(processor, "push_frame", fake_push_frame)
    await processor.process_frame(UserStoppedSpeakingFrame(), FrameDirection.DOWNSTREAM)
    await processor.process_frame(BotStartedSpeakingFrame(), FrameDirection.DOWNSTREAM)

    rows = read_transcript(log.path)
    assert len(rows) == 1
    assert rows[0]["role"] == "latency"
    assert isinstance(rows[0]["latency"], float)
    assert rows[0]["latency"] >= 0.0
    assert len(pushed) == 2
