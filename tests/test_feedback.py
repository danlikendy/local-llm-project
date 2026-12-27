from voicaj_llm import VoicajLLM


def test_vague_feedback_cannot_reschedule_or_mutate_original():
    model = VoicajLLM.__new__(VoicajLLM)
    original = [{"type": "task", "dueDate": "2025-10-08 12:00", "tags": []}]
    changes = model._analyze_feedback("Неверная дата, мало тегов")
    result = model._apply_improvements(original, changes)
    assert result[0]["dueDate"] == "2025-10-08 12:00"
    assert result[0]["tags"]
    assert original[0]["tags"] == []
