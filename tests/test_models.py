from kimetsu.models import Context, Status, Memory


def test_models_parse_and_tolerate_extra():
    ctx = Context.model_validate({"capsules": [{"text": "x"}], "note": "unexpected"})
    assert ctx.capsules[0]["text"] == "x"
    st = Status.model_validate({"initialized": True, "accepted": 5})
    assert st.initialized is True and st.accepted == 5
    m = Memory.model_validate({"id": "01ABC", "text": "lesson"})
    assert m.id == "01ABC"


def test_context_surfaces_the_bundles_judgement_of_itself():
    """A bundle that answers the question and one that touches half of it look
    identical from ``capsules`` alone. The coverage fields are the difference,
    so a caller must not have to know they exist to reach them."""
    ctx = Context.model_validate(
        {
            "capsules": [{"summary": "project:fact - a thing"}],
            "skipped": False,
            "top_score": 0.61,
            "evidence_coverage": 0.3,
            "uncovered_terms": ["kubernetes", "rollout"],
            "partial_evidence_notice": "nothing above covers kubernetes, rollout.",
        }
    )
    assert ctx.evidence_coverage == 0.3
    assert ctx.uncovered_terms == ["kubernetes", "rollout"]
    assert "kubernetes" in ctx.partial_evidence_notice
    assert ctx.top_score == 0.61


def test_context_fields_are_optional_against_an_older_server():
    """The SDK must keep working against a brain that predates these fields,
    rather than failing validation on their absence."""
    ctx = Context.model_validate({"capsules": []})
    assert ctx.evidence_coverage is None
    assert ctx.uncovered_terms is None
    assert ctx.chronological is None


def test_an_ordering_bundle_is_marked_as_such():
    ctx = Context.model_validate(
        {
            "capsules": [{"summary": "project:fact - [2026-01-15] migrated the schema"}],
            "chronological": True,
            "chronological_note": "These memories are in chronological order, oldest first.",
        }
    )
    assert ctx.chronological is True
    assert "chronological" in ctx.chronological_note
