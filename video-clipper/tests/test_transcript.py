import json
import unittest
from src.transcript.parser import parse_transcripts
from src.transcript.validator import validate_transcript

class TestTranscript(unittest.TestCase):

    def setUp(self):
        with open('data/sample_transcript.json', 'r') as f:
            self.transcript_data = json.load(f)

    def test_parse_transcripts(self):
        parsed_data = parse_transcripts(self.transcript_data)
        self.assertIsInstance(parsed_data, list)
        self.assertGreater(len(parsed_data), 0)

    def test_validate_transcript(self):
        valid = validate_transcript(self.transcript_data)
        self.assertTrue(valid)

    def test_invalid_transcript(self):
        invalid_data = {
            "segments": [
                {"start": 0, "end": 5, "text": "Hello"},
                {"start": 5, "end": 10}  # Missing text
            ]
        }
        valid = validate_transcript(invalid_data)
        self.assertFalse(valid)

if __name__ == '__main__':
    unittest.main()