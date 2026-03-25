"""
Simple PDF Tool - Merge / Extract Pages / Split Pages
CustomTkinter + pypdf | Zero-flicker theme & language switching
"""

import os
import sys
import subprocess
import webbrowser
import customtkinter as ctk
from tkinter import filedialog, messagebox
from pypdf import PdfReader, PdfWriter

if getattr(sys, "frozen", False):
    APP_DIR = sys._MEIPASS
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Font — per-language readable fonts
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
_FONT = {
    "EN": "Segoe UI",
    "KO": "Malgun Gothic",
    "JA": "Meiryo UI",
}
_FALLBACK = "Segoe UI"

def _f(lang, size, weight=""):
    """Return font tuple for current language."""
    face = _FONT.get(lang, _FALLBACK)
    return (face, size, weight) if weight else (face, size)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Theme — (light, dark) tuples for auto-switch
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
_T = {
    "bg":           ("#eef0f4", "#181825"),
    "card":         ("#ffffff", "#1e1e2e"),
    "card_alt":     ("#f2f3f7", "#252540"),
    "accent":       ("#4a6fa5", "#5b7fc5"),
    "primary":      ("#c0334e", "#e94560"),
    "primary_hov":  ("#a82a42", "#d63a53"),
    "text":         ("#1a1a2e", "#e8e8ec"),
    "text_dim":     ("#5a5a6e", "#909098"),
    "success":      ("#1a8a3a", "#40c463"),
    "item_bg":      ("#f0f0f5", "#252540"),
    "item_sel":     ("#d0ddf0", "#3b5998"),
    "guide_bg":     ("#e4e8f0", "#14142a"),
    "guide_bd":     ("#c0c8d8", "#2a2a4a"),
    "status_bg":    ("#e4e8f0", "#14142a"),
    "status_work":  ("#fff8d0", "#2a3000"),
    "status_done":  ("#d0f0d8", "#0a2e1a"),
    "entry_bg":     ("#ffffff", "#252540"),
    "entry_bd":     ("#b0b8c8", "#3b5998"),
    "seg_bg":       ("#dcdce5", "#1e1e2e"),
    "seg_sel":      ("#c0334e", "#e94560"),
    "seg_unsel":    ("#c8c8d5", "#2a2a4a"),
    "btn2":         ("#e2e2ea", "#1e1e2e"),
    "btn2_hov":     ("#d0d0da", "#2a2a4a"),
    "outline":      ("#c0334e", "#e94560"),
    "del_hov":      ("#c0334e", "#e94560"),
}

def ct(k):
    """Color tuple (light, dark) — CTk auto-selects by appearance mode."""
    return _T[k]

# Single-mode color (for dynamic status updates)
def cm(k, mode):
    return _T[k][0] if mode == "light" else _T[k][1]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# i18n
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LANGS = ["EN", "KO", "JA"]

