import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QLabel, QPushButton, QTextEdit, QGroupBox
)
from PyQt5.QtCore import Qt

from kiwoom_backend import KiwoomBackend


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("키움증권 실시간 주가 + 매매 프로그램")
        self.resize(900, 600)

        # 백엔드 객체
        self.backend = KiwoomBackend()

        # UI 구성
        self._init_ui()

        # 백엔드 시그널 연결
        self._connect_signals()

        # 프로그램 켜지면 자동 로그인 시도
        self.log("프로그램 시작됨. [로그인] 버튼을 눌러 접속하세요.")

    # --------------------------
    # UI 구성
    # --------------------------
    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout()
        central.setLayout(main_layout)

        # 상단: 로그인/계좌 상태
        top_layout = QHBoxLayout()
        self.label_login = QLabel("로그인 상태: ❌ 미접속")
        self.label_login.setStyleSheet("font-weight: bold; color: red;")
        self.label_account = QLabel("계좌번호: -")
        top_layout.addWidget(self.label_login)
        top_layout.addWidget(self.label_account)
        top_layout.addStretch()

        self.btn_login = QPushButton("로그인")
        top_layout.addWidget(self.btn_login)

        main_layout.addLayout(top_layout)

        # 중단: 종목 / 주문 / 시세
        middle_layout = QHBoxLayout()
        main_layout.addLayout(middle_layout)

        # ▶ 왼쪽: 종목/주문 입력 영역
        left_box = QGroupBox("종목 / 주문 입력")
        left_layout = QFormLayout()
        left_box.setLayout(left_layout)

        self.edit_code = QLineEdit()
        self.edit_code.setPlaceholderText("예: 005930 (삼성전자)")
        left_layout.addRow("종목코드", self.edit_code)

        self.edit_qty = QLineEdit()
        self.edit_qty.setPlaceholderText("예: 10")
        left_layout.addRow("수량", self.edit_qty)

        btn_row = QHBoxLayout()
        self.btn_request_price = QPushButton("현재가 조회")
        self.btn_start_real = QPushButton("실시간 시작")
        btn_row.addWidget(self.btn_request_price)
        btn_row.addWidget(self.btn_start_real)
        left_layout.addRow(btn_row)

        order_btn_row = QHBoxLayout()
        self.btn_buy = QPushButton("시장가 매수")
        self.btn_sell = QPushButton("시장가 매도")
        order_btn_row.addWidget(self.btn_buy)
        order_btn_row.addWidget(self.btn_sell)
        left_layout.addRow(order_btn_row)

        middle_layout.addWidget(left_box, 2)

        # ▶ 오른쪽: 현재가/실시간 정보
        right_box = QGroupBox("시세 정보")
        right_layout = QFormLayout()
        right_box.setLayout(right_layout)

        self.label_name = QLabel("-")
        self.label_price = QLabel("-")
        self.label_change = QLabel("-")
        self.label_rate = QLabel("-")
        self.label_volume = QLabel("-")

        right_layout.addRow("종목명", self.label_name)
        right_layout.addRow("현재가", self.label_price)
        right_layout.addRow("전일대비", self.label_change)
        right_layout.addRow("등락률", self.label_rate)
        right_layout.addRow("거래량", self.label_volume)

        middle_layout.addWidget(right_box, 3)

        # 하단: 로그창
        log_box = QGroupBox("로그 / 체결내역")
        log_layout = QVBoxLayout()
        log_box.setLayout(log_layout)

        self.text_log = QTextEdit()
        self.text_log.setReadOnly(True)
        log_layout.addWidget(self.text_log)

        main_layout.addWidget(log_box, 3)

        # 버튼 스타일 약간 꾸미기
        self.btn_buy.setStyleSheet("background-color: #ffdddd;")
        self.btn_sell.setStyleSheet("background-color: #ddddff;")
        self.btn_start_real.setStyleSheet("background-color: #ddffdd;")

    # --------------------------
    # 백엔드 신호 연결
    # --------------------------
    def _connect_signals(self):
        self.btn_login.clicked.connect(self.on_login_clicked)
        self.btn_request_price.clicked.connect(self.on_request_price_clicked)
        self.btn_start_real.clicked.connect(self.on_start_real_clicked)
        self.btn_buy.clicked.connect(self.on_buy_clicked)
        self.btn_sell.clicked.connect(self.on_sell_clicked)

        # 백엔드 → 프론트
        self.backend.signals.login.connect(self.on_login_result)
        self.backend.signals.price.connect(self.on_price_update)
        self.backend.signals.real.connect(self.on_real_update)
        self.backend.signals.order.connect(self.on_order_result)
        self.backend.signals.chejan.connect(self.on_chejan_update)

    # --------------------------
    # 로그 출력
    # --------------------------
    def log(self, msg: str):
        self.text_log.append(msg)
        # 자동 스크롤 맨 아래로
        self.text_log.moveCursor(self.text_log.textCursor().End)

    # --------------------------
    # 버튼 핸들러
    # --------------------------
    def on_login_clicked(self):
        self.log("[로그인] 버튼 클릭됨. 키움 OpenAPI+ 로그인 시도...")
        self.backend.login()

    def on_request_price_clicked(self):
        code = self.edit_code.text().strip()
        if not code:
            self.log("⚠ 종목코드를 입력하세요.")
            return
        self.log(f"[현재가 조회] {code} 요청")
        self.backend.request_price(code)

    def on_start_real_clicked(self):
        code = self.edit_code.text().strip()
        if not code:
            self.log("⚠ 종목코드를 입력하세요.")
            return
        self.log(f"[실시간 등록] {code} 실시간 체결 등록")
        self.backend.register_real(code)

    def on_buy_clicked(self):
        code = self.edit_code.text().strip()
        qty_text = self.edit_qty.text().strip()
        if not code or not qty_text:
            self.log("⚠ 종목코드와 수량을 모두 입력하세요.")
            return
        try:
            qty = int(qty_text)
        except ValueError:
            self.log("⚠ 수량은 숫자로 입력하세요.")
            return

        self.log(f"[매수 주문] 종목: {code}, 수량: {qty}, 시장가")
        # order_type 1 = 신규매수
        self.backend.send_order(1, code, qty, 0)

    def on_sell_clicked(self):
        code = self.edit_code.text().strip()
        qty_text = self.edit_qty.text().strip()
        if not code or not qty_text:
            self.log("⚠ 종목코드와 수량을 모두 입력하세요.")
            return
        try:
            qty = int(qty_text)
        except ValueError:
            self.log("⚠ 수량은 숫자로 입력하세요.")
            return

        self.log(f"[매도 주문] 종목: {code}, 수량: {qty}, 시장가")
        # order_type 2 = 신규매도
        self.backend.send_order(2, code, qty, 0)

    # --------------------------
    # 백엔드 시그널 콜백
    # --------------------------
    def on_login_result(self, success: bool):
        if success:
            self.label_login.setText("로그인 상태: ✅ 연결됨")
            self.label_login.setStyleSheet("font-weight: bold; color: green;")
            self.label_account.setText(f"계좌번호: {self.backend.account}")
            self.log(f"✅ 로그인 성공. 계좌번호: {self.backend.account}")
        else:
            self.label_login.setText("로그인 상태: ❌ 실패")
            self.label_login.setStyleSheet("font-weight: bold; color: red;")
            self.log("❌ 로그인 실패. HTS에서 OpenAPI 사용 가능 여부 확인 필요.")

    def on_price_update(self, data: dict):
        # { "name": ..., "price": ... }
        name = data.get("name", "-")
        price = data.get("price", "-")

        self.label_name.setText(name)
        self.label_price.setText(price)
        self.log(f"[현재가 수신] {name} / {price}")

    def on_real_update(self, data: dict):
        # { "code", "price", "volume", "change", "rate" }
        price = data.get("price", "-")
        volume = data.get("volume", "-")
        change = data.get("change", "-")
        rate = data.get("rate", "-")

        self.label_price.setText(price)
        self.label_change.setText(change)
        self.label_rate.setText(rate)
        self.label_volume.setText(volume)

        self.log(f"[실시간] 가격: {price}, 전일대비: {change}, 등락률: {rate}, 거래량: {volume}")

    def on_order_result(self, data: dict):
        # { "success": bool, "type": order_type, "code": code }
        success = data.get("success", False)
        order_type = data.get("type", 0)
        code = data.get("code", "")

        type_str = "매수" if order_type == 1 else "매도"

        if success:
            self.log(f"✅ [{type_str} 주문 전송 성공] 종목: {code}")
        else:
            self.log(f"❌ [{type_str} 주문 전송 실패] 종목: {code} (에러코드 확인 필요)")

    def on_chejan_update(self, data: dict):
        # { "code", "name", "price", "qty" }
        code = data.get("code", "")
        name = data.get("name", "")
        price = data.get("price", "")
        qty = data.get("qty", "")

        self.log(f"[체결] {name}({code}) / 가격: {price} / 수량: {qty}")


if __name__ == "__main__":
    # ✅ 반드시 32bit Python + Windows + 키움 OpenAPI+ 설치 환경
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
