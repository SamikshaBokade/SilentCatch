from silentcatch.help_content import FAQ_ITEMS, load_user_manual, search_faq


def test_manual_fallback_is_created_when_file_is_missing(tmp_path):
    manual_path = tmp_path / "docs" / "USER_MANUAL.md"

    manual = load_user_manual(manual_path)

    assert "SilentCatch" in manual
    assert manual_path.read_text(encoding="utf-8") == manual


def test_faq_has_all_required_questions():
    questions = [question for question, _ in FAQ_ITEMS]

    assert len(questions) == 19
    assert "What does SilentCatch do?" in questions
    assert "Why is my ZIP or folder scan failing?" in questions


def test_faq_search_filters_by_question_and_answer():
    assert search_faq("ZIP") == [
        item for item in FAQ_ITEMS if "zip" in f"{item[0]} {item[1]}".lower()
    ]
    assert search_faq("not a real question") == []
