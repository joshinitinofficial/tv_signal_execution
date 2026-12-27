# TradingView Webhook Bot

This repository contains a lightweight Python FastAPI webhook receiver that captures trade signals from TradingView alerts and processes them. It also includes the Pine Script v5 strategy needed to trigger alerts automatically.

## Project Structure

* `main.py`: The Python bot containing the `/webhook` endpoint.
* `requirements.txt`: Python package dependencies.
* `tradingview_alert.txt`: Reference code for Pine Script v5 and alert structures.

---

## Step-by-Step Setup Guide

### 1. Setup the Python Bot locally

1. Open your terminal in the project directory.
2. Initialize a Python virtual environment:
   ```bash
   python3 -m venv venv
   ```
3. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the FastAPI server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
   *(Keep this terminal window running!)*

---

### 2. Expose the Server to the Internet (using ngrok)

TradingView needs a public HTTPS URL to send alerts. Since your server runs locally, use `ngrok`:

1. Install ngrok (if not already installed):
   ```bash
   brew install ngrok/ngrok/ngrok
   ```
2. Configure your ngrok auth token (from your [ngrok dashboard](https://dashboard.ngrok.com/)):
   ```bash
   ngrok config add-authtoken <YOUR_NGROK_TOKEN>
   ```
3. Start the tunnel, pointing explicitly to your local IPv4 address:
   ```bash
   ngrok http 127.0.0.1:8000
   ```
4. Copy the secure forwarding URL (e.g. `https://xxxx-xx-xx.ngrok-free.dev`).
5. Your webhook URL will be: `https://xxxx-xx-xx.ngrok-free.dev/webhook`

---

### 3. Setup TradingView Alerts

#### Option A: Using Pine Script v5 (Recommended)
1. Add the following alert JSON format into your strategy script:
   ```pinescript
   longAlertJson  = '{"passphrase": "your_secure_passphrase_here", "action": "long_strategy"}'
   shortAlertJson = '{"passphrase": "your_secure_passphrase_here", "action": "short_strategy"}'
   
   if (longCondition)
       alert(longAlertJson, alert.freq_once_per_bar_close)
       
   if (shortCondition)
       alert(shortAlertJson, alert.freq_once_per_bar_close)
   ```
2. In TradingView, create a new alert on your strategy.
3. Under **Condition**, choose your strategy name, and select **`alert() function calls only`** from the second dropdown.
4. Go to the **Notifications** tab, check the **Webhook URL** box, and paste your ngrok webhook URL.
5. Save the alert.

#### Option B: Manual Alert (Without script modification)
If you create a standard price alert on a chart, you can paste the JSON payload directly into the **Message** box:
```json
{
  "passphrase": "your_secure_passphrase_here",
  "action": "long_strategy"
}
```

---

## Testing locally with `curl`

To manually verify if your server is running and accessible via ngrok, run this command in your terminal (replace the domain with your current ngrok domain):

```bash
curl -X POST https://xxxx-xx-xx.ngrok-free.dev/webhook \
  -H "Content-Type: application/json" \
  -d '{"passphrase": "your_secure_passphrase_here", "action": "long_strategy"}'
```
You should get a JSON success response with a timestamp.
