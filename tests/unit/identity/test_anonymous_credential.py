"""AnonymousCredential: no token on the wire, NOMAD decides."""

import httpx
import pytest

import nomad_python_api  # noqa: F401  Import before fixtures patch httpx.Client.
from nomad_python_api import NomadClient
from nomad_python_api.exceptions import ClientAuthenticationError, CredentialEndpointMismatchError
from nomad_python_api.identity import AnonymousCredential
from fake_nomad import nomad_info


def test_anonymous_requests_carry_no_authorization(nomad_http):
    seen = []

    def respond(request):
        seen.append(request.headers.get("Authorization"))
        if request.url.path.endswith("/info"):
            return httpx.Response(200, json=nomad_info())
        return httpx.Response(401, json={"detail": "login required"})

    nomad_http.respond = respond
    with NomadClient(credential=AnonymousCredential()) as client:
        assert client.info.get().version == "2.0.1"
        with pytest.raises(ClientAuthenticationError):
            client.uploads.get("UP1")
    assert seen == [None, None]


def test_anonymous_credential_is_bound_to_its_deployment():
    credential = AnonymousCredential(endpoint="https://oasis.example.org/nomad-oasis/api/v1")
    assert credential.granted_scopes is None and "oasis.example.org" in repr(credential)
    with pytest.raises(CredentialEndpointMismatchError):
        credential._get_token(endpoint="https://nomad-lab.eu/prod/v1/api/v1", scopes=frozenset())
