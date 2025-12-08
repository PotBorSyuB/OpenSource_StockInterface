from PyQt5.QAxContainer import QAxWidget
from PyQt5.QtCore import QObject, pyqtSignal

# -----------------------------
# PyQt 신호만 담당하는 클래스
# -----------------------------
class KiwoomSignals(QObject):
    login = pyqtSignal(bool)
    price = pyqtSignal(dict)
    real = pyqtSignal(dict)
    order = pyqtSignal(dict)
    chejan = pyqtSignal(dict)


# -----------------------------
# 키움 OpenAPI 백엔드
# (COM 이벤트만 처리)
# -----------------------------
class KiwoomBackend(QAxWidget):
    def __init__(self):
        super().__init__()
        self.setControl("KHOPENAPI.KHOpenAPICtrl.1")

        # 시그널 묶음 객체 생성
        self.signals = KiwoomSignals()

        # 이벤트 연결
        self.OnEventConnect.connect(self._on_login)
        self.OnReceiveTrData.connect(self._on_trdata)
        self.OnReceiveRealData.connect(self._on_realdata)
        self.OnReceiveChejanData.connect(self._on_chejan)

        self.account = None
        self.screen_tr = "1000"
        self.screen_real = "2000"

    # -----------------------------
    # 로그인
    # -----------------------------
    def login(self):
        self.dynamicCall("CommConnect()")

    def _on_login(self, errCode):
        if errCode == 0:
            accounts = self.dynamicCall("GetLoginInfo(QString)", "ACCNO").split(";")
            self.account = accounts[0]
            self.signals.login.emit(True)
        else:
            self.signals.login.emit(False)

    # -----------------------------
    # TR 데이터 처리
    # -----------------------------
    def request_price(self, code):
        self.dynamicCall("SetInputValue(QString, QString)", "종목코드", code)
        self.dynamicCall("CommRqData(QString, QString, int, QString)",
                         "opt10001_req", "opt10001", 0, self.screen_tr)

    def _on_trdata(self, screen, rqname, trcode, record, next):
        if rqname == "opt10001_req":
            name = self.dynamicCall("GetCommData(QString, QString, int, QString)",
                                    trcode, rqname, 0, "종목명").strip()
            price = self.dynamicCall("GetCommData(QString, QString, int, QString)",
                                     trcode, rqname, 0, "현재가").strip()
            data = {"name": name, "price": price}
            self.signals.price.emit(data)

    # -----------------------------
    # 실시간 체결
    # -----------------------------
    def register_real(self, code):
        self.dynamicCall("SetRealReg(QString, QString, QString, QString)",
                         self.screen_real, code, "10;11;12;15", "0")

    def _on_realdata(self, code, realType, realData):
        if realType == "주식체결":
            price = self.dynamicCall("GetCommRealData(QString, int)", code, 10).strip()
            change = self.dynamicCall("GetCommRealData(QString, int)", code, 11).strip()
            rate = self.dynamicCall("GetCommRealData(QString, int)", code, 12).strip()
            volume = self.dynamicCall("GetCommRealData(QString, int)", code, 15).strip()
            data = {
                "code": code,
                "price": price,
                "change": change,
                "rate": rate,
                "volume": volume
            }
            self.signals.real.emit(data)

    # -----------------------------
    # 주문 처리
    # -----------------------------
    def send_order(self, order_type, code, qty, price=0):
        result = self.dynamicCall(
            "SendOrder(QString, QString, QString, int, QString, int, int, QString, QString)",
            ["주문", self.screen_tr, self.account,
             order_type, code, qty, price,
             "03" if price == 0 else "00", ""]
        )
        self.signals.order.emit({
            "success": (result == 0),
            "type": order_type,
            "code": code
        })

    # -----------------------------
    # 체결 이벤트
    # -----------------------------
    def _on_chejan(self, gubun, itemCnt, fidList):
        code = self.dynamicCall("GetChejanData(int)", 9001).strip()
        name = self.dynamicCall("GetChejanData(int)", 302).strip()
        price = self.dynamicCall("GetChejanData(int)", 910).strip()
        qty = self.dynamicCall("GetChejanData(int)", 930).strip()
        self.signals.chejan.emit({
            "code": code,
            "name": name,
            "price": price,
            "qty": qty
        })
