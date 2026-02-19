import time
import os
import google.generativeai as genai
import json
from config import GEMINI_API_KEY, MODEL_NAME, GENERATION_CONFIG

class VideoAnalyzer:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in config or environment variables.")
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(
            MODEL_NAME,
            generation_config=GENERATION_CONFIG
        )

    def _upload_to_gemini(self, video_path):
        """Uploads video to Gemini API."""
        print(f"Uploading video: {video_path}...")
        video_file = genai.upload_file(path=video_path)
        print(f"Completed upload: {video_file.uri}")

        # Wait for video processing
        while video_file.state.name == "PROCESSING":
            print("Waiting for video processing...")
            time.sleep(5)
            video_file = genai.get_file(video_file.name)

        if video_file.state.name == "FAILED":
            print(f"Video processing failed. State: {video_file.state.name}")
            raise ValueError("Video processing failed.")

        print(f"Video ready: {video_file.name}")
        return video_file

    def _convert_to_mp4(self, video_path):
        """Converts video to MP4 format using MoviePy if needed."""
        from moviepy import VideoFileClip
        import os
        
        output_path = os.path.splitext(video_path)[0] + "_converted.mp4"
        print(f"Converting {video_path} to {output_path} for compatibility...")
        
        try:
            clip = VideoFileClip(video_path)
            clip.write_videofile(output_path, codec="libx264", audio_codec="aac", logger=None)
            return output_path
        except Exception as e:
            print(f"Conversion failed: {e}")
            return video_path 

    def analyze_video(self, video_path, video_description="", commentary_interval=0.1, commentator_key=None, analyst_key=None):
        """Analyzes video using Gemini API and generates commentary."""
        
        # Load Configs
        from config import CHARACTERS, DEFAULT_COMMENTATOR, DEFAULT_ANALYST
        
        c_key = commentator_key or DEFAULT_COMMENTATOR
        a_key = analyst_key or DEFAULT_ANALYST
        
        c_p = CHARACTERS.get(c_key, CHARACTERS[DEFAULT_COMMENTATOR])
        a_p = CHARACTERS.get(a_key, CHARACTERS[DEFAULT_ANALYST])
        
        # Convert to MP4 if necessary (e.g. MOV files often fail with Gemini)
        print(f"*** DEBUG: Starting analysis for {video_path} ***")
        
        # FORCE CONVERSION / RE-ENCODING for ALL files to ensure compatibility
        # This fixes issues with corrupted MOVs or weird codecs.
        print(f"*** DEBUG: Forcing conversion/re-encoding to MP4... ***")
        try:
            converted_path = self._convert_to_mp4(video_path)
            if converted_path and os.path.exists(converted_path):
                print(f"*** DEBUG: Conversion successful. Using: {converted_path} ***")
                video_path = converted_path
            else:
                print("Error: Conversion returned invalid path.")
                raise ValueError("Could not convert video to MP4. ffmpeg/moviepy might be failing.")
        except Exception as e:
            print(f"*** CRITICAL ERROR during conversion: {e} ***")
            raise e

        # 1. Upload Video
        video_file = self._upload_to_gemini(video_path)
        
        # Wait for processing (already handled in _upload_to_gemini, but keeping the check for robustness)
        while video_file.state.name == "PROCESSING":
            print('.', end='', flush=True)
            time.sleep(2)
            video_file = genai.get_file(video_file.name)
            
        if video_file.state.name == "FAILED":
            raise ValueError(f"Video processing failed: {video_file.state.name}")
            
        # Get duration for density calculation
        try:
             with VideoFileClip(video_path) as clip:
                 duration = clip.duration
        except Exception as e:
             print(f"Warning: Could not determine video duration with MoviePy: {e}")
             duration = 30.0 # fallback
        
        # Calculate target lines based on Interval
        divisor = 1.5 + float(commentary_interval)
        target_lines = max(5, int(duration / divisor))
        
        description_text = ""
        if video_description:
            description_text = f"\n    **動画の状況説明（ユーザー入力）**: {video_description}\n"
        
        interval_instruction = f"**各セリフの実質的な間隔（インターバル）は{commentary_interval}秒程度にしてください。**"
        if float(commentary_interval) < 0.3:
             interval_instruction += " 息つく暇もないマシンガントークを展開してください。"

        prompt = f"""
        あなたは熟練のゲーム実況者（キレ気味な）と、冷静な解説者の2役を演じてください。
        この動画は、FPS/TPSゲーム（スプラトゥーンなど）のプレイ動画です。
        
        **状況**: 「eスポーツ世界大会の決勝戦」のメイン実況・解説として振る舞ってください。
        熱狂的な実況と、冷静かつ的確な戦況分析が求められます。
        {description_text}
        
        **【最重要：試合内容の実況を最優先】**
        **ただのリアクションや雑談ではなく、「画面内で起きている戦況」を具体的に実況・分析してください。**
        *   **実録重視**: 「誰が誰をキルしたか」「どの武器を使っているか」「スペシャルのタイミング」「ポジショニングの有利不利」を逃さず言葉にしてください。
        *   **専門性**: 単に「すごい」と言うのではなく、「今のエイムは神懸かっていましたね！」「裏取りの判断が刺さりました！」など、ゲーマー視点の言語化をしてください。
        
        **【重要：会話と掛け合い（プロレス）】**
        **一方的な発言ではなく、実況と解説で「息の合ったプロレス（掛け合い）」をさせてください。**
        *   **基本構造**: 「実況が叫び、解説が冷静に分析する」「解説がボケて、実況が突っ込む」など。
        *   **呼びかけ**: 互いの名前（「{a_p['name']}さん」「{c_p['name']}」）を呼び合ってください。
        *   **リアクション**: 相手の発言を無視せず、必ず反応してください。
        *   **テンポ**: 二人が互いの言葉を被せ合うような、スピーディーな展開を目指してください。

        **【重要：キャラクター設定（ペルソナ）】**
        以下の口調と性格を**絶対に守ってください**。

        **1. 実況（Commentator）：{c_p['name']}**
        {c_p['persona_prompt']}

        **2. 解説（Analyst）：{a_p['name']}**
        {a_p['persona_prompt']}

        **【重要：映像の解析とゲーム実況】**
        **動画のフレームを詳細に観察し、FPS/TPS特有の動きを捉えてください。**
        *   **アクション**: 射撃（エイム）、移動（イカ移動/ジャンプ）、潜伏、壁登り。
        *   **イベント**: キル（敵を倒した）、デス（やられた）、スペシャルウェポン発動、ナイスプレー。
        *   **戦況**: 「攻め込まれている！」「打開のチャンス！」「裏取りを狙っている！」など。
        *   **感情**: ピンチの時の焦り、キルを取った時の興奮、負けた時の悔しさ。
        
        **これらを「神プレイ」「戦犯」「沼プ」などのネットスラングを適度に交えつつ（キャラに合わせて）、実況してください。**

        【重要：実況の密度について】
        動画の長さは **{duration:.1f}秒** です。
        この時間のあいだ、喋り続けてください。
        {interval_instruction}
        
        **制約事項:**
        1. **実況の密度**: 試合展開に遅れないよう、密度濃く喋り続けてください。沈黙を作らないでください。
        2. **セリフ数**: {0}秒から{int(duration)}秒までの間に、必ず **{target_lines}回以上** のセリフを入れてください。
        3. **文章の長さ**: 一言一句は**短すぎず、長すぎず**。
           - 「あ！」のような無意味な叫びだけでなく、「今のキル速はえぐい！」「裏からの打開が決まった！」のような**内容のある短い文章**を積み重ねてください。
           - 10〜30文字程度を目安に、テンポよく情報を伝えてください。長文の演説は禁止です。
        4. **時間配分**: 動画の**最後の0.1秒まで**喋り続けてください。
        5. **締め**: 動画の終了に合わせて「GG！」「ナイスゲーム！」などとピタリと終わるようにしてください。
        6. **フォーマット**: 以下のJSON配列形式で出力してください。

        ```json
        [
            {{
                "timestamp_seconds": 0,
                "speaker": "commentator",
                "text": "さあ始まりました！実況の{c_p['name']}なのだ！",
                "emotion": "shock"
            }},
            {{
                "timestamp_seconds": 2.5,
                "speaker": "analyst",
                "text": "解説の{a_p['name']}です。よろしくお願いします。",
                "emotion": "serious"
            }},
            ...
        ]
        ```

        Role definitions:
        - commentator: 実況 ({c_p['name']}). Left side.
        - analyst: 解説 ({a_p['name']}). Right side.

        Emotion definitions (Generic mapping):
        - standard: 平常 (Standard/Smile/Pure/Elephant)
        - joy: 喜び・勝利 (Joy/Exult/Love/Sassy) - キル・勝利時
        - anger: 怒り・反抗 (Anger/Mad/Sharp) - デス・劣勢時
        - sassy: 煽り・攻撃的・笑顔 (Sassy/Mischievous/Mad/Sharp)
        - despair: 困惑・ダメージ (Despair/Troubled/Nervous)
        - serious: 真剣・集中 (Serious/Love/Dumbfounded/Cool)
        - shock: 驚き・パニック (Shock/Surprise)
        """

        print("Generating commentary script with Gemini...")
        response = self.model.generate_content(
            [video_file, prompt]
        )

        try:
            # Clean up response text if needed (Gemini usually returns clean JSON in json mode, but just in case)
            text = response.text.replace("```json", "").replace("```", "").strip()
            script = json.loads(text)
            
            # Simple validation
            if not isinstance(script, list):
                 print("Warning: Response is not a list. Wrapping.")
                 script = [script]
            
            return script
        except json.JSONDecodeError:
            print("Failed to decode JSON from Gemini response.")
            print(response.text)
            return None
        except Exception as e:
             print(f"Error parsing response: {e}")
             return None

if __name__ == "__main__":
    pass
