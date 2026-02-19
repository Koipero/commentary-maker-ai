# 実況メーカー (Commentary Maker)

動画をアップロードすると、AIキャラクター（ずんだもん、四国めたん等）が実況・解説を行う動画を自動生成するアプリケーションです。

## 機能

*   **動画分析**: Google Gemini APIを使用して動画の内容を分析し、実況スクリプトを生成します。
*   **音声合成**: VOICEVOXを使用して、キャラクターの音声を生成します。
*   **動画編集**: MoviePyを使用して、元の動画にキャラクターの音声と立ち絵を合成します。

## 必要要件

*   Python 3.9+
*   [VOICEVOX](https://voicevox.hiroshiba.jp/) (ローカルまたは別サーバーで稼働していること)
*   Google Gemini API Key
*   FFmpeg (MoviePyが使用)

## セットアップ (ローカル環境)

1.  **リポジトリのクローン**:
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **仮想環境の作成とライブラリのインストール**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **環境変数の設定**:
    `.env`ファイルを作成し、以下の変数を設定してください。
    ```env
    GEMINI_API_KEY=your_gemini_api_key
    VOICEVOX_URL=http://localhost:50021  # VOICEVOXが稼働しているURL
    ```

4.  **VOICEVOXの起動**:
    VOICEVOXアプリを起動してください。

5.  **アプリケーションの実行**:
    ```bash
    python app.py
    ```
    ブラウザで `http://localhost:5001` にアクセスしてください。

## Renderへのデプロイ (推奨)

このボタンをクリックすると、Renderに簡単にデプロイできます。

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Koipero/commentary-maker-ai)

### 設定手順
1.  上のボタンをクリックし、Renderのアカウントでログインします。
2.  **Environment Variables** (環境変数) の設定画面で、以下を入力します。
    *   `GEMINI_API_KEY`: Google GeminiのAPIキー
    *   `VOICEVOX_URL`: VOICEVOXエンジンのURL
        *   ※ローカルPCのVOICEVOXを使う場合は、ngrok等で発行したURL (`https://xxxx.ngrok.io`) を入力してください。
        *   ※Render内でVOICEVOXを動かす場合は別途設定が必要です（無料プランではメモリ不足の可能性あり）。

### 制限事項
*   Renderの無料プランでは、15分間アクセスがないとサーバーがスリープします（起動に時間がかかります）。
*   動画生成はCPUを多く使うため、処理に時間がかかる場合があります。
