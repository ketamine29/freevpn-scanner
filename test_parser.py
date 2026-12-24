import base64
import json
import unittest

from scanner.parser import extract_uris, parse_uri


class ParserTests(unittest.TestCase):
    def test_extract_deduplicates(self):
        text = "vless://uuid@example.com:443#one\nvless://uuid@example.com:443#one"
        self.assertEqual(len(extract_uris(text)), 1)

    def test_parse_vless(self):
        node = parse_uri("vless://uuid@example.com:443#test")
        self.assertEqual(node["scheme"], "vless")
        self.assertEqual(node["host"], "example.com")
        self.assertEqual(node["port"], "443")

    def test_parse_ipv6_authority(self):
        node = parse_uri("trojan://password@[2001:db8::1]:443#edge")
        self.assertEqual(node["host"], "2001:db8::1")
        self.assertEqual(node["port"], "443")

    def test_parse_vmess(self):
        payload = base64.urlsafe_b64encode(json.dumps({
            "add": "node.example", "port": "443", "ps": "test"
        }).encode()).decode().rstrip("=")
        node = parse_uri("vmess://" + payload)
        self.assertEqual(node["host"], "node.example")
        self.assertEqual(node["scheme"], "vmess")


if __name__ == "__main__":
    unittest.main()
