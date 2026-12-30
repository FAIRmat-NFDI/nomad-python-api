# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

"""The browser's way back: a one-time HTTP listener on ``127.0.0.1`` for an OAuth redirect.

Browser sign-in opens the identity provider's page in the user's browser. After sign-in, the
provider sends the browser to ``http://127.0.0.1:<port><path>?code=...&state=...``, where this
listener waits. It is deliberately small and strict:

- it binds the IPv4 loopback address only, exclusively, and closes after the redirect;
- it accepts only ``GET <path>`` with the expected ``Host``, one ``state`` that matches
  (compared in constant time), and, when present, the expected issuer (``iss``, RFC 9207);
- other requests (a favicon, a stray tab) get ``400`` and the listener keeps waiting, until
  ``timeout`` seconds have passed;
- its pages are plain text, never echo what was sent, and are not cached.
"""

from __future__ import annotations

import socket
from collections.abc import Callable
from dataclasses import dataclass
from hmac import compare_digest
from threading import Event, Thread
from time import monotonic
from urllib.parse import parse_qs, urlsplit

HOST = '127.0.0.1'
_MAX_HEADERS = 8192
_POLL = 0.2  # seconds between checks of the deadline and of the browser launcher


@dataclass(frozen=True)
class Redirect:
    """What the browser brought back: an authorization ``code``, or the provider's ``error``."""

    redirect_uri: str
    code: str | None = None
    error: str | None = None


class LoopbackError(Exception):
    """The listener could not finish; ``reason`` is ``"browser"``, ``"timeout"``, or ``"listen"``."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(reason)


def plain(value: object) -> bool:
    """Whether ``value`` is a nonempty printable ASCII string without whitespace."""
    return (
        isinstance(value, str)
        and bool(value)
        and value.isascii()
        and value.isprintable()
        and not any(c.isspace() for c in value)
    )


def receive_redirect(  # noqa: PLR0913 (one keyword per check the listener makes)
    open_browser: Callable[[str], bool],
    make_url: Callable[[str], str],
    *,
    port: int,
    path: str,
    state: str,
    issuer: str | None,
    timeout: float,
) -> Redirect:
    """Listen on ``127.0.0.1:port``, open ``make_url(redirect_uri)``, and wait for the redirect.

    ``port`` 0 picks a free port. ``open_browser`` returns ``False`` when no browser could be
    opened.

    Raises:
        LoopbackError: no browser, no valid redirect within ``timeout``, or no listener.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            if hasattr(
                socket, 'SO_EXCLUSIVEADDRUSE'
            ):  # Windows: no other socket may share it
                listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            listener.bind((HOST, port))
            listener.listen(4)
            authority = f'{HOST}:{listener.getsockname()[1]}'
            redirect_uri = f'http://{authority}{path}'
            failed = Event()
            Thread(
                target=_open,
                args=(open_browser, make_url(redirect_uri), failed),
                daemon=True,
            ).start()
            deadline = monotonic() + timeout
            while (remaining := deadline - monotonic()) > 0 and not failed.is_set():
                listener.settimeout(min(remaining, _POLL))
                try:
                    connection, _ = listener.accept()
                except TimeoutError:
                    continue
                with connection:
                    redirect = _answer(
                        connection, deadline, authority, path, state, issuer
                    )
                if redirect is not None:
                    return Redirect(redirect_uri, *redirect)
    except OSError:
        raise LoopbackError('listen') from None
    raise LoopbackError('browser' if failed.is_set() else 'timeout')


def _open(open_browser: Callable[[str], bool], url: str, failed: Event) -> None:
    try:
        if open_browser(url):
            return
    except Exception:  # noqa: BLE001 (launchers are platform-specific; their errors may hold the URL)
        pass
    failed.set()


def _answer(  # noqa: PLR0913, PLR0917 (the listener's checks, in one place)
    connection: socket.socket,
    deadline: float,
    authority: str,
    path: str,
    state: str,
    issuer: str | None,
) -> tuple[str | None, str | None] | None:
    try:
        headers = _read_headers(connection, deadline)
        redirect = _parse(headers, authority, path, state, issuer)
        _respond(connection, redirect is not None)
    except OSError:
        return None
    return redirect


def _read_headers(connection: socket.socket, deadline: float) -> bytes:
    data = bytearray()
    deadline = min(
        deadline, monotonic() + 2
    )  # a slow or idle connection cannot hold it open
    while b'\r\n\r\n' not in data and len(data) < _MAX_HEADERS:
        remaining = deadline - monotonic()
        if remaining <= 0:
            break
        connection.settimeout(remaining)
        chunk = connection.recv(_MAX_HEADERS - len(data))
        if not chunk:
            break
        data.extend(chunk)
    head, separator, _ = bytes(data).partition(b'\r\n\r\n')
    return head if separator else b''


def _query(headers: bytes, authority: str, path: str) -> dict[str, list[str]] | None:
    """The query of ``GET <path>`` sent to ``authority``, or ``None`` for any other request."""
    try:
        request, *lines = headers.decode('ascii').split('\r\n')
        method, target, version = request.split(' ')
        hosts = [
            value.strip()
            for name, _, value in (line.partition(':') for line in lines)
            if name.strip().lower() == 'host'
        ]
        parsed = urlsplit(target)
        args = parse_qs(
            parsed.query,
            keep_blank_values=True,
            strict_parsing=bool(parsed.query),
            max_num_fields=16,
        )
    except ValueError:
        return None
    valid = (
        method == 'GET'
        and version in ('HTTP/1.0', 'HTTP/1.1')
        and hosts == [authority]
        and not (parsed.scheme or parsed.netloc or parsed.fragment)
        and parsed.path == path
    )
    return args if valid else None


def _parse(
    headers: bytes, authority: str, path: str, state: str, issuer: str | None
) -> tuple[str | None, str | None] | None:
    """``(code, None)`` or ``(None, error)`` for a valid redirect, else ``None``."""
    args = _query(headers, authority, path)
    if args is None:
        return None
    states = args.get('state', [])
    if len(states) != 1 or not compare_digest(states[0].encode(), state.encode()):
        return None
    if (
        issuer is not None
        and 'iss' in args
        and [value.rstrip('/') for value in args['iss']] != [issuer.rstrip('/')]
    ):
        return None
    errors, codes = args.get('error', []), args.get('code', [])
    if len(errors) == 1 and not codes:
        return None, errors[0]
    if len(codes) == 1 and not errors and plain(codes[0]):
        return codes[0], None
    return None


def _respond(connection: socket.socket, accepted: bool) -> None:
    status = b'200 OK' if accepted else b'400 Bad Request'
    body = (
        b'NOMAD received the sign-in. You can close this tab and return to Python.'
        if accepted
        else b'This is not the sign-in NOMAD is waiting for.'
    )
    connection.settimeout(_POLL)
    connection.sendall(
        b'HTTP/1.1 ' + status + b'\r\n'
        b'Connection: close\r\n'
        b'Cache-Control: no-store\r\n'
        b'Referrer-Policy: no-referrer\r\n'
        b"Content-Security-Policy: default-src 'none'\r\n"
        b'Content-Type: text/plain; charset=utf-8\r\n'
        b'Content-Length: ' + str(len(body)).encode() + b'\r\n\r\n' + body
    )
