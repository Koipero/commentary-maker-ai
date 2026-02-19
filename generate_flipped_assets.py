from PIL import Image, ImageOps
import os
from config import CHARACTERS

def flip_and_save_assets():
    print("Starting asset generation...")
    
    # We want to ensure we have both "Left Facing" and "Right Facing" versions.
    # User Request: "Right Facing" AND "Left Facing" versions.
    # Convention: 
    # Original filenames don't say direction (usually).
    # We will create suffixes: "_L.png" (Face Left) and "_R.png" (Face Right).
    # Based on "default_facing", we know what the ORIGINAL is.

    for key, char_config in CHARACTERS.items():
        name = char_config['name']
        asset_dir = os.path.join("assets", char_config['asset_dir'])
        default_facing = char_config.get('default_facing', 'left') 
        # Note: I just updated config.py, so these values are correct now:
        # Zunda, Metan, Amehare = 'left' (Original looks Left)
        # Tsumugi = 'right' (Original looks Right)

        if not os.path.exists(asset_dir):
            print(f"Skipping {name}: Directory not found ({asset_dir})")
            continue

        print(f"Processing {name} ({default_facing})...")
        
        # Iterate all pngs
        for filename in os.listdir(asset_dir):
            if not filename.endswith(".png") or "_flipped" in filename or "_L.png" in filename or "_R.png" in filename:
                continue

            full_path = os.path.join(asset_dir, filename)
            try:
                img = Image.open(full_path)
                
                # Determine Identity
                if default_facing == 'left':
                    img_L = img
                    img_R = ImageOps.mirror(img)
                else:
                    img_R = img
                    img_L = ImageOps.mirror(img)
                
                # Save Flipped Version Only? Or Both?
                # User request: "Generate flipped images... and save"
                # "Each Right and Left Facing inverted images... save to assets"
                # I will generate `_flipped.png` which is the INVERSE of original.
                
                base_name = os.path.splitext(filename)[0]
                flipped_name = f"{base_name}_flipped.png"
                flipped_path = os.path.join(asset_dir, flipped_name)
                
                if default_facing == 'left':
                    # Original is Left. Flipped is Right.
                    img_R.save(flipped_path)
                    print(f"  Generated {flipped_name} (Facing Right)")
                else:
                    # Original is Right. Flipped is Left.
                    img_L.save(flipped_path)
                    print(f"  Generated {flipped_name} (Facing Left)")
                    
            except Exception as e:
                print(f"  Error processing {filename}: {e}")

    print("Done!")

if __name__ == "__main__":
    flip_and_save_assets()
