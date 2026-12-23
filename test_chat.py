import pytest
import json
from fastapi.testclient import TestClient
import time
from main import app, manager

client = TestClient(app)


def test_islam_connect():
    with client.websocket_connect("/ws/Islam") as ws:
        assert "Islam" in manager.active_connections


def test_islam_disconnect():
    with client.websocket_connect("/ws/Islam") as ws:
        assert "Islam" in manager.active_connections
    assert "Islam" not in manager.active_connections


def test_broadcast_three_clients():
    with client.websocket_connect("/ws/Ясик") as ws1, \
         client.websocket_connect("/ws/Аиша") as ws2, \
         client.websocket_connect("/ws/Самса") as ws3:
        time.sleep(0.5)
        ws1.send_json({"type": "message", "text": "1уйре дика хийла массане"})
        assert ws1.receive_json()["text"] == "1уйре дика хийла массане"
        assert ws2.receive_json()["text"] == "1уйре дика хийла массане"
        assert ws3.receive_json()["text"] == "1уйре дика хийла массане"


def test_disconnect_one_client():
    with client.websocket_connect("/ws/Ясик") as ws1, \
         client.websocket_connect("/ws/Аиша") as ws2, \
         client.websocket_connect("/ws/Самса") as ws3:
        time.sleep(0.5)
        ws3.close()
        time.sleep(0.3)
        ws1.send_json({"type": "message", "text": "Самса ушла за хлебом"})
        assert ws1.receive_json()["text"] == "Самса ушла за хлебом"
        assert ws2.receive_json()["text"] == "Самса ушла за хлебом"


def test_duplicate_names():
    ws1 = client.websocket_connect("/ws/TestUser")
    ws1.__enter__()
    try:
        ws2 = client.websocket_connect("/ws/TestUser")
        ws2.__enter__()
        ws2.send_json({"type": "message", "text": "hello"})
        ws2.close()
    except Exception:
        pass
    ws1.close()
    with client.websocket_connect("/ws/NewUser") as ws:
        ws.send_json({"type": "message", "text": "server alive"})
        assert ws.receive_json() is not None


def test_message_structure():
    with client.websocket_connect("/ws/TestUser") as ws:
        time.sleep(0.2)
        ws.send_json({"type": "message", "text": "Проверка"})
        msg = ws.receive_json()
        assert "type" in msg
        assert "username" in msg
        assert "text" in msg
        assert "timestamp" in msg
        assert msg["type"] == "message"
        assert msg["username"] == "TestUser"


def test_timestamp():
    with client.websocket_connect("/ws/TimeUser") as ws:
        time.sleep(0.2)
        ws.send_json({"type": "message", "text": "Время"})
        msg = ws.receive_json()
        ts = msg["timestamp"]
        assert isinstance(ts, str)
        try:
            from datetime import datetime
            datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            float(ts)
        ws.send_json({"type": "message", "text": "Ещё"})
        msg2 = ws.receive_json()
        assert type(ts) == type(msg2["timestamp"])


def test_invalid_json():
    with client.websocket_connect("/ws/StressUser") as ws:
        time.sleep(0.2)
        ws.send_text("это не json {{{")
        time.sleep(0.3)
        ws.send_json({"type": "message", "text": "дийн е"})
        msg = ws.receive_json()
        assert msg["text"] == "дийн е"


def test_cyrillic_emoji():
    with client.websocket_connect("/ws/Элиза") as ws:
        time.sleep(0.2)
        ws.send_json({"type": "message", "text": "ди дика хийла"})
        msg = ws.receive_json()
        assert msg["username"] == "Элиза"
        assert "хихи" in msg["text"]
        assert "марш воаг1ал" in msg["text"]
