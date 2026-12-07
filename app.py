from PySide6.QtWidgets import QApplication, QLabel, QListWidget, QVBoxLayout, QWidget, QPushButton, QStackedWidget, QGridLayout, QButtonGroup
from PySide6.QtCore import Qt
from engine import names_of_all_avaliable_monitors
from region_picker import RegionPicker

app = QApplication([])

# SELECT MONITOR 
pages = QStackedWidget()
window = QWidget()
window.setWindowTitle("Ambient Light")
window.resize(600,450)

window_layout = QVBoxLayout(window)
window_layout.addWidget(pages)#

select_page = QListWidget()
select_layout = QVBoxLayout(select_page)
select_layout.addWidget(QLabel("Choose your monitor"))

monitor_list = QListWidget()
monitor_list.addItems(names_of_all_avaliable_monitors)
select_layout.addWidget(monitor_list)#

select_button = QPushButton("Select")
select_button.setEnabled(False)
select_layout.addWidget(select_button)
pages.addWidget(select_page)

mode_page = QWidget()
mode_layout = QVBoxLayout(mode_page)

selected_label = QLabel()
mode_layout.addWidget(selected_label)

default_button = QPushButton("Default")
manual_button = QPushButton("Manual")
back_button = QPushButton("Back")

mode_layout.addWidget(default_button)
mode_layout.addWidget(manual_button)
mode_layout.addWidget(back_button)
pages.addWidget(mode_page)


def update_select_button():
    select_button.setEnabled(monitor_list.currentItem() is not None)

def open_mode_page():
    selected_monitor = monitor_list.currentItem().text()
    selected_label.setText(f"Choose a mode for {selected_monitor}")
    pages.setCurrentWidget(mode_page)


def go_back():
    pages.setCurrentWidget(select_page)


monitor_list.currentItemChanged.connect(update_select_button)
select_button.clicked.connect(open_mode_page)
back_button.clicked.connect(go_back)

def on_monitor_clicked(item):
    selected_label.setText(f"Selected Monitor: {item.text()}")

monitor_list.itemClicked.connect(on_monitor_clicked)

select_button.setObjectName("primaryButton")
select_layout.setSpacing(12)


# MANUAL MODE
manual_page = QWidget()
manual_layout = QVBoxLayout(manual_page)
manual_layout.addWidget(QLabel("Capture area"))
manual_layout.addWidget(QLabel("Click and drag inside the box"))

region_picker = RegionPicker()
manual_layout.addWidget(region_picker, stretch=1)

manual_back_button = QPushButton("Back")
manual_layout.addWidget(manual_back_button)
pages.addWidget(manual_page)

manual_button.clicked.connect(lambda: pages.setCurrentWidget(manual_page))
manual_back_button.clicked.connect(lambda: pages.setCurrentWidget(mode_page))

#LIGHT OUTPUT
output_label = QLabel("Choose LED output")
output_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
manual_layout.addWidget(output_label)

output_grid = QGridLayout()
output_group = QButtonGroup(manual_page)
output_group.setExclusive(True)

monitor_icon = QLabel("▣")
monitor_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
output_grid.addWidget(monitor_icon, 1, 1)

output_positions = [
    ("↑ Top", 0, 1),
    ("← Left", 1, 0),
    ("Middle", 1, 1),
    ("Right →", 1, 2),
    ("↓ Bottom", 2, 1),
]

for output_id, (text, row, column) in enumerate(output_positions):
    button = QPushButton(text)
    button.setCheckable(True)
    output_group.addButton(button, output_id)
    output_grid.addWidget(button, row, column)

manual_layout.addLayout(output_grid)

window.setStyleSheet("""
    QWidget {
        background-color: #0b101c;
        color: #eef2f8;
        font-family: "Segoe UI";
        font-size: 14px;
        font-weight: 600;
    }

    QLabel {
        background-color: transparent;
        font-size: 16px;
    }

    QListWidget {
        background-color: #111827;
        border: 1px solid #2b3548;
        border-radius: 10px;
        padding: 6px;
    }

    QListWidget::item {
        padding: 12px;
        margin: 2px;
        border: 1px solid transparent;
        border-radius: 7px;
    }

    QListWidget::item:hover {
        background-color: #1b2537;
    }

    QListWidget::item:selected {
        background-color: #25334e;
        border-color: #788dad;
        color: white;
    }

    QPushButton {
        background-color: #1c2639;
        border: 1px solid #34415a;
        border-radius: 8px;
        padding: 9px 16px;
    }

    QPushButton:hover {
        background-color: #2a3750;
    }

    QPushButton#primaryButton {
        background-color: #2b3d5c;
        border-color: #536b8e;
    }

    QPushButton#primaryButton:disabled {
        background-color: #131b2b;
        border-color: #293244;
        color: #8591a5;
    }

    QFrame#regionPicker {
    background-color: #1b2537;
    border: 2px solid #788dad;
    border-radius: 8px;
    }
""")




window.show()
app.exec()