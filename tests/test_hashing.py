import pytest

from app.core.security import hash_password, verify_password

pytestmark = pytest.mark.unit


def test_hash_password_is_salted_and_verifiable():
    mot_de_passe = "un-mot-de-passe"

    premier = hash_password(mot_de_passe)
    second = hash_password(mot_de_passe)

    assert premier != mot_de_passe
    assert verify_password(mot_de_passe, premier) is True
    assert verify_password("un-autre-mot-de-passe", premier) is False
    assert premier != second
