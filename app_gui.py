import sys
import datetime
import os
import shutil
from pathlib import Path
from pathlib import PureWindowsPath

from PySide6 import QtWidgets

from genCa import generate_ca
from geniCode import DEFAULT_LICENSE_ID, generate_license
from license_part import LicensePart


class MainWindow(QtWidgets.QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("iCode Generator")
        self.setMinimumWidth(520)

        self.license_input = QtWidgets.QLineEdit(DEFAULT_LICENSE_ID)
        self.user_input = QtWidgets.QLineEdit("NoBody")
        self.day_input = QtWidgets.QLineEdit(
            (datetime.date.today().replace(year=datetime.date.today().year + 10)).isoformat()
        )
        self.output_input = QtWidgets.QLineEdit(str(Path(__file__).resolve().parent))
        self.output_button = QtWidgets.QPushButton("Browse")
        self.run_button = QtWidgets.QPushButton("Generate")
        self.zip_checkbox = QtWidgets.QCheckBox("Generate ja-netfilter.zip")
        self.zip_checkbox.setChecked(True)
        self.vm_output = QtWidgets.QLineEdit("")
        self.vm_output.setReadOnly(True)
        self.copy_vm_button = QtWidgets.QPushButton("复制VM参数")
        self.code_status = QtWidgets.QLabel("激活码未生成")
        self.copy_button = QtWidgets.QPushButton("复制激活码")
        self.copy_button.setEnabled(False)

        self.output_button.clicked.connect(self.choose_output_dir)
        self.run_button.clicked.connect(self.run_generation)
        self.copy_button.clicked.connect(self.copy_active_code)
        self.copy_vm_button.clicked.connect(self.copy_vm_param)

        form_layout = QtWidgets.QFormLayout()
        form_layout.addRow("License ID", self.license_input)
        form_layout.addRow("User Name", self.user_input)
        form_layout.addRow("Day (YYYY-MM-DD)", self.day_input)
        form_layout.addRow("Zip Output", self.zip_checkbox)

        output_row = QtWidgets.QHBoxLayout()
        output_row.addWidget(self.output_input)
        output_row.addWidget(self.output_button)
        form_layout.addRow("Output Folder", output_row)
        vm_row = QtWidgets.QHBoxLayout()
        vm_row.addWidget(self.vm_output)
        vm_row.addWidget(self.copy_vm_button)
        form_layout.addRow("VM 参数", vm_row)
        form_layout.addRow("激活码", self.code_status)

        layout = QtWidgets.QVBoxLayout()
        layout.addLayout(form_layout)
        layout.addWidget(self.copy_button)
        layout.addWidget(self.run_button)
        self.setLayout(layout)

    def choose_output_dir(self) -> None:
        current_dir = self.output_input.text().strip()
        chosen = QtWidgets.QFileDialog.getExistingDirectory(self, "Select Output Folder", current_dir)
        if chosen:
            self.output_input.setText(chosen)

    def format_javaagent(self, temp_dir: Path) -> str:
        jar_path = temp_dir / "ja-netfilter.jar"
        if os.name == "nt":
            jar_str = str(PureWindowsPath(jar_path))
        else:
            jar_str = str(jar_path)
        return f"-javaagent:{jar_str}"

    def get_resource_base(self) -> Path:
        if hasattr(sys, "_MEIPASS"):
            return Path(sys._MEIPASS)  # type: ignore[attr-defined]
        return Path(__file__).resolve().parent

    def copy_active_code(self) -> None:
        if not hasattr(self, "active_code_text"):
            return
        QtWidgets.QApplication.clipboard().setText(self.active_code_text)
        QtWidgets.QMessageBox.information(self, "已复制", "激活码已复制到剪贴板。")

    def copy_vm_param(self) -> None:
        vm_text = self.vm_output.text().strip()
        if not vm_text:
            return
        QtWidgets.QApplication.clipboard().setText(vm_text)
        QtWidgets.QMessageBox.information(self, "已复制", "VM 参数已复制到剪贴板。")

    def run_generation(self) -> None:
        license_id = self.license_input.text().strip()
        user_name = self.user_input.text().strip()
        day_value = self.day_input.text().strip()
        output_text = self.output_input.text().strip()

        if not license_id:
            QtWidgets.QMessageBox.warning(self, "Missing License ID", "Please enter a License ID.")
            return
        if not user_name:
            QtWidgets.QMessageBox.warning(self, "Missing User Name", "Please enter a user name.")
            return
        if not day_value:
            QtWidgets.QMessageBox.warning(self, "Missing Day", "Please enter a day (YYYY-MM-DD).")
            return
        if not output_text:
            QtWidgets.QMessageBox.warning(self, "Missing Output Folder", "Please select an output folder.")
            return

        output_dir = Path(output_text).expanduser().resolve()
        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            src_netfilter = self.get_resource_base() / "ja-netfilter"
            target_base = output_dir / "ja-netfilter"
            if src_netfilter.exists() and src_netfilter.is_dir():
                if src_netfilter.resolve() != target_base.resolve():
                    shutil.copytree(src_netfilter, target_base, dirs_exist_ok=True)
            else:
                target_base.mkdir(parents=True, exist_ok=True)

            generate_ca(target_base)

            temp_dir = target_base
            temp_dir.mkdir(parents=True, exist_ok=True)
            license_json = LicensePart.build_json(user_name, day_value, license_id)
            license_json_path = temp_dir / "license_part.json"
            license_json_path.write_text(license_json, encoding="utf-8")

            result = generate_license(
                target_base,
                license_json,
                license_id,
                generate_zip=self.zip_checkbox.isChecked(),
            )
            self.vm_output.setText(self.format_javaagent(temp_dir))
            try:
                self.active_code_text = Path(result["active_code"]).read_text(encoding="utf-8")
                self.code_status.setText("激活码已生成，点击复制")
                self.copy_button.setEnabled(True)
            except Exception as exc:
                self.code_status.setText(f"激活码读取失败: {exc}")
                self.copy_button.setEnabled(False)

        except Exception as exc:
            self.code_status.setText(f"生成失败: {exc}")
            self.copy_button.setEnabled(False)
            QtWidgets.QMessageBox.critical(self, "Error", str(exc))


def main() -> None:
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
