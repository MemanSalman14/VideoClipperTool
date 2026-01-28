import json
import logging
from typing import List, Dict, Any, Tuple
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

def analyze_transcript_with_llm(
    llm_client,
    transcript_segments: List[Dict[str, Any]],
    clips_count: int = 4,
    target_duration: int = 35,
    min_duration: int = 30,
    max_duration: int = 40,
    save_analysis: bool = True,
    video_name: str = "unknown"
) -> Tuple[List[Dict[str, Any]], str]:
    """
    Analyze transcript with LLM to identify important segments for clipping.
    
    Args:
        llm_client: Initialized LLM client
        transcript_segments: List of transcript segments with timestamps
        clips_count: Number of clips to generate
        target_duration: Target duration for each clip in seconds
        min_duration: Minimum clip duration
        max_duration: Maximum clip duration
        save_analysis: Whether to save analysis to JSON file
        video_name: Name of the video being processed
        
    Returns:
        Tuple of (list of selected clips, raw LLM response)
    """
    from src.transcript.parser import get_full_transcript_text
    
    full_text = get_full_transcript_text(transcript_segments)
    total_duration = transcript_segments[-1]['end']
    
    prompt = _build_analysis_prompt(
        full_text=full_text,
        total_duration=total_duration,
        clips_count=clips_count,
        target_duration=target_duration
    )
    
    logger.info("📤 Sending request to LLM...")
    response = llm_client.send_request(prompt, temperature=0.3, max_tokens=2000)
    
    clips = _parse_llm_response(response, transcript_segments)
    
    if not clips:
        logger.warning("⚠️  LLM didn't return valid clips, using fallback selection")
        clips = _fallback_clip_selection(transcript_segments, clips_count, target_duration)
    
    # Adjust clip durations
    adjusted_clips = []
    for i, clip in enumerate(clips[:clips_count], 1):
        adjusted_clip = _adjust_clip_duration(
            clip, 
            transcript_segments,
            target_duration,
            min_duration,
            max_duration
        )
        adjusted_clip['clip_number'] = i
        adjusted_clips.append(adjusted_clip)
        
        logger.info(
            f"   Clip {i}: {adjusted_clip['start']:.1f}s - {adjusted_clip['end']:.1f}s "
            f"({adjusted_clip['duration']:.1f}s)"
        )
    
    # Save analysis to file
    if save_analysis and adjusted_clips:
        _save_analysis_to_file(adjusted_clips, response, video_name)
    
    return adjusted_clips, response


def _save_analysis_to_file(clips: List[Dict[str, Any]], llm_response: str, video_name: str):
    """Save LLM analysis and selected clips to JSON file for review."""
    try:
        output_dir = Path("output_clips")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create analysis file with video name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        analysis_file = output_dir / f"{video_name}_analysis.json"
        
        analysis_data = {
            "video_name": video_name,
            "timestamp": timestamp,
            "total_clips": len(clips),
            "clips": [
                {
                    "clip_number": clip['clip_number'],
                    "start_time": f"{clip['start']:.2f}s",
                    "end_time": f"{clip['end']:.2f}s",
                    "duration": f"{clip['duration']:.2f}s",
                    "reason": clip.get('reason', 'N/A'),
                    "importance_score": clip.get('importance_score', 'N/A'),
                    "text_preview": clip.get('text', '')[:300] + "..." if len(clip.get('text', '')) > 300 else clip.get('text', '')
                }
                for clip in clips
            ],
            "llm_reasoning": {
                "full_response": llm_response,
                "model_used": "AI selected these segments based on content importance"
            }
        }
        
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Analysis saved: {analysis_file}")
        
    except Exception as e:
        logger.warning(f"Could not save analysis file: {e}")


