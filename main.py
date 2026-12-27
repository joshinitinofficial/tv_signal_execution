import logging
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Request, Header
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="TradingView Webhook Receiver")

# Define expected payload structure
class TradeSignal(BaseModel):
    passphrase: str
    action: str  # e.g. "long_strategy", "short_strategy"
    ticker: Optional[str] = "UNKNOWN"
    price: Optional[float] = 0.0
    quantity: Optional[float] = 0.0
    strategy_name: Optional[str] = "TradingView Strategy"

# Secret passphrase to secure the webhook endpoint.
# TradingView webhook alerts should include this passphrase to authenticate.
WEBHOOK_PASSPHRASE = "your_secure_passphrase_here"

@app.get("/")
def read_root():
    return {"status": "running", "message": "Webhook receiver is active."}

@app.post("/webhook")
async def receive_webhook(request: Request):
    # Read raw body first for debugging
    raw_body = await request.body()
    body_str = raw_body.decode("utf-8")
    logger.info(f"Incoming Raw Payload: {body_str}")
    
    # Parse JSON manually to handle validation
    try:
        data = await request.json()
        signal = TradeSignal(**data)
    except Exception as e:
        logger.error(f"Validation Error: {str(e)} | Raw Body: {body_str}")
        raise HTTPException(status_code=422, detail=f"Unprocessable Content: {str(e)}")

    # Verify authorization passphrase
    if signal.passphrase != WEBHOOK_PASSPHRASE:
        logger.warning(f"Unauthorized access attempt with invalid passphrase: {signal.passphrase}")
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid passphrase.")
    
    # Log received signal details
    logger.info(f"Signal Received -> Strategy: {signal.strategy_name} | Ticker: {signal.ticker} | Action: {signal.action.upper()} | Price: {signal.price} | Qty: {signal.quantity}")
    
    # Process signal (this is where you will plug in your broker API connection later)
    # Example:
    # if signal.action.lower() == "buy":
    #     broker.place_buy_order(symbol=signal.ticker, qty=signal.quantity)
    
    import datetime
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return {
        "status": "success",
        "message": "Signal received successfully",
        "timestamp": current_time,
        "received_data": {
            "ticker": signal.ticker,
            "action": signal.action,
            "price": signal.price,
            "quantity": signal.quantity
        }
    }
