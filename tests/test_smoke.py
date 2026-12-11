import kimetsu


def test_version_exposed():
    assert isinstance(kimetsu.__version__, str)
