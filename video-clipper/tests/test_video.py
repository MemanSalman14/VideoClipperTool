import unittest
from src.video.clipper import select_clips
from src.video.ffmpeg_wrapper import trim_video

class TestVideoClipping(unittest.TestCase):

    def test_select_clips(self):
        transcript = [
            {"start": 0, "end": 30, "text": "Introduction"},
            {"start": 31, "end": 70, "text": "Main content"},
            {"start": 71, "end": 100, "text": "Conclusion"}
        ]
        selected_clips = select_clips(transcript)
        self.assertEqual(len(selected_clips), 2)
        self.assertTrue(all(30 <= clip['end'] - clip['start'] <= 40 for clip in selected_clips))

    def test_trim_video(self):
        # Assuming a test video file exists at this path
        video_path = 'test_video.mp4'
        output_path = 'trimmed_video.mp4'
        start_time = 0
        end_time = 30
        
        result = trim_video(video_path, output_path, start_time, end_time)
        self.assertTrue(result)
        # Additional checks can be added to verify the output file exists and is valid

if __name__ == '__main__':
    unittest.main()