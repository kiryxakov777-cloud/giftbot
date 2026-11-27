"""Обход битого DNS для api.telegram.org без прав администратора.

Провайдер отдаёт нерабочий IP, поэтому при импорте быстро проверяем, какой
адрес реально принимает TCP-соединение, и подменяем DNS-ответ только на него.
TLS остаётся корректным: имя хоста берётся из URL, а не из IP.
"""
import socket

CANDIDATES = ["149.154.167.220", "149.154.167.197", "149.154.175.50", "149.154.164.250"]
TARGETS = {"api.telegram.org"}
PROBE_TIMEOUT = 1.5

_orig_getaddrinfo = socket.getaddrinfo


def _probe(ip: str, port: int = 443) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=PROBE_TIMEOUT):
            return True
    except OSError:
        return False


def _pick_ip() -> str:
    for ip in CANDIDATES:
        if _probe(ip):
            return ip
    return CANDIDATES[0]


GOOD_IP = _pick_ip()


def _patched_getaddrinfo(host, port, *args, **kwargs):
    if isinstance(host, bytes):
        name = host.decode("idna", "ignore")
    else:
        name = host or ""
    if name in TARGETS:
        try:
            return _orig_getaddrinfo(GOOD_IP, port, *args, **kwargs)
        except OSError:
            pass
    return _orig_getaddrinfo(host, port, *args, **kwargs)


socket.getaddrinfo = _patched_getaddrinfo
