from PySide6.QtWidgets import QApplication
import sys
from ui.main_window import ActiGraphS3Uploader
from core.logger import AWS_ACCESS_KEY, AWS_SECRET_KEY
from PySide6.QtWidgets import QMessageBox

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    if AWS_ACCESS_KEY == "YOUR_ACCESS_KEY_HERE" or AWS_SECRET_KEY == "YOUR_SECRET_KEY_HERE":
        QMessageBox.critical(None, "Configuration Error",
                             "Please set your AWS credentials in the code before running the application.")
        sys.exit(1)

    window = ActiGraphS3Uploader()
    window.show()

    app.aboutToQuit.connect(window.logger.finalize_session)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()