#!/usr/bin/env python3
"""Modbus TCP 橋接器（大衛工控資訊站 · Modbus 模擬器用）

在能連到 Modbus TCP 裝置的電腦上執行：
    python3 modbus_bridge.py
網頁透過 http://127.0.0.1:8502 送出指令，本程式再以 Modbus TCP 送到區域網路內的裝置。
只需要 Python 3，不需要安裝其他套件。
"""
import json
import socket
import struct
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LISTEN = ("127.0.0.1", 8502)
ALLOWED_ORIGINS = {
    "https://daviddada.jachyi.com",
    "https://daviddada.vercel.app",
    "http://127.0.0.1:8502",
    "http://localhost:8502",
}
ALLOWED_HOSTS = {"127.0.0.1:8502", "localhost:8502"}
FC = {"coil": 1, "discrete": 2, "holding": 3, "input": 4}
EXC = {1: "非法功能碼", 2: "非法資料位址", 3: "非法資料值", 4: "從站裝置故障"}


class ModbusError(Exception):
    pass


def recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ModbusError("裝置關閉了連線")
        buf += chunk
    return buf


def transact(host, port, unit, pdu, timeout=3.0):
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(struct.pack(">HHHB", 1, 0, len(pdu) + 1, unit) + pdu)
        _, _, length, _ = struct.unpack(">HHHB", recv_exact(s, 7))
        body = recv_exact(s, length - 1)
    if body[0] & 0x80:
        code = body[1] if len(body) > 1 else 0
        raise ModbusError(f"裝置回傳例外 {code}：{EXC.get(code, '未知錯誤')}")
    return body


def read_values(host, port, unit, area, addr, count):
    fc = FC[area]
    body = transact(host, port, unit, struct.pack(">BHH", fc, addr, count))
    if fc in (1, 2):
        return [bool(body[2 + i // 8] >> (i % 8) & 1) for i in range(count)]
    return [struct.unpack(">H", body[2 + 2 * i: 4 + 2 * i])[0] for i in range(count)]


def write_values(host, port, unit, area, addr, values):
    if area == "coil":
        if len(values) == 1:
            pdu = struct.pack(">BHH", 5, addr, 0xFF00 if values[0] else 0x0000)
        else:
            data = bytearray((len(values) + 7) // 8)
            for i, v in enumerate(values):
                if v:
                    data[i // 8] |= 1 << (i % 8)
            pdu = struct.pack(">BHHB", 15, addr, len(values), len(data)) + bytes(data)
    elif area == "holding":
        if len(values) == 1:
            pdu = struct.pack(">BHH", 6, addr, values[0])
        else:
            pdu = struct.pack(">BHHB", 16, addr, len(values), 2 * len(values))
            pdu += b"".join(struct.pack(">H", v) for v in values)
    else:
        raise ModbusError("此區域為唯讀")
    transact(host, port, unit, pdu)


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Private-Network", "true")
            return True
        return False

    def _origin_allowed(self, require_origin=False):
        """伺服器端強制檢查 Host 與 Origin，不只靠 CORS 標頭。

        POST（讀寫裝置）必須帶白名單內的 Origin；其他網站送來的
        請求（包含表單式的簡單請求）一律拒絕。換自訂網域時，
        記得把新網域的 Origin 加進 ALLOWED_ORIGINS。
        """
        if self.headers.get("Host", "") not in ALLOWED_HOSTS:
            return False
        origin = self.headers.get("Origin", "")
        if not origin:
            return not require_origin
        return origin in ALLOWED_ORIGINS

    def _send(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204 if self._cors() else 403)
        self.end_headers()

    def do_GET(self):
        if not self._origin_allowed():
            return self._send(403, {"ok": False, "error": "來源不允許"})
        self._send(200, {"ok": True, "bridge": "modbus-tcp"})

    def do_POST(self):
        if not self._origin_allowed(require_origin=True):
            return self._send(403, {"ok": False, "error": "來源不允許"})
        if self.path != "/api/op":
            return self._send(404, {"ok": False, "error": "找不到路徑"})
        if "application/json" not in self.headers.get("Content-Type", ""):
            return self._send(415, {"ok": False, "error": "需要 application/json"})
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            host, port = str(req["host"]).strip(), int(req.get("port", 502))
            unit, area, addr = int(req.get("unit", 1)), req["area"], int(req["addr"])
            if area not in FC:
                raise ModbusError("區域代號錯誤")
            if not 1 <= port <= 65535:
                raise ModbusError("埠號需在 1 到 65535 之間")
            if not 0 <= unit <= 247:
                raise ModbusError("Unit ID 需在 0 到 247 之間")
            if not 0 <= addr <= 65535:
                raise ModbusError("位址需在 0 到 65535 之間")
            if req["op"] == "read":
                count = int(req.get("count", 1))
                limit = 2000 if area in ("coil", "discrete") else 125
                if not 1 <= count <= limit:
                    raise ModbusError(f"數量需在 1 到 {limit} 之間")
                if addr + count > 65536:
                    raise ModbusError("起始位址加數量超出範圍")
                data = read_values(host, port, unit, area, addr, count)
                return self._send(200, {"ok": True, "data": data})
            if req["op"] == "write":
                values = [int(v) for v in req["values"]]
                if not 1 <= len(values) <= 123:
                    raise ModbusError("一次寫入 1 到 123 筆")
                if addr + len(values) > 65536:
                    raise ModbusError("起始位址加數量超出範圍")
                if area == "coil" and any(v not in (0, 1) for v in values):
                    raise ModbusError("線圈寫入值需為 0 或 1")
                if area == "holding" and any(not 0 <= v <= 65535 for v in values):
                    raise ModbusError("暫存器寫入值需在 0 到 65535 之間")
                write_values(host, port, unit, area, addr, values)
                return self._send(200, {"ok": True})
            raise ModbusError("不支援的操作")
        except Exception as e:  # 連線錯誤、逾時、參數錯誤都回傳給網頁
            self._send(400, {"ok": False, "error": str(e) or e.__class__.__name__})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print(f"Modbus TCP 橋接器已啟動：http://{LISTEN[0]}:{LISTEN[1]}（按 Ctrl+C 結束）")
    ThreadingHTTPServer(LISTEN, Handler).serve_forever()
