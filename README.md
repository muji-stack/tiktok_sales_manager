# TikTok売上管理アプリ

Google Sheetsと連携したTikTok配信の売上データ管理GUIアプリケーションです。

## 機能

- ✅ Google Sheetsとの自動同期
- ✅ データの追加・編集・削除
- ✅ データの検索・フィルタリング
- ✅ 日付から曜日を自動計算
- ✅ 直感的なGUI操作

## 管理項目

1. 日付
2. 曜日（自動計算）
3. 時間帯（朝/昼/夕方/夜）
4. 配信時間（分）
5. 最大同接
6. 視聴者数合計
7. いいね数
8. コメント数
9. 獲得フォロワー数
10. ギフトコイン数
11. 推定報酬額（USD）
12. サブスク売上（人数）
13. 合計売上（円）

## セットアップ

### 1. 必要なライブラリをインストール

**Windows / macOS / Linux 共通:**

```bash
cd tiktok_sales_manager
pip install -r requirements.txt
```

**macOS の場合:**
macOSではHiragino Sansフォントが自動で使用されます。追加のフォントインストールは不要です。

### 2. Google Sheets API認証設定

詳細は [SETUP.md](SETUP.md) を参照してください。

簡単な手順：
1. Google Cloud Consoleでプロジェクトを作成
2. Google Sheets APIを有効化
3. サービスアカウントを作成
4. 認証キー（JSON）をダウンロードし、`credentials.json`として保存
5. Google Sheetsにサービスアカウントのメールアドレスを共有（編集権限）
6. Spreadsheet IDをメモ

### 3. アプリの起動

**Windows:**
```bash
python main.py
```
または、`start_windows.bat` をダブルクリック

**macOS / Linux:**
```bash
python3 main.py
```
または、`start_mac.sh` に実行権限を付与してから起動:
```bash
chmod +x start_mac.sh
./start_mac.sh
```

## 対応OS

- ✅ Windows 10/11
- ✅ macOS (10.14 Mojave 以降)
- ✅ Linux (Ubuntu等)

## 使い方

### 初回起動時

1. アプリを起動すると、接続設定ダイアログが表示されます
2. 認証ファイルパス（デフォルト: `credentials.json`）を確認
3. Spreadsheet IDを入力
4. 「接続」ボタンをクリック

### データ操作

#### 新規追加
1. ツールバーの「新規追加」ボタンをクリック
2. 各項目を入力
3. 日付を入力すると曜日が自動計算されます
4. 「保存」ボタンをクリック

#### 編集
1. 編集したい行をダブルクリック（または選択して「編集」ボタン）
2. データを修正
3. 「保存」ボタンをクリック

#### 削除
1. 削除したい行を選択
2. 「削除」ボタンをクリック
3. 確認ダイアログで「はい」を選択

#### 検索
1. 検索ボックスにキーワードを入力
2. 「検索」ボタンをクリック
3. 検索結果が表示されます
4. 「クリア」ボタンで全データを再表示

#### 更新
- 「更新」ボタンをクリックすると、Google Sheetsから最新データを取得します

## ファイル構成

```
tiktok_sales_manager/
├── main.py              # メインGUIアプリケーション
├── sheets_manager.py    # Google Sheets連携クラス
├── requirements.txt     # 必要なライブラリ
├── SETUP.md            # セットアップガイド
├── README.md           # このファイル
├── start_windows.bat   # Windows用起動スクリプト
├── start_mac.sh        # macOS/Linux用起動スクリプト
└── credentials.json    # Google API認証情報（要作成）
```

## トラブルシューティング

### 接続エラーが発生する場合
- `credentials.json` が正しい場所に配置されているか確認
- Spreadsheet IDが正しいか確認
- サービスアカウントに対してGoogle Sheetsの共有設定がされているか確認

### データが表示されない場合
- 「更新」ボタンをクリックしてデータを再読み込み
- Google Sheetsに正しくデータが入力されているか確認

### 日本語が文字化けする場合
- Windowsの場合、コマンドプロンプトで `chcp 65001` を実行してからアプリを起動
- macOSの場合、ターミナルのエンコーディングがUTF-8になっていることを確認

### macOSでアプリが起動しない場合
- Python 3.7以上がインストールされているか確認: `python3 --version`
- tkinterがインストールされているか確認: `python3 -m tkinter`
- 必要に応じて: `brew install python-tk`

## ライセンス

このプロジェクトは個人利用・商用利用ともに自由に使用できます。

## サポート

問題が発生した場合は、以下を確認してください：

**共通:**
1. Python 3.7以上がインストールされているか
2. 必要なライブラリがすべてインストールされているか (`pip list`で確認)
3. Google Sheets APIの設定が正しいか

**macOS固有:**
1. `python3`コマンドを使用しているか
2. tkinterがインストールされているか (`python3 -m tkinter`で確認)
3. Homebrewを使用している場合: `brew install python-tk`

**Windows固有:**
1. コマンドプロンプトのエンコーディングがUTF-8か (`chcp 65001`)
2. Visual C++ Redistributableがインストールされているか

---

**作成日:** 2025年10月7日
