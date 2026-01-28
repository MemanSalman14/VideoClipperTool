def convert_timestamp_to_seconds(timestamp):
    parts = timestamp.split(':')
    if len(parts) == 4:  # HH:MM:SS:MS
        hours, minutes, seconds, centiseconds = map(float, parts)
        return hours * 3600 + minutes * 60 + seconds + centiseconds / 100
    elif len(parts) == 3:  # HH:MM:SS
        hours, minutes, seconds = map(float, parts)
        return hours * 3600 + minutes * 60 + seconds
    else:
        raise ValueError("Invalid timestamp format")

def convert_seconds_to_timestamp(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centiseconds = round((seconds % 1) * 100)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}:{centiseconds:02d}"

def calculate_duration(start, end):
    start_seconds = convert_timestamp_to_seconds(start)
    end_seconds = convert_timestamp_to_seconds(end)
    return end_seconds - start_seconds