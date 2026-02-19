import requests
import json
import os
from config import VOICEVOX_URL

class TTSGenerator:
    def __init__(self, base_url=VOICEVOX_URL):
        self.base_url = base_url

    def generate_audio(self, text, speaker_id, output_path, speed_scale=1.0):
        """Generates audio using Voicevox and saves to output_path."""
        query_payload = {"text": text, "speaker": speaker_id}
        
        # 1. Create Audio Query
        try:
            query_response = requests.post(
                f"{self.base_url}/audio_query",
                params=query_payload
            )
            query_response.raise_for_status()
            query_data = query_response.json()
            
            # Apply speed scale
            query_data['speedScale'] = speed_scale
            
        except requests.exceptions.RequestException as e:
            print(f"Error creating audio query: {e}")
            return False

        # 2. Synthesize Audio
        try:
            synth_response = requests.post(
                f"{self.base_url}/synthesis",
                params={"speaker": speaker_id},
                json=query_data
            )
            synth_response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error synthesizing audio: {e}")
            return False

        # 3. Save to file
        with open(output_path, "wb") as f:
            f.write(synth_response.content)
        
        return True

if __name__ == "__main__":
    # Test stub
    tts = TTSGenerator()
    # tts.generate_audio("テスト音声です", 1, "test.wav")
