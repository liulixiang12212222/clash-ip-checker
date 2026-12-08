import unittest
from unittest.mock import Mock

from starlette.requests import Request

from routers.views import index
from web import configure_console_encoding


class WebPageTests(unittest.IsolatedAsyncioTestCase):
    async def test_home_page_renders_successfully(self):
        request = Request({"type": "http", "method": "GET", "path": "/", "headers": []})

        response = await index(request)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Clash", response.body.decode("utf-8"))

    def test_console_streams_are_reconfigured_for_unicode_node_names(self):
        stdout = Mock()
        stderr = Mock()

        configure_console_encoding(stdout, stderr)

        stdout.reconfigure.assert_called_once_with(encoding="utf-8", errors="backslashreplace")
        stderr.reconfigure.assert_called_once_with(encoding="utf-8", errors="backslashreplace")


if __name__ == "__main__":
    unittest.main()
