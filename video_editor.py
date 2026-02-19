from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip, concatenate_audioclips, ImageClip, concatenate_videoclips, CompositeVideoClip
from moviepy.audio.fx import AudioLoop, MultiplyVolume
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import math
import os
import textwrap
from config import BGM_PATH

class SubtitleOverlay:
    def __init__(self, font_path=None, font_size=40):
        self.font_path = font_path # Optional custom font
        self.font_size = font_size

    def create_text_image(self, text, width=1280, height=100, color="black"):
        # Create transparent image
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Load font logic
        def get_font(size):
            try:
                # Try a standard Japanese font if on Mac
                font_path = self.font_path or "/System/Library/Fonts/Hiragino Sans GB.ttc"
                return ImageFont.truetype(font_path, size)
            except:
                try:
                     return ImageFont.truetype("Arial", size)
                except:
                     return ImageFont.load_default()

        # Dynamic font sizing and wrapping
        current_font_size = self.font_size
        font = get_font(current_font_size)
        
        lines = []
        
        # Simple algorithm to fit text
        for _ in range(5): # Try scaling down 5 times max
            # Estimate chars per line based on width and font size
            # Use 1.2 as average char width factor (Japanese chars are wide)
            chars_per_line = int(width / (current_font_size * 1.0)) 
            if chars_per_line < 1: chars_per_line = 1
            
            lines = textwrap.wrap(text, width=chars_per_line)
            
            # Check total height
            line_height = current_font_size * 1.5
            total_height = len(lines) * line_height
            
            # Check if it fits
            if total_height <= height:
                # Check width of longest line
                max_w = 0
                for l in lines:
                    try:
                        bbox = draw.textbbox((0,0), l, font=font)
                        w = bbox[2] - bbox[0]
                    except:
                        w = len(l) * current_font_size
                    max_w = max(max_w, w)
                
                if max_w <= width:
                    break
            
            current_font_size -= 4
            if current_font_size < 10: current_font_size = 10
            font = get_font(current_font_size)
        
        # Draw text centered vertically and horizontally
        line_height = current_font_size * 1.5
        total_text_height = len(lines) * line_height
        
        current_y = (height - total_text_height) // 2
        
        # Border/Stroke settings
        outline_width = 2
        outline_color = "white"

        for line in lines:
            try:
                bbox = draw.textbbox((0, 0), line, font=font)
                w = bbox[2] - bbox[0]
            except:
                w = len(line) * current_font_size
            
            x = (width - w) // 2
            
            # Draw outline
            for dx in range(-outline_width, outline_width+1):
                for dy in range(-outline_width, outline_width+1):
                    draw.text((x+dx, current_y+dy), line, font=font, fill=outline_color)
            
            draw.text((x, current_y), line, font=font, fill=color)
            current_y += line_height
            
        return np.array(img)

    def create_subtitle_clip(self, audio_plan, video_size):
        # Unused legacy method, keeping empty to avoid breaking older calls if any
        return []

