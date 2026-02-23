#!/usr/bin/env python3
"""
Single-file DNS + HTTPS Reverse Proxy to localhost:3000
"""

import ssl
import time
import socketserver
import threading
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
from dnslib import DNSRecord, DNSHeader, RR, A, QTYPE
import subprocess
import os

# ───────────────────── CONFIG ─────────────────────
DNS_PORT = 5053
HTTPS_PORT = 8443
LOCAL_IP = "127.0.0.1"
TARGET_PORT = 3000   # 🔥 YOUR LOCAL APP
TTL = 300

CERT_FILE = "cert.pem"
KEY_FILE = "key.pem"

DOMAINS = {
    "blog.mylocal.test",
    "mylocal.test",
}
# ──────────────────────────────────────────────────


def generate_ssl_certificates():
    """Generate self-signed SSL certificates if they don't exist"""
    if os.path.exists(CERT_FILE) and os.path.exists(KEY_FILE):
        print("✅ SSL certificates already exist")
        return True
    
    print("🔐 Generating self-signed SSL certificates...")
    
    try:
        # Generate private key
        subprocess.run([
            "openssl", "genrsa", "-out", KEY_FILE, "2048"
        ], check=True, capture_output=True, text=True)
        
        # Generate certificate signing request (CSR)
        subprocess.run([
            "openssl", "req", "-new", "-key", KEY_FILE, "-out", "cert.csr",
            "-subj", f"/C=US/ST=Local/L=Local/O=Local/OU=Local/CN={list(DOMAINS)[0]}"
        ], check=True, capture_output=True, text=True)
        
        # Generate self-signed certificate
        subprocess.run([
            "openssl", "x509", "-req", "-in", "cert.csr", "-signkey", KEY_FILE,
            "-out", CERT_FILE, "-days", "365"
        ], check=True, capture_output=True, text=True)
        
        # Clean up CSR
        if os.path.exists("cert.csr"):
            os.remove("cert.csr")
            
        print("✅ SSL certificates generated successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to generate SSL certificates: {e}")
        return False
    except Exception as e:
        print(f"❌ Error generating SSL certificates: {e}")
        return False


# ─────────────── DNS SERVER ───────────────
class DNSHandler(socketserver.BaseRequestHandler):
    def handle(self):
        data, sock = self.request
        request = DNSRecord.parse(data)
        qname = str(request.q.qname).rstrip(".")

        reply = DNSRecord(
            DNSHeader(id=request.header.id, qr=1, aa=1),
            q=request.q
        )

        if qname in DOMAINS:
            reply.add_answer(
                RR(
                    rname=request.q.qname,
                    rtype=QTYPE.A,
                    rclass=1,
                    ttl=TTL,
                    rdata=A(LOCAL_IP)
                )
            )
            print(f"🌐 DNS   {qname} → {LOCAL_IP}")

        sock.sendto(reply.pack(), self.client_address)


# ─────────────── HTTPS REVERSE PROXY ───────────────
class HTTPSProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.proxy()

    def do_POST(self):
        self.proxy()

    def proxy(self):
        try:
            conn = http.client.HTTPConnection("127.0.0.1", TARGET_PORT)
            headers = dict(self.headers)
            headers["Host"] = f"127.0.0.1:{TARGET_PORT}"

            body = None
            if "Content-Length" in headers:
                body = self.rfile.read(int(headers["Content-Length"]))

            conn.request(self.command, self.path, body=body, headers=headers)
            resp = conn.getresponse()

            self.send_response(resp.status)
            for h, v in resp.getheaders():
                if h.lower() != "transfer-encoding":
                    self.send_header(h, v)
            self.end_headers()

            self.wfile.write(resp.read())
            conn.close()

            print(f"🔐 HTTPS proxy → localhost:{TARGET_PORT}")

        except Exception as e:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(str(e).encode())

    def log_message(self, *args):
        pass


def start_dns():
    server = socketserver.ThreadingUDPServer(("", DNS_PORT), DNSHandler)
    server.serve_forever()


def start_https():
    httpd = HTTPServer(("", HTTPS_PORT), HTTPSProxyHandler)

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)

    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()


# ─────────────── MAIN ───────────────
if __name__ == "__main__":
    print("\n🚀 DNS + HTTPS Reverse Proxy STARTED\n")
    
    # Generate SSL certificates if needed
    if not generate_ssl_certificates():
        print("❌ Server startup failed - missing SSL certificates")
        exit(1)

    threading.Thread(target=start_dns, daemon=True).start()
    threading.Thread(target=start_https, daemon=True).start()

    print(f"🌐 DNS   UDP  {DNS_PORT}")
    print(f"🔐 HTTPS TCP {HTTPS_PORT}")
    print(f"➡️  Forwarding to localhost:{TARGET_PORT}")
    print("Press CTRL+C to stop\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
