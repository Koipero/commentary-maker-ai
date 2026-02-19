from moviepy import VideoFileClip
print("Attributes of VideoFileClip:")
for attr in dir(VideoFileClip):
    if "clip" in attr.lower() or "sec" in attr.lower() or "sub" in attr.lower():
        print(attr)
