import tkinter as tk


class Display:
    @staticmethod
    def setup_canvas(frame):
        canvas = tk.Canvas(frame, width=250, height=250, bg="#111827", highlightthickness=0)
        circle = canvas.create_oval(20, 20, 230, 230, outline="white", width=6)
        temp_text = canvas.create_text(
            125, 125, text="--°C", font=("Segoe UI", 32, "bold"), fill="white"
        )
        canvas.pack(pady=20)
        return canvas, circle, temp_text

    @staticmethod
    def update(canvas, circle, temp_text, status_label, temp, estado):
        if temp < 18:
            color = "#3b82f6"  # Azul
        elif temp < 25:
            color = "#22c55e"  # Verde
        else:
            color = "#f97316"  # Naranja

        canvas.itemconfig(temp_text, text=f"{temp:.1f}°C", fill=color)
        canvas.itemconfig(circle, outline=color)
        status_label.config(text=estado)
