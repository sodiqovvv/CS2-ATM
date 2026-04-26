import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QLineEdit,
                             QStackedWidget, QGridLayout, QFrame)
from PyQt6.QtCore import Qt
from database import DatabaseHandler
from atm_logic import ATMLogic

class ATMApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Uzbek Som ATM")
        self.setMinimumSize(600, 700)

        self.db = DatabaseHandler()

        self.central_widget = QStackedWidget()
        self.setCentralWidget(self.central_widget)

        self.init_user_ui()
        self.init_admin_login_ui()
        self.init_admin_dashboard_ui()

        self.central_widget.setCurrentIndex(0) # Start with User UI

    def init_user_ui(self):
        self.user_widget = QWidget()
        layout = QVBoxLayout()

        # Header
        header = QLabel("Welcome to ATM")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 24px; font-weight: bold; margin: 20px;")
        layout.addWidget(header)

        # Display for amount
        self.amount_display = QLineEdit()
        self.amount_display.setReadOnly(True)
        self.amount_display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.amount_display.setStyleSheet("font-size: 32px; padding: 10px; background-color: #f0f0f0;")
        self.amount_display.setText("0")
        layout.addWidget(self.amount_display)

        # Status Label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 16px; color: blue; margin: 10px;")
        layout.addWidget(self.status_label)

        # Numpad
        numpad_layout = QGridLayout()
        buttons = [
            '7', '8', '9',
            '4', '5', '6',
            '1', '2', '3',
            '0', 'Clear', 'Withdraw'
        ]

        row, col = 0, 0
        for button_text in buttons:
            btn = QPushButton(button_text)
            btn.setMinimumHeight(60)
            btn.setStyleSheet("font-size: 18px;")
            if button_text.isdigit():
                btn.clicked.connect(lambda ch, b=button_text: self.append_digit(b))
            elif button_text == 'Clear':
                btn.clicked.connect(self.clear_amount)
                btn.setStyleSheet("font-size: 18px; background-color: #ffcccc;")
            elif button_text == 'Withdraw':
                btn.clicked.connect(self.process_withdrawal)
                btn.setStyleSheet("font-size: 18px; background-color: #ccffcc; font-weight: bold;")

            numpad_layout.addWidget(btn, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        layout.addLayout(numpad_layout)

        layout.addStretch()

        # Admin button
        admin_btn = QPushButton("Admin Mode")
        admin_btn.clicked.connect(lambda: self.central_widget.setCurrentIndex(1))
        layout.addWidget(admin_btn)

        self.user_widget.setLayout(layout)
        self.central_widget.addWidget(self.user_widget)

    def append_digit(self, digit):
        current = self.amount_display.text()
        if current == "0":
            self.amount_display.setText(digit)
        else:
            self.amount_display.setText(current + digit)

    def clear_amount(self):
        self.amount_display.setText("0")
        self.status_label.setText("")

    def process_withdrawal(self):
        try:
            amount = int(self.amount_display.text())
        except ValueError:
            self.status_label.setText("Invalid amount")
            return

        stock = self.db.get_current_stock()
        dispensed, error = ATMLogic.calculate_notes(amount, stock)

        if error:
            self.status_label.setStyleSheet("font-size: 16px; color: red; margin: 10px;")
            self.status_label.setText(error)
        else:
            self.db.record_transaction(amount, dispensed)
            self.status_label.setStyleSheet("font-size: 16px; color: green; margin: 10px;")
            dispensed_str = ", ".join([f"{count}x {denom:,}" for denom, count in sorted(dispensed.items(), reverse=True)])
            self.status_label.setText(f"Success! Dispensed: {dispensed_str}")
            self.clear_amount()

    def init_admin_login_ui(self):
        self.admin_login_widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Admin Login")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form_layout = QGridLayout()
        form_layout.addWidget(QLabel("Username:"), 0, 0)
        self.username_input = QLineEdit()
        form_layout.addWidget(self.username_input, 0, 1)

        form_layout.addWidget(QLabel("Password:"), 1, 0)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.password_input, 1, 1)

        layout.addLayout(form_layout)

        self.login_error_label = QLabel("")
        self.login_error_label.setStyleSheet("color: red;")
        layout.addWidget(self.login_error_label)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        back_btn = QPushButton("Back to User Mode")
        back_btn.clicked.connect(self.back_to_user_mode)
        layout.addWidget(back_btn)

        self.admin_login_widget.setLayout(layout)
        self.central_widget.addWidget(self.admin_login_widget)

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if username == "admin" and password == "admin123":
            self.login_error_label.setText("")
            self.username_input.clear()
            self.password_input.clear()
            self.refresh_admin_dashboard()
            self.central_widget.setCurrentIndex(2)
        else:
            self.login_error_label.setText("Invalid username or password")

    def back_to_user_mode(self):
        self.username_input.clear()
        self.password_input.clear()
        self.login_error_label.setText("")
        self.central_widget.setCurrentIndex(0)

    def init_admin_dashboard_ui(self):
        self.admin_dashboard_widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel("Admin Dashboard - Inventory Management")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # Stock Table
        self.stock_layout = QGridLayout()
        self.stock_labels = {}
        self.refill_inputs = {}

        denominations = ATMLogic.DENOMINATIONS

        header_denom = QLabel("Denomination")
        header_denom.setStyleSheet("font-weight: bold;")
        header_count = QLabel("Current Count")
        header_count.setStyleSheet("font-weight: bold;")
        header_action = QLabel("Add Notes")
        header_action.setStyleSheet("font-weight: bold;")

        self.stock_layout.addWidget(header_denom, 0, 0)
        self.stock_layout.addWidget(header_count, 0, 1)
        self.stock_layout.addWidget(header_action, 0, 2)

        for i, denom in enumerate(denominations):
            self.stock_layout.addWidget(QLabel(f"{denom:,} UZS"), i + 1, 0)

            count_label = QLabel("0")
            self.stock_labels[denom] = count_label
            self.stock_layout.addWidget(count_label, i + 1, 1)

            refill_input = QLineEdit()
            refill_input.setPlaceholderText("Count")
            refill_input.setFixedWidth(80)
            self.refill_inputs[denom] = refill_input

            refill_btn = QPushButton("Refill")
            refill_btn.clicked.connect(lambda ch, d=denom: self.handle_refill(d))

            action_layout = QHBoxLayout()
            action_layout.addWidget(refill_input)
            action_layout.addWidget(refill_btn)
            self.stock_layout.addLayout(action_layout, i + 1, 2)

        layout.addLayout(self.stock_layout)

        layout.addStretch()

        logout_btn = QPushButton("Logout")
        logout_btn.clicked.connect(lambda: self.central_widget.setCurrentIndex(0))
        layout.addWidget(logout_btn)

        self.admin_dashboard_widget.setLayout(layout)
        self.central_widget.addWidget(self.admin_dashboard_widget)

    def refresh_admin_dashboard(self):
        stock = self.db.get_current_stock()
        for denom, count in stock.items():
            if denom in self.stock_labels:
                self.stock_labels[denom].setText(str(count))

    def handle_refill(self, denom):
        input_field = self.refill_inputs[denom]
        try:
            count = int(input_field.text())
            if count <= 0:
                raise ValueError()
            self.db.record_refill(denom, count)
            input_field.clear()
            self.refresh_admin_dashboard()
        except ValueError:
            # Optionally show an error message
            pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ATMApp()
    window.show()
    sys.exit(app.exec())
