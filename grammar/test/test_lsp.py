"""Standalone integration test: python3 grammar/test/test_lsp.py."""

import json
import queue
import re
import shutil
import subprocess
import threading
import unittest
from pathlib import Path


FIXTURE = Path(__file__).parent / "fixtures" / "kitchen_sink.als"
TIMEOUT = 20


def position(text, offset):
    before = text[:offset]
    line = before.count("\n")
    # LSP positions are UTF-16 code units, not Python character offsets.
    character = len(before.rsplit("\n", 1)[-1].encode("utf-16-le")) // 2
    return {"line": line, "character": character}


class LspDefinitionTest(unittest.TestCase):
    def test_node_parameter_definition(self):
        text = FIXTURE.read_text(encoding="utf-8")
        declaration = re.search(r"\bsig\s+(Node)\s*\{\s*edge\s*:\s*set\s+Node\s*\}", text)
        parameter = re.search(r"\bpred\s+connected\s*\[\s*n\s*:\s*(Node)\s*\]", text)
        body = re.search(r"\bpred\s+connected\s*\[[^\]]*\]\s*\{\s*some\s+n\s*\.\s*edge\s*\}", text)
        run = re.search(r"\brun\s+connected\b", text)
        self.assertTrue(declaration and parameter and body and run, "Kitchen-sink navigation fixture changed")
        self.check_definition(FIXTURE, text, parameter, FIXTURE, text, declaration)

    def test_imported_signature_definition(self):
        client = FIXTURE.parent / "navigation_client.als"
        library = FIXTURE.parent / "navigation_library.als"
        text = client.read_text(encoding="utf-8")
        library_text = library.read_text(encoding="utf-8")
        self.assertRegex(text, r"\bopen\s+navigation_library\b")
        reference = re.search(r"\bpred\s+usesImported\s*\[\s*n\s*:\s*(ImportedNode)\s*\]", text)
        declaration = re.search(r"\bsig\s+(ImportedNode)\s*\{", library_text)
        self.assertTrue(reference and declaration, "Cross-file navigation fixtures changed")
        self.check_definition(client, text, reference, library, library_text, declaration)

    def check_definition(self, source, text, reference, target, target_text, declaration):
        alloy = shutil.which("alloy")
        self.assertIsNotNone(alloy, "Alloy 6.2 is required; 'alloy' was not found on PATH")
        try:
            version = subprocess.run(
                [alloy, "version"], capture_output=True, text=True, timeout=TIMEOUT
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            self.fail(f"Could not determine Alloy version: {exc}")
        self.assertEqual(version.returncode, 0, f"alloy version failed: {version.stderr}")
        version_match = re.fullmatch(r"(\d+)\.(\d+)(?:\.\d+)?", version.stdout.strip())
        self.assertIsNotNone(version_match, f"Unrecognized Alloy version: {version.stdout!r}")
        self.assertGreaterEqual(tuple(map(int, version_match.groups())), (6, 2), "Alloy 6.2 or later is required")


        try:
            process = subprocess.Popen(
                [alloy, "lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
        except OSError as exc:
            self.fail(f"Could not start alloy lsp: {exc}")
        messages = queue.Queue()
        stderr = bytearray()

        def read_stdout():
            try:
                while True:
                    headers = {}
                    while True:
                        line = process.stdout.readline()
                        if not line:
                            raise EOFError("Alloy LSP closed stdout")
                        if line in (b"\r\n", b"\n"):
                            break
                        name, value = line.decode("ascii").split(":", 1)
                        headers[name.lower()] = value.strip()
                    length = int(headers["content-length"])
                    payload = bytearray()
                    while len(payload) < length:
                        chunk = process.stdout.read(length - len(payload))
                        if not chunk:
                            raise EOFError("Alloy LSP closed stdout mid-message")
                        payload.extend(chunk)
                    messages.put(json.loads(payload.decode("utf-8")))
            except Exception as exc:
                messages.put(exc)

        def read_stderr():
            while True:
                chunk = process.stderr.read(4096)
                if not chunk:
                    break
                stderr.extend(chunk)

        stdout_thread = threading.Thread(target=read_stdout, daemon=True)
        stderr_thread = threading.Thread(target=read_stderr, daemon=True)
        stdout_thread.start()
        stderr_thread.start()

        def send(message):
            payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
            process.stdin.write(f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii") + payload)
            process.stdin.flush()

        def response(request_id):
            import time
            deadline = time.monotonic() + TIMEOUT
            while True:
                try:
                    message = messages.get(timeout=max(0, deadline - time.monotonic()))
                except queue.Empty:
                    self.fail(f"Timed out waiting for LSP response {request_id}; stderr: {stderr.decode('utf-8', 'replace')}")
                if isinstance(message, Exception):
                    self.fail(f"LSP stdout error: {message}; stderr: {stderr.decode('utf-8', 'replace')}")
                if message.get("id") == request_id and ("result" in message or "error" in message):
                    self.assertNotIn("error", message, f"LSP request {request_id} failed: {message}")
                    return message["result"]

        try:
            root_uri = source.parent.resolve().as_uri()
            uri = source.resolve().as_uri()
            target_uri = target.resolve().as_uri()
            send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
                "processId": None, "rootUri": root_uri, "capabilities": {},
            }})
            initialized = response(1)
            self.assertIsInstance(initialized, dict, "initialize did not return a result")
            send({"jsonrpc": "2.0", "method": "initialized", "params": {}})
            send({"jsonrpc": "2.0", "method": "textDocument/didOpen", "params": {
                "textDocument": {"uri": uri, "languageId": "alloy", "version": 1, "text": text},
            }})
            send({"jsonrpc": "2.0", "id": 2, "method": "textDocument/definition", "params": {
                "textDocument": {"uri": uri}, "position": position(text, reference.start(1)),
            }})
            result = response(2)
            locations = result if isinstance(result, list) else [result]
            expected_range = {
                "start": position(target_text, declaration.start(1)),
                "end": position(target_text, declaration.end(1)),
            }
            def matches_declaration(loc):
                if not isinstance(loc, dict) or loc.get("uri") != target_uri:
                    return False
                result_range = loc.get("range")
                if not isinstance(result_range, dict) or result_range.get("start") != expected_range["start"]:
                    return False
                end = result_range.get("end")
                if not isinstance(end, dict) or not isinstance(end.get("line"), int) or not isinstance(end.get("character"), int):
                    return False
                expected_end = expected_range["end"]
                return (end["line"], end["character"]) >= (expected_end["line"], expected_end["character"])

            self.assertTrue(
                any(matches_declaration(loc) for loc in locations),
                f"Expected declaration at {target_uri} containing {expected_range}; got {result!r}",
            )
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            stdout_thread.join(timeout=5)
            stderr_thread.join(timeout=5)
            process.stdin.close()
            process.stdout.close()
            process.stderr.close()


if __name__ == "__main__":
    unittest.main()
