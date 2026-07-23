from kimetsu.models import Context, Status, Memory


def test_models_parse_and_tolerate_extra():
    ctx = Context.model_validate({"capsules": [{"text": "x"}], "note": "unexpected"})
    assert ctx.capsules[0]["text"] == "x"
    st = Status.model_validate({"initialized": True, "accepted": 5})
    assert st.initialized is True and st.accepted == 5
    m = Memory.model_validate({"id": "01ABC", "text": "lesson"})
    assert m.id == "01ABC"
