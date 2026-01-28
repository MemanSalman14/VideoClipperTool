"""
Transcript validation module for ensuring data integrity.
"""
from typing import List, Dict


def validate_transcript_segment(segment: Dict, segment_index: int = 0) -> None:
    """
    Validate a single transcript segment.
    
    Args:
        segment: Transcript segment dictionary
        segment_index: Index of segment for error reporting
        
    Raises:
        ValueError: If validation fails
    """
    required_fields = ['start', 'end', 'text']
    
    # Check required fields
    for field in required_fields:
        if field not in segment:
            raise ValueError(
                f"Missing required field '{field}' in segment {segment_index}: {segment}"
            )
    
    # Validate field types
    if not isinstance(segment['start'], (int, float)):
        raise ValueError(
            f"'start' must be numeric in segment {segment_index}: {segment['start']}"
        )
    
    if not isinstance(segment['end'], (int, float)):
        raise ValueError(
            f"'end' must be numeric in segment {segment_index}: {segment['end']}"
        )
    
    if not isinstance(segment['text'], str):
        raise ValueError(
            f"'text' must be a string in segment {segment_index}: {segment['text']}"
        )
    
    # Validate time logic
    if segment['start'] < 0:
        raise ValueError(
            f"'start' time cannot be negative in segment {segment_index}: {segment['start']}"
        )
    
    if segment['end'] < 0:
        raise ValueError(
            f"'end' time cannot be negative in segment {segment_index}: {segment['end']}"
        )
    
    if segment['start'] >= segment['end']:
        raise ValueError(
            f"'start' time must be less than 'end' time in segment {segment_index}: "
            f"start={segment['start']}, end={segment['end']}"
        )
    
    # Validate text content
    if not segment['text'].strip():
        raise ValueError(
            f"'text' cannot be empty in segment {segment_index}"
        )


def validate_transcript_segments(segments: List[Dict]) -> None:
    """
    Validate a list of transcript segments.
    
    Args:
        segments: List of transcript segment dictionaries
        
    Raises:
        ValueError: If validation fails
    """
    if not isinstance(segments, list):
        raise ValueError("Transcript segments must be a list")
    
    if len(segments) == 0:
        raise ValueError("Transcript segments list is empty")
    
    # Validate each segment
    for i, segment in enumerate(segments):
        if not isinstance(segment, dict):
            raise ValueError(f"Segment {i} is not a dictionary: {type(segment)}")
        validate_transcript_segment(segment, i)
    
    # Check for time overlaps and gaps
    for i in range(len(segments) - 1):
        current_end = segments[i]['end']
        next_start = segments[i + 1]['start']
        
        # Warning for overlaps (not critical, but worth noting)
        if current_end > next_start:
            print(
                f"⚠️  Warning: Segments {i} and {i+1} overlap "
                f"({current_end}s > {next_start}s)"
            )


def validate_transcript_file_structure(data: Dict) -> None:
    """
    Validate the structure of a transcript JSON file.
    
    Args:
        data: Parsed JSON data
        
    Raises:
        ValueError: If structure is invalid
    """
    if not isinstance(data, dict):
        raise ValueError("Transcript file must contain a JSON object")
    
    # Check for expected keys
    if 'transcript' not in data and 'segments' not in data:
        if not isinstance(data, list):
            raise ValueError(
                "Transcript file must have 'transcript' or 'segments' key, "
                "or be a JSON array"
            )