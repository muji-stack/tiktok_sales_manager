"""
TikTok売上管理アプリ - メインGUI
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import os
import platform
from ttkthemes import ThemedTk
from sheets_manager import SheetsManager, get_weekday_japanese


class TikTokSalesApp:
    """TikTok売上管理アプリケーションのメインクラス"""

    # カラーパレット定義
    COLORS = {
        'primary': '#4A90E2',        # メインカラー（青）
        'primary_dark': '#357ABD',   # 濃い青
        'secondary': '#7B8794',      # セカンダリ（グレー）
        'accent': '#FF6B6B',         # アクセント（赤）
        'success': '#51CF66',        # 成功（緑）
        'warning': '#FFA94D',        # 警告（オレンジ）
        'bg_main': '#F5F7FA',        # メイン背景
        'bg_card': '#FFFFFF',        # カード背景
        'text_primary': '#2C3E50',   # メインテキスト
        'text_secondary': '#6C757D', # サブテキスト
        'border': '#DEE2E6',         # ボーダー
        'hover': '#E3F2FD',          # ホバー時
        'selected': '#BBDEFB'        # 選択時
    }

    def __init__(self, root):
        self.root = root
        self.root.title("TikTok売上管理")
        self.root.geometry("1400x700")
        self.root.configure(bg=self.COLORS['bg_main'])

        # Sheets Managerの初期化
        self.sheets_manager = None
        self.current_data = []

        # OS判定とフォント設定
        self.setup_font()

        # カスタムスタイルの設定
        self.setup_styles()

        # UIの構築
        self.create_widgets()

        # 接続ダイアログを表示
        self.show_connection_dialog()

    def setup_font(self):
        """OSに応じたフォント設定"""
        system = platform.system()
        if system == 'Darwin':  # macOS
            self.font_family = 'Hiragino Sans'
            self.font_family_en = 'SF Pro Text'
        elif system == 'Windows':
            self.font_family = 'Yu Gothic UI'
            self.font_family_en = 'Yu Gothic UI'
        else:  # Linux等
            self.font_family = 'Noto Sans CJK JP'
            self.font_family_en = 'Noto Sans'

    def setup_styles(self):
        """カスタムスタイルを設定"""
        style = ttk.Style()

        # 全体の背景色
        style.configure('TFrame', background=self.COLORS['bg_main'])

        # ボタンスタイル（プライマリ）
        style.configure('Primary.TButton',
                       font=(self.font_family, 10, 'bold'),
                       padding=10,
                       background=self.COLORS['primary'],
                       foreground='white')

        style.map('Primary.TButton',
                 background=[('active', self.COLORS['primary_dark'])],
                 foreground=[('active', 'white')])

        # ボタンスタイル（セカンダリ）
        style.configure('Secondary.TButton',
                       font=(self.font_family, 10),
                       padding=8)

        # ボタンスタイル（削除用）
        style.configure('Danger.TButton',
                       font=(self.font_family, 10),
                       padding=8)

        # ボタンスタイル（成功用）
        style.configure('Success.TButton',
                       font=(self.font_family, 10, 'bold'),
                       padding=10)

        # ラベルスタイル
        style.configure('Title.TLabel',
                       font=(self.font_family, 14, 'bold'),
                       foreground=self.COLORS['text_primary'],
                       background=self.COLORS['bg_main'])

        style.configure('Normal.TLabel',
                       font=(self.font_family, 10),
                       foreground=self.COLORS['text_primary'],
                       background=self.COLORS['bg_main'])

        # Treeviewスタイル
        style.configure('Treeview',
                       font=(self.font_family, 9),
                       rowheight=32,
                       background=self.COLORS['bg_card'],
                       fieldbackground=self.COLORS['bg_card'],
                       foreground=self.COLORS['text_primary'],
                       borderwidth=1)

        style.configure('Treeview.Heading',
                       font=(self.font_family, 10, 'bold'),
                       padding=10,
                       background=self.COLORS['primary'],
                       foreground='white',
                       relief='flat')

        style.map('Treeview',
                 background=[('selected', self.COLORS['selected'])],
                 foreground=[('selected', self.COLORS['text_primary'])])

        style.map('Treeview.Heading',
                 background=[('active', self.COLORS['primary_dark'])],
                 foreground=[('active', 'white')])

    def create_widgets(self):
        """UI要素を作成"""

        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # タイトルフレーム
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))

        ttk.Label(title_frame, text="TikTok 売上管理システム", style='Title.TLabel').pack(side=tk.LEFT)

        # ツールバーフレーム
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))

        # ボタン類（左側）
        button_container = ttk.Frame(toolbar_frame)
        button_container.pack(side=tk.LEFT)

        ttk.Button(button_container, text="➕ 新規追加", command=self.add_record, style='Success.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_container, text="✏️ 編集", command=self.edit_record, style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_container, text="🗑️ 削除", command=self.delete_record, style='Danger.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(button_container, text="🔄 更新", command=self.refresh_data, style='Secondary.TButton').pack(side=tk.LEFT, padx=5)

        # 検索フレーム（右側）
        search_frame = ttk.Frame(toolbar_frame)
        search_frame.pack(side=tk.RIGHT)

        ttk.Label(search_frame, text="🔍 検索:", style='Normal.TLabel').pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30, font=(self.font_family, 10))
        self.search_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="検索", command=self.search_data, style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="クリア", command=self.clear_search, style='Secondary.TButton').pack(side=tk.LEFT, padx=5)

        # データ表示用のTreeviewフレーム
        tree_frame = ttk.Frame(main_frame)
        tree_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Treeviewの作成
        columns = [
            "日付", "曜日", "時間帯", "配信時間(分)", "最大同接", "視聴者数合計",
            "いいね数", "コメント数", "獲得フォロワー数", "ギフトコイン数",
            "推定報酬額(USD)", "サブスク売上(人数)", "合計売上(円)"
        ]

        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=25)

        # 交互行のタグを設定
        self.tree.tag_configure('oddrow', background='#F8F9FA')
        self.tree.tag_configure('evenrow', background='#FFFFFF')

        # カラム設定
        column_widths = {
            "日付": 100, "曜日": 50, "時間帯": 80, "配信時間(分)": 100,
            "最大同接": 80, "視聴者数合計": 100, "いいね数": 80,
            "コメント数": 80, "獲得フォロワー数": 120, "ギフトコイン数": 100,
            "推定報酬額(USD)": 120, "サブスク売上(人数)": 130, "合計売上(円)": 100
        }

        for col in columns:
            self.tree.heading(col, text=col)
            width = column_widths.get(col, 100)
            self.tree.column(col, width=width, anchor='center')

        # スクロールバー
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        # グリッド配置
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        hsb.grid(row=1, column=0, sticky=(tk.W, tk.E))

        # リサイズ設定
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        # ダブルクリックで編集
        self.tree.bind('<Double-1>', lambda e: self.edit_record())

    def show_connection_dialog(self):
        """接続ダイアログを表示"""
        dialog = tk.Toplevel(self.root)
        dialog.title("📊 Google Sheets 接続設定")
        dialog.geometry("550x350")
        dialog.configure(bg=self.COLORS['bg_main'])
        dialog.transient(self.root)
        dialog.grab_set()

        # メインフレーム
        main_frame = ttk.Frame(dialog, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # タイトル
        ttk.Label(main_frame, text="Google Sheets 接続", style='Title.TLabel').grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # 認証ファイルパス
        ttk.Label(main_frame, text="📁 認証ファイルパス:", style='Normal.TLabel').grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        creds_var = tk.StringVar(value="credentials.json")
        ttk.Entry(main_frame, textvariable=creds_var, width=40, font=(self.font_family, 10)).grid(row=1, column=1, padx=10, pady=10)

        # Spreadsheet ID
        ttk.Label(main_frame, text="📋 Spreadsheet ID:", style='Normal.TLabel').grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        sheet_id_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=sheet_id_var, width=40, font=(self.font_family, 10)).grid(row=2, column=1, padx=10, pady=10)

        # シート選択（初期は非表示）
        sheet_label = ttk.Label(main_frame, text="📄 シート名:", style='Normal.TLabel')
        sheet_var = tk.StringVar()
        sheet_combo = ttk.Combobox(main_frame, textvariable=sheet_var, width=38, state='disabled', font=(self.font_family, 10))

        def connect():
            creds_path = creds_var.get()
            sheet_id = sheet_id_var.get()

            if not os.path.exists(creds_path):
                messagebox.showerror("エラー", f"認証ファイルが見つかりません: {creds_path}")
                return

            if not sheet_id:
                messagebox.showerror("エラー", "Spreadsheet IDを入力してください")
                return

            # 接続を試みる
            self.sheets_manager = SheetsManager(creds_path, sheet_id)
            if self.sheets_manager.connect():
                # シート一覧を取得
                worksheets = self.sheets_manager.get_worksheets()
                if worksheets:
                    # シート選択UIを表示
                    sheet_label.grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
                    sheet_combo['values'] = worksheets
                    sheet_combo['state'] = 'readonly'
                    sheet_combo.grid(row=3, column=1, padx=10, pady=10)
                    sheet_combo.current(0)
                    messagebox.showinfo("✅ 成功", "Google Sheetsに接続しました。\nシートを選択してください。")
                else:
                    messagebox.showerror("❌ エラー", "シートが見つかりませんでした")
            else:
                messagebox.showerror("❌ エラー", "接続に失敗しました")

        def select_sheet():
            selected_sheet = sheet_var.get()
            if not selected_sheet:
                messagebox.showwarning("⚠️ 警告", "シートを選択してください")
                return

            if self.sheets_manager.select_sheet(selected_sheet):
                messagebox.showinfo("✅ 成功", f"シート '{selected_sheet}' を選択しました")
                dialog.destroy()
                self.refresh_data()
            else:
                messagebox.showerror("❌ エラー", "シートの選択に失敗しました")

        # ボタンフレーム
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="🔗 接続", command=connect, style='Primary.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="✔️ シート選択", command=select_sheet, style='Success.TButton').pack(side=tk.LEFT, padx=10)

    def refresh_data(self):
        """データを再読み込み"""
        if not self.sheets_manager:
            messagebox.showerror("エラー", "Google Sheetsに接続されていません")
            return

        self.current_data = self.sheets_manager.get_all_data()
        self.display_data(self.current_data)

    def display_data(self, data):
        """データを表示"""
        # 既存データをクリア
        for item in self.tree.get_children():
            self.tree.delete(item)

        # データを追加
        for idx, record in enumerate(data):
            values = [
                record.get("日付", ""),
                record.get("曜日", ""),
                record.get("時間帯", ""),
                record.get("配信時間(分)", ""),
                record.get("最大同接", ""),
                record.get("視聴者数合計", ""),
                record.get("いいね数", ""),
                record.get("コメント数", ""),
                record.get("獲得フォロワー数", ""),
                record.get("ギフトコイン数", ""),
                record.get("推定報酬額(USD)", ""),
                record.get("サブスク売上(人数)", ""),
                record.get("合計売上(円)", "")
            ]
            # 交互行の色とrow_indexタグを設定
            row_tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.tree.insert('', tk.END, values=values, tags=(record.get("_row_index", ""), row_tag))

    def add_record(self):
        """新規レコード追加"""
        if not self.sheets_manager:
            messagebox.showerror("エラー", "Google Sheetsに接続されていません")
            return

        # 入力ダイアログを表示
        record = self.show_edit_dialog()
        if record:
            if self.sheets_manager.add_data(record):
                messagebox.showinfo("成功", "データを追加しました")
                self.refresh_data()
            else:
                messagebox.showerror("エラー", "データの追加に失敗しました")

    def edit_record(self):
        """選択レコードを編集"""
        if not self.sheets_manager:
            messagebox.showerror("エラー", "Google Sheetsに接続されていません")
            return

        # 選択されている行を取得
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("警告", "編集するレコードを選択してください")
            return

        item = selection[0]
        values = self.tree.item(item, 'values')
        tags = self.tree.item(item, 'tags')

        # 現在のデータを辞書形式に変換
        current_record = {
            "日付": values[0],
            "曜日": values[1],
            "時間帯": values[2],
            "配信時間(分)": values[3],
            "最大同接": values[4],
            "視聴者数合計": values[5],
            "いいね数": values[6],
            "コメント数": values[7],
            "獲得フォロワー数": values[8],
            "ギフトコイン数": values[9],
            "推定報酬額(USD)": values[10],
            "サブスク売上(人数)": values[11],
            "合計売上(円)": values[12]
        }

        # 編集ダイアログを表示
        updated_record = self.show_edit_dialog(current_record)
        if updated_record:
            row_index = int(tags[0]) if tags and tags[0] else None
            if row_index and self.sheets_manager.update_data(row_index, updated_record):
                messagebox.showinfo("成功", "データを更新しました")
                self.refresh_data()
            else:
                messagebox.showerror("エラー", "データの更新に失敗しました")

    def delete_record(self):
        """選択レコードを削除"""
        if not self.sheets_manager:
            messagebox.showerror("エラー", "Google Sheetsに接続されていません")
            return

        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("警告", "削除するレコードを選択してください")
            return

        # 確認ダイアログ
        result = messagebox.askyesno("確認", "選択したレコードを削除しますか?")
        if result:
            item = selection[0]
            tags = self.tree.item(item, 'tags')
            row_index = int(tags[0]) if tags and tags[0] else None

            if row_index and self.sheets_manager.delete_data(row_index):
                messagebox.showinfo("成功", "データを削除しました")
                self.refresh_data()
            else:
                messagebox.showerror("エラー", "データの削除に失敗しました")

    def search_data(self):
        """データを検索"""
        if not self.sheets_manager:
            messagebox.showerror("エラー", "Google Sheetsに接続されていません")
            return

        keyword = self.search_var.get()
        if keyword:
            results = self.sheets_manager.search_data(keyword)
            self.display_data(results)
        else:
            self.refresh_data()

    def clear_search(self):
        """検索をクリア"""
        self.search_var.set("")
        self.refresh_data()

    def show_edit_dialog(self, record=None):
        """編集ダイアログを表示"""
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ データ編集" if record else "➕ 新規追加")
        dialog.geometry("600x700")
        dialog.configure(bg=self.COLORS['bg_main'])
        dialog.transient(self.root)
        dialog.grab_set()

        # メインフレーム
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # タイトル
        ttk.Label(main_frame, text="データ編集" if record else "新規データ追加", style='Title.TLabel').grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # 入力フィールド
        fields = {}
        row = 1

        # 日付
        ttk.Label(main_frame, text="📅 日付 (YYYY-MM-DD):", style='Normal.TLabel').grid(row=row, column=0, padx=10, pady=8, sticky=tk.W)
        fields["日付"] = tk.StringVar(value=record.get("日付", "") if record else datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(main_frame, textvariable=fields["日付"], width=35, font=(self.font_family, 10)).grid(row=row, column=1, padx=10, pady=8)
        row += 1

        # 曜日（自動計算）
        ttk.Label(main_frame, text="📆 曜日 (自動計算):", style='Normal.TLabel').grid(row=row, column=0, padx=10, pady=8, sticky=tk.W)
        fields["曜日"] = tk.StringVar(value=record.get("曜日", "") if record else "")
        ttk.Label(main_frame, textvariable=fields["曜日"], font=(self.font_family, 10, 'bold')).grid(row=row, column=1, padx=10, pady=8, sticky=tk.W)
        row += 1

        # 時間帯
        ttk.Label(main_frame, text="🕐 時間帯:", style='Normal.TLabel').grid(row=row, column=0, padx=10, pady=8, sticky=tk.W)
        fields["時間帯"] = tk.StringVar(value=record.get("時間帯", "") if record else "")
        time_combo = ttk.Combobox(main_frame, textvariable=fields["時間帯"], values=["朝", "昼", "夕方", "夜"], width=33, font=(self.font_family, 10))
        time_combo.grid(row=row, column=1, padx=10, pady=8)
        row += 1

        # 数値入力フィールド
        numeric_fields = [
            ("⏱️ 配信時間(分)", "配信時間(分)"),
            ("👥 最大同接", "最大同接"),
            ("👁️ 視聴者数合計", "視聴者数合計"),
            ("❤️ いいね数", "いいね数"),
            ("💬 コメント数", "コメント数"),
            ("➕ 獲得フォロワー数", "獲得フォロワー数"),
            ("🎁 ギフトコイン数", "ギフトコイン数"),
            ("💵 推定報酬額(USD)", "推定報酬額(USD)"),
            ("📺 サブスク売上(人数)", "サブスク売上(人数)"),
            ("💰 合計売上(円)", "合計売上(円)")
        ]

        for display_name, field_name in numeric_fields:
            ttk.Label(main_frame, text=f"{display_name}:", style='Normal.TLabel').grid(row=row, column=0, padx=10, pady=8, sticky=tk.W)
            fields[field_name] = tk.StringVar(value=record.get(field_name, "") if record else "")
            ttk.Entry(main_frame, textvariable=fields[field_name], width=35, font=(self.font_family, 10)).grid(row=row, column=1, padx=10, pady=8)
            row += 1

        # 日付変更時に曜日を自動更新
        def update_weekday(*args):
            date_str = fields["日付"].get()
            weekday = get_weekday_japanese(date_str)
            fields["曜日"].set(weekday)

        fields["日付"].trace('w', update_weekday)
        update_weekday()  # 初期値を設定

        # 保存用の変数
        result_data = {}

        def save():
            # データを収集
            for field_name, var in fields.items():
                result_data[field_name] = var.get()
            dialog.destroy()

        def cancel():
            dialog.destroy()

        # ボタン
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        ttk.Button(button_frame, text="💾 保存", command=save, style='Success.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="❌ キャンセル", command=cancel, style='Secondary.TButton').pack(side=tk.LEFT, padx=10)

        # ダイアログが閉じられるまで待つ
        self.root.wait_window(dialog)

        return result_data if result_data else None


def main():
    """メイン関数"""
    root = ThemedTk(theme="arc")  # モダンなテーマを適用
    app = TikTokSalesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
