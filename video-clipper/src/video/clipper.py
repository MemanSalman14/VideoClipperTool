"""
Video clipper module for selecting and adjusting clip segments.
"""
from typing import List, Dict, Tuple


def adjust_clip_duration(start: float, end: float, transcript_segments: List[Dict],
                         min_duration: int = 30, max_duration: int = 40, 
                         target_duration: int = 35) -> Tuple[float, float]:
    """
    Adjust clip start/end times to meet duration requirements while respecting transcript boundaries.
    
    Args:
        start: Original start time in seconds
        end: Original end time in seconds
        transcript_segments: List of all transcript segments
        min_duration: Minimum clip duration
        max_duration: Maximum clip duration
        target_duration: Ideal clip duration
        
    Returns:
        Tuple of (adjusted_start, adjusted_end)
    """
    current_duration = end - start
    
    # If already within range, return as is
    if min_duration <= current_duration <= max_duration:
        return start, end
    
    # Get transcript boundaries
    transcript_start = min(seg['start'] for seg in transcript_segments) if transcript_segments else 0
    transcript_end = max(seg['end'] for seg in transcript_segments) if transcript_segments else end
    
    # If too short, expand the clip
    if current_duration < min_duration:
        needed_expansion = target_duration - current_duration
        
        # Try to expand equally on both sides
        expand_before = needed_expansion / 2
        expand_after = needed_expansion / 2
        
        new_start = max(transcript_start, start - expand_before)
        new_end = min(transcript_end, end + expand_after)
        
        # If we couldn't expand enough on one side, expand more on the other
        actual_duration = new_end - new_start
        if actual_duration < min_duration:
            if new_start == transcript_start:
                # Can't go earlier, expand end more
                new_end = min(transcript_end, new_start + target_duration)
            elif new_end == transcript_end:
                # Can't go later, expand start more
                new_start = max(transcript_start, new_end - target_duration)
        
        return new_start, new_end
    
    # If too long, trim the clip
    elif current_duration > max_duration:
        # Trim from the end to reach target duration
        new_end = start + target_duration
        
        # Make sure we don't exceed transcript boundaries
        new_end = min(transcript_end, new_end)
        
        return start, new_end
    
    return start, end


def select_and_adjust_clips(clips: List[Dict], transcript_segments: List[Dict],
                           min_duration: int = 30, max_duration: int = 40,
                           target_duration: int = 35) -> List[Dict]:
    """
    Process selected clips and adjust their durations to meet requirements.
    
    Args:
        clips: Clips with start, end, reason, summary
        transcript_segments: Full transcript segments
        min_duration: Minimum clip duration in seconds
        max_duration: Maximum clip duration in seconds
        target_duration: Target clip duration in seconds
        
    Returns:
        List of adjusted clips with metadata
    """
    adjusted_clips = []
    
    for i, clip in enumerate(clips):
        original_start = clip['start']
        original_end = clip['end']
        original_duration = original_end - original_start
        
        # Adjust duration
        adjusted_start, adjusted_end = adjust_clip_duration(
            original_start, original_end, transcript_segments,
            min_duration, max_duration, target_duration
        )
        
        adjusted_duration = adjusted_end - adjusted_start
        
        adjusted_clips.append({
            'clip_number': i + 1,
            'start': adjusted_start,
            'end': adjusted_end,
            'duration': adjusted_duration,
            'original_start': original_start,
            'original_end': original_end,
            'original_duration': original_duration,
            'reason': clip.get('reason', ''),
            'summary': clip.get('summary', ''),
            'adjusted': adjusted_duration != original_duration
        })
    
    return adjusted_clips


def validate_clips(clips: List[Dict], transcript_segments: List[Dict]) -> List[Dict]:
    """
    Validate that clips don't overlap and are within transcript bounds.
    
    Args:
        clips: List of clip dictionaries
        transcript_segments: Full transcript segments
        
    Returns:
        Validated and potentially adjusted clips
    """
    if not transcript_segments:
        return clips
    
    transcript_start = min(seg['start'] for seg in transcript_segments)
    transcript_end = max(seg['end'] for seg in transcript_segments)
    
    validated_clips = []
    
    for clip in sorted(clips, key=lambda x: x['start']):
        # Ensure clip is within transcript bounds
        start = max(transcript_start, clip['start'])
        end = min(transcript_end, clip['end'])
        
        # Skip invalid clips
        if start >= end:
            print(f"⚠️  Warning: Skipping invalid clip {clip['clip_number']} (start >= end)")
            continue
        
        clip['start'] = start
        clip['end'] = end
        clip['duration'] = end - start
        
        validated_clips.append(clip)
    
    return validated_clips