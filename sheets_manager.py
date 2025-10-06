"""
Google Sheets連携クラス
TikTok売上データの読み書きを管理
"""
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from typing import List, Dict, Optional


class SheetsManager:
    """Google Sheetsとの連携を管理するクラス"""

    # カラム定義
    COLUMNS = [
        "日付",
        "曜日",
        "時間帯",
        "配信時間(分)",
        "最大同接",
        "視聴者数合計",
        "いいね数",
        "コメント数",
        "獲得フォロワー数",
        "ギフトコイン数",
        "推定報酬額(USD)",
        "サブスク売上(人数)",
        "合計売上(円)"
    ]

    def __init__(self, credentials_path: str, spreadsheet_id: str):
        """
        初期化

        Args:
            credentials_path: 認証情報JSONファイルのパス
            spreadsheet_id: Google SheetsのID
        """
        self.credentials_path = credentials_path
        self.spreadsheet_id = spreadsheet_id
        self.client = None
        self.sheet = None
        self.spreadsheet = None

    def connect(self) -> bool:
        """
        Google Sheetsに接続

        Returns:
            bool: 接続成功時True
        """
        try:
            # 認証情報を読み込み
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = Credentials.from_service_account_file(
                self.credentials_path,
                scopes=scopes
            )

            # クライアントを作成
            self.client = gspread.authorize(creds)

            # スプレッドシートを開く
            self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)

            return True

        except Exception as e:
            print(f"接続エラー: {e}")
            return False

    def get_worksheets(self) -> List[str]:
        """
        スプレッドシート内の全シート名を取得

        Returns:
            List[str]: シート名のリスト
        """
        try:
            if not self.spreadsheet:
                return []
            worksheets = self.spreadsheet.worksheets()
            return [ws.title for ws in worksheets]
        except Exception as e:
            print(f"シート一覧取得エラー: {e}")
            return []

    def select_sheet(self, sheet_name: str) -> bool:
        """
        特定のシートを選択

        Args:
            sheet_name: 選択するシート名

        Returns:
            bool: 選択成功時True
        """
        try:
            if not self.spreadsheet:
                return False

            # シートを取得（存在しない場合は作成）
            try:
                self.sheet = self.spreadsheet.worksheet(sheet_name)
            except gspread.WorksheetNotFound:
                self.sheet = self.spreadsheet.add_worksheet(
                    title=sheet_name,
                    rows=1000,
                    cols=len(self.COLUMNS)
                )
                # ヘッダー行を設定
                self.sheet.update('A1', [self.COLUMNS])

            return True

        except Exception as e:
            print(f"シート選択エラー: {e}")
            return False

    def get_all_data(self) -> List[Dict]:
        """
        全データを取得

        Returns:
            List[Dict]: データのリスト
        """
        try:
            # 全データを取得（ヘッダー行を除く）
            all_values = self.sheet.get_all_values()

            if len(all_values) <= 1:
                return []

            # ヘッダー行を取得
            headers = all_values[0]

            # データ行を辞書形式に変換
            data_list = []
            for row_idx, row in enumerate(all_values[1:], start=2):
                row_data = {"_row_index": row_idx}
                for col_idx, value in enumerate(row):
                    if col_idx < len(headers):
                        row_data[headers[col_idx]] = value
                data_list.append(row_data)

            return data_list

        except Exception as e:
            print(f"データ取得エラー: {e}")
            return []

    def add_data(self, data: Dict) -> bool:
        """
        新しいデータを追加

        Args:
            data: 追加するデータ（辞書形式）

        Returns:
            bool: 追加成功時True
        """
        try:
            # データを行形式に変換
            row_data = []
            for col in self.COLUMNS:
                row_data.append(data.get(col, ""))

            # 最後の行に追加
            self.sheet.append_row(row_data)
            return True

        except Exception as e:
            print(f"データ追加エラー: {e}")
            return False

    def update_data(self, row_index: int, data: Dict) -> bool:
        """
        既存のデータを更新

        Args:
            row_index: 更新する行番号（1始まり、ヘッダー行含む）
            data: 更新するデータ（辞書形式）

        Returns:
            bool: 更新成功時True
        """
        try:
            # データを行形式に変換
            row_data = []
            for col in self.COLUMNS:
                row_data.append(data.get(col, ""))

            # 指定行を更新
            range_name = f'A{row_index}:{chr(64 + len(self.COLUMNS))}{row_index}'
            self.sheet.update(range_name, [row_data])
            return True

        except Exception as e:
            print(f"データ更新エラー: {e}")
            return False

    def delete_data(self, row_index: int) -> bool:
        """
        データを削除

        Args:
            row_index: 削除する行番号（1始まり、ヘッダー行含む）

        Returns:
            bool: 削除成功時True
        """
        try:
            self.sheet.delete_rows(row_index)
            return True

        except Exception as e:
            print(f"データ削除エラー: {e}")
            return False

    def search_data(self, keyword: str, column: Optional[str] = None) -> List[Dict]:
        """
        データを検索

        Args:
            keyword: 検索キーワード
            column: 検索対象のカラム名（Noneの場合は全カラムを対象）

        Returns:
            List[Dict]: 検索結果のリスト
        """
        all_data = self.get_all_data()

        if not keyword:
            return all_data

        results = []
        for row_data in all_data:
            if column:
                # 特定カラムのみ検索
                if column in row_data and keyword.lower() in str(row_data[column]).lower():
                    results.append(row_data)
            else:
                # 全カラムを検索
                for value in row_data.values():
                    if keyword.lower() in str(value).lower():
                        results.append(row_data)
                        break

        return results


def get_weekday_japanese(date_str: str) -> str:
    """
    日付から日本語の曜日を取得

    Args:
        date_str: 日付文字列（YYYY-MM-DD形式）

    Returns:
        str: 曜日（日本語）
    """
    weekdays = ["月", "火", "水", "木", "金", "土", "日"]
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        return weekdays[date_obj.weekday()]
    except:
        return ""
