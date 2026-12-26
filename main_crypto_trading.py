#!/usr/bin/env python3
"""
Hydra Trading Bot - Crypto Trading Main Application
Version: 2025.7.15
Main entry point with web interface and API endpoints
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

# FastAPI for web interface
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.auto_trading_system import AutoTradingSystem
from config import load_config
from utils.logger import setup_logger

# Configure logging
logger = setup_logger(__name__)

# Create FastAPI app
app = FastAPI(title="Hydra Crypto Trading Bot", version="2025.7.15")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global trading system instance
trading_system: Optional[AutoTradingSystem] = None

# WebSocket connections
websocket_clients = []

@app.on_event("startup")
async def startup_event():
    """Initialize the trading system on startup"""
    global trading_system
    
    try:
        # Load configuration
        config = load_config()
        
        # Create and initialize trading system
        trading_system = AutoTradingSystem(config)
        await trading_system.initialize()
        
        # Start automated trading
        await trading_system.start()
        
        logger.info("Hydra Crypto Trading Bot started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start trading system: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Clean shutdown of the trading system"""
    global trading_system
    
    if trading_system:
        await trading_system.stop()
        logger.info("Trading system shut down")

@app.get("/")
async def root():
    """Serve the main dashboard"""
    with open("templates/crypto_dashboard.html", "r") as f:
        return HTMLResponse(content=f.read())

@app.get("/api/status")
async def get_status():
    """Get current system status"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    return trading_system.get_system_status()

@app.get("/api/market/movers")
async def get_market_movers():
    """Get top gainers and losers"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    return await trading_system.get_market_movers()

@app.get("/api/bots/active")
async def get_active_bots():
    """Get all active grid bots"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    bots = trading_system.bot_manager.get_active_bots()
    return {"bots": bots, "count": len(bots)}

@app.get("/api/bots/history")
async def get_bot_history(limit: int = 50):
    """Get bot history"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    history = trading_system.bot_manager.get_bot_history(limit)
    return {"history": history, "count": len(history)}

@app.get("/api/bots/performance")
async def get_performance():
    """Get overall performance summary"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    return trading_system.bot_manager.get_performance_summary()

@app.post("/api/bots/analyze")
async def run_analysis():
    """Manually trigger market analysis"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    # Run analysis in background
    analysis_task = asyncio.create_task(trading_system.run_market_analysis())
    
    # Wait a bit for initial results
    await asyncio.sleep(2)
    
    return {
        "status": "analysis_started",
        "message": "Market analysis initiated. Results will be available soon."
    }

@app.get("/api/analysis/latest")
async def get_latest_analysis():
    """Get latest AI analysis results"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    recommendations = trading_system.ai_analyzer.get_latest_recommendations()
    history = trading_system.ai_analyzer.get_analysis_history(hours=1)
    
    return {
        "recommendations": recommendations,
        "analysis_count": len(history),
        "last_analysis": history[0] if history else None
    }

@app.post("/api/bots/{bot_id}/stop")
async def stop_bot(bot_id: str):
    """Stop a specific bot"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    success = await trading_system.bot_manager.stop_bot(bot_id, reason="manual_stop")
    
    if not success:
        raise HTTPException(status_code=404, detail="Bot not found")
    
    return {"status": "stopped", "bot_id": bot_id}

@app.post("/api/config/update")
async def update_config(
    profit_threshold: Optional[float] = None,
    loss_threshold: Optional[float] = None,
    analysis_interval: Optional[int] = None
):
    """Update system configuration"""
    if not trading_system:
        raise HTTPException(status_code=503, detail="Trading system not initialized")
    
    trading_system.update_config(
        profit_threshold=profit_threshold,
        loss_threshold=loss_threshold,
        analysis_interval=analysis_interval
    )
    
    return {"status": "updated", "config": trading_system.get_system_status()['config']}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await websocket.accept()
    websocket_clients.append(websocket)
    
    try:
        # Send initial status
        status = trading_system.get_system_status() if trading_system else {}
        await websocket.send_json({"type": "status", "data": status})
        
        # Keep connection alive and send updates
        while True:
            # Send periodic updates
            if trading_system:
                # Get active bots
                bots = trading_system.bot_manager.get_active_bots()
                await websocket.send_json({"type": "bots", "data": bots})
                
                # Get performance
                performance = trading_system.bot_manager.get_performance_summary()
                await websocket.send_json({"type": "performance", "data": performance})
            
            await asyncio.sleep(5)
            
    except WebSocketDisconnect:
        websocket_clients.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in websocket_clients:
            websocket_clients.remove(websocket)

async def broadcast_update(update_type: str, data: Dict):
    """Broadcast updates to all connected WebSocket clients"""
    disconnected = []
    
    for client in websocket_clients:
        try:
            await client.send_json({"type": update_type, "data": data})
        except:
            disconnected.append(client)
    
    # Remove disconnected clients
    for client in disconnected:
        if client in websocket_clients:
            websocket_clients.remove(client)

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        log_level="info",
        reload=False
    ) 