I = {
    "app_title":    {"EN": "Simple PDF Tool",  "KO": "심플 PDF 툴",      "JA": "シンプルPDFツール"},
    "app_sub":      {"EN": "Merge · Extract · Split",
                     "KO": "합치기 · 추출 · 분리",   "JA": "結合 · 抽出 · 分割"},
    "tab_merge":    {"EN": "  Merge  ",        "KO": "  합치기  ",        "JA": "  結合  "},
    "tab_extract":  {"EN": "  Extract  ",      "KO": "  추출  ",          "JA": "  抽出  "},
    "tab_split":    {"EN": "  Split  ",        "KO": "  분리  ",          "JA": "  分割  "},
    "ready":        {"EN": "Ready",            "KO": "준비",              "JA": "準備完了"},
    # Merge
    "mg_title":     {"EN": "How it works",     "KO": "사용 방법",         "JA": "使い方"},
    "mg_body": {
        "EN": "1. Click '+ Add Files' to select PDFs.\n"
              "2. Click a row to select it, then ▲ ▼ to reorder.\n"
              "3. Click 'Merge' — output saved next to the first file.",
        "KO": "1. '+ 파일 추가'로 PDF를 선택합니다.\n"
              "2. 항목을 클릭 선택 후 ▲ ▼로 순서를 변경합니다.\n"
              "3. '합치기 실행' → 첫 번째 파일 폴더에 저장됩니다.",
        "JA": "1. 「+ ファイル追加」でPDFを選択。\n"
              "2. 行をクリックして選択、▲ ▼ で並び替え。\n"
              "3. 「結合実行」→ 最初のファイルと同じフォルダに保存。",
    },
    "add_files":    {"EN": "+ Add Files",      "KO": "+ 파일 추가",       "JA": "+ ファイル追加"},
    "clear_all":    {"EN": "Clear All",        "KO": "전체 삭제",         "JA": "全削除"},
    "n_files":      {"EN": "{n} files",        "KO": "{n}개 파일",        "JA": "{n}ファイル"},
    "mg_empty":     {"EN": "Add PDF files to merge",
                     "KO": "합칠 PDF 파일을 추가하세요",
                     "JA": "結合するPDFを追加してください"},
    "mg_run":       {"EN": "Merge",            "KO": "합치기 실행",       "JA": "結合実行"},
    "mg_warn":      {"EN": "Add at least 2 PDFs.", "KO": "2개 이상 추가하세요.", "JA": "2つ以上追加してください。"},
    "merging":      {"EN": "Merging...",       "KO": "합치는 중...",       "JA": "結合中..."},
    "mg_done":      {"EN": "Done — {p}p from {f} files",
                     "KO": "완료 — {f}개 파일, {p}페이지",
                     "JA": "完了 — {f}ファイル、{p}ページ"},
    "saved":        {"EN": "Saved:\n{path}",   "KO": "저장됨:\n{path}",   "JA": "保存先:\n{path}"},
    "added_n":      {"EN": "{n} file(s) added","KO": "{n}개 추가됨",      "JA": "{n}件追加"},
    "removed":      {"EN": "'{name}' removed", "KO": "'{name}' 제거됨",   "JA": "「{name}」削除"},
    "cleared":      {"EN": "List cleared",     "KO": "목록 초기화",       "JA": "リストクリア"},
    "sel_to_move":  {"EN": "Click a row first, then ▲ ▼",
                     "KO": "먼저 항목을 클릭하세요",    "JA": "先に行をクリックしてください"},
    # Extract
    "ex_title":     {"EN": "How it works",     "KO": "사용 방법",         "JA": "使い方"},
    "ex_body": {
        "EN": "1. Select a PDF.\n"
              "2. Enter pages: comma-separated (1,3,5), ranges (5-8), or mixed.\n"
              "3. Extracted in EXACT order you type. Duplicates allowed.\n"
              "   e.g. '3,1,5,1' → pages 3,1,5,1.\n"
              "Output saved next to the original.",
        "KO": "1. PDF를 선택합니다.\n"
              "2. 페이지 입력: 콤마(1,3,5), 범위(5-8), 혼합 가능.\n"
              "3. 입력 순서 그대로 추출. 중복 허용.\n"
              "   예) '3,1,5,1' → 3,1,5,1 순서로 추출.\n"
              "원본과 같은 폴더에 저장됩니다.",
        "JA": "1. PDFを選択。\n"
              "2. ページ入力: カンマ(1,3,5)、範囲(5-8)、組合せ可。\n"
              "3. 入力順のまま抽出。重複可。\n"
              "   例）'3,1,5,1' → 3,1,5,1の順。\n"
              "元ファイルと同じフォルダに保存。",
    },
    "sel_pdf":      {"EN": "Select PDF",       "KO": "PDF 선택",          "JA": "PDF選択"},
    "no_file":      {"EN": "No file selected", "KO": "파일 없음",         "JA": "ファイル未選択"},
    "pg_label":     {"EN": "Pages to extract", "KO": "추출할 페이지",     "JA": "抽出するページ"},
    "pg_hint":      {"EN": "Order & duplicates preserved.",
                     "KO": "입력 순서 유지, 중복 허용.",  "JA": "入力順維持、重複可。"},
    "pg_ph":        {"EN": "e.g. 1, 3, 5-8, 3","KO": "예: 1, 3, 5-8, 3", "JA": "例: 1, 3, 5-8, 3"},
    "ex_run":       {"EN": "Extract",          "KO": "추출 실행",         "JA": "抽出実行"},
    "w_sel_pdf":    {"EN": "Select a PDF first.","KO": "PDF를 선택하세요.","JA": "PDFを選択してください。"},
    "w_enter_pg":   {"EN": "Enter page numbers.","KO": "페이지를 입력하세요.","JA": "ページを入力してください。"},
    "e_pg_fmt":     {"EN": "Invalid page format.","KO": "형식이 올바르지 않습니다.","JA": "形式が正しくありません。"},
    "w_no_pg":      {"EN": "No valid pages.",  "KO": "유효한 페이지 없음.","JA": "有効なページなし。"},
    "extracting":   {"EN": "Extracting...",    "KO": "추출 중...",         "JA": "抽出中..."},
    "ex_done":      {"EN": "Done — {n} pages extracted",
                     "KO": "완료 — {n}페이지 추출",     "JA": "完了 — {n}ページ抽出"},
    "loaded":       {"EN": "'{name}' — {n}p",  "KO": "'{name}' — {n}p",   "JA": "「{name}」— {n}p"},
    # Split
    "sp_title":     {"EN": "How it works",     "KO": "사용 방법",         "JA": "使い方"},
    "sp_body": {
        "EN": "1. Select a PDF.\n"
              "2. Click 'Split' — each page becomes a separate PDF.\n"
              "Files: original_page1.pdf, _page2.pdf, ...\n"
              "All saved in the same folder.",
        "KO": "1. PDF를 선택합니다.\n"
              "2. '분리 실행' → 각 페이지가 개별 PDF로 저장됩니다.\n"
              "파일명: 원본_page1.pdf, _page2.pdf, ...\n"
              "원본과 같은 폴더에 저장됩니다.",
        "JA": "1. PDFを選択。\n"
              "2. 「分割実行」→ 各ページが個別PDFに。\n"
              "ファイル名: 元名_page1.pdf, _page2.pdf, ...\n"
              "同じフォルダに保存。",
    },
    "sp_run":       {"EN": "Split",            "KO": "분리 실행",         "JA": "分割実行"},
    "sp_pv_empty":  {"EN": "Select a file to preview.",
                     "KO": "파일 선택 시 미리보기 표시",  "JA": "ファイル選択でプレビュー表示"},
    "sp_pv_label":  {"EN": "Output preview",   "KO": "결과 미리보기",     "JA": "出力プレビュー"},
    "sp_pv": {
        "EN": "{n} files:\n  {b}_page1.pdf … {b}_page{n}.pdf",
        "KO": "{n}개 파일:\n  {b}_page1.pdf … {b}_page{n}.pdf",
        "JA": "{n}ファイル:\n  {b}_page1.pdf … {b}_page{n}.pdf",
    },
    "splitting":    {"EN": "Splitting… {i}/{n}","KO": "분리 중… {i}/{n}",  "JA": "分割中… {i}/{n}"},
    "sp_done":      {"EN": "Done — {n} files", "KO": "완료 — {n}개 파일", "JA": "完了 — {n}ファイル"},
    "n_created":    {"EN": "{n} files created:\n{d}",
                     "KO": "{n}개 파일 생성:\n{d}",      "JA": "{n}ファイル作成:\n{d}"},
    # Shared
    "open_dir":     {"EN": "Open Folder",      "KO": "폴더 열기",         "JA": "フォルダを開く"},
    "about_app":    {"EN": "About",            "KO": "앱 설명",           "JA": "アプリ説明"},
    "more_tools":   {"EN": "More Tools →",     "KO": "더 많은 도구 →",    "JA": "他のツール →"},
    "no_output":    {"EN": "Run first.",       "KO": "먼저 실행하세요.",   "JA": "先に実行してください。"},
    "done":         {"EN": "Done",             "KO": "완료",              "JA": "完了"},
    "notice":       {"EN": "Notice",           "KO": "알림",              "JA": "通知"},
    "error":        {"EN": "Error",            "KO": "오류",              "JA": "エラー"},
}

