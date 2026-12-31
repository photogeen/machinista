import json
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch

from tools.update_rpc import prepare


class UpdateHandshakeTests(unittest.TestCase):
    def handshake(self, mounted, result):
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            root = Path(tmp)
            endpoint = root / ('cache' if mounted else 'samples') / '.sound-control.sock'
            endpoint.parent.mkdir()
            received = []
            with socket.socket(socket.AF_UNIX) as server:
                server.bind(str(endpoint))
                server.listen(1)
                server.settimeout(2)

                def reply():
                    with server.accept()[0] as connection:
                        with connection.makefile('rb') as stream:
                            received.append(json.loads(stream.readline()))
                        connection.sendall(json.dumps(result).encode() + b'\n')

                worker = threading.Thread(target=reply)
                worker.start()
                try:
                    with patch.object(Path, 'is_mount', return_value=mounted):
                        prepare(root)
                finally:
                    worker.join(3)
                    self.assertFalse(worker.is_alive())
                    self.assertEqual(received, [{'operation': 'update_prepare'}])

    def test_shared_exfat_uses_cache_socket(self):
        self.handshake(True, {'ok': True})

    def test_legacy_storage_uses_samples_socket(self):
        self.handshake(False, {'ok': True})

    def test_rejected_handshake_cannot_proceed(self):
        with self.assertRaisesRegex(ValueError, 'Stop playback'):
            self.handshake(True, {'error': 'Stop playback'})


if __name__ == '__main__':
    unittest.main()
