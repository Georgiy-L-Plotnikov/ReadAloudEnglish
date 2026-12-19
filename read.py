
import tkinter as tk
from tkinter import scrolledtext
import subprocess
import threading
import re

PIPER_BIN = "/home/komp/tts-env/bin/piper"
MODEL_PATH = "/home/komp/en_US-lessac-high.onnx"

class TTSReader:
    def __init__(self, root):
        self.root = root
        self.root.title("English Piper Reader")
        self.root.geometry("820x520")

        # Темная тема для главного окна
        self.root.configure(bg="#121212")

        self.is_playing = False
        self.current_index = 0
        self.sentences = []
        self.current_process = None
        self.aplay_process = None
        self.skip_sentence = False

        # Текстовое поле: черный фон, серые буквы
        self.text_area = scrolledtext.ScrolledText(
            root, wrap=tk.WORD, font=("Sans", 13), padx=10, pady=10,
            bg="#1e1e1e", fg="#b0b0b0", insertbackground="white",
            bd=0, highlightthickness=0
        )
        self.text_area.pack(expand=True, fill=tk.BOTH, padx=10, pady=(10, 5))

        # Подсветка текущего предложения в темной теме (темно-желтый фон, черный текст)
        self.text_area.tag_configure("highlight", background="#b89600", foreground="#000000")

        # Настройка скроллбара под темную тему
        try:
            self.text_area.vbar.configure(troughcolor="#121212", bg="#2e2e2e")
        except Exception:
            pass

        control_frame = tk.Frame(root, bg="#121212")
        control_frame.pack(fill=tk.X, padx=10, pady=10)

        # Кнопка «Назад»
        self.back_btn = tk.Button(
            control_frame, text="⏮ Назад", command=self.previous_sentence,
            font=("Sans", 11), bg="#333333", fg="#e0e0e0",
            activebackground="#444444", activeforeground="white", padx=10, bd=0
        )
        self.back_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка «Читать»
        self.play_btn = tk.Button(
            control_frame, text="▶ Читать", command=self.start_reading,
            font=("Sans", 11, "bold"), bg="#2e7d32", fg="white",
            activebackground="#388e3c", activeforeground="white", padx=15, bd=0
        )
        self.play_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка «Очистить»
        self.clear_btn = tk.Button(
            control_frame, text="Очистить", command=self.clear_text,
            font=("Sans", 11), bg="#424242", fg="#e0e0e0",
            activebackground="#4f4f4f", activeforeground="white", padx=10, bd=0
        )
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        # Переключатель автоматического повтора (Loop)
        self.loop_var = tk.BooleanVar(value=True)
        self.loop_check = tk.Checkbutton(
            control_frame, text="Повтор", variable=self.loop_var,
            font=("Sans", 10), bg="#121212", fg="#b0b0b0",
            selectcolor="#1e1e1e", activebackground="#121212", activeforeground="#b0b0b0"
        )
        self.loop_check.pack(side=tk.LEFT, padx=10)

        # Ползунок скорости
        tk.Label(control_frame, text="Скорость (%):", font=("Sans", 10), bg="#121212", fg="#b0b0b0").pack(side=tk.LEFT, padx=(10, 5))
        self.speed_scale = tk.Scale(
            control_frame, from_=10, to=100, resolution=5, orient=tk.HORIZONTAL, length=140,
            bg="#121212", fg="#b0b0b0", troughcolor="#333333", highlightthickness=0, bd=0
        )
        self.speed_scale.set(100)
        self.speed_scale.pack(side=tk.LEFT)

    def start_reading(self):
        if self.is_playing:
            return
        full_text = self.text_area.get("1.0", tk.END).strip()
        if not full_text:
            return

        # Разбиваем текст на предложения один раз при старте
        self.sentences = list(re.finditer(r'[^.!?\n]+[.!?\n]*', full_text))
        if not self.sentences:
            return

        self.is_playing = True
        self.current_index = 0
        self.play_btn.config(state=tk.DISABLED)
        threading.Thread(target=self.read_loop, daemon=True).start()

    def read_loop(self):
        while self.is_playing:
            if self.current_index < 0:
                self.current_index = 0

            # Если текст закончился
            if self.current_index >= len(self.sentences):
                if self.loop_var.get():  # Если включен автоповтор, начинаем сначала
                    self.current_index = 0
                else:
                    break

            match = self.sentences[self.current_index]
            sentence = match.group(0).strip()

            if not sentence:
                self.current_index += 1
                continue

            start_idx = f"1.0 + {match.start()} chars"
            end_idx = f"1.0 + {match.end()} chars"
            self.root.after(0, self.highlight_range, start_idx, end_idx)

            # Расчет скорости
            speed_percent = self.speed_scale.get()
            length_scale = round(100.0 / speed_percent, 2)

            cmd = [PIPER_BIN, "-m", MODEL_PATH, "--length-scale", str(length_scale), "--output-raw"]

            self.skip_sentence = False
            self.current_process = subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
            )
            self.aplay_process = subprocess.Popen(
                ["aplay", "-r", "22050", "-f", "S16_LE", "-t", "raw", "-"],
                stdin=self.current_process.stdout, stderr=subprocess.DEVNULL
            )

            try:
                self.current_process.stdin.write(sentence.encode('utf-8'))
                self.current_process.stdin.close()
                self.aplay_process.wait()
            except Exception:
                pass

            # Если мы не нажимали кнопку "Назад", то переходим к следующему предложению
            if not self.skip_sentence:
                self.current_index += 1

        self.root.after(0, self.on_finish)

    def previous_sentence(self):
        """Прерывает текущее чтение и откатывает индекс на 1 назад (фактически на 2, учитывая текущее)"""
        if not self.is_playing or not self.sentences:
            return

        self.skip_sentence = True
        # Убиваем звуковые процессы, чтобы завершить .wait() в цикле
        subprocess.run(["pkill", "-f", "aplay -r 22050"], stderr=subprocess.DEVNULL)
        if self.current_process:
            try: self.current_process.terminate()
            except: pass

        # Откатываемся назад (текущее предложение прервано, возвращаемся к предыдущему)
        self.current_index -= 1

    def highlight_range(self, start_idx, end_idx):
        self.text_area.tag_remove("highlight", "1.0", tk.END)
        self.text_area.tag_add("highlight", start_idx, end_idx)
        self.text_area.see(start_idx)

    def stop_all_processes(self):
        self.is_playing = False
        subprocess.run(["pkill", "-f", "aplay -r 22050"], stderr=subprocess.DEVNULL)
        if self.current_process:
            try: self.current_process.terminate()
            except: pass

    def clear_text(self):
        self.stop_all_processes()
        self.text_area.delete("1.0", tk.END)

    def on_finish(self):
        self.is_playing = False
        self.text_area.tag_remove("highlight", "1.0", tk.END)
        self.play_btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = TTSReader(root)
    root.mainloop()
