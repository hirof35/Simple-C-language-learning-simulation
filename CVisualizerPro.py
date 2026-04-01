import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
import re

class CVisualizerPro(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("C-Visualizer Pro: 究極のC言語学習体験")
        self.geometry("1200x800")
        self.configure(bg="#1e1e1e")

        # --- 内部データ管理 ---
        self.current_step = -1
        self.memory = {}
        self.pointers = {}
        self.is_playing = False
        self.score = 0
        self.total_questions = 0

        # 学習シナリオ（本来は動的解析で生成する部分）
        self.steps = [
            {"line": 6, "msg": "変数 a に 10 を代入しました。", "act": lambda: self.set_mem("a", 10)},
            {"line": 7, "msg": "ポインタ p に a の住所をセットします。", 
             "quiz": {"q": "p の中身は何になる？（ヒント：住所）", "a": "0x700", "type": "text"},
             "act": lambda: self.set_ptr("p", "a")},
            {"line": 9, "msg": "配列 nums[0] に 100 を代入します。", "act": lambda: self.set_mem("nums[0]", 100)},
            {"line": 10, "msg": "構造体 point の x メンバに 5 を代入します。", 
             "quiz": {"q": "point.x の箱はどれ？（クリックして！）", "target": "point.x", "type": "click"},
             "act": lambda: self.set_mem("point.x", 5)},
            {"line": 12, "msg": "全工程終了！お疲れ様でした。", "act": lambda: None}
        ]

        self.help_dict = {
            "int": "【型】整数を保持します（4バイト）",
            "struct": "【構造体】複数の変数を1つにまとめたもの",
            "for": "【ループ】条件を満たす間、処理を繰り返します"
        }

        self.setup_ui()
        self.apply_highlight()

    # --- UI構築 ---
    def setup_ui(self):
        # メインレイアウト
        upper_frame = tk.Frame(self, bg="#1e1e1e")
        upper_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 左：エディタ
        editor_frame = tk.Frame(upper_frame, bg="#1e1e1e")
        editor_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.editor = tk.Text(editor_frame, font=("Consolas", 14), bg="#1e1e1e", fg="#d4d4d4", padx=10, pady=10)
        self.editor.pack(fill=tk.BOTH, expand=True)
        self.editor.insert("1.0", "#include <stdio.h>\n\nstruct Point { int x; int y; };\n\nint main() {\n    int a = 10;\n    int *p = &a;\n    int nums[2];\n    struct Point point;\n    point.x = 5;\n    return 0;\n}")
        self.editor.bind("<Motion>", self.handle_tooltip)

        # 右：メモリマップ
        viz_frame = tk.Frame(upper_frame, bg="#2d2d2d", width=450)
        viz_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        self.canvas = tk.Canvas(viz_frame, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 下：操作パネル
        control_frame = tk.Frame(self, bg="#333333", height=120)
        control_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.msg_label = tk.Label(control_frame, text="💡 「自動再生」で学習を始めましょう", bg="#333333", fg="#4ec9b0", font=("MS Gothic", 12))
        self.msg_label.pack(pady=5)

        btn_box = tk.Frame(control_frame, bg="#333333")
        btn_box.pack(pady=5)
        self.btn_auto = tk.Button(btn_box, text="▶ 自動再生", command=self.toggle_auto, width=12)
        self.btn_auto.pack(side=tk.LEFT, padx=5)
        tk.Button(btn_box, text="次へ ➡", command=self.next_step, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_box, text="リセット", command=self.reset_all, width=10).pack(side=tk.LEFT, padx=5)
        self.btn_hint = tk.Button(btn_box, text="💡 ヒント", command=self.show_hint, state=tk.DISABLED)
        self.btn_hint.pack(side=tk.LEFT, padx=5)

        # スコア表示
        self.score_lbl = tk.Label(control_frame, text="Score: 0", bg="#333333", fg="white")
        self.score_lbl.pack()

    # --- ロジック ---
    def set_mem(self, name, val): self.memory[name] = val
    def set_ptr(self, name, target): self.pointers[name] = target

    def next_step(self):
        self.current_step += 1
        if self.current_step < len(self.steps):
            step = self.steps[self.current_step]
            
            # クイズ判定
            if "quiz" in step:
                self.handle_quiz(step["quiz"])

            # 実行
            self.editor.tag_remove("active", "1.0", tk.END)
            self.editor.tag_add("active", f"{step['line']}.0", f"{step['line']}.end")
            self.editor.tag_config("active", background="#3e3e3e")
            self.msg_label.config(text=f"💡 {step['msg']}")
            step["act"]()
            self.draw_memory()
            
            if self.current_step == len(self.steps) - 1: self.show_result()
            return True
        return False

    def handle_quiz(self, quiz):
        self.total_questions += 1
        if quiz["type"] == "text":
            ans = simpledialog.askstring("Quiz", quiz["q"])
            if ans == quiz["a"]: self.score += 1
        else:
            # クリッククイズの場合
            self.msg_label.config(text=f"❓ {quiz['q']}", fg="#ffeb3b")
            self.wait_for_click(quiz["target"])

    def wait_for_click(self, target):
        self.target_to_guess = target
        self.btn_hint.config(state=tk.NORMAL)

    def on_box_click(self, name):
        if hasattr(self, 'target_to_guess'):
            if name == self.target_to_guess:
                messagebox.showinfo("正解！", "メモリの位置を正しく把握していますね！")
                self.score += 1
            else:
                messagebox.showerror("残念", f"そこは {name} です。")
            del self.target_to_guess
            self.btn_hint.config(state=tk.DISABLED)
            self.score_lbl.config(text=f"Score: {self.score}")

    def show_hint(self):
        messagebox.showinfo("ヒント", "構造体のメンバはメモリ上に連続して並んでいます。")

    def toggle_auto(self):
        self.is_playing = not self.is_playing
        self.btn_auto.config(text="■ 停止" if self.is_playing else "▶ 自動再生")
        if self.is_playing: self.run_auto()

    def run_auto(self):
        if self.is_playing and self.next_step():
            self.after(2000, self.run_auto)

    def draw_memory(self):
        self.canvas.delete("all")
        x, y = 150, 40
        addr_map = {}
        items = ["a", "p", "nums[0]", "point.x", "point.y"]
        
        for name in items:
            val = self.memory.get(name, "?")
            tag = f"obj_{name}"
            # 箱
            color = "#e1f5fe" if "point" in name else "white"
            self.canvas.create_rectangle(x, y, x+150, y+35, fill=color, tags=tag)
            self.canvas.create_text(x-10, y+17, text=name, anchor="e", font=("Consolas", 10))
            
            if name in self.pointers:
                target = self.pointers[name]
                self.canvas.create_text(x+75, y+17, text=f"&{target}", fill="red", tags=tag)
                addr_map[name] = (x+150, y+17, target)
            else:
                self.canvas.create_text(x+75, y+17, text=str(val), tags=tag)
            
            addr_map[name] = (x, y+17)
            self.canvas.tag_bind(tag, "<Button-1>", lambda e, n=name: self.on_box_click(n))
            y += 45

        # 矢印描画
        for name, info in self.pointers.items():
            start_pos = addr_map[name]
            target_name = self.pointers[name]
            if target_name in addr_map:
                tx, ty = addr_map[target_name]
                self.canvas.create_line(x+150, start_pos[1], x+180, start_pos[1], x+180, ty, x+150, ty, 
                                        arrow=tk.LAST, fill="red", smooth=True)

    def show_result(self):
        rank = "ポインタ・マスター 🏆" if self.score == self.total_questions else "ポインタ見習い 🌱"
        messagebox.showinfo("リザルト", f"スコア: {self.score}/{self.total_questions}\nランク: {rank}")

    def apply_highlight(self):
        kw = r"\b(int|struct|for|return|include)\b"
        self.editor.tag_configure("kw", foreground="#569cd6")
        for m in re.finditer(kw, self.editor.get("1.0", tk.END)):
            self.editor.tag_add("kw", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")

    def handle_tooltip(self, event):
        idx = self.editor.index(f"@{event.x},{event.y}")
        word = self.editor.get(f"{idx} wordstart", f"{idx} wordend").strip()
        if word in self.help_dict:
            self.msg_label.config(text=f"📚 {self.help_dict[word]}", fg="#9cdcfe")
        
    def reset_all(self):
        self.current_step = -1
        self.memory, self.pointers = {}, {}
        self.score, self.total_questions = 0, 0
        self.score_lbl.config(text="Score: 0")
        self.draw_memory()

if __name__ == "__main__":
    CVisualizerPro().mainloop()
