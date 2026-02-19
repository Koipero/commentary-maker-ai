import os
from dotenv import load_dotenv

load_dotenv()

# Gemini API Config
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3-flash-preview"

# Other settings
GENERATION_CONFIG = {
    "temperature": 1,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 8192,
    "response_mime_type": "application/json",
}

# Voicevox settings
VOICEVOX_URL = "http://localhost:50021"
# Speaker IDs (Example: 1=Zundamon, 2=Shikoku Metan)
# Adjust these based on installed Voicevox speakers
# Character Configuration
CHARACTERS = {
    "zundamon": {
        "name": "ずんだもん",
        "speaker_id": 3,  # Standard Zundamon
        "asset_dir": "zundamon",
        "default_facing": "left", # User reported: Left Facing
        "persona_prompt": """
        *   **性格**: 元気いっぱい、ちょっと生意気、自信満々な「ボクっ娘」。
        *   **一人称**: 「ボク」
        *   **語尾**: **「〜なのだ」「〜なのだわ」「〜のだ」を多用する。**
        *   **例**: 「すごいスピードなのだ！」「これは見逃せないのだ！」
        """,
        "image_map": {
            "standard": "01_Standard",
            "joy": "02_Sassy",      # High energy/Smug
            "anger": "02_Sassy",    # High energy
            "sassy": "02_Sassy",
            "despair": "03_Despair",
            "serious": "04_Serious",
            "shock": "05_Shock"
        }
    },
    "metan": {
        "name": "四国めたん",
        "speaker_id": 2,  # Standard Metan
        "asset_dir": "shikokumetan",
        "default_facing": "left", # User reported: Left Facing
        "persona_prompt": """
        *   **性格**: 良家のお嬢で、**大人のお姉さん**。
        *   **一人称**: 「私（わたくし）」
        *   **口調**: 基本は丁寧なお嬢様言葉（〜ですわ、〜ますの）。
        """,
        "image_map": {
            "standard": "01_Elegant",
            "joy": "03_Exult",      # New! Unused asset
            "anger": "04_Sharp",
            "sassy": "04_Sharp",
            "despair": "02_Cool",   # Cool/Despair share 02
            "serious": "02_Cool",
            "shock": "05_Flustered"
        }
    },
    "amehare": {
        "name": "雨晴はう",
        "speaker_id": 10,  # Standard Amehare
        "asset_dir": "Amehare",
        "default_facing": "left", # User reported: Left Facing
        "persona_prompt": """
        *   **性格**: 清楚で少し内気な看護師さん。優しく癒やし系だが、たまに黒い一面が見える。
        *   **一人称**: 「私」
        *   **口調**: 丁寧語（〜ですね、〜でしょうか）。
        *   **例**: 「うふふ、痛くないですよ…？」「あら、手元が狂ってしまいました…」
        """,
        "image_map": {
            "standard": "01_Pure",
            "joy": "03_Love",       # Re-mapped from Serious
            "anger": "02_Mad",
            "sassy": "02_Mad",
            "despair": "04_Nervous",
            "serious": "01_Pure",   # Fallback to Pure/Standard for Serious
            "shock": "05_Shock"
        }
    },
    "tsumugi": {
        "name": "春日部つむぎ",
        "speaker_id": 8,  # Standard Tsumugi
        "asset_dir": "Tsumugi",
        "default_facing": "right", # User reported: Right Facing
        "persona_prompt": """
        *   **性格**: 明るいギャル。埼玉出身。
        *   **一人称**: 「あーし」
        *   **口調**: ギャル語（〜だし、〜じゃん）。
        *   **例**: 「マジウケるんだけど！」「これヤバくない？」
        """,
        "image_map": {
            "standard": "01_Smile",
            "joy": "02_Mischievous", # High energy
            "anger": "02_Mischievous",
            "sassy": "02_Mischievous",
            "despair": "03_Troubled",
            "serious": "05_Dumbfounded", 
            "shock": "04_Surprise"
        }
    }
}

# Default Selection
DEFAULT_COMMENTATOR = "zundamon"
DEFAULT_ANALYST = "metan"

# Audio Config
BGM_PATH = os.path.join(os.path.dirname(__file__), "assets", "bgm.mp3") 
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)
