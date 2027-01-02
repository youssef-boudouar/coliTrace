import pytest

from app.core.config import Settings

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("prefixe", ["postgres://", "postgresql://", "postgresql+psycopg://"])
def test_database_url_always_uses_psycopg(prefixe):
    reste = "user:p%40ss@host:5432/base?sslmode=require"

    config = Settings(_env_file=None, database_url=prefixe + reste, jwt_secret_key="test")

    assert config.database_url == "postgresql+psycopg://" + reste
