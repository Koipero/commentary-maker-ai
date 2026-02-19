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

## Vercel等のサーバーレス環境での制限について

このアプリケーションは、以下の理由によりVercelなどの一般的なサーバーレス環境（FaaS）の**無料プランでは正常に動作しません**。

1.  **処理時間**: 動画の分析とエンコードには時間がかかります（数分以上）。サーバーレス関数のタイムアウト（通常10秒〜60秒）を超過します。
2.  **外部依存**: VOICEVOXアプリ（またはEngine）が別途必要です。
3.  **システムリソース**: FFmpegによる動画処理はCPU/メモリを大量に消費します。

**推奨環境**:
*   ローカルPC (Mac/Windows/Linux)
*   GPUインスタンスを持つクラウドサーバー (AWS EC2, Google Compute Engine, Render Background Workersなど)