class AvatarOverlay:
    def __init__(self, asset_dir, patterns=None):
        self.asset_dir = asset_dir
        self.images = {}
        
        # Define the 5 patterns (Default: Zundamon)
        self.patterns = patterns if patterns else {
            "standard": "01_Standard",
            "sassy": "02_Sassy",
            "despair": "03_Despair",
            "serious": "04_Serious",
            "shock": "05_Shock"
        }
        
        # Load Open/Close images for each pattern (Standard, Left, Right)
        for emotion, prefix in self.patterns.items():
            for state in ["Open", "Close"]:
                # Base key (e.g. standard_open)
                base_key = f"{emotion}_{state.lower()}"
                
                # Determine possible suffixes based on common naming conventions
                # Some assets use _Open/_Close, others use _Open0000/_Close0001
                full_suffixes = [f"_{state}"]
                if state == "Open":
                    full_suffixes.append(f"_{state}0000")
                elif state == "Close":
                    full_suffixes.append(f"_{state}0001")
                
                # Try explicit directions
                for direction in ["left", "right"]:
                    key_dir = f"{base_key}_{direction}"
                    found = False
                    for suffix in full_suffixes:
                        filename = f"{prefix}{suffix}_{direction}.png"
                        path = os.path.join(asset_dir, filename)
                        
                        if os.path.exists(path):
                            self.images[key_dir] = path
                            found = True
                            break
                    if not found:
                        self.images[key_dir] = None
                
                # Fallback to standard (unsuffixed)
                found_std = False
                for suffix in full_suffixes:
                    filename_std = f"{prefix}{suffix}.png"
                    path_std = os.path.join(asset_dir, filename_std)
                    if os.path.exists(path_std):
                        self.images[base_key] = path_std
                        found_std = True
                        break
                if not found_std:
                    self.images[base_key] = None

        # Load Announce Desk & Bubble (User Assets)
        # Check specific folder first, then shared (parent) folder
        self.desk_path = os.path.join(asset_dir, "announce.PNG")
        if not os.path.exists(self.desk_path):
             self.desk_path = os.path.join(os.path.dirname(asset_dir), "announce.PNG")

        self.bubble_path = os.path.join(asset_dir, "fukidashi.PNG")
        if not os.path.exists(self.bubble_path):
             self.bubble_path = os.path.join(os.path.dirname(asset_dir), "fukidashi.PNG")

    def create_avatar_clip(self, audio_plan, total_duration, target_speaker=None, facing=None):
        # facing: 'left' or 'right' (Target looking direction)
        
        # Default state (Close)
        # Try to find a default image that matches the requested facing
        default_img_path = None
        if facing:
            default_img_path = self.images.get(f"standard_close_{facing}")
        
        # Fallback to standard
        if not default_img_path:
             default_img_path = self.images.get("standard_close")
             
        if not default_img_path:
            return None



        clips = []
        current_time = 0.0
        
        # Sort plan
        sorted_plan = sorted(audio_plan, key=lambda x: x['time'])

        for item in sorted_plan:
            start_time = item['time']
            duration = item.get('duration', 2.0)
            emotion = item.get('emotion', 'standard')
            speaker = item.get('speaker', None)
            
            should_speak = True
            if target_speaker and speaker and speaker != target_speaker:
                should_speak = False
            
            if emotion not in self.patterns:
                emotion = "standard"

            # Helper to create an ImageClip with direction logic
            def create_clip_segment(img_key, dur):
                path = None
                must_mirror = False
                
                # 1. Try Specific Direction
                if facing:
                    path = self.images.get(f"{img_key}_{facing}")
                
                # 2. Fallback: Try Standard
                if not path:
                    path = self.images.get(img_key)
                    # Note: If we use standard, we might need to mirror it if we knew its native facing.
                    # But AvatarOverlay doesn't know native facing here easily unless we pass it.
                    # However, we generated explicit _left/_right assets for everything.
                    # So this fallback shouldn't trigger commonly if assets are standardized.
                    # If it triggers, we accept it might be wrong direction or assume standard is okay.
                
                if path:
                    return ImageClip(path).with_duration(dur)
                return None

            # 1. Fill silence before this clip
            gap = start_time - current_time
            if gap > 0:
                clip = create_clip_segment("standard_close", gap)
                if clip: clips.append(clip)
            
            # 2. Create Speaking Clip OR Listening Clip
            if should_speak:
                # Talking Animation
                segment_duration = 0.2
                num_segments = math.ceil(duration / segment_duration)
                
                speech_clips = []
                for i in range(num_segments):
                    # Toggle Open/Close
                    state = "open" if i % 2 == 0 else "close"
                    key = f"{emotion}_{state}"
                    seg_dur = min(segment_duration, duration - (i * segment_duration))
                    
                    c = create_clip_segment(key, seg_dur)
                    if c: speech_clips.append(c)
                
                if speech_clips:
                    clips.append(concatenate_videoclips(speech_clips))
            else:
                 # Listening (Close)
                 key = f"{emotion}_close"
                 c = create_clip_segment(key, duration)
                 if c: clips.append(c)
            
            current_time = start_time + duration

        # 3. Fill remaining time
        remaining = total_duration - current_time
        if remaining > 0:
            c = create_clip_segment("standard_close", remaining)
            if c: clips.append(c)

        if not clips:
            return None
            
        full_avatar = concatenate_videoclips(clips)
        return full_avatar

