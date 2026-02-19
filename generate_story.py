import os
import argparse
import json
import google.generativeai as genai
from config import GEMINI_API_KEY, MODEL_NAME, GENERATION_CONFIG, CHARACTERS, DEFAULT_COMMENTATOR, DEFAULT_ANALYST
from tts_generator import TTSGenerator
import shutil

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
REMOTION_PUBLIC_DIR = os.path.join(CURRENT_DIR, "..", "Remotion動画生成", "public")
AUDIO_OUTPUT_DIR = os.path.join(REMOTION_PUBLIC_DIR, "audio")
JSON_OUTPUT_PATH = os.path.join(REMOTION_PUBLIC_DIR, "story.json")

def generate_script(topic):
    """Generates a dialogue script using Gemini."""
    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        generation_config=GENERATION_CONFIG,
        system_instruction=f"""
        You are a scriptwriter for a video featuring two characters: {CHARACTERS[DEFAULT_COMMENTATOR]['name']} (Zundamon) and {CHARACTERS[DEFAULT_ANALYST]['name']} (Metan).
        
        Roles:
        - {CHARACTERS[DEFAULT_COMMENTATOR]['name']}: {CHARACTERS[DEFAULT_COMMENTATOR]['persona_prompt']}
        - {CHARACTERS[DEFAULT_ANALYST]['name']}: {CHARACTERS[DEFAULT_ANALYST]['persona_prompt']}
        
        Task:
        Create a short, entertaining conversation (about 8-12 lines total) on the topic: "{topic}".
        The conversation should be natural, funny, and character-driven.
        
        Output Format:
        JSON array of objects. Each object must have:
        - "speaker": "zundamon" or "metan"
        - "text": The spoken text (keep it under 30 characters per line for better pacing).
        - "emotion": One of ["standard", "joy", "anger", "sassy", "despair", "serious", "shock"].
        """
    )

    response = model.generate_content(f"Topic: {topic}")
    
    try:
        script = json.loads(response.text)
        return script
    except json.JSONDecodeError:
        print("Error analyzing JSON response from Gemini.")
        print(response.text)
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate a conversation video script.")
    parser.add_argument("topic", help="Topic of the conversation")
    args = parser.parse_args()

    print(f"Generating script for topic: {args.topic}")
    script = generate_script(args.topic)
    
    if not script:
        print("Failed to generate script.")
        return

    print("Script generated successfully. Synthesizing audio...")
    
    # Ensure audio directory exists
    if os.path.exists(AUDIO_OUTPUT_DIR):
        shutil.rmtree(AUDIO_OUTPUT_DIR)
    os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)
    
    tts = TTSGenerator()
    final_story = []

    for idx, line in enumerate(script):
        speaker_key = line["speaker"]
        text = line["text"]
        emotion = line.get("emotion", "standard")
        
        # Get Speaker ID
        if speaker_key not in CHARACTERS:
            # Fallback mapping if Gemini outputs slightly different keys
            if "zunda" in speaker_key: speaker_key = "zundamon"
            elif "metan" in speaker_key: speaker_key = "metan"
            else: speaker_key = DEFAULT_COMMENTATOR

        speaker_config = CHARACTERS.get(speaker_key, CHARACTERS[DEFAULT_COMMENTATOR])
        speaker_id = speaker_config["speaker_id"]
        
        filename = f"line_{idx:03d}_{speaker_key}.wav"
        output_path = os.path.join(AUDIO_OUTPUT_DIR, filename)
        
        # Speed adjustments
        speed = 1.3 if speaker_key == "zundamon" else 1.1

        print(f"[{idx+1}/{len(script)}] {speaker_config['name']}: {text}")
        success = tts.generate_audio(text, speaker_id, output_path, speed_scale=speed)
        
        if success:
            final_story.append({
                "speaker": speaker_key,
                "text": text,
                "emotion": emotion,
                "audio": f"/audio/{filename}",
                "duration": 0 # Placeholder, will be calculated in Remotion or estimated here? 
                # Calculating duration here might be better if we can read the wav file, 
                # but for now let's let Remotion handle it or read it here.
                # Let's read it here to be safe if possible, but minimal deps.
                # Actually Remotion's <Audio> component handles duration well usually for visualization,
                # but for sequencing we need duration. 
                # Let's skip duration calculation here to keep it simple and rely on Remotion's delay/sequence, 
                # OR we use a simple estimator. 
                # Better: Use a simple wave library or just estimate? 
                # Let's import soundfile or wave if available? 
                # The existing 'main.py' uses MoviePy to check duration. We can use that.
            })

    # Add durations using MoviePy (since we have it in the environment)
    from moviepy import AudioFileClip
    for item in final_story:
        abs_path = os.path.join(REMOTION_PUBLIC_DIR, item["audio"].lstrip("/"))
        try:
             with AudioFileClip(abs_path) as clip:
                item["duration_sec"] = clip.duration
                item["duration_frames"] = int(clip.duration * 30) # Assuming 30fps
        except Exception as e:
            print(f"Error reading duration for {abs_path}: {e}")
            item["duration_sec"] = 3.0
            item["duration_frames"] = 90

    # Save manifest
    with open(JSON_OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(final_story, f, indent=2, ensure_ascii=False)

    print(f"Done! Story saved to {JSON_OUTPUT_PATH}")

if __name__ == "__main__":
    main()
