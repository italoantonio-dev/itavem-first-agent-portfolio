from __future__ import annotations

import base64
import hashlib
import secrets
from dataclasses import dataclass
from urllib.parse import urlencode, urlsplit

AUTHORIZATION_ENDPOINT = "https://auth.openai.com/api/accounts/authorize"
SCOPES = "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"
RESOURCE = "https://api.openai.com/v1"


@dataclass(frozen=True, slots=True)
class AuthorizationAttempt:
    url: str
    query: dict[str, str]
    state: str
    nonce: str
    code_verifier: str
    redirect_uri: str


def _require_loopback_callback(uri: str) -> None:
    parsed = urlsplit(uri)
    if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or not parsed.port or parsed.path != "/auth/callback":
        raise ValueError(
            "redirect_uri deve usar HTTP loopback 127.0.0.1:<porta>/auth/callback."
        )
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("redirect_uri contém componentes não permitidos.")

def create_authorization_attempt(
    *,
    client_id: str,
    agent_name_hint: str,
    ext_agent_host_id: str,
    redirect_uri: str,
    initial_registration: bool,
) -> AuthorizationAttempt:
    _require_loopback_callback(redirect_uri)
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode("ascii")).digest()
    ).rstrip(b"=").decode("ascii")
    query = {
        "client_id": client_id,
        "ext_agent_host_id": ext_agent_host_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": SCOPES,
        "resource": RESOURCE,
        "state": state,
        "nonce": nonce,
        "code_challenge_method": "S256",
        "code_challenge": challenge,
    }
    if initial_registration:
        if client_id != "dynamic_agent_client":
            raise ValueError("Primeiro registro deve usar dynamic_agent_client.")
        if not agent_name_hint.strip():
            raise ValueError("agent_name_hint é obrigatório no primeiro registro.")
        query["agent_name_hint"] = agent_name_hint
    elif client_id == "dynamic_agent_client":
        raise ValueError("Reautorização requer client_id emitido.")
    return AuthorizationAttempt(
        url=f"{AUTHORIZATION_ENDPOINT}?{urlencode(query)}",
        query=query,
        state=state,
        nonce=nonce,
        code_verifier=verifier,
        redirect_uri=redirect_uri,
    )
