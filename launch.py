import webbrowser
from server import ThreadingHTTPServer, Handler

if __name__ == '__main__':
    try:
        server = ThreadingHTTPServer(('127.0.0.1',8090),Handler)
    except OSError:
        server = ThreadingHTTPServer(('127.0.0.1',0),Handler)
    with server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url, '  |  Ctrl+C to stop', flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
