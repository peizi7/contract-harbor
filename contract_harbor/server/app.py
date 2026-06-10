from http.server import ThreadingHTTPServer

from contract_harbor.engine.service import ValidationService
from contract_harbor.server.handlers import HarborRequestHandler


def build_handler(state_dir=None):
    class ConfiguredHandler(HarborRequestHandler):
        service_factory = staticmethod(lambda: ValidationService(state_dir))

    return ConfiguredHandler


def run_server(host: str = "127.0.0.1", port: int = 8128, state_dir=None):
    handler = build_handler(state_dir)
    server = ThreadingHTTPServer((host, port), handler)
    print("Contract Harbor listening on http://%s:%s" % (host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

