import sys
import os
import traceback

# Redirect ALL output (stdout + stderr) to a log file for debugging the packaged .exe
log_path = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "ProjectPaws", "crash.log")
os.makedirs(os.path.dirname(log_path), exist_ok=True)

import builtins
_orig_excepthook = sys.excepthook

def crash_hook(exc_type, exc_value, exc_tb):
    with open(log_path, "a", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("UNHANDLED EXCEPTION\n")
        import traceback as tb
        tb.print_exception(exc_type, exc_value, exc_tb, file=f)
    _orig_excepthook(exc_type, exc_value, exc_tb)

sys.excepthook = crash_hook

# Also redirect stderr to the log file so Qt errors get captured
class Tee:
    def __init__(self, file):
        self._file = file
    def write(self, s):
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(s)
    def flush(self):
        pass

sys.stderr = Tee(log_path)

import os
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

try:
    # Ensure pet package is importable when frozen
    if getattr(sys, 'frozen', False):
        bundle_dir = os.path.dirname(sys.executable)
        sys.path.insert(0, bundle_dir)
        sys.path.insert(0, os.path.join(bundle_dir, '_internal'))
    else:
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
    from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QBrush
    from PyQt6.QtCore import Qt

    from pet.core.pet import PetController
    from pet.ui.desktop import DesktopPet

    def get_resource_path(relative_path):
        try:
            base_path = sys._MEIPASS
        except AttributeError:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_path, relative_path)

    def create_tray_icon() -> QIcon:
        icon_path = get_resource_path("pet/data/app_icon.png")
        if os.path.exists(icon_path):
            return QIcon(icon_path)
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        paw_color = QColor("#3B82F6")
        painter.setBrush(QBrush(paw_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(8, 14, 16, 12)
        painter.drawEllipse(6, 6, 6, 6)
        painter.drawEllipse(11, 4, 6, 6)
        painter.drawEllipse(16, 4, 6, 6)
        painter.drawEllipse(21, 6, 6, 6)
        painter.end()
        return QIcon(pixmap)

    def main():
        app = QApplication(sys.argv)
        app.setQuitOnLastWindowClosed(False)

        # Set global app icon if available
        icon_path = get_resource_path("pet/data/app_icon.png")
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))

        controller = PetController()
        pet_window = DesktopPet(controller)

        tray_icon = QSystemTrayIcon(create_tray_icon(), app)
        tray_icon.setToolTip("Project Paws - Desktop Pet")

        tray_menu = QMenu()
        tray_menu.setStyleSheet("""
            QMenu {
                background-color: #1F2937;
                color: #F9FAFB;
                border: 1px solid rgba(255, 255, 255, 0.1);
                padding: 4px;
            }
            QMenu::item { padding: 6px 16px; }
            QMenu::item:selected { background-color: #3B82F6; }
        """)

        summon_action = tray_menu.addAction("Summon Pet 👋")
        summon_action.triggered.connect(lambda: pet_window._snap_to_bottom_right())
        stats_action = tray_menu.addAction("Show Stats 📊")
        stats_action.triggered.connect(pet_window.open_dashboard)
        settings_action = tray_menu.addAction("Settings ⚙️")
        settings_action.triggered.connect(pet_window.open_settings)
        tray_menu.addSeparator()
        exit_action = tray_menu.addAction("Exit 🚪")
        exit_action.triggered.connect(pet_window.close_app)

        tray_icon.setContextMenu(tray_menu)
        tray_icon.show()

        sys.exit(app.exec())

    main()

except Exception as e:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write("STARTUP CRASH:\n")
        traceback.print_exc(file=f)
