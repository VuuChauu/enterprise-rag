import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from pydantic import ValidationError

from api.schemas import ChatRequest
from api.monitoring import install_metrics
from scripts.start_api import (
    fingerprint,
    prepare_index
)


class RequestTests(unittest.TestCase):

    def test_valid_question(self):

        request = ChatRequest(
            question="  Học phí bao nhiêu?  "
        )

        self.assertEqual(
            request.question,
            "Học phí bao nhiêu?"
        )

    def test_empty_question(self):

        with self.assertRaises(ValidationError):

            ChatRequest(question="   ")


class MonitoringTests(unittest.TestCase):

    def setUp(self):

        app = FastAPI()

        @app.post("/chat")
        async def chat(body: ChatRequest):

            if body.question == "offline":

                raise HTTPException(
                    status_code=503,
                    detail="Ollama offline"
                )

            return {"answer": "Test answer"}

        install_metrics(app)

        self.client = TestClient(app)

        self.addCleanup(self.client.close)

    def test_success(self):

        response = self.client.post(
            "/chat",
            json={"question": "Hello"}
        )

        self.assertEqual(
            response.status_code,
            200
        )

        metrics = self.client.get(
            "/metrics"
        ).json()

        self.assertEqual(
            metrics["chat_2xx"],
            1
        )

    def test_validation_error(self):

        self.client.post(
            "/chat",
            json={"question": "   "}
        )

        metrics = self.client.get(
            "/metrics"
        ).json()

        self.assertEqual(
            metrics["chat_4xx"],
            1
        )

    def test_server_error(self):

        self.client.post(
            "/chat",
            json={"question": "offline"}
        )

        metrics = self.client.get(
            "/metrics"
        ).json()

        self.assertEqual(
            metrics["chat_5xx"],
            1
        )

    def test_latency(self):

        self.client.post(
            "/chat",
            json={"question": "Hello"}
        )

        metrics = self.client.get(
            "/metrics"
        ).json()

        self.assertIsNotNone(
            metrics["mean_ms"]
        )

        self.assertIsNotNone(
            metrics["p95_ms"]
        )


class IndexTests(unittest.TestCase):

    def setUp(self):

        temp = tempfile.TemporaryDirectory()

        self.addCleanup(temp.cleanup)

        self.root = Path(temp.name)

        (self.root / "data/raw").mkdir(
            parents=True
        )

        (self.root / "src").mkdir()

        for name in [
            "main.py",
            "build_index.py",
            "requirements.txt"
        ]:

            (self.root / name).touch()

        self.pdf = (
            self.root / "data/raw/test.pdf"
        )

        self.pdf.write_bytes(b"test content")

    def test_same_data_same_hash(self):

        first_hash = fingerprint(self.root)

        second_hash = fingerprint(self.root)

        self.assertEqual(
            first_hash,
            second_hash
        )

    def test_data_change(self):

        first_hash = fingerprint(self.root)

        self.pdf.write_bytes(b"updated content")

        second_hash = fingerprint(self.root)

        self.assertNotEqual(
            first_hash,
            second_hash
        )

    def test_missing_pdf(self):

        self.pdf.unlink()

        with self.assertRaises(RuntimeError):

            fingerprint(self.root)

    def test_failed_document_processing(self):

        with patch("scripts.start_api.subprocess.run"):

            with self.assertRaises(RuntimeError):

                prepare_index(self.root)

        self.assertFalse(
            (
                self.root / "data/.phase8-index"
            ).exists()
        )


if __name__ == "__main__":

    unittest.main()