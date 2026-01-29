## Quick Start

### Configuration

# Create a `.env` file in the project root:
REDIS_URL=redis://<host>:<port>/<db>
REDIS_BROADCAST_CHANNEL=<channel_name>
REDIS_CONN_COUNT_KEY=<connection_counter_key>

### Install Dependencies
pip install -r requirements.txt

### Run the Application
uvicorn src.main:app --port 8000

### Test WebSocket
const ws = new WebSocket("ws://localhost:8000/ws");
ws.onmessage = e => console.log(e.data);

### Shutdown Graceful shutdown logic

1. When the process receives a shutdown signal (`SIGINT` or `SIGTERM`), Uvicorn initiates the application shutdown.
2. FastAPI triggers the shutdown handler.
3. A shared shutdown flag is set to signal background tasks to stop.
4. Background tasks are cancelled:
   - Redis subscriber task
   - Periodic notification task
5. The application waits until one of the following conditions is met:
   - all active WebSocket connections are closed, or
   - a maximum shutdown timeout is reached.
6. Shutdown progress (connection count and remaining time) is logged.
7. The application exits cleanly.

### Multi-worker considerations

- Each Uvicorn worker tracks its own in-memory WebSocket connections.
- A global connection counter stored in Redis is used to determine when all connections across workers are closed.
- This allows coordinated shutdown behavior even when multiple workers are running.

