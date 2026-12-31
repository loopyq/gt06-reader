import unittest
from gt06_parser import GT06Parser

class Frames(unittest.TestCase):
    def test_bad_frame(self):
        for frame in (b"", b"x", b"xx123", bytes.fromhex("78780501000100000d0a"), bytes.fromhex("78780513000100000000")):
            self.assertIsNone(GT06Parser().parse(frame))

    def test_heartbeat(self):
        self.assertEqual(GT06Parser().parse(bytes.fromhex("78780513000100000d0a"))["type"], "heartbeat")

    def test_login(self):
        frame = bytes.fromhex("78780d01" + "01" * 8 + "000100000d0a")
        self.assertEqual(GT06Parser().parse(frame)["serial"], 1)
