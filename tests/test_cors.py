def _preflight(client, origine):
    return client.options(
        "/colis/1/statut",
        headers={"Origin": origine, "Access-Control-Request-Method": "PATCH"},
    )


def test_preflight_from_an_allowed_origin_is_accepted(client):
    reponse = _preflight(client, "http://localhost:5173")

    assert reponse.status_code == 200
    assert reponse.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_preflight_from_an_unknown_origin_is_not_allowed(client):
    reponse = _preflight(client, "http://evil.example")

    assert "access-control-allow-origin" not in reponse.headers
