#!/usr/bin/env python3
import http.server
import ssl
import socketserver
import http.client
import subprocess
import os

# ---------------- CONFIG ----------------
YOUR_DOMAIN = "your_domain.test"  # 🔥 YOUR DOMAIN
TARGET_HOST = "127.0.0.1"
TARGET_PORT = 3000
CERT_FILE = f"{YOUR_DOMAIN}.pem"
KEY_FILE = f"{YOUR_DOMAIN}-key.pem"
HTTPS_PORT = 8443
# ---------------------------------------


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
            "-subj", f"/C=US/ST=Local/L=Local/O=Local/OU=Local/CN={YOUR_DOMAIN}"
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

class ReverseProxy(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.forward_request()

    def do_POST(self):
        self.forward_request()

    def forward_request(self):
        # Forward request to target server
        conn = http.client.HTTPConnection(TARGET_HOST, TARGET_PORT)
        body = None
        if self.command == "POST":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)

        # Send request
        conn.request(self.command, self.path, body=body, headers=self.headers)
        res = conn.getresponse()

        # Send response back to client
        self.send_response(res.status)
        for h, v in res.getheaders():
            if h.lower() not in ["transfer-encoding", "connection"]:
                self.send_header(h, v)
        self.end_headers()
        self.wfile.write(res.read())
        conn.close()

        print(f"🔐 {self.command} {self.headers.get('Host')} → http://{TARGET_HOST}:{TARGET_PORT}")


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    # Generate SSL certificates if needed
    if not generate_ssl_certificates():
        print("❌ Server startup failed - missing SSL certificates")
        exit(1)
    
    httpd = socketserver.TCPServer(("", HTTPS_PORT), ReverseProxy)

    # Modern SSLContext (works in Python 3.12+)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)

    print(f"🚀 HTTPS Proxy running on https://{YOUR_DOMAIN} → http://{TARGET_HOST}:{TARGET_PORT}")
    httpd.serve_forever()
    