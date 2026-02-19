import os
import argparse
from video_analyzer import VideoAnalyzer
from tts_generator import TTSGenerator
from video_editor import VideoEditor
from config import OUTPUT_DIR, CHARACTERS, DEFAULT_COMMENTATOR, DEFAULT_ANALYST
from moviepy import AudioFileClip, VideoFileClip

def process_video(input_video, status_callback=None, zundamon_size=1.0, audio_balance=0.3, video_description="", commentary_interval=0.1, commentator_key=None, analyst_key=None, aspect_ratio="16:9", is_preview=False):
    if not os.path.exists(input_video):
        print(f"Error: File not found: {input_video}")
        return None

    # Defaults
    c_key = commentator_key or DEFAULT_COMMENTATOR
    a_key = analyst_key or DEFAULT_ANALYST
    
    # Get Configs
    c_config = CHARACTERS.get(c_key, CHARACTERS[DEFAULT_COMMENTATOR])
    a_config = CHARACTERS.get(a_key, CHARACTERS[DEFAULT_ANALYST])

    def update_status(msg):
        print(msg)
        if status_callback:
            status_callback(msg)

    # Initialize Modules
    analyzer = VideoAnalyzer()
    tts = TTSGenerator()
    editor = VideoEditor()

    # --- Preview Mode Handling ---
    if is_preview:
        update_status("--- Preview Mode: Creating 5s clip ---")
        try:
            with VideoFileClip(input_video) as clip:
                end_t = min(5.0, clip.duration)
                preview_clip = clip.subclipped(0, end_t)
                
                # Create temp path
                dir_name = os.path.dirname(input_video)
                base_name = os.path.basename(input_video)
                preview_path = os.path.join(dir_name, f"preview_{base_name}")
                
                preview_clip.write_videofile(preview_path, codec="libx264", audio_codec="aac")
                input_video = preview_path # Override input path for subsequent steps
                
                # Override parameters for preview?
                # commentary_interval = 0.5 # Encourage faster speech?
                
        except Exception as e:
            update_status(f"Error creating preview clip: {e}")
            return None

    # 1. Analyze Video
    update_status(f"--- Phase 1: Analyzing Video ({c_config['name']} & {a_config['name']}) ---")
    script = analyzer.analyze_video(input_video, video_description, commentary_interval, c_key, a_key)
    if not script:
        update_status("Analysis failed.")
        return None

    update_status("Generated Script:")
    for line in script:
        print(f"[{line['timestamp_seconds']}s] {line['speaker']}: {line['text']}")

    # 2. Generate Audio
    update_status("\n--- Phase 2: Generating Audio ---")
    audio_plan = []
    
    for idx, line in enumerate(script):
        timestamp = line['timestamp_seconds']
        speaker_role = line['speaker']
        text = line['text']
        emotion = line.get('emotion', 'normal')
        
        # Determine Speaker ID based on role and selected characters
        if speaker_role == "commentator":
            speaker_id = c_config['speaker_id']
        else:
            speaker_id = a_config['speaker_id']
        
        output_filename = f"speech_{idx:03d}_{speaker_role}.wav"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        
        print(f"Generating line {idx+1}/{len(script)}: {text} (ID: {speaker_id})")
        # Speed: Commentator faster (1.3), Analyst standard/slightly fast (1.1)
        speed = 1.3 if speaker_role == "commentator" else 1.1
        success = tts.generate_audio(text, speaker_id, output_path, speed_scale=speed)
        
        if success:
            audio_plan.append({
                'time': float(timestamp),
                'file': output_path,
                'emotion': emotion,
                'text': text,
                'speaker': speaker_role
            })
        else:
            print("Skipping failed line.")

    # 3. Adjust Timing (Prevent Overlap & Strict Cutoff)
    update_status("\n--- Phase 3: Adjusting Audio Timing ---")
    
    # Get total video duration for limit
    try:
        with VideoFileClip(input_video) as clip:
            video_duration = clip.duration
    except:
        video_duration = 30.0 # fallback

    audio_plan.sort(key=lambda x: x['time'])
    
    adjusted_plan = []
    current_end_time = 0.0
    padding = float(commentary_interval) # Use user-defined interval as padding

    for item in audio_plan:
        file_path = item['file']
        scheduled_time = item['time']
        emotion = item.get('emotion', 'normal')
        
        try:
            with AudioFileClip(file_path) as clip:
                duration = clip.duration
        except Exception as e:
            print(f"Error reading duration for {file_path}: {e}")
            duration = 5.0

        # Calculate Start Time (No Overlap)
        # STRICT BUT FIT logic:
        # Base playback primarily on video time.
        # If audio starts significantly after video ends, skip it.
        # If it starts before the end, allow it to play out (natural finish).
        start_time = max(scheduled_time, current_end_time)
        end_time = start_time + duration

        if start_time >= video_duration:
             print(f"Skipping {os.path.basename(file_path)} (Starts at {start_time:.2f}s >= Video {video_duration:.2f}s)")
             continue
        
        warn_msg = ""
        if end_time > video_duration:
             warn_msg = f" [Extends beyond video by {end_time - video_duration:.2f}s]"

        if start_time != scheduled_time:
             print(f"Scheduled: {scheduled_time}s -> Actual: {start_time}s{warn_msg}")
        
        adjusted_plan.append({
            'time': start_time,
            'file': file_path,
            'emotion': emotion,
            'duration': duration,
            'text': item.get('text', ''),
            'speaker': item.get('speaker', 'commentator')
        })
        current_end_time = start_time + duration + padding

    # 4. Create Final Video
    update_status("\n--- Phase 4: Creating VLOG ---")
    output_prefix = "preview_vlog_" if is_preview else "vlog_"
    output_video_name = f"{output_prefix}{os.path.basename(input_video)}"
    output_video_path = os.path.join(OUTPUT_DIR, output_video_name)
    
    try:
        editor.create_vlog(
            input_video, 
            adjusted_plan, 
            output_video_path,
            zundamon_size=float(zundamon_size),
            audio_balance=float(audio_balance),
            commentator_key=c_key,
            analyst_key=a_key,
            aspect_ratio=aspect_ratio
        )
        update_status(f"\nDone! Output saved to: {output_video_path}")
        return output_video_path
    except Exception as e:
        print(f"Error creating vlog: {e}")
        update_status(f"Error creating vlog: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Baby VLOG Auto Commentary")
    parser.add_argument("video_path", help="Path to input video file")
    args = parser.parse_args()
    process_video(args.video_path)
