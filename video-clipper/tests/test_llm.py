import unittest
from src.llm.client import LLMClient
from src.llm.summarizer import summarize_transcript

class TestLLM(unittest.TestCase):

    def setUp(self):
        self.llm_client = LLMClient(api_key='test_api_key')

    def test_llm_client_initialization(self):
        self.assertIsNotNone(self.llm_client)

    def test_summarize_transcript(self):
        sample_transcript = {
            "transcript": [
                {"start": 0, "end": 10, "text": "Hello world."},
                {"start": 11, "end": 20, "text": "This is a test."}
            ]
        }
        summary, timestamps = summarize_transcript(sample_transcript, self.llm_client)
        self.assertIsInstance(summary, str)
        self.assertIsInstance(timestamps, list)

if __name__ == '__main__':
    unittest.main()