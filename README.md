# DNS + HTTPS Reverse Proxy

A simple DNS and HTTPS reverse proxy implementation to forward requests to a local application.

## Files

### 1. dns_https_redirect.py
A combined DNS server and HTTPS reverse proxy that forwards requests to a local application.

**Key Features:**
- DNS server (UDP port 5053) that resolves configured domains to 127.0.0.1
- HTTPS reverse proxy (TCP port 8443) that forwards requests to localhost:3000
- Automatic generation of self-signed SSL certificates if they don't exist
- Multi-threaded server for handling both DNS and HTTPS requests
- Logging of DNS and HTTPS proxy activity

**Configuration (lines 16-30):**
```python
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
```

### 2. https_proxy.py
A standalone HTTPS reverse proxy server.

**Key Features:**
- HTTPS proxy server (port 8443) that forwards requests to a local target
- Automatic generation of self-signed SSL certificates
- Supports both GET and POST requests
- Logs proxy activity

**Configuration (lines 9-15):**
```python
YOUR_DOMAIN = "your_domain.test"  # 🔥 YOUR DOMAIN
TARGET_HOST = "127.0.0.1"
TARGET_PORT = 3000
CERT_FILE = f"{YOUR_DOMAIN}.pem"
KEY_FILE = f"{YOUR_DOMAIN}-key.pem"
HTTPS_PORT = 8443
```

### 3. requirements.txt
Lists the Python dependencies required for the project:
```
dnslib==0.9.26
```

## Installation

### Prerequisites
- Python 3.6 or higher
- pip package manager
- OpenSSL (for generating SSL certificates)

### Installation Steps

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Using dns_https_redirect.py (Combined DNS + HTTPS Proxy)

Start the combined server:
```bash
python dns_https_redirect.py
```

The server will:
1. Generate self-signed SSL certificates if they don't exist
2. Start DNS server on port 5053
3. Start HTTPS proxy on port 8443
4. Forward all requests to localhost:3000

### Using https_proxy.py (Standalone HTTPS Proxy)

Start the standalone proxy:
```bash
python https_proxy.py
```

The server will:
1. Generate self-signed SSL certificates if they don't exist
2. Start HTTPS proxy on port 8443
3. Forward all requests to localhost:3000

## Configuration

### Updating Target Port
Change the `TARGET_PORT` variable in either script to point to your local application's port.

### Adding Domains (dns_https_redirect.py)
Update the `DOMAINS` set to include additional domains to be resolved.

### Customizing Ports
Modify `DNS_PORT` and `HTTPS_PORT` variables to use different ports.

## Testing the Setup

1. Add entries to your hosts file (or configure your DNS server) to resolve the domains to 127.0.0.1
2. Start your local application on port 3000
3. Start the proxy server(s)
4. Access your application using HTTPS with one of the configured domains

## Security Considerations

- This implementation uses self-signed SSL certificates, which will cause browser security warnings
- For production environments, use properly signed certificates from a trusted CA
- The DNS server is not intended for production use and should only be used for local development
- Ensure your local network is secure when using these servers

## License

This project is licensed under the MIT License.
