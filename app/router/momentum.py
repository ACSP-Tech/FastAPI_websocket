from fastapi import APIRouter,  WebSocket, WebSocketDisconnect
import httpx
from fastapi import HTTPException, status
from ..utils.momentum import get_coaching_reply


router = APIRouter(tags=["A2A Coaching"])

@router.websocket("/a2a/NextStep")
async def websocket_action_accelerator(websocket: WebSocket):
    """
    Establishes a WebSocket connection for continuous, real-time coaching.
    The client sends a raw text message, and the server sends a formatted reply.
    """
    await websocket.accept()
    print("WebSocket accepted.")
    
    # Note: We create a single httpx client session for the entire connection duration
    async with httpx.AsyncClient() as client:
        try:
            while True:
                # 1. Receive message from client (The user's progress message)
                data = await websocket.receive_text()
                
                # Check for empty message
                if not data:
                    continue 
                
                print(f"WS received message: {data}")
                
                # 2. Process the message using the core logic
                try:
                    # 'data' (the message) is treated as the 'current_focus_area'
                    reply_text = await get_coaching_reply(client, data)
                    
                    # 3. Send the final formatted reply back to the client
                    await websocket.send_text(reply_text)
                    
                except HTTPException as http_e:
                    # Send HTTP exceptions back as text (e.g., moderation failure)
                    await websocket.send_text(f"Error: {http_e.detail}")
                except Exception as e:
                    # Handle unexpected errors gracefully within the loop
                    error_message = f"Internal processing error: {type(e).__name__}"
                    await websocket.send_text(error_message)
                    print(f"Error in WS processing loop: {e}")
                    
        except WebSocketDisconnect:
            # Connection closed by the client
            print("WebSocket disconnected.")
        except Exception as e:
            # General connection error
            print(f"WebSocket fatal error: {e}")
        finally:
            # Attempt to gracefully close the connection if it hasn't been already
            try:
                await websocket.close()
            except RuntimeError:
                pass # Connection already closed


@router.get("/", status_code=status.HTTP_200_OK)
def read_root():
    """
    API Health Check: Confirms the Momentum Analyst Service is running.
    """
    return {"message": "Momentum Analyst AI Service is Operational"}