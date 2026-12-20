import sys
import sqlite3
from contextlib import closing

from PyQt6.QtGui import QFont,QIcon
from PyQt6.QtWidgets import QApplication,QMessageBox

from db import BASE_DIR,connect_db
from mainwindow import MainWindow
from style import APP_STYLE


def main():
    app=QApplication(sys.argv)
    app.setApplicationName("Столовая техникума — учёт продуктов питания")
    app.setStyle("Fusion")
    app.setFont(QFont("Times New Roman",12))
    app.setStyleSheet(APP_STYLE)
    app.setWindowIcon(QIcon(str(BASE_DIR/"Icon.ico")))
    try:
        with closing(connect_db()) as connection:
            connection.execute("SELECT id FROM roles LIMIT 1")
    except sqlite3.Error as error:
        QMessageBox.critical(None,"Ошибка базы данных",f"Не удалось открыть food.db.\n{error}")
        return 1
    window=MainWindow()
    window.show()
    return app.exec()


if __name__=="__main__":
    sys.exit(main())