def t(k, lang, **kw):
    s = I.get(k, {}).get(lang, I.get(k, {}).get("EN", k))
    return s.format(**kw) if kw else s


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# App
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SimplePDFTool(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.lang = "EN"
        self.mode = "dark"
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Simple PDF Tool")
        self.geometry("720x660")
        self.minsize(620, 560)
        self.configure(fg_color=ct("bg"))

        # Icon
        icon = os.path.join(APP_DIR, "icon.png")
        if os.path.exists(icon):
            from tkinter import PhotoImage
            self._icon = PhotoImage(file=icon)
            self.iconphoto(True, self._icon)

        # State
        self.merge_files: list[str] = []
        self.merge_items = []
        self.extract_file = ""
        self.split_file = ""
        self._out_dirs: dict[str, str] = {}
        self._status_frames: dict[str, ctk.CTkFrame] = {}
        self._status_labels: dict[str, ctk.CTkLabel] = {}
        self._tab_keys = ["tab_merge", "tab_extract", "tab_split"]
        self._cur_tab = "tab_merge"

        # Build UI once — never destroyed
        self._build_header()
        self._build_tab_bar()
        self._build_merge()
        self._build_extract()
        self._build_split()
        self._show_tab("tab_merge")

    # ── Header ──────────────────────────
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color=ct("card"), height=50, corner_radius=0)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        self._hdr_title = ctk.CTkLabel(hdr, text=t("app_title", self.lang),
                                        font=_f(self.lang, 21, "bold"),
                                        text_color=ct("primary"))
        self._hdr_title.pack(side="left", padx=20)
        self._hdr_sub = ctk.CTkLabel(hdr, text=t("app_sub", self.lang),
                                      font=_f(self.lang, 13),
                                      text_color=ct("text_dim"))
        self._hdr_sub.pack(side="left", padx=5)

        ctl = ctk.CTkFrame(hdr, fg_color="transparent")
        ctl.pack(side="right", padx=15)

        # Lang buttons
        self._lang_btns: dict[str, ctk.CTkButton] = {}
        for lc in LANGS:
            b = ctk.CTkButton(ctl, text=lc, width=36, height=28,
                               font=(_FALLBACK, 11, "bold"), corner_radius=6,
                               fg_color=ct("primary") if lc == self.lang else "transparent",
                               hover_color=ct("accent"), text_color=ct("text"),
                               border_width=1, border_color=ct("accent"),
                               command=lambda c=lc: self._switch_lang(c))
            b.pack(side="left", padx=2)
            self._lang_btns[lc] = b

        # Theme toggle
        lbl = "Light" if self.mode == "dark" else "Dark"
        self._theme_btn = ctk.CTkButton(
            ctl, text=lbl, width=56, height=28,
            font=(_FALLBACK, 11, "bold"), corner_radius=6,
            fg_color=ct("card_alt"), hover_color=ct("accent"),
            text_color=ct("text"), border_width=1, border_color=ct("accent"),
            command=self._toggle_theme)
        self._theme_btn.pack(side="left", padx=(8, 0))

    # ── Tab bar ─────────────────────────
    def _build_tab_bar(self):
        vals = [t(k, self.lang) for k in self._tab_keys]
        self._tab_bar = ctk.CTkSegmentedButton(
            self, values=vals, command=self._on_tab_click,
            font=_f(self.lang, 14, "bold"), height=36, corner_radius=8,
            fg_color=ct("seg_bg"), selected_color=ct("seg_sel"),
            selected_hover_color=ct("primary_hov"),
            unselected_color=ct("seg_unsel"),
            unselected_hover_color=ct("btn2_hov"),
            text_color=ct("text"))
        self._tab_bar.pack(fill="x", padx=15, pady=(10, 0))
        self._tab_bar.set(vals[0])

        self._tab_container = ctk.CTkFrame(self, fg_color=ct("bg"))
        self._tab_container.pack(fill="both", expand=True, padx=15, pady=(8, 10))
        self._tab_frames: dict[str, ctk.CTkFrame] = {}

    def _on_tab_click(self, value):
        for k in self._tab_keys:
            if t(k, self.lang) == value:
                self._show_tab(k)
                return

    def _show_tab(self, key):
        for k, f in self._tab_frames.items():
            if k == key:
                f.pack(fill="both", expand=True)
            else:
                f.pack_forget()
        self._cur_tab = key

    # ── Shared bottom bar builder ───────
    def _build_bottom(self, parent, tab_key, run_key, run_cmd):
        m = self.mode
        bot = ctk.CTkFrame(parent, fg_color="transparent")
        bot.pack(fill="x", side="bottom")

        row = ctk.CTkFrame(bot, fg_color="transparent")
        row.pack(fill="x", pady=(0, 6))

        run_btn = ctk.CTkButton(row, text=t(run_key, self.lang), width=160, height=40,
                                 fg_color=ct("primary"), hover_color=ct("primary_hov"),
                                 font=_f(self.lang, 15, "bold"), command=run_cmd)
        run_btn.pack(side="left")

        open_btn = ctk.CTkButton(row, text=t("open_dir", self.lang), width=120, height=40,
                                  fg_color=ct("btn2"), hover_color=ct("btn2_hov"),
                                  text_color=ct("text"), font=_f(self.lang, 13),
                                  command=lambda: self._open_folder(tab_key))
        open_btn.pack(side="left", padx=(8, 0))

        more_btn = ctk.CTkButton(row, text=t("more_tools", self.lang), width=130, height=40,
                                  fg_color="transparent", hover_color=ct("btn2_hov"),
                                  text_color=ct("accent"), font=_f(self.lang, 12),
                                  border_width=1, border_color=ct("accent"),
                                  command=lambda: webbrowser.open("https://apps.txid.uk/"))
        more_btn.pack(side="right")

        about_btn = ctk.CTkButton(row, text=t("about_app", self.lang), width=100, height=40,
                                   fg_color="transparent", hover_color=ct("btn2_hov"),
                                   text_color=ct("accent"), font=_f(self.lang, 12),
                                   border_width=1, border_color=ct("accent"),
                                   command=self._open_about)
        about_btn.pack(side="right", padx=(0, 8))

        sf = ctk.CTkFrame(bot, fg_color=ct("status_bg"), corner_radius=8, height=34)
        sf.pack(fill="x")
        sf.pack_propagate(False)
        sl = ctk.CTkLabel(sf, text=t("ready", self.lang), font=_f(self.lang, 12, "bold"),
                           text_color=ct("text_dim"), anchor="w")
        sl.pack(fill="x", padx=12, pady=5)

        self._status_frames[tab_key] = sf
        self._status_labels[tab_key] = sl

        # Store button refs for language update
        if not hasattr(self, "_bot_widgets"):
            self._bot_widgets = {}
        self._bot_widgets[tab_key] = (run_btn, open_btn, about_btn, more_btn, run_key)

    def _open_about(self):
        lang_path = {"EN": "en", "KO": "ko", "JA": "ja"}.get(self.lang, "en")
        webbrowser.open(f"https://apps.txid.uk/{lang_path}/simple-pdf-tool/")

    def _set_status(self, text, tab_key, color=None, bg=None):
        m = self.mode
        if tab_key in self._status_labels:
            self._status_labels[tab_key].configure(
                text=text, text_color=color or ct("text_dim"))
            if bg:
                self._status_frames[tab_key].configure(fg_color=bg)
            else:
                self._status_frames[tab_key].configure(fg_color=ct("status_bg"))
        self.update_idletasks()

    def _open_folder(self, tab_key):
        d = self._out_dirs.get(tab_key)
        if not d or not os.path.isdir(d):
            messagebox.showinfo(t("notice", self.lang), t("no_output", self.lang))
            return
        if sys.platform == "win32":
            os.startfile(d)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", d])
        else:
            subprocess.Popen(["xdg-open", d])

    # ── Theme toggle (zero flicker) ────
    def _toggle_theme(self):
        self.mode = "light" if self.mode == "dark" else "dark"
        ctk.set_appearance_mode(self.mode)
        self._theme_btn.configure(text="Light" if self.mode == "dark" else "Dark")
        # Reset dynamic status colors to default
        for k in self._status_frames:
            self._status_frames[k].configure(fg_color=ct("status_bg"))
            self._status_labels[k].configure(text=t("ready", self.lang),
                                              text_color=ct("text_dim"))

    # ── Language switch (zero flicker) ──
    def _switch_lang(self, new_lang):
        if new_lang == self.lang:
            return
        self.lang = new_lang
        L = self.lang

        # Lang button highlights
        for lc, b in self._lang_btns.items():
            b.configure(fg_color=ct("primary") if lc == L else "transparent")

        # Header (text + font)
        self._hdr_title.configure(text=t("app_title", L), font=_f(L, 21, "bold"))
        self._hdr_sub.configure(text=t("app_sub", L), font=_f(L, 13))

        # Tab bar
        vals = [t(k, L) for k in self._tab_keys]
        self._tab_bar.configure(values=vals, font=_f(L, 14, "bold"))
        self._tab_bar.set(t(self._cur_tab, L))

        # Guide cards
        self._mg_guide.set_text(t("mg_title", L), t("mg_body", L))
        self._ex_guide.set_text(t("ex_title", L), t("ex_body", L))
        self._sp_guide.set_text(t("sp_title", L), t("sp_body", L))

        # Merge tab
        self._mg_add_btn.configure(text=t("add_files", L), font=_f(L, 14, "bold"))
        self._mg_clr_btn.configure(text=t("clear_all", L))
        self._mg_count.configure(text=t("n_files", L, n=len(self.merge_files)))
        if not self.merge_files:
            self._mg_empty.configure(text=t("mg_empty", L))

        # Extract tab
        self._ex_sel_btn.configure(text=t("sel_pdf", L))
        if not self.extract_file:
            self._ex_file_lbl.configure(text=t("no_file", L))
        self._ex_pg_lbl.configure(text=t("pg_label", L))
        self._ex_pg_hint.configure(text=t("pg_hint", L))
        self._ex_entry.configure(placeholder_text=t("pg_ph", L))

        # Split tab
        self._sp_sel_btn.configure(text=t("sel_pdf", L))
        if not self.split_file:
            self._sp_file_lbl.configure(text=t("no_file", L))
        self._sp_pv_title.configure(text=t("sp_pv_label", L))
        if not self.split_file:
            self._sp_pv_body.configure(text=t("sp_pv_empty", L))
        else:
            n = self._sp_page_count
            b = os.path.splitext(os.path.basename(self.split_file))[0]
            self._sp_pv_body.configure(text=t("sp_pv", L, n=n, b=b))

        # Bottom bars (text + font)
        for tk, (run_b, open_b, about_b, more_b, run_k) in self._bot_widgets.items():
            run_b.configure(text=t(run_k, L), font=_f(L, 15, "bold"))
            open_b.configure(text=t("open_dir", L), font=_f(L, 13))
            about_b.configure(text=t("about_app", L), font=_f(L, 12))
            more_b.configure(text=t("more_tools", L), font=_f(L, 12))

        # Status bars
        for k in self._status_labels:
            self._status_labels[k].configure(text=t("ready", L))
            self._status_frames[k].configure(fg_color=ct("status_bg"))

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. Merge
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def _build_merge(self):
        f = ctk.CTkFrame(self._tab_container, fg_color=ct("bg"))
        self._tab_frames["tab_merge"] = f

        self._mg_guide = self._make_guide(f, "mg_title", "mg_body")
        self._mg_guide.pack(fill="x", pady=(0, 8))

        bar = ctk.CTkFrame(f, fg_color="transparent")
        bar.pack(fill="x", pady=(0, 8))
        self._mg_add_btn = ctk.CTkButton(
            bar, text=t("add_files", self.lang), width=120, height=32,
            fg_color=ct("accent"), hover_color=ct("primary"),
            font=_f(self.lang, 14, "bold"), command=self._merge_add)
        self._mg_add_btn.pack(side="left", padx=(0, 6))
        ctk.CTkButton(bar, text="▲", width=36, height=32, fg_color=ct("btn2"),
                       hover_color=ct("btn2_hov"), text_color=ct("text"),
                       command=lambda: self._merge_move(-1)).pack(side="left", padx=2)
        ctk.CTkButton(bar, text="▼", width=36, height=32, fg_color=ct("btn2"),
                       hover_color=ct("btn2_hov"), text_color=ct("text"),
                       command=lambda: self._merge_move(1)).pack(side="left", padx=2)
        self._mg_clr_btn = ctk.CTkButton(
            bar, text=t("clear_all", self.lang), width=80, height=32,
            fg_color="transparent", hover_color=ct("primary"),
            border_width=1, border_color=ct("outline"), text_color=ct("outline"),
            command=self._merge_clear)
        self._mg_clr_btn.pack(side="right")
        self._mg_count = ctk.CTkLabel(bar, text=t("n_files", self.lang, n=0),
                                       font=_f(self.lang, 13), text_color=ct("text_dim"))
        self._mg_count.pack(side="right", padx=10)

        self._mg_scroll = ctk.CTkScrollableFrame(f, fg_color=ct("card"), corner_radius=10)
        self._mg_scroll.pack(fill="both", expand=True, pady=(0, 8))
        self._mg_empty = ctk.CTkLabel(self._mg_scroll, text=t("mg_empty", self.lang),
                                       font=_f(self.lang, 13), text_color=ct("text_dim"))
        self._mg_empty.pack(pady=40)

        self._build_bottom(f, "merge", "mg_run", self._merge_run)

    def _merge_refresh(self):
        for it in self.merge_items:
            it.destroy()
        self.merge_items.clear()
        if not self.merge_files:
            self._mg_empty.configure(text=t("mg_empty", self.lang))
            self._mg_empty.pack(pady=40)
        else:
            self._mg_empty.pack_forget()
            for i, p in enumerate(self.merge_files):
                it = _FileItem(self._mg_scroll, os.path.basename(p), p, i,
                               on_remove=self._merge_remove_at)
                it.pack(fill="x", padx=5, pady=2)
                self.merge_items.append(it)
        self._mg_count.configure(text=t("n_files", self.lang, n=len(self.merge_files)))

    def _merge_add(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        n = 0
        for fp in files:
            if fp not in self.merge_files:
                self.merge_files.append(fp)
                n += 1
        if n:
            self._merge_refresh()
            self._set_status(t("added_n", self.lang, n=n), "merge")

    def _merge_remove_at(self, idx):
        if 0 <= idx < len(self.merge_files):
            name = os.path.basename(self.merge_files.pop(idx))
            self._merge_refresh()
            self._set_status(t("removed", self.lang, name=name), "merge")

    def _merge_clear(self):
        self.merge_files.clear()
        self._merge_refresh()
        self._set_status(t("cleared", self.lang), "merge")

    def _merge_move(self, d):
        sel = [it for it in self.merge_items if it.selected]
        if not sel:
            self._set_status(t("sel_to_move", self.lang), "merge",
                             color=ct("primary"))
            return
        idxs = sorted([it.index for it in sel], reverse=(d == 1))
        for i in idxs:
            j = i + d
            if 0 <= j < len(self.merge_files):
                self.merge_files[i], self.merge_files[j] = \
                    self.merge_files[j], self.merge_files[i]
        new_sel = {i + d for i in idxs if 0 <= i + d < len(self.merge_files)}
        self._merge_refresh()
        for it in self.merge_items:
            if it.index in new_sel:
                it.set_selected(True)

    def _merge_run(self):
        if len(self.merge_files) < 2:
            messagebox.showwarning(t("notice", self.lang), t("mg_warn", self.lang))
            return
        self._set_status(t("merging", self.lang), "merge",
                         color=ct("primary"), bg=cm("status_work", self.mode))
        w = PdfWriter()
        tp = 0
        for p in self.merge_files:
            for pg in PdfReader(p).pages:
                w.add_page(pg)
                tp += 1
        d = os.path.dirname(self.merge_files[0])
        out = _unique(os.path.join(d, "merged.pdf"))
        w.write(out)
        self._out_dirs["merge"] = d
        self._set_status(t("mg_done", self.lang, p=tp, f=len(self.merge_files)),
                         "merge", color=cm("success", self.mode),
                         bg=cm("status_done", self.mode))
        messagebox.showinfo(t("done", self.lang), t("saved", self.lang, path=out))

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. Extract
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def _build_extract(self):
        f = ctk.CTkFrame(self._tab_container, fg_color=ct("bg"))
        self._tab_frames["tab_extract"] = f

        self._ex_guide = self._make_guide(f, "ex_title", "ex_body")
        self._ex_guide.pack(fill="x", pady=(0, 10))

        card = ctk.CTkFrame(f, fg_color=ct("card"), corner_radius=10)
        card.pack(fill="x", pady=(0, 10))
        inn = ctk.CTkFrame(card, fg_color="transparent")
        inn.pack(fill="x", padx=15, pady=12)
        self._ex_sel_btn = ctk.CTkButton(inn, text=t("sel_pdf", self.lang),
                                          width=110, height=34,
                                          fg_color=ct("accent"),
                                          hover_color=ct("primary"),
                                          font=_f(self.lang, 14, "bold"),
                                          command=self._extract_pick)
        self._ex_sel_btn.pack(side="left")
        self._ex_file_lbl = ctk.CTkLabel(inn, text=t("no_file", self.lang),
                                          font=_f(self.lang, 13), text_color=ct("text_dim"))
        self._ex_file_lbl.pack(side="left", padx=12)
        self._ex_badge = ctk.CTkLabel(inn, text="", font=_f(self.lang, 13, "bold"),
                                       text_color=ct("primary"))
        self._ex_badge.pack(side="right", padx=5)

        rc = ctk.CTkFrame(f, fg_color=ct("card"), corner_radius=10)
        rc.pack(fill="x", pady=(0, 10))
        ri = ctk.CTkFrame(rc, fg_color="transparent")
        ri.pack(fill="x", padx=15, pady=12)
        self._ex_pg_lbl = ctk.CTkLabel(ri, text=t("pg_label", self.lang),
                                        font=_f(self.lang, 14, "bold"), text_color=ct("text"))
        self._ex_pg_lbl.pack(anchor="w")
        self._ex_pg_hint = ctk.CTkLabel(ri, text=t("pg_hint", self.lang),
                                         font=_f(self.lang, 12), text_color=ct("text_dim"))
        self._ex_pg_hint.pack(anchor="w", pady=(2, 8))
        self._ex_entry = ctk.CTkEntry(ri, height=38,
                                       placeholder_text=t("pg_ph", self.lang),
                                       font=_f(self.lang, 14), fg_color=ct("entry_bg"),
                                       border_color=ct("entry_bd"),
                                       text_color=ct("text"))
        self._ex_entry.pack(fill="x")

        self._build_bottom(f, "extract", "ex_run", self._extract_run)

    def _extract_pick(self):
        fp = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if fp:
            self.extract_file = fp
            n = len(PdfReader(fp).pages)
            self._ex_file_lbl.configure(text=os.path.basename(fp), text_color=ct("text"))
            self._ex_badge.configure(text=f"{n}p")
            self._set_status(t("loaded", self.lang, name=os.path.basename(fp), n=n),
                             "extract")

    def _parse_pages(self, text, mx):
        pages = []
        for part in text.replace(" ", "").split(","):
            if not part:
                continue
            if "-" in part:
                a, b = part.split("-", 1)
                for p in range(int(a), int(b) + 1):
                    if 1 <= p <= mx:
                        pages.append(p - 1)
            else:
                p = int(part)
                if 1 <= p <= mx:
                    pages.append(p - 1)
        return pages

    def _extract_run(self):
        L = self.lang
        if not self.extract_file:
            messagebox.showwarning(t("notice", L), t("w_sel_pdf", L)); return
        raw = self._ex_entry.get().strip()
        if not raw:
            messagebox.showwarning(t("notice", L), t("w_enter_pg", L)); return
        r = PdfReader(self.extract_file)
        try:
            pgs = self._parse_pages(raw, len(r.pages))
        except ValueError:
            messagebox.showerror(t("error", L), t("e_pg_fmt", L)); return
        if not pgs:
            messagebox.showwarning(t("notice", L), t("w_no_pg", L)); return

        self._set_status(t("extracting", L), "extract",
                         color=ct("primary"), bg=cm("status_work", self.mode))
        w = PdfWriter()
        for i in pgs:
            w.add_page(r.pages[i])
        base, ext = os.path.splitext(self.extract_file)
        sfx = raw.replace(",", "_").replace(" ", "")
        out = _unique(f"{base}_p{sfx}{ext}")
        w.write(out)
        self._out_dirs["extract"] = os.path.dirname(self.extract_file)
        self._set_status(t("ex_done", L, n=len(pgs)), "extract",
                         color=cm("success", self.mode),
                         bg=cm("status_done", self.mode))
        messagebox.showinfo(t("done", L), t("saved", L, path=out))

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. Split
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def _build_split(self):
        f = ctk.CTkFrame(self._tab_container, fg_color=ct("bg"))
        self._tab_frames["tab_split"] = f

        self._sp_guide = self._make_guide(f, "sp_title", "sp_body")
        self._sp_guide.pack(fill="x", pady=(0, 10))

        card = ctk.CTkFrame(f, fg_color=ct("card"), corner_radius=10)
        card.pack(fill="x", pady=(0, 10))
        inn = ctk.CTkFrame(card, fg_color="transparent")
        inn.pack(fill="x", padx=15, pady=12)
        self._sp_sel_btn = ctk.CTkButton(inn, text=t("sel_pdf", self.lang),
                                          width=110, height=34,
                                          fg_color=ct("accent"),
                                          hover_color=ct("primary"),
                                          font=_f(self.lang, 14, "bold"),
                                          command=self._split_pick)
        self._sp_sel_btn.pack(side="left")
        self._sp_file_lbl = ctk.CTkLabel(inn, text=t("no_file", self.lang),
                                          font=_f(self.lang, 13), text_color=ct("text_dim"))
        self._sp_file_lbl.pack(side="left", padx=12)
        self._sp_badge = ctk.CTkLabel(inn, text="", font=_f(self.lang, 13, "bold"),
                                       text_color=ct("primary"))
        self._sp_badge.pack(side="right", padx=5)

        pc = ctk.CTkFrame(f, fg_color=ct("card"), corner_radius=10)
        pc.pack(fill="x", pady=(0, 10))
        pi = ctk.CTkFrame(pc, fg_color="transparent")
        pi.pack(fill="x", padx=15, pady=12)
        self._sp_pv_title = ctk.CTkLabel(pi, text=t("sp_pv_label", self.lang),
                                          font=_f(self.lang, 14, "bold"), text_color=ct("text"))
        self._sp_pv_title.pack(anchor="w")
        self._sp_pv_body = ctk.CTkLabel(pi, text=t("sp_pv_empty", self.lang),
                                         font=_f(self.lang, 12), text_color=ct("text_dim"),
                                         justify="left", anchor="w")
        self._sp_pv_body.pack(anchor="w", pady=(6, 0), fill="x")
        self._sp_page_count = 0

        self._build_bottom(f, "split", "sp_run", self._split_run)

    def _split_pick(self):
        fp = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if fp:
            self.split_file = fp
            n = len(PdfReader(fp).pages)
            self._sp_page_count = n
            b = os.path.splitext(os.path.basename(fp))[0]
            self._sp_file_lbl.configure(text=os.path.basename(fp), text_color=ct("text"))
            self._sp_badge.configure(text=f"{n}p")
            self._sp_pv_body.configure(text=t("sp_pv", self.lang, n=n, b=b))
            self._set_status(t("loaded", self.lang, name=os.path.basename(fp), n=n),
                             "split")

    def _split_run(self):
        L = self.lang
        if not self.split_file:
            messagebox.showwarning(t("notice", L), t("w_sel_pdf", L)); return
        r = PdfReader(self.split_file)
        base, ext = os.path.splitext(self.split_file)
        cnt = len(r.pages)
        for i, pg in enumerate(r.pages, 1):
            w = PdfWriter()
            w.add_page(pg)
            w.write(f"{base}_page{i}{ext}")
            self._set_status(t("splitting", L, i=i, n=cnt), "split",
                             color=ct("primary"), bg=cm("status_work", self.mode))
        self._out_dirs["split"] = os.path.dirname(self.split_file)
        self._set_status(t("sp_done", L, n=cnt), "split",
                         color=cm("success", self.mode),
                         bg=cm("status_done", self.mode))
        messagebox.showinfo(t("done", L),
                            t("n_created", L, n=cnt, d=os.path.dirname(self.split_file)))

    # ── Helpers ─────────────────────────
    def _make_guide(self, parent, title_key, body_key):
        gf = ctk.CTkFrame(parent, fg_color=ct("guide_bg"), corner_radius=8,
                           border_width=1, border_color=ct("guide_bd"))
        inn = ctk.CTkFrame(gf, fg_color="transparent")
        inn.pack(fill="x", padx=12, pady=10)
        tl = ctk.CTkLabel(inn, text=t(title_key, self.lang), font=_f(self.lang, 13, "bold"),
                           text_color=ct("primary"))
        tl.pack(anchor="w")
        bl = ctk.CTkLabel(inn, text=t(body_key, self.lang), font=_f(self.lang, 12),
                           text_color=ct("text_dim"), justify="left", anchor="w")
        bl.pack(anchor="w", pady=(4, 0), fill="x")
        gf.set_text = lambda title, body: (tl.configure(text=title),
                                            bl.configure(text=body))
        return gf


class _FileItem(ctk.CTkFrame):
    def __init__(self, master, name, path, index, on_remove=None, **kw):
        super().__init__(master, height=36, corner_radius=6, fg_color=ct("item_bg"), **kw)
        self.pack_propagate(False)
        self.fullpath = path
        self.index = index
        self.selected = False
        self._on_remove = on_remove

        self._num = ctk.CTkLabel(self, text=f"  {index+1}.", width=35,
                                  font=(_FALLBACK, 13, "bold"), text_color=ct("primary"))
        self._num.pack(side="left")
        self._name = ctk.CTkLabel(self, text=name, font=(_FALLBACK, 13),
                                   text_color=ct("text"), anchor="w")
        self._name.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(self, text="✕", width=28, height=28, fg_color="transparent",
                       hover_color=ct("del_hov"), font=(_FALLBACK, 13),
                       command=lambda: on_remove(index) if on_remove else None
                       ).pack(side="right", padx=(0, 5))
        for w in [self, self._num, self._name]:
            w.bind("<Button-1>", self._toggle)

    def _toggle(self, e=None):
        self.selected = not self.selected
        self.configure(fg_color=ct("item_sel") if self.selected else ct("item_bg"))

    def set_selected(self, v):
        self.selected = v
        self.configure(fg_color=ct("item_sel") if v else ct("item_bg"))


def _unique(path):
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 1
    while os.path.exists(f"{base}({n}){ext}"):
        n += 1
    return f"{base}({n}){ext}"


if __name__ == "__main__":
    app = SimplePDFTool()
    app.mainloop()
