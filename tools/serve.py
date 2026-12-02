# -*- coding: utf-8 -*-
"""
로컬 미리보기 서버.

    python tools/serve.py [포트]

파이썬 기본 `http.server` 는 캐시 관련 헤더를 보내지 않아서,
파일을 고쳐도 브라우저가 예전 화면을 계속 보여주는 일이 생깁니다.
이 서버는 매번 새로 받도록 Cache-Control: no-store 를 붙입니다.
"""

import os
import sys
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class NoCacheHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, fmt, *args):
        # 404 와 500 만 남깁니다 (정상 요청 로그는 너무 많습니다)
        if args and str(args[1]).startswith(("4", "5")):
            sys.stderr.write("%s %s\n" % (args[1], args[0]))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    handler = partial(NoCacheHandler, directory=ROOT)
    srv = HTTPServer(("127.0.0.1", port), handler)
    print("미리보기 서버 http://localhost:%d  (캐시 없음)" % port)
    print("폴더: %s" % ROOT)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n종료")


if __name__ == "__main__":
    main()