class VideoEditor:
    def __init__(self):
        pass

    def create_vlog(self, video_path, audio_plan, output_path, zundamon_size=1.0, audio_balance=0.3, aspect_ratio="16:9", **kwargs):
        print(f"Loading video: {video_path}")
        video_clip = VideoFileClip(video_path)
        
        # Audio Composition
        audio_clips = []
        original_audio = video_clip.audio
        if original_audio:
            # audio_balance: 0.0 (Silent) -> 1.0 (Full Volume)
            # This controls the background video volume relative to commentary
            audio_clips.append(original_audio.with_effects([MultiplyVolume(audio_balance)]))
        
        # Constants for layout
        from config import DEFAULT_COMMENTATOR, DEFAULT_ANALYST, CHARACTERS

        if os.path.exists(BGM_PATH):
            bgm = AudioFileClip(BGM_PATH)
            if bgm.duration < video_clip.duration:
                bgm = bgm.with_effects([AudioLoop(duration=video_clip.duration)])
            else:
                bgm = bgm.subclipped(0, video_clip.duration)
            
            bgm_volume = min(audio_balance * 0.5, 0.1) 
            bgm = bgm.with_effects([MultiplyVolume(bgm_volume)])

        for item in audio_plan:
            start_time = item['time']
            audio_file = item['file']
            
            if os.path.exists(audio_file):
                clip = AudioFileClip(audio_file).with_start(start_time)
                audio_clips.append(clip)
                
        final_audio = CompositeAudioClip(audio_clips)
        
        # Apply Audio to Gameplay Video
        gameplay_video = video_clip.with_audio(final_audio)

        # --- Canvas Setup (Aspect Ratio) ---
        from moviepy import ColorClip
        
        # Determine Canvas Size (VW, VH)
        if aspect_ratio == "9:16":
            # Portrait Mode (e.g. Smartphone Vertical)
            # Target standard HD Portrait: 1080x1920
            # Scale logic: Fit width?
            VW, VH = 1080, 1920
            
            # Resize Gameplay Video
            # Fit to Width (1080)
            if gameplay_video.w != VW:
                gameplay_video = gameplay_video.resized(width=VW)
            
            # Center Vertically on Canvas
            v_pos = (VH - gameplay_video.h) // 2
            gameplay_video = gameplay_video.with_position(('center', v_pos))
            
            # Background (Black)
            bg = ColorClip(size=(VW, VH), color=(0,0,0)).with_duration(gameplay_video.duration)
            
            # Base Layers
            video_layers = [bg, gameplay_video]
            
        else:
            # Landscape (16:9) or Passthrough
            VW, VH = gameplay_video.w, gameplay_video.h
            video_layers = [gameplay_video]

        # --- UI Composition ---
        # 1. Initialize Generators
        assets_root = os.path.join(os.path.dirname(__file__), "assets")
        
        # Determine Character Keys
        commentator_key = kwargs.get('commentator_key', DEFAULT_COMMENTATOR)
        analyst_key = kwargs.get('analyst_key', DEFAULT_ANALYST)
        
        def get_char_config(key):
            return CHARACTERS.get(key, CHARACTERS[DEFAULT_COMMENTATOR])

        c_config = get_char_config(commentator_key)
        a_config = get_char_config(analyst_key)

        # Initialize Generators
        c_dir = os.path.join(assets_root, c_config['asset_dir'])
        a_dir = os.path.join(assets_root, a_config['asset_dir'])
        
        c_gen = AvatarOverlay(c_dir, c_config['image_map'])
        a_gen = AvatarOverlay(a_dir, a_config['image_map'])
        
        # --- Determine Facing Needs ---
        # Commentator (Left Slot) needs to face RIGHT.
        # Analyst (Right Slot) needs to face LEFT.
        
        # 2. Create Raw Clips (Pass explicit facing)
        c_raw = c_gen.create_avatar_clip(audio_plan, video_clip.duration, target_speaker="commentator", facing='right')
        a_raw = a_gen.create_avatar_clip(audio_plan, video_clip.duration, target_speaker="analyst", facing='left')
        
        if c_raw or a_raw:
            print("Composing UI layers (Dual Avatar)...")
            
            # --- Layout Constants ---
            # Used VW, VH determined above
            margin_bottom = 0
            margin_right = 20
            
            # 1. Scaling
            base_scale = 0.5 * zundamon_size
            target_h = int(VH * base_scale)
            if target_h < 50: target_h = 50
            
            # 2. Prepare Clips and Calculate Widths
            avatars_to_render = []
            
            # ANALYST (Right Edge)
            a_w = 0
            if a_raw:
                a_clip = a_raw.resized(height=target_h)
                a_w = a_clip.w
                a_x = VW - a_w - margin_right
                a_y = VH - target_h - margin_bottom
                a_clip = a_clip.with_position((a_x, a_y))
                avatars_to_render.append(a_clip)
            else:
                a_x = VW - (target_h * 0.6) - margin_right 
            
            # COMMENTATOR (Left Edge)
            c_w = 0
            if c_raw:
                c_clip = c_raw.resized(height=target_h)
                c_w = c_clip.w
                c_x = margin_right 
                c_y = VH - target_h - margin_bottom
                c_clip = c_clip.with_position((c_x, c_y))
                avatars_to_render.insert(0, c_clip)
            else:
                 c_x = margin_right

            # 3. Desk (Announce Sheet) - Scale to span the distance
            
            # Calculate total span
            if c_raw and a_raw:
                 left_edge = c_x
                 right_edge = a_x + a_w
            elif c_raw:
                 left_edge = c_x
                 right_edge = c_x + c_w + 300 # Arbitrary Extension
            elif a_raw:
                 left_edge = a_x - 300
                 right_edge = a_x + a_w
            else:
                 left_edge = 0
                 right_edge = 0
            
            total_span_width = right_edge - left_edge
            
            if os.path.exists(c_gen.desk_path):
                desk_img = Image.open(c_gen.desk_path).convert("RGBA")
                
                # Desk Sizing
                # We want it to cover the span + some padding
                desk_target_w = int(total_span_width * 1.1)
                
                # Maintain aspect ratio logic (or stretched?)
                # If we stretch too much it looks weird.
                # Let's keep the aspect ratio somewhat reasonable but wide.
                # Use strict height relative to screen or relative to width?
                # Let's trust the width-based scaling logic but cap height
                desk_ratio = desk_img.height / desk_img.width
                desk_h = int(desk_target_w * desk_ratio)
                
                # Cap height if it gets too tall (e.g. > 40% of screen)
                max_desk_h = int(VH * 0.4)
                if desk_h > max_desk_h:
                     desk_h = max_desk_h
                     # Re-read width based on this height if we were doing aspect fit, 
                     # but here we are stretching width to cover avatars.
                     # So we just stretch: (desk_target_w, desk_h)
                
                # Resize
                desk_img = desk_img.resize((desk_target_w, desk_h), Image.Resampling.LANCZOS)
                
                desk_clip = ImageClip(np.array(desk_img)).with_duration(video_clip.duration)
                
                # Center the desk between left_edge and right_edge
                span_center = left_edge + (total_span_width // 2)
                desk_x = span_center - (desk_target_w // 2)
                
                # Position Vertical: Align bottom
                desk_y = VH - desk_h - 10
                
                desk_clip = desk_clip.with_position((desk_x, desk_y))
                
                # Render Order: Avatars -> Desk (Desk covers bottom)
                # But wait, usually desk is in front of body.
                # Previous code: video_layers.append(avatar); append(desk). Yes desk in front.
                
                video_layers.extend(avatars_to_render)
                video_layers.append(desk_clip)
            else:
                video_layers.extend(avatars_to_render)

        # Write
        print(f"Writing video to {output_path}...")
        final_video = CompositeVideoClip(video_layers, size=(VW, VH))
        # Ensure audio is attached to the composite if strictly needed, 
        # but layers[0] carries it usually. Explicitly setting it on composite is safer.
        final_video.audio = final_audio 
        
        final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")
        print("Video creation complete!")
