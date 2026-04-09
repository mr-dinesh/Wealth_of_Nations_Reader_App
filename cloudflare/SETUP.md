# Cloudflare Tunnel Setup

## 1. Install cloudflared

```bash
# Debian/Ubuntu
curl -L https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-main.gpg >/dev/null
echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' | sudo tee /etc/apt/sources.list.d/cloudflared.list
sudo apt update && sudo apt install cloudflared
```

## 2. Authenticate with your Cloudflare account

```bash
cloudflared tunnel login
# Opens browser → select your domain → saves cert to ~/.cloudflared/cert.pem
```

## 3. Create the tunnel

```bash
cloudflared tunnel create wealth-reader
# Outputs: TUNNEL_ID (a UUID) — copy it
```

## 4. Edit tunnel.yml

Replace `TUNNEL_ID_HERE` and `reader.yourdomain.com` in `cloudflare/tunnel.yml`.

## 5. Create DNS record

```bash
cloudflared tunnel route dns wealth-reader reader.yourdomain.com
```

## 6. Run the tunnel (alongside the Flask app)

```bash
# Terminal 1 — Flask app
source venv/bin/activate && python app.py

# Terminal 2 — Cloudflare tunnel
cloudflared tunnel --config cloudflare/tunnel.yml run
```

Your app is now live at https://reader.yourdomain.com — HTTPS handled automatically by Cloudflare.

## 7. Run as a system service (optional, auto-starts on boot)

```bash
sudo cloudflared service install
# Copies tunnel config to /etc/cloudflared/ and registers a systemd service
sudo systemctl enable cloudflared
sudo systemctl start cloudflared
```

## Access restriction

The Flask app already requires a password (set `ACCESS_PASSWORD` in `.env`).

For an extra layer, you can enable **Cloudflare Zero Trust Access** in the dashboard:
- Go to Zero Trust → Access → Applications → Add an application
- Set your hostname, add a policy: "Emails → is → your@email.com"
- Cloudflare will gate the entire site behind an email OTP before even reaching your Flask login.
