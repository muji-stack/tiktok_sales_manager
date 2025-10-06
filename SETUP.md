# Google Sheets API 認証設定ガイド

## 1. Google Cloud Consoleでプロジェクトを作成

1. [Google Cloud Console](https://console.cloud.google.com/)にアクセス
2. 新しいプロジェクトを作成（または既存のプロジェクトを選択）

## 2. Google Sheets APIを有効化

1. 左側のメニューから「APIとサービス」→「ライブラリ」を選択
2. 「Google Sheets API」を検索
3. 「有効にする」をクリック

## 3. サービスアカウントを作成

1. 左側のメニューから「APIとサービス」→「認証情報」を選択
2. 「認証情報を作成」→「サービスアカウント」を選択
3. サービスアカウント名を入力（例：tiktok-sales-manager）
4. 「作成して続行」をクリック
5. ロールは特に設定不要（スキップ可）
6. 「完了」をクリック

## 4. 認証キー（JSONファイル）をダウンロード

1. 作成したサービスアカウントをクリック
2. 「キー」タブを選択
3. 「鍵を追加」→「新しい鍵を作成」
4. キーのタイプは「JSON」を選択
5. 「作成」をクリック
6. ダウンロードされたJSONファイルを `credentials.json` という名前で保存
7. このファイルを `tiktok_sales_manager` フォルダに配置

## 5. Google Sheetsにサービスアカウントを共有

1. ダウンロードした `credentials.json` を開く
2. `client_email` の値をコピー（例：xxxxx@xxxxxx.iam.gserviceaccount.com）
3. 使用するGoogle Sheetsを開く
4. 右上の「共有」ボタンをクリック
5. コピーしたメールアドレスを貼り付け
6. 権限を「編集者」に設定
7. 「送信」をクリック

## 6. Spreadsheet IDをメモ

Google SheetsのURLから Spreadsheet ID を確認します：

```
https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit
```

この `{SPREADSHEET_ID}` の部分をコピーして、アプリ起動時に使用します。

## 完了！

これでGoogle Sheets APIの認証設定が完了しました。
アプリを起動する際に、Spreadsheet IDを入力してください。
