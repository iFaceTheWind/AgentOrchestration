import asyncio

import pytest

from src.sdk.decorators import task


class TestTaskDecorator:
    def test_rejects_zero_timeout_when_created(self):
        with pytest.raises(ValueError, match="greater than 0"):
            task(timeout=0)

    def test_rejects_negative_timeout_when_created(self):
        with pytest.raises(ValueError, match="greater than 0"):
            task(timeout=-1)

    def test_accepts_positive_timeout_and_sets_task_config(self):
        @task(name="example", retries=2, timeout=1)
        async def handler():
            return "ok"

        assert handler.__task_config__ == {
            "name": "example",
            "retries": 2,
            "timeout": 1,
        }
        assert asyncio.run(handler()) == "ok"
