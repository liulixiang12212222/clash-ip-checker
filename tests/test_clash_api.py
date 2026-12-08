import unittest
from unittest.mock import AsyncMock

import core.clash_api as clash_api


class ClashControllerTests(unittest.IsolatedAsyncioTestCase):
    def test_discovers_active_clash_verge_production_pipe(self):
        self.assertTrue(hasattr(clash_api, "find_clash_verge_pipe"))
        pipe = clash_api.find_clash_verge_pipe(
            [
                "unrelated-pipe",
                "verge-mihomo-sidecar-release-old",
                "verge-mihomo-production-current",
            ]
        )

        self.assertEqual(pipe, r"\\.\pipe\verge-mihomo-production-current")

    async def test_get_running_port_does_not_hide_controller_connection_failure(self):
        controller = clash_api.ClashController("http://127.0.0.1:9097")
        controller._request = AsyncMock(side_effect=ConnectionError("controller unavailable"))

        with self.assertRaisesRegex(ConnectionError, "controller unavailable"):
            await controller.get_running_port()


if __name__ == "__main__":
    unittest.main()
