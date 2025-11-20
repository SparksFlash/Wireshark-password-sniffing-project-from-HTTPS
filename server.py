import http.server
import socketserver
import urllib.parse
import ssl
import argparse
import os
import datetime

# Load HTML templates from the `templates/` directory when available.
def _load_template(name):
    base = os.path.dirname(__file__)
    path = os.path.join(base, 'templates', name)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception:
        return ''

LOGIN_HTML = _load_template('index.html') or '<html><body><h1>Wireshark Lab</h1><form method="POST" action="/login"><input name="username"><input name="password"><button>Submit</button></form></body></html>'

SUCCESS_HTML = _load_template('success.html') or '<html><body><h1>Access Granted</h1><p>Username: {username}</p><p>Password: {password}</p></body></html>'


class PremiumHandler(http.server.SimpleHTTPRequestHandler):
    is_https = False

    def do_GET(self):
        if self.path == '/favicon.ico':
            return self.send_response(204)
        # let the base handler serve static files under /static/ and common assets
        static_exts = ('.css', '.js', '.png', '.svg', '.ico', '.woff2', '.woff', '.json')
        if self.path.startswith('/static/') or self.path.endswith(static_exts):
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
        mode = "HTTPS" if self.is_https else "HTTP"
        mode_color = "#7ef3d6" if self.is_https else "#ff9aa2"
        warning = ("All credentials are transmitted in CLEAR TEXT and visible in Wireshark!" 
                   if not self.is_https else
                   "All credentials are ENCRYPTED with TLS 1.3 - protected from packet sniffers.")

        html = LOGIN_HTML.replace("{mode}", mode).replace("{mode_color}", mode_color).replace("{warning}", warning)

        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.send_header('X-XSS-Protection', '0')
        self.end_headers()
        self.wfile.write(html.encode())

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        params = urllib.parse.parse_qs(post_data.decode())

        username = params.get('username', [''])[0]
        password = params.get('password', [''])[0]

        encryption_note = ("POST contents will be visible in clear-text on the wire (Wireshark)" 
                           if not self.is_https else
                           "POST contents are transmitted over TLS and are encrypted on the wire.")

        response = SUCCESS_HTML.replace("{username}", username).replace("{password}", password).replace("{encryption_note}", encryption_note)

        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(response.encode())


# === Server Setup ===
parser = argparse.ArgumentParser(description='Premium Wireshark Security Demo')
parser.add_argument('--secure', action='store_true', help='Run as HTTPS (TLS encrypted)')
args = parser.parse_args()

PORT = 8000
Handler = PremiumHandler

httpd = socketserver.TCPServer(("", PORT), Handler)

if args.secure:
    if not os.path.exists('server_cert.pem'):
        print("Generating self-signed certificate for HTTPS...")
        os.system(
            "openssl req -new -x509 -days 365 -nodes -out server_cert.pem -keyout server_key.pem -subj '/CN=localhost' > /dev/null 2>&1")

    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(certfile="server_cert.pem", keyfile="server_key.pem")
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    Handler.is_https = True
    protocol = "HTTPS"
    url = f"https://localhost:{PORT}"
else:
    protocol = "HTTP"
    url = f"http://localhost:{PORT}"

print("=" * 60)
print("    WIRESHARK PASSWORD SNIFFING LAB - PREMIUM EDITION")
print("=" * 60)
print(f"   Mode: {protocol} (TLS {'ENABLED 🛡️' if args.secure else 'DISABLED ⚠️'})")
print(f"   Open: {url}")
print("   Use credentials: admin / P@ssw0rd123!")
print("   Start Wireshark → Capture on loopback → Filter: tcp.port == 8000")
print("=" * 60)
httpd.serve_forever()