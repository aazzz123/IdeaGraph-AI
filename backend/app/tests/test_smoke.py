from app.core.database import initialize_database


def test_database_init() -> None:
    initialize_database()
    assert True

