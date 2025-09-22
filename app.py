import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

from pdf_paragraph_extractor import extract_paragraph_images


class ParagraphExporterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PDF Paragraph Image Exporter")
        self.geometry("560x320")

        self.pdf_path = tk.StringVar()
        self.output_dir = tk.StringVar()

        self.dpi = tk.IntVar(value=200)
        self.min_chars = tk.IntVar(value=20)
        self.min_height_pt = tk.DoubleVar(value=12.0)
        self.expand_pt = tk.DoubleVar(value=2.0)
        self.ignore_headers_footers = tk.BooleanVar(value=True)

        self._build_ui()

    def _build_ui(self) -> None:
        pad = 8

        row = 0
        tk.Label(self, text="PDF 파일").grid(row=row, column=0, sticky="e", padx=pad, pady=pad)
        tk.Entry(self, textvariable=self.pdf_path, width=48).grid(row=row, column=1, sticky="we", padx=pad, pady=pad)
        tk.Button(self, text="찾기", command=self._choose_pdf).grid(row=row, column=2, padx=pad, pady=pad)

        row += 1
        tk.Label(self, text="출력 폴더").grid(row=row, column=0, sticky="e", padx=pad, pady=pad)
        tk.Entry(self, textvariable=self.output_dir, width=48).grid(row=row, column=1, sticky="we", padx=pad, pady=pad)
        tk.Button(self, text="선택", command=self._choose_output).grid(row=row, column=2, padx=pad, pady=pad)

        row += 1
        tk.Label(self, text="DPI").grid(row=row, column=0, sticky="e", padx=pad, pady=pad)
        tk.Entry(self, textvariable=self.dpi, width=10).grid(row=row, column=1, sticky="w", padx=pad, pady=pad)

        row += 1
        tk.Label(self, text="최소 글자수").grid(row=row, column=0, sticky="e", padx=pad, pady=pad)
        tk.Entry(self, textvariable=self.min_chars, width=10).grid(row=row, column=1, sticky="w", padx=pad, pady=pad)

        row += 1
        tk.Label(self, text="최소 블록 높이(pt)").grid(row=row, column=0, sticky="e", padx=pad, pady=pad)
        tk.Entry(self, textvariable=self.min_height_pt, width=10).grid(row=row, column=1, sticky="w", padx=pad, pady=pad)

        row += 1
        tk.Label(self, text="패딩 확장(pt)").grid(row=row, column=0, sticky="e", padx=pad, pady=pad)
        tk.Entry(self, textvariable=self.expand_pt, width=10).grid(row=row, column=1, sticky="w", padx=pad, pady=pad)

        row += 1
        tk.Checkbutton(self, text="헤더/푸터 무시(약식)", variable=self.ignore_headers_footers).grid(row=row, column=1, sticky="w", padx=pad, pady=pad)

        row += 1
        self.status_var = tk.StringVar(value="대기 중")
        tk.Label(self, textvariable=self.status_var, fg="#2d6cdf").grid(row=row, column=0, columnspan=3, sticky="w", padx=pad, pady=(pad, 0))

        row += 1
        tk.Button(self, text="실행", command=self._run).grid(row=row, column=1, sticky="e", padx=pad, pady=pad)

        self.columnconfigure(1, weight=1)

    def _choose_pdf(self) -> None:
        file_path = filedialog.askopenfilename(
            title="PDF 파일 선택",
            filetypes=[("PDF", "*.pdf")],
        )
        if file_path:
            self.pdf_path.set(file_path)

    def _choose_output(self) -> None:
        dir_path = filedialog.askdirectory(title="출력 폴더 선택")
        if dir_path:
            self.output_dir.set(dir_path)

    def _run(self) -> None:
        pdf = self.pdf_path.get().strip()
        out_dir = self.output_dir.get().strip()
        if not pdf:
            messagebox.showwarning("확인", "PDF 파일을 선택하세요.")
            return
        if not out_dir:
            messagebox.showwarning("확인", "출력 폴더를 선택하세요.")
            return

        self.status_var.set("실행 중... 잠시만 기다려주세요")
        self.update_idletasks()

        def task() -> None:
            try:
                saved = extract_paragraph_images(
                    pdf_path=pdf,
                    output_dir=out_dir,
                    dpi=self.dpi.get(),
                    min_chars=self.min_chars.get(),
                    min_height_pt=self.min_height_pt.get(),
                    expand_pt=self.expand_pt.get(),
                    ignore_headers_footers=self.ignore_headers_footers.get(),
                )
                self.status_var.set(f"완료: {len(saved)}개의 이미지 저장")
                messagebox.showinfo("완료", f"{len(saved)}개의 문단 이미지를 저장했습니다.")
            except Exception as e:  # noqa: BLE001
                self.status_var.set("에러 발생")
                messagebox.showerror("에러", str(e))

        threading.Thread(target=task, daemon=True).start()


if __name__ == "__main__":
    ParagraphExporterApp().mainloop()


