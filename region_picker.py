from PySide6.QtCore import QRect, Qt
from PySide6.QtWidgets import QRubberBand, QWidget, QFrame

class RegionPicker(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("regionPicker")
        self.setMinimumSize(320, 180)
        self.setCursor(Qt.CursorShape.CrossCursor)

        self.start_point = None
        self.region = QRect()
        self.outline = QRubberBand(QRubberBand.Shape.Rectangle, self)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_point = event.position().toPoint()
            self.region = QRect()
            self.outline.setGeometry(QRect(self.start_point, self.start_point))
            self.outline.show()

    def mouseMoveEvent(self, event):
        if self.start_point is not None:
            self.outline.setGeometry(self.rectangle_to(event))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.start_point is not None:
            self.region = self.rectangle_to(event)
            self.start_point = None

            if self.region.width() < 5 or self.region.height() < 5:
                self.region = QRect()
                self.outline.hide()
                return

            self.outline.setGeometry(self.region)
            print(
                f"x={self.region.x()}, y={self.region.y()}, "
                f"width={self.region.width()}, height={self.region.height()}"
            )

    def rectangle_to(self, event):
        end_point = event.position().toPoint()
        rectangle = QRect(self.start_point, end_point).normalized()
        return rectangle.intersected(self.rect())

    def clear_region(self):
        self.start_point = None
        self.region = QRect()
        self.outline.hide()