import os
from video_analyzer import VideoAnalyzer

# Create a dummy MOV file
dummy_mov = "test_video.mov"
with open(dummy_mov, "w") as f:
    f.write("dummy content")

print(f"Created {dummy_mov}")

analyzer = VideoAnalyzer()

# We only want to test if the "if" block is entered.
# We can mock _convert_to_mp4 or just let it fail (since file is dummy).
# But better to check the method signature or behavior.

print("--- Testing analyze_video logic ---")
try:
    # This will fail at upload (or conversion if ffmpeg runs on dummy), 
    # but we want to see the PRINTS before that.
    analyzer.analyze_video(dummy_mov)
except Exception as e:
    print(f"\nCaptured Exception (Expected): {e}")

print("--- Finished Test ---")
if os.path.exists(dummy_mov):
    os.remove(dummy_mov)
