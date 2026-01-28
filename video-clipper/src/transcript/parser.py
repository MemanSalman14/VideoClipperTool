import json
import logging
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

def parse_transcript_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse transcript JSON file and extract segments with timestamps.
    Handles multiple JSON formats including nested arrays.
    
    Args:
        file_path: Path to the transcript JSON file
        
    Returns:
        List of segment dictionaries with 'start', 'end', and 'text' keys
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Transcript file not found: {file_path}")
    
    # Read and parse JSON
    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    
    return _extract_segments(data)

def get_full_transcript_text(segments: List[Dict[str, Any]]) -> str:
    """
    Combine all transcript segments into a single text string.
    
    Args:
        segments: List of segment dictionaries with 'text' key
        
    Returns:
        Full transcript as a single string
    """
    if not segments:
        return ""
    
    # Join all text segments with spaces
    full_text = " ".join(seg.get('text', '') for seg in segments if seg.get('text'))
    return full_text.strip()

def _extract_segments(data: Any) -> List[Dict[str, Any]]:
    """
    Extract segments from various JSON structures.
    
    Supported formats:
    1. [{"array": [{"start": ..., "end": ..., "transcript": ...}]}]  ← YOUR FORMAT
    2. {"segments": [...]}
    3. {"transcription": {"segments": [...]}}
    4. Direct array: [...]
    5. {"results": [...]}
    """
    segments = []
    
    # Format 1: Nested array structure (YOUR FORMAT)
    if isinstance(data, list) and len(data) > 0:
        first_item = data[0]
        if isinstance(first_item, dict) and 'array' in first_item:
            segments = first_item['array']
            logger.info("Detected nested array format")
    
    # Format 2: Direct segments key
    elif isinstance(data, dict) and 'segments' in data:
        segments = data['segments']
    
    # Format 3: Nested in transcription
    elif isinstance(data, dict) and 'transcription' in data:
        if isinstance(data['transcription'], dict) and 'segments' in data['transcription']:
            segments = data['transcription']['segments']
    
    # Format 4: Direct array of segments
    elif isinstance(data, list):
        # Check if it's already a list of segments
        if data and isinstance(data[0], dict) and ('start' in data[0] or 'transcript' in data[0] or 'text' in data[0]):
            segments = data
    
    # Format 5: Results key
    elif isinstance(data, dict) and 'results' in data:
        segments = data['results']
    
    # Format 6: Try to find any key that contains a list
    elif isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, list) and value and isinstance(value[0], dict):
                if 'start' in value[0] or 'text' in value[0] or 'transcript' in value[0]:
                    segments = value
                    break
    
    if not segments:
        raise ValueError("Could not find segments in transcript data")
    
    # Normalize segment format
    normalized_segments = []
    for seg in segments:
        if not isinstance(seg, dict):
            continue
        
        # Skip metadata entries
        if '__IMTKEY__' in seg:
            continue
            
        # Extract start time
        start = seg.get('start') or seg.get('start_time') or seg.get('startTime') or 0
        
        # Extract end time
        end = seg.get('end') or seg.get('end_time') or seg.get('endTime')
        
        # If no end time, try to calculate from duration
        if end is None:
            duration = seg.get('duration') or seg.get('dur') or 0
            end = start + duration
        
        # Extract text - check multiple possible keys
        text = (seg.get('transcript') or 
                seg.get('text') or 
                seg.get('content') or 
                seg.get('transcription') or '')
        text = text.strip()
        
        if text and end > start:
            normalized_segments.append({
                'start': float(start),
                'end': float(end),
                'text': text
            })
    
    if not normalized_segments:
        raise ValueError("No valid segments found in transcript")
    
    logger.info(f"✓ Extracted {len(normalized_segments)} segments from transcript")
    return normalized_segments