# Wireshark Security Lab — Demo

This project is licensed under the MIT License — see `LICENSE`.

A lightweight demo server that illustrates how credentials flow over the network and how packet capture tools like Wireshark can observe (and — when configured — decrypt) network traffic. This repository provides a small HTTP/HTTPS server with a premium-themed UI for hands-on learning about clear-text vs encrypted transmissions.

---

## Table of Contents
- [Project Overview](#project-overview)
- [Files](#files)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
  - [HTTP (plain)](#http-plain)
  - [HTTPS (TLS)](#https-tls)
- [Capturing with Wireshark](#capturing-with-wireshark)
  - [Selecting loopback (`lo`)](#selecting-loopback-lo)
  - [Capture and display filters](#capture-and-display-filters)
  - [Follow TCP stream to view POST body](#follow-tcp-stream-to-view-post-body)
- [Decrypting HTTPS in Wireshark](#decrypting-https-in-wireshark)
  - [Preferred: Browser SSL key logging](#preferred-browser-ssl-key-logging)
  - [Alternative: Server private key (limited)](#alternative-server-private-key-limited)
- [Automated capture example (tcpdump)](#automated-capture-example-tcpdump)
- [Security & Safety Notes](#security--safety-notes)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

---

## Project Overview
This project provides a minimal Python HTTP server that serves a login form and demonstrates how credentials appear on the network when submitted. It supports running on HTTP (plain) and HTTPS (self-signed certificate) and includes a modern UI (`templates/`) and static assets (`static/css`, `static/js`). The demo is intended for learning and lab environments only.

## Files
- `server.py` — main server program. Run this to start the demo server.
- `templates/index.html` — login page template.
- `templates/success.html` — success page template.
- `static/css/style.css` — theme and layout styles.
- `static/js/bg.js` — security-themed radar & grid background animation.

## Prerequisites
- Python 3.8+ (system Python 3 on most Linux distributions)
- `openssl` (optional — server will generate a self-signed cert if `--secure` is used)
- Wireshark (for packet capture and analysis)
- Optional: `tcpdump` for command-line capture

## Installation
Clone the repository and change into the project directory:

```bash
git clone <your-repo-url> wireshark-demo
cd wireshark-demo
```

No external Python packages are required for this demo — it uses the standard library http.server.

## Usage
Run the demo server.

### HTTP (plain)
```bash
python3 server.py
# Open http://localhost:8000 in your browser
```

![HTTP capture showing plain credentials](images/http.png)

![HTTP mode screenshot](images/httpmode.png)

### HTTPS (TLS)
This will generate `server_cert.pem` and `server_key.pem` automatically if they don't exist.

```bash
python3 server.py --secure
# Open https://localhost:8000 and accept the self-signed certificate in your browser
```

![HTTPS capture showing encrypted TLS records](images/https.png)

![HTTPS mode screenshot](images/httpsmode.png)

Default demo credentials (printed at startup): `admin / P@ssw0rd123!` — the login form is prefilled for convenience.

## Capturing with Wireshark
This demo is designed to be captured on the loopback interface (local traffic). The common steps:

1. Start Wireshark and choose the loopback interface (`lo`) or use `tshark -D` to list interfaces.
2. Start a capture.
3. Submit the form in your browser or use `curl` to POST credentials.
4. Stop the capture and inspect packets.

### Selecting loopback (`lo`)
On Linux, the loopback interface is usually named `lo`. If you prefer the command line, list interfaces:

```bash
ip link show
# or
ip addr show
# or
sudo tshark -D
```

In the Wireshark GUI you should see an entry named `lo` or `Loopback`. Pick that and start capturing.

### Capture and display filters
- Capture filter (applies while recording):
```
 tcp port 8000
```
- Useful display filter after capture:
```
 tcp.port == 8000
```

### Follow TCP stream to view POST body
Find a packet that contains the HTTP `POST /login` request, right-click it and choose `Follow` → `TCP Stream`. The full HTTP request and response (including the POST body with `username` and `password`) will be shown as text.

## Decrypting HTTPS in Wireshark
If you run the demo using `--secure` TLS will encrypt the POST data. To decrypt and view the HTTP contents in Wireshark you can use one of these methods.

### Preferred: Browser SSL key logging
This is the most reliable way to decrypt TLS sessions for browsers using modern (ECDHE) ciphers.

1. Set `SSLKEYLOGFILE` and start your browser from the same shell (example for Firefox/Chromium on Linux):

```bash
export SSLKEYLOGFILE="$HOME/sslkeys.log"
firefox &
# or for chromium
# SSLKEYLOGFILE="$HOME/sslkeys.log" chromium &
```

2. In Wireshark: `Edit` → `Preferences` → `Protocols` → `TLS` (or `SSL`) → set `(Pre)-Master-Secret log filename` to `~/sslkeys.log`.
3. Start capture on `lo`, visit `https://localhost:8000`, submit the form. Wireshark will use the keys in the log file to decrypt TLS sessions it can.

Notes:
- Make sure the browser is launched after exporting `SSLKEYLOGFILE` so it writes session keys.
- You will still need to accept the self-signed certificate in the browser to complete the handshake.

### Alternative: Server private key (limited)
You can configure Wireshark to use the server private key (Preferences → Protocols → TLS → RSA keys list). This only works for RSA key exchange (rare with modern defaults) and will not decrypt ECDHE sessions. For modern browsers/servers, prefer the SSL key logging method.

## Automated capture example (tcpdump)
If you want a repeatable capture saved to a pcap file:

```bash
# record loopback traffic for port 8000
sudo tcpdump -i lo -w demo.pcap 'tcp port 8000'
# while tcpdump runs, submit the form or run:
curl -v -X POST -d "username=admin&password=P@ssw0rd123!" http://127.0.0.1:8000/login
# stop tcpdump with Ctrl-C and open demo.pcap in Wireshark
wireshark demo.pcap
```

## Security & Safety Notes
- This project intentionally demonstrates credential capture for educational purposes. Do **not** use real credentials on this demo server.
- Only run captures on hosts and networks you control and have permission to monitor.
- Self-signed certificates are fine for lab use but should not be used in production.

## Contributing
Contributions are welcome. If you want to add features (e.g., logging captured credentials to a file, adding example PCAPs, or improving the UI), open an issue or send a pull request.

## License
This project is provided as-is for educational purposes. Add your preferred license (e.g., MIT) here.

## Contact
Maintainer: Sandipta Saha

---

If you'd like, I can also:
- Add a small helper script (`run_and_capture.sh`) that starts a short tcpdump, posts demo credentials, and saves a pcap for easy inspection.
- Add a `CONTRIBUTING.md` and `LICENSE` file (MIT template).
- Replace Google font imports with local `woff2` files so the demo works offline.

Tell me which of these you'd like next and I will add it to the repo.