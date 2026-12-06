from PySide6.QtWidgets import QApplication, QLabel, QListWidget, QVBoxLayout, QWidget
from engine import names_of_all_avaliable_monitors

app = QApplication([])

window = QWidget()
window.setWindowTitle("Ambient Light")
window.resize(400,250)

layout = QVBoxLayout(window)
layout.addWidget(QLabel("Choose your monitor"))

monitor_list = QListWidget()
monitor_list.addItems(names_of_all_avaliable_monitors)
layout.addWidget(monitor_list)

selected_label = QLabel("No monitor selected")
layout.addWidget(selected_label)

def on_monitor_clicked(item):
    selected_label.setText(f"Selected Monitor: {item.text()}")

monitor_list.itemClicked.connect(on_monitor_clicked)








window.show()
app.exec()