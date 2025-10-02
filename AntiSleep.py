import sys
import json
import time
import threading
import pyautogui
import keyboard
import os
from PyQt6.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QFileDialog, QMessageBox
from PyQt6.QtGui import QPainter, QPen, QColor
from PyQt6.QtCore import Qt, QPoint


class DrawingCanvas(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('AntiSleep')
        self.setFixedSize(800, 600)

        self.setStyleSheet(f"""
            QWidget {{
                background-color: white;
                color: black;
            }}
            QPushButton {{
                background-color: #1b72cf;
                color: white;
                border: 1px solid #1b72cf;
                padding: 8px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background-color: #155bb5;
            }}
            QLabel {{
                color: black;
            }}
            QMessageBox {{
                background-color: white;
            }}
            QMessageBox QLabel {{
                color: black;
            }}
        """)

        self.drawing = False
        self.last_point = QPoint()
        self.lines = []

        self.control_pressed_time = None
        self.jiggling_active = False

        self.show_first_time_explanation()

        self.setMouseTracking(True)

        self.save_button = QPushButton('Save Canvas')
        self.save_button.clicked.connect(self.save_canvas)
        self.save_button.setFixedWidth(120)

        self.load_button = QPushButton('Load Drawing')
        self.load_button.clicked.connect(self.load_drawing)
        self.load_button.setFixedWidth(120)

        self.clear_button = QPushButton('Clear Canvas')
        self.clear_button.clicked.connect(self.clear_canvas)
        self.clear_button.setFixedWidth(120)

        self.jiggle_button = QPushButton('Start Mouse Jiggling')
        self.jiggle_button.clicked.connect(self.start_mouse_jiggling)
        self.jiggle_button.setFixedWidth(150)

        layout = QVBoxLayout()
        layout.addWidget(self.save_button)
        layout.addWidget(self.load_button)
        layout.addWidget(self.clear_button)
        layout.addWidget(self.jiggle_button)
        layout.addStretch()
        self.setLayout(layout)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = True
            self.last_point = event.pos()

    def mouseMoveEvent(self, event):
        if self.drawing and event.buttons() & Qt.MouseButton.LeftButton:
            current_point = event.pos()
            self.lines.append((self.last_point, current_point))
            self.last_point = current_point
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = False

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor("#1b72cf"))
        pen.setWidth(2)
        painter.setPen(pen)

        for line_start, line_end in self.lines:
            painter.drawLine(line_start, line_end)

        self._draw_watermark(painter)

    def save_canvas(self):
        if not self.lines:
            return

        canvas_data = {
            "lines": []
        }

        for line_start, line_end in self.lines:
            line_data = {
                "start": {"x": line_start.x(), "y": line_start.y()},
                "end": {"x": line_end.x(), "y": line_end.y()}
            }
            canvas_data["lines"].append(line_data)

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Canvas",
            "drawing.json",
            "JSON files (*.json)"
        )

        if filename:
            try:
                with open(filename, 'w') as file:
                    json.dump(canvas_data, file, indent=2)
            except Exception as e:
                pass

    def load_drawing(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Load Drawing",
            "",
            "JSON files (*.json)"
        )

        if filename:
            try:
                with open(filename, 'r') as file:
                    canvas_data = json.load(file)

                self.lines.clear()

                if "lines" in canvas_data:
                    for line_data in canvas_data["lines"]:
                        start_x = line_data["start"]["x"]
                        start_y = line_data["start"]["y"]
                        end_x = line_data["end"]["x"]
                        end_y = line_data["end"]["y"]

                        start_point = QPoint(start_x, start_y)
                        end_point = QPoint(end_x, end_y)

                        self.lines.append((start_point, end_point))

                self.update()

            except Exception as e:
                pass

    def clear_canvas(self):
        self.lines.clear()
        self.update()

    def start_mouse_jiggling(self):
        if not self.lines:
            return

        self.jiggling_active = True

        jiggle_thread = threading.Thread(target=self._jiggle_mouse, daemon=True)
        jiggle_thread.start()

        self.hide()

    def _jiggle_mouse(self):
        try:
            pyautogui.FAILSAFE = True

            screen_width, screen_height = pyautogui.size()
            canvas_width, canvas_height = self.width(), self.height()

            scale_x = screen_width / canvas_width
            scale_y = screen_height / canvas_height

            cycle_count = 0
            while self.jiggling_active:
                cycle_count += 1

                for i, (line_start, line_end) in enumerate(self.lines):
                    if keyboard.is_pressed('ctrl') or keyboard.is_pressed('left ctrl') or keyboard.is_pressed('right ctrl'):
                        if self.control_pressed_time is None:
                            self.control_pressed_time = time.time()
                        elif time.time() - self.control_pressed_time >= 2.0:
                            self._stop_jiggling_and_show_gui()
                            return
                    else:
                        self.control_pressed_time = None

                    start_x = int(line_start.x() * scale_x)
                    start_y = int(line_start.y() * scale_y)
                    end_x = int(line_end.x() * scale_x)
                    end_y = int(line_end.y() * scale_y)

                    start_x = max(0, min(start_x, screen_width - 1))
                    start_y = max(0, min(start_y, screen_height - 1))
                    end_x = max(0, min(end_x, screen_width - 1))
                    end_y = max(0, min(end_y, screen_height - 1))

                    pyautogui.moveTo(start_x, start_y, duration=0.1)

                    move_duration = 0.05
                    pyautogui.moveTo(end_x, end_y, duration=move_duration)

                    time.sleep(0.02)

                time.sleep(0.5)

        except KeyboardInterrupt:
            pass
        except pyautogui.FailSafeException:
            pass
        except Exception as e:
            pass
        finally:
            self.jiggling_active = False

    def _stop_jiggling_and_show_gui(self):
        self.jiggling_active = False
        self.control_pressed_time = None

        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, self.show_gui_safely)

    def show_gui_safely(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def _draw_watermark(self, painter):
        watermark_font = painter.font()
        watermark_font.setPointSize(10)
        watermark_font.setItalic(True)
        painter.setFont(watermark_font)

        watermark_color = QColor(0, 0, 0, 128)
        painter.setPen(watermark_color)

        text = "by Niels Coert"
        font_metrics = painter.fontMetrics()
        text_width = font_metrics.horizontalAdvance(text)
        text_height = font_metrics.height()

        canvas_width = self.width()
        canvas_height = self.height()

        x = canvas_width - text_width - 10
        y = canvas_height - 10

        painter.drawText(x, y, text)

    def show_first_time_explanation(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("AntiSleep - Welcome!")
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setText("Welcome to the AntiSleep application!")
        msg_box.setInformativeText(
            "This application allows you to:\n\n"
            "• Draw on the canvas with your mouse\n"
            "• Save your drawings as JSON files\n"
            "• Load previously saved drawings\n"
            "• Clear the canvas\n"
            "• Start automated mouse jiggling that follows your drawn pattern\n\n"
            "Mouse Jiggling Controls:\n"
            "• Hold Control key for 2 seconds to stop jiggling and restore GUI\n\n"
            "The mouse will follow your exact drawing pattern."
        )
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)

        msg_box.setWindowModality(Qt.WindowModality.ApplicationModal)
        msg_box.exec()


app = QApplication(sys.argv)

canvas = DrawingCanvas()
canvas.show()

sys.exit(app.exec())
