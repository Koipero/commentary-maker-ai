from moviepy import ColorClip
import os

input_file = "debug_input.mp4" # Create MP4 directly first to see if writing works
output_file = "debug_output.mp4"

print("Step 1: Creating dummy video...")
try:
    # Create a simple red clip, 2 seconds, 640x480
    clip = ColorClip(size=(640, 480), color=(255, 0, 0), duration=2.0)
    clip.fps = 24
    clip.write_videofile(input_file, codec="libx264", audio_codec="aac")
    print("Success: Created dummy video.")
except Exception as e:
    print(f"FAILED to create video: {e}")
    exit(1)

print("\nStep 2: Checking if file exists...")
if os.path.exists(input_file):
    print(f"File {input_file} exists. Size: {os.path.getsize(input_file)} bytes")
else:
    print("File missing!")
    exit(1)

# Now try to convert it using our function logic (mocked)
print("\nStep 3: Attempting conversion via helper function logic...")
try:
    from moviepy import VideoFileClip
    clip2 = VideoFileClip(input_file)
    clip2.write_videofile(output_file, codec="libx264", audio_codec="aac")
    print("Success: Converted/Re-encoded video.")
except Exception as e:
    print(f"FAILED to convert video: {e}")

# Clean up
# if os.path.exists(input_file): os.remove(input_file)
# if os.path.exists(output_file): os.remove(output_file)
