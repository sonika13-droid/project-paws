from PyQt6.QtCore import Qt, QPoint, QTimer, QPropertyAnimation, QEasingCurve, QRectF
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QPainterPath, QFont

class SpeechBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | 
                                 Qt.WindowType.WindowStaysOnTopHint | 
                                 Qt.WindowType.Tool)
        
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        
        # UI Layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(12, 10, 12, 16) # extra bottom margin for the speech triangle
        
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setWordWrap(True)
        
        # Premium glassmorphic typography
        font = QFont("Outfit", 9)
        if font.families()[0] != "Outfit":
            font = QFont("Segoe UI", 9)
        font.setBold(True)
        self.label.setFont(font)
        
        # Text color - dark Charcoal grey
        self.label.setStyleSheet("color: #111827; background: transparent;")
        self.layout.addWidget(self.label)
        
        # Timer to hide after some time
        self.display_timer = QTimer(self)
        self.display_timer.setSingleShot(True)
        self.display_timer.timeout.connect(self.fade_out)
        
        # Fade animation
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(400)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        self.setWindowOpacity(0.0)
        self.resize(160, 70)

    def show_message(self, message: str, duration_ms: int = 4000):
        self.label.setText(message)
        
        # Adjust height based on text length
        self.label.adjustSize()
        w = max(140, self.label.width() + 24)
        h = max(60, self.label.height() + 28)
        self.resize(w, h)
        
        # Show and fade in
        self.display_timer.stop()
        self.fade_animation.stop()
        
        self.show()
        self.fade_animation.setStartValue(self.windowOpacity())
        self.fade_animation.setEndValue(0.95) # Sleek opacity
        self.fade_animation.start()
        
        # Start hide timer
        self.display_timer.start(duration_ms)

    def fade_out(self):
        self.fade_animation.stop()
        self.fade_animation.setStartValue(self.windowOpacity())
        self.fade_animation.setEndValue(0.0)
        self.fade_animation.finished.connect(self.hide)
        self.fade_animation.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        w = self.width()
        h = self.height()
        bubble_h = h - 10  # leave space for triangle
        
        # Glassmorphic Bubble Path
        path = QPainterPath()
        path.addRoundedRect(QRectF(1, 1, w - 2, bubble_h - 2), 10.0, 10.0)
        
        # Draw bottom pointer triangle (pointing to the center of the pet)
        tri_w = 12
        tri_h = 10
        tri_x = w / 2.0
        
        triangle = QPainterPath()
        triangle.moveTo(tri_x - tri_w/2.0, bubble_h - 1)
        triangle.lineTo(tri_x, h - 1)
        triangle.lineTo(tri_x + tri_w/2.0, bubble_h - 1)
        triangle.closeSubpath()
        
        # Combine bubble & triangle
        path = path.united(triangle)
        
        # Gradient Fill (Soft modern white-translucent glow)
        gradient = QColor(255, 255, 255, 240)
        painter.setBrush(QBrush(gradient))
        
        # Soft dark charcoal border
        painter.setPen(QPen(QColor(17, 24, 39, 45), 1.5))
        painter.drawPath(path)
        
        # Internal subtle shine/highlight
        painter.setPen(QPen(QColor(255, 255, 255, 120), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(2, 2, w - 4, bubble_h - 4), 9.0, 9.0)

    def reposition_above(self, pet_geometry):
        """Position speech bubble relative to the pet widget geometry."""
        pet_center_x = pet_geometry.x() + pet_geometry.width() / 2.0
        bubble_x = int(pet_center_x - self.width() / 2.0)
        bubble_y = int(pet_geometry.y() - self.height() + 2)
        self.move(bubble_x, bubble_y)
