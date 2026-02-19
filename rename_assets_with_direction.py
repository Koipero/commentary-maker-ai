import os
import shutil
from config import CHARACTERS

def rename_assets():
    print("Starting asset standardization...")

    # Rules based on user input:
    # Zundamon, Metan, Amehare -> Original is LEFT.
    # Tsumugi -> Original is RIGHT.
    
    # We want to end up with:
    # filename_left.png
    # filename_right.png
    
    # Current State in folder:
    # 1. filename.png (Original)
    # 2. filename_flipped.png (The opposite)
    
    for key, char_config in CHARACTERS.items():
        name = char_config['name']
        asset_dir = os.path.join("assets", char_config['asset_dir'])
        default_facing = char_config.get('default_facing', 'left') 
        
        if not os.path.exists(asset_dir):
            continue
            
        print(f"Processing {name} (Native: {default_facing})...")
        
        # Get all files
        files = os.listdir(asset_dir)
        
        for filename in files:
            if not filename.endswith(".png"):
                continue
                
            # Skip files that are already processed (have _left or _right at end of stem)
            base_name = os.path.splitext(filename)[0]
            if base_name.endswith("_left") or base_name.endswith("_right"):
                continue
                
            full_path = os.path.join(asset_dir, filename)
            
            # Identify if this is a "flipped" file or "original" file
            is_flipped_file = "_flipped" in base_name
            
            # Determine canonical base name (remove _flipped if present)
            if is_flipped_file:
                canonical_base = base_name.replace("_flipped", "")
            else:
                canonical_base = base_name
            
            # Determine Constraints
            # If Native is LEFT:
            #   Original -> LEFT
            #   Flipped -> RIGHT
            # If Native is RIGHT:
            #   Original -> RIGHT
            #   Flipped -> LEFT
            
            target_suffix = ""
            
            if default_facing == 'left':
                if is_flipped_file:
                    target_suffix = "_right"
                else:
                    target_suffix = "_left"
            else: # right
                if is_flipped_file:
                    target_suffix = "_left"
                else:
                    target_suffix = "_right"
            
            new_filename = f"{canonical_base}{target_suffix}.png"
            new_path = os.path.join(asset_dir, new_filename)
            
            # Copy instead of Rename to be safe? 
            # User said "Add name and save". 
            # Let's Copy.
            if not os.path.exists(new_path):
                shutil.copy2(full_path, new_path)
                print(f"  Created {new_filename} from {filename}")
            else:
                # print(f"  Skipped {new_filename} (Exists)")
                pass

    print("Done standardization.")

if __name__ == "__main__":
    rename_assets()
