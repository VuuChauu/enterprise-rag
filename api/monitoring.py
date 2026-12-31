import json
import logging

from collections import Counter, deque
from math import ceil
from time import perf_counter

from fastapi import FastAPI, Request


logger = logging.getLogger("uvicorn.error")


def install_metrics(app: FastAPI):

    counts = Counter()

    recent_latencies = deque(maxlen=100)

    @app.middleware("http")
    async def monitor_request(
        request: Request,
        call_next
    ):

        if (
            request.method != "POST"
            or request.url.path != "/chat"
        ):

            return await call_next(request)

        start_time = perf_counter()

        status = 500

        try:

            response = await call_next(request)

            status = response.status_code

            return response

        finally:

            latency_ms = round(
                (
                    perf_counter() - start_time
                ) * 1000,
                2
            )

            counts[f"{status // 100}xx"] += 1

            if 200 <= status < 300:

                recent_latencies.append(
                    latency_ms
                )

            logger.info(
                json.dumps({
                    "event": "chat",
                    "status": status,
                    "latency_ms": latency_ms
                })
            )

    @app.get("/metrics", tags=["monitoring"])
    async def get_metrics():

        values = sorted(recent_latencies)

        count = len(values)

        mean_ms = (
            round(sum(values) / count, 2)
            if count else None
        )

        p95_ms = (
            values[ceil(count * 0.95) - 1]
            if count else None
        )

        return {
            "chat_requests": sum(counts.values()),
            "chat_2xx": counts["2xx"],
            "chat_4xx": counts["4xx"],
            "chat_5xx": counts["5xx"],
            "recent_success_count": count,
            "mean_ms": mean_ms,
            "p95_ms": p95_ms
        }