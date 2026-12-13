import http.client
import socket
import sys
from time import perf_counter

HOST = "localhost"
PORT = 8000


def elapsed_ms(start):
    return (perf_counter() - start) * 1000


def main(path):
    stage = "이름 해석"
    try:
        start = perf_counter()
        addresses = socket.getaddrinfo(
            HOST, PORT, family=socket.AF_INET, type=socket.SOCK_STREAM
        )
        address = addresses[0][4]
        print(f"{stage}: {address[0]} ({elapsed_ms(start):.2f} ms)")

        stage = "TCP 연결"
        start = perf_counter()
        with socket.create_connection(address, timeout=3) as connection:
            print(f"{stage}: {connection.getpeername()} ({elapsed_ms(start):.2f} ms)")
            stage = "HTTP 응답 헤더"
            start = perf_counter()
            request = f"GET {path} HTTP/1.1\r\nHost: {HOST}:{PORT}\r\nConnection: close\r\n\r\n"
            connection.sendall(request.encode("ascii"))
            with http.client.HTTPResponse(connection) as response:
                response.begin()
                print(f"{stage}: {response.status} {response.reason} ({elapsed_ms(start):.2f} ms)")
    except (OSError, http.client.HTTPException) as error:
        print(f"{stage} 실패: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "/"
    if not path.startswith("/") or not path.isascii() or any(
        ord(character) <= 32 or ord(character) == 127 for character in path
    ):
        sys.exit("ASCII 경로를 입력하세요. 공백은 %20으로 표기합니다.")
    sys.exit(main(path))
