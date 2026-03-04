import tkinter as tk

# 설정값
DOT_SIZE = 6          # 점 크기 (픽셀)
BLINK_INTERVAL = 500  # 깜빡임 주기(ms)

class BlinkingDot:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=200, height=200, bg="black")
        self.canvas.pack()

        # 화면 중앙에 점 생성
        x = y = 100
        self.dot = self.canvas.create_oval(
            x - DOT_SIZE,
            y - DOT_SIZE,
            x + DOT_SIZE,
            y + DOT_SIZE,
            fill="red",
            outline=""
        )

        self.visible = True
        self.blink()

    def blink(self):
        if self.visible:
            self.canvas.itemconfigure(self.dot, state="hidden")
        else:
            self.canvas.itemconfigure(self.dot, state="normal")

        self.visible = not self.visible
        self.root.after(BLINK_INTERVAL, self.blink)

# 실행
root = tk.Tk()
root.title("Blinking Dot")
root.resizable(False, False)

BlinkingDot(root)
root.mainloop()