import pytest

from cliproxy_usage_server.redact import redact_key, redact_source


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("sk-proj-abc123xyz", "sk-*******-abc123xyz"),
        ("sk-or-v1-0123456789abcdef", "sk-*******-cdef"),
        ("abcdefghij-middle-0123456789", "abcdefghij-*******-0123456789"),
        ("abcdefghijk-middle-01234567890", "abcd-*******-7890"),
        ("abcdefghijk-middle-alice", "abcd-*******-alice"),
        ("sk-abc123xyz9", "*******xyz9"),
        ("abc123xyz9", "*******xyz9"),
        ("xy", "*******xy"),
        ("", "*******"),
        ("sk-team-proj-abcd", "sk-*******-abcd"),  # >3 parts: first + last
    ],
)
def test_redact_key(raw: str, expected: str) -> None:
    assert redact_key(raw) == expected
    assert redact_key(expected) == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        # OAuth emails pass through unchanged
        ("codex-user@example.test", "codex-user@example.test"),
        ("claude-user@example.test", "claude-user@example.test"),
        ("team-account@example.test", "team-account@example.test"),
        # Non-email values are treated as keys/opaque secrets
        ("openrouter:sk-or-v1-0123456789abcdef", "open-*******-cdef"),
        ("sk-*******-0123456789abcdef", "sk-*******-cdef"),
        ("openai:sk-proj-abc123xyz", "openai:sk-*******-abc123xyz"),
        ("anthropic:sk-ant-12345678", "anth-*******-12345678"),
        ("openai-compat:sk-team-proj-abcd", "openai-*******-abcd"),
        ("openai:abc123xyz9", "*******xyz9"),
        ("sk-rawkey-abc-1234", "sk-*******-1234"),
        ("rawkey1234", "*******1234"),
        # Empty
        ("", "<empty>"),
    ],
)
def test_redact_source(raw: str, expected: str) -> None:
    assert redact_source(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "codex-user@example.test",
        "openai:sk-proj-abc123xyz",
        "openai:abc123xyz9",
        "sk-rawkey-abc-1234",
        "",
    ],
)
def test_redact_source_idempotent(raw: str) -> None:
    once = redact_source(raw)
    twice = redact_source(once)
    assert once == twice