def _build_analysis_prompt(
    full_text: str,
    total_duration: float,
    clips_count: int,
    target_duration: int
) -> str:
    """Build the prompt for LLM analysis."""
    
    prompt = f"""You are an expert video editor analyzing a transcript to identify the most important and engaging segments for short clips.

VIDEO INFORMATION:
- Total Duration: {total_duration:.1f} seconds ({total_duration/60:.1f} minutes)
- Target: Select {clips_count} clips
- Each clip should be approximately {target_duration} seconds long

TRANSCRIPT:
{full_text}

INSTRUCTIONS:
Analyze this transcript and identify the {clips_count} MOST IMPORTANT segments that would make the best standalone clips. For each segment:

1. Choose content that is:
   - Self-contained (complete thought/story)
   - High-impact (hooks, key insights, powerful moments)
   - Engaging (interesting, surprising, or valuable)
   - Clear context (makes sense without seeing the rest)

2. Provide the approximate timestamp range (start and end time in seconds)

3. Explain WHY this segment is important

OUTPUT FORMAT (respond ONLY with valid JSON):
{{
  "clips": [
    {{
      "start": 0.0,
      "end": 35.0,
      "reason": "Strong opening hook that grabs attention",
      "importance_score": 9
    }},
    ...
  ]
}}

Select the {clips_count} best segments now:"""
    
    return prompt


def _parse_llm_response(response: str, transcript_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Parse LLM response to extract clip information."""
    try:
        # Try to extract JSON from response
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start == -1 or json_end == 0:
            logger.error("No JSON found in LLM response")
            return []
        
        json_str = response[json_start:json_end]
        data = json.loads(json_str)
        
        clips = data.get('clips', [])
        
        # Enrich clips with transcript text
        enriched_clips = []
        for clip in clips:
            start = float(clip.get('start', 0))
            end = float(clip.get('end', 0))
            
            # Find matching transcript segments
            clip_text = _get_text_for_timerange(transcript_segments, start, end)
            
            enriched_clips.append({
                'start': start,
                'end': end,
                'duration': end - start,
                'reason': clip.get('reason', 'No reason provided'),
                'importance_score': clip.get('importance_score', 'N/A'),
                'text': clip_text
            })
        
        logger.info(f"✓ Parsed {len(enriched_clips)} clips from LLM response")
        return enriched_clips
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM response as JSON: {e}")
        return []
    except Exception as e:
        logger.error(f"Error parsing LLM response: {e}")
        return []


def _get_text_for_timerange(segments: List[Dict[str, Any]], start: float, end: float) -> str:
    """Extract transcript text for a given time range."""
    text_parts = []
    for seg in segments:
        seg_start = seg['start']
        seg_end = seg['end']
        
        # Check if segment overlaps with time range
        if seg_start < end and seg_end > start:
            text_parts.append(seg['text'])
    
    return " ".join(text_parts)


def _adjust_clip_duration(
    clip: Dict[str, Any],
    transcript_segments: List[Dict[str, Any]],
    target_duration: int,
    min_duration: int,
    max_duration: int
) -> Dict[str, Any]:
    """Adjust clip duration to meet target while respecting boundaries."""
    
    current_duration = clip['end'] - clip['start']
    
    # If already in acceptable range, return as-is
    if min_duration <= current_duration <= max_duration:
        return clip
    
    # If too short, try to expand
    if current_duration < min_duration:
        shortage = min_duration - current_duration
        clip['end'] = min(clip['end'] + shortage / 2, transcript_segments[-1]['end'])
        clip['start'] = max(clip['start'] - shortage / 2, 0)
    
    # If too long, trim to target
    elif current_duration > max_duration:
        excess = current_duration - target_duration
        clip['end'] = clip['end'] - excess / 2
        clip['start'] = clip['start'] + excess / 2
    
    clip['duration'] = clip['end'] - clip['start']
    return clip


def _fallback_clip_selection(
    segments: List[Dict[str, Any]],
    clips_count: int,
    target_duration: int
) -> List[Dict[str, Any]]:
    """Fallback method if LLM fails - evenly distribute clips."""
    total_duration = segments[-1]['end']
    interval = total_duration / clips_count
    
    clips = []
    for i in range(clips_count):
        start = i * interval
        end = start + target_duration
        
        clips.append({
            'start': start,
            'end': min(end, total_duration),
            'duration': min(target_duration, total_duration - start),
            'reason': f'Fallback selection - segment {i+1}',
            'importance_score': 'N/A',
            'text': _get_text_for_timerange(segments, start, min(end, total_duration))
        })
    
    return clips