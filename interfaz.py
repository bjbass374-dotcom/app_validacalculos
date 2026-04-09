"""
Verificación de Planilla de Cálculos - Calibración de Pesas Patrón
Requiere: PyQt6

Instalación:
    pip install PyQt6

Variables de acceso a los datos capturados (atributos del objeto `app` o ventana principal):
    ─── DUT ────────────────────────────────────────────────────────────
    sel_nominal_dut     → QComboBox  – Valor nominal del DUT
    sel_unidades_dut    → QComboBox  – Unidades del DUT (mg / g / kg)
    dens_dut            → QLineEdit  – Densidad DUT [kg/m³]
    udens_dut           → QLineEdit  – u Densidad DUT (k=1) [kg/m³]
    sel_clase_dut       → QComboBox  – Clase del DUT (E1, E2, F1 …)

    ─── PATRÓN ─────────────────────────────────────────────────────────
    sel_patron          → QComboBox  – Código del patrón

    ─── AUXILIARES ─────────────────────────────────────────────────────
    sel_termo           → QComboBox  – Termohigrómetro
    sel_comparador      → QComboBox  – Comparador

    ─── CONDICIONES INICIALES ──────────────────────────────────────────
    ini_hora            → QTimeEdit  – Hora inicial
    ini_fecha           → QDateEdit  – Fecha inicial
    ini_temp            → QLineEdit  – Temperatura inicial
    ini_hum             → QLineEdit  – Humedad inicial
    ini_pres            → QLineEdit  – Presión atmosférica inicial

    ─── MEDICIONES ─────────────────────────────────────────────────────
    mediciones[fila][col] → QLineEdit  (fila: 0=A1, 1=B1, 2=B2, 3=A2 / col: 0-7)
    delta[col]            → QLineEdit  (readonly, Δm calculado, col: 0-7)
    med_unidades          → QComboBox  – Unidades de las mediciones (mg / g / kg)
    num_ciclos            → QLineEdit  – Número de ciclos (por ahora fijo en 8)

    ─── CONDICIONES FINALES ────────────────────────────────────────────
    fin_temp            → QLineEdit  – Temperatura final
    fin_hum             → QLineEdit  – Humedad final
    fin_pres            → QLineEdit  – Presión atmosférica final

    ─── RESULTADOS ─────────────────────────────────────────────────────
    resultado[0..5]     → QLineEdit  – Resultados del cálculo (readonly)
"""


import sys


from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QGroupBox, QLabel, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QTimeEdit, QDateEdit,
    QFrame, QScrollArea, QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import Qt, QTime, QDate
from PyQt6.QtGui import QFont, QPalette, QColor

import data_TH
import data_patrones
import data_comparadores
import densidad_aire
import masa_abba   # Asegúrate de que el archivo se llame massa_abba.py (con doble 's')


# ─── Paleta de colores ────────────────────────────────────────────────────────
CLR_BG          = "#f0f4f8"
CLR_CARD        = "#ffffff"
CLR_BORDER      = "#e2e8f0"
CLR_TITLE_BG    = "#2d3748"
CLR_TITLE_FG    = "#ffffff"
CLR_PANEL_HDR   = "#4a5568"
CLR_SECTION     = "#718096"
CLR_LABEL       = "#4a5568"
CLR_INPUT_BG    = "#f7fafc"
CLR_INPUT_RO    = "#edf2f7"
CLR_BTN         = "#3182ce"
CLR_BTN_HOV     = "#2c5282"
CLR_DELTA_BG    = "#ebf8ff"
CLR_DELTA_BORDER = "#90cdf4"

STYLE_SHEET = f"""
QMainWindow, QWidget#central {{
    background: {CLR_BG};
}}
QGroupBox {{
    background: {CLR_CARD};
    border: 1px solid {CLR_BORDER};
    border-radius: 10px;
    margin-top: 14px;
    padding: 8px 10px 10px 10px;
    font-weight: 600;
    color: {CLR_PANEL_HDR};
    font-size: 11px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 8px;
    background: {CLR_CARD};
    border-radius: 4px;
    color: {CLR_PANEL_HDR};
    font-size: 11px;
    font-weight: 700;
}}
QLabel.field-label {{
    color: {CLR_LABEL};
    font-size: 11px;
    font-weight: 600;
}}
QLineEdit, QComboBox, QTimeEdit, QDateEdit {{
    background: {CLR_INPUT_BG};
    border: 1px solid #cbd5e0;
    border-radius: 5px;
    padding: 4px 7px;
    font-size: 11px;
    color: #2d3748;
}}
QLineEdit:read-only {{
    background: {CLR_INPUT_RO};
    color: {CLR_LABEL};
}}
QLineEdit[delta="true"] {{
    background: {CLR_DELTA_BG};
    border: 1px solid {CLR_DELTA_BORDER};
    color: #2b6cb0;
    font-weight: 700;
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QTableWidget {{
    background: {CLR_CARD};
    border: 1px solid {CLR_BORDER};
    border-radius: 6px;
    gridline-color: #e2e8f0;
    font-size: 11px;
}}
QTableWidget QHeaderView::section {{
    background: {CLR_PANEL_HDR};
    color: white;
    font-weight: 700;
    font-size: 11px;
    padding: 5px;
    border: none;
}}
QTableWidget QTableWidgetItem {{
    padding: 2px;
}}
QPushButton#btn_calcular {{
    background: {CLR_BTN};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 30px;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
}}
QPushButton#btn_calcular:hover {{
    background: {CLR_BTN_HOV};
}}
QLabel#main_title {{
    color: {CLR_TITLE_FG};
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 1px;
    padding: 14px 20px;
    background: {CLR_TITLE_BG};
    border-radius: 10px;
}}
QLabel#section_title {{
    color: {CLR_SECTION};
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    padding: 6px 0 2px 0;
    border-bottom: 1px solid {CLR_BORDER};
}}
QFrame#separator {{
    background: {CLR_BORDER};
    max-height: 1px;
}}
"""


        

# ─── Helper widgets ────────────────────────────────────────────────────────────

def lbl(text):
    """Etiqueta de campo."""
    l = QLabel(text)
    l.setProperty("class", "field-label")
    l.setStyleSheet(f"color:{CLR_LABEL}; font-size:11px; font-weight:600;")
    return l


def combo(options, placeholder="Seleccione"):
    """QComboBox con placeholder y opciones."""
    c = QComboBox()
    c.addItem(placeholder)
    c.model().item(0).setEnabled(False)
    for o in options:
        c.addItem(str(o))
    return c


def field_row(label_text, widget, layout):
    """Añade una fila label + widget al layout dado."""
    row = QHBoxLayout()
    lb = lbl(label_text)
    lb.setFixedWidth(175)
    row.addWidget(lb)
    row.addWidget(widget)
    layout.addLayout(row)


def ro_input(placeholder="", font_size=13, height=40, bg_color="#e2e8f0", text_color="#1a202c"):
    """QLineEdit de solo lectura con estilo gris plomo y texto oscuro."""
    e = QLineEdit()
    e.setReadOnly(True)
    e.setPlaceholderText(placeholder)
    e.setMinimumHeight(height)
    font = QFont("Segoe UI", font_size, QFont.Weight.Bold)
    e.setFont(font)
    e.setStyleSheet(f"""
        background: {bg_color};
        color: {text_color};
        border: 1px solid #cbd5e0;
        border-radius: 6px;
        padding: 4px 8px;
    """)
    return e


def section_title(text):
    l = QLabel(text.upper())
    l.setObjectName("section_title")
    return l


# ─── Ventana principal ────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Verificación de Planilla de Cálculos")
        self.setMinimumWidth(1050)

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        # Scroll area para contenido largo
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setObjectName("central")
        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)

        scroll.setWidget(content)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

        # ── Título ────────────────────────────────────────────────
        title = QLabel("VERIFICACIÓN DE PLANILLA DE CÁLCULOS")
        title.setObjectName("main_title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # ── Sección de datos (3 columnas) ─────────────────────────
        data_row = QHBoxLayout()
        data_row.setSpacing(14)
        data_row.addWidget(self._card_dut())
        data_row.addWidget(self._card_patron())
        data_row.addWidget(self._card_auxiliares())
        main_layout.addLayout(data_row)

        # ── Panel de mediciones ───────────────────────────────────
        main_layout.addWidget(self._panel_mediciones())

        # ── Botón + resultados ────────────────────────────────────
        main_layout.addWidget(self._panel_resultados())

        main_layout.addStretch()

    # ── Tarjeta DUT ──────────────────────────────────────────────────────────
    def _card_dut(self):
        gb = QGroupBox("DATOS DE DISPOSITIVO BAJO PRUEBA (DUT)")
        lay = QVBoxLayout(gb)
        lay.setSpacing(8)

        self.sel_nominal_dut = combo([1, 2, 5, 10, 20, 50, 100, 200, 500, 1000])
        self.sel_unidades_dut = QComboBox()
        self.sel_unidades_dut.addItems(["mg", "g", "kg"])
        self.sel_unidades_dut.setCurrentText("kg")

        self.dens_dut  = QLineEdit(); self.dens_dut.setPlaceholderText("Ingrese valor")
        self.udens_dut = QLineEdit(); self.udens_dut.setPlaceholderText("Ingrese valor")
        self.sel_clase_dut = combo(["E1", "E2", "F1", "F2", "M1", "M2", "M3"])

        field_row("VALOR NOMINAL",            self.sel_nominal_dut,  lay)
        field_row("UNIDADES",                 self.sel_unidades_dut, lay)
        field_row("DENSIDAD [kg/m³]",         self.dens_dut,         lay)
        field_row("u DENSIDAD [kg/m³] (k=1)", self.udens_dut,        lay)
        field_row("CLASE",                    self.sel_clase_dut,    lay)
        return gb

    # ── Tarjeta Patrón ───────────────────────────────────────────────────────
    def _card_patron(self):
        gb = QGroupBox("DATOS DEL PATRÓN")
        lay = QVBoxLayout(gb)
        lay.setSpacing(8)

        self.sel_patron = combo(["MPR-01", "MPR-02", "MPT-46"])
        field_row("PATRÓN", self.sel_patron, lay)
        return gb

    # ── Tarjeta Auxiliares ───────────────────────────────────────────────────
    def _card_auxiliares(self):
        gb = QGroupBox("DISPOSITIVOS AUXILIARES")
        lay = QVBoxLayout(gb)
        lay.setSpacing(8)

        self.sel_termo      = combo(["MEA-12", "MEA-20", "TH-LM-05"])
        self.sel_comparador = combo(["MEA-18", "MEA-14", "MEA-28", "MEA-02"])

        field_row("TERMOHIGRÓMETRO", self.sel_termo,      lay)
        field_row("COMPARADOR",      self.sel_comparador, lay)
        lay.addStretch()
        return gb

    # ── Panel de mediciones ──────────────────────────────────────────────────
    def _panel_mediciones(self):
        gb = QGroupBox("DATOS DE MEDICIÓN")
        lay = QVBoxLayout(gb)
        lay.setSpacing(10)

        # Condiciones iniciales
        lay.addWidget(section_title("Condiciones Iniciales"))
        row_ci = QHBoxLayout()
        self.ini_hora  = QTimeEdit(); self.ini_hora.setDisplayFormat("HH:mm")
        self.ini_fecha = QDateEdit(); self.ini_fecha.setCalendarPopup(True)
        self.ini_fecha.setDate(QDate.currentDate())
        self.ini_temp  = QLineEdit(); self.ini_temp.setPlaceholderText("°C")
        self.ini_hum   = QLineEdit(); self.ini_hum.setPlaceholderText("%HR")
        self.ini_pres  = QLineEdit(); self.ini_pres.setPlaceholderText("hPa")

        for lb, wg in [("Hora:", self.ini_hora), ("Fecha:", self.ini_fecha),
                       ("Temperatura:", self.ini_temp), ("Humedad:", self.ini_hum),
                       ("Pres. Atm.:", self.ini_pres)]:
            row_ci.addWidget(lbl(lb))
            row_ci.addWidget(wg)
            row_ci.addSpacing(8)
        lay.addLayout(row_ci)

        # ─── Fila: título + ciclos + unidades ─────────────────────
        cyc_row = QHBoxLayout()
        cyc_row.addWidget(section_title("MEDICIONES"))
        cyc_row.addStretch()

        # Ciclos
        cyc_row.addWidget(lbl("Ciclos:"))
        self.num_ciclos = QLineEdit("8")
        self.num_ciclos.setFixedWidth(50)
        cyc_row.addWidget(self.num_ciclos)
        cyc_row.addSpacing(15)

        # Unidades de medición
        cyc_row.addWidget(lbl("Unidades:"))
        self.med_unidades = QComboBox()
        self.med_unidades.addItems(["mg", "g", "kg"])
        self.med_unidades.setCurrentText("g")
        cyc_row.addWidget(self.med_unidades)

        cyc_row.addStretch()
        lay.addLayout(cyc_row)

        # Tabla de mediciones
        FILAS   = ["A", "B", "B", "A", "Δm"]
        CICLOS  = 8
        self.tabla = QTableWidget(5, CICLOS)
        self.tabla.setVerticalHeaderLabels(FILAS)
        self.tabla.setHorizontalHeaderLabels([f"Ciclo {i+1}" for i in range(CICLOS)])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.tabla.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tabla.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        #self.tabla.setFixedHeight(185)

        # Matrices de acceso directo
        self.mediciones = [[None]*CICLOS for _ in range(4)]
        self.delta      = [None]*CICLOS

        for col in range(CICLOS):
            for row in range(4):
                e = QLineEdit()
                e.setAlignment(Qt.AlignmentFlag.AlignCenter)
                e.setStyleSheet("background:transparent; border:none;")
                e.textChanged.connect(self._calc_delta)
                self.mediciones[row][col] = e
                self.tabla.setCellWidget(row, col, e)
            # Δm
            d = QLineEdit()
            d.setReadOnly(True)
            d.setAlignment(Qt.AlignmentFlag.AlignCenter)
            d.setProperty("delta", "true")
            d.setStyleSheet(f"background:{CLR_DELTA_BG}; border:1px solid {CLR_DELTA_BORDER};"
                            f"color:#2b6cb0; font-weight:700; border-radius:3px;")
            d.setPlaceholderText("—")
            self.delta[col] = d
            self.tabla.setCellWidget(4, col, d)

        lay.addWidget(self.tabla)

        # Condiciones finales
        lay.addWidget(section_title("Condiciones Finales"))
        row_cf = QHBoxLayout()
        self.fin_temp = QLineEdit(); self.fin_temp.setPlaceholderText("°C")
        self.fin_hum  = QLineEdit(); self.fin_hum.setPlaceholderText("%HR")
        self.fin_pres = QLineEdit(); self.fin_pres.setPlaceholderText("hPa")

        for lb, wg in [("Temperatura:", self.fin_temp),
                       ("Humedad:", self.fin_hum),
                       ("Pres. Atm.:", self.fin_pres)]:
            row_cf.addWidget(lbl(lb))
            row_cf.addWidget(wg)
            row_cf.addSpacing(8)
        lay.addLayout(row_cf)

        return gb

    # ── Panel resultados ─────────────────────────────────────────────────────
    def _panel_resultados(self):
        gb = QGroupBox("RESULTADOS")
        lay = QVBoxLayout(gb)

        # Botón calcular
        btn_lay = QHBoxLayout()
        self.btn_calcular = QPushButton("CALCULAR")
        self.btn_calcular.setObjectName("btn_calcular")
        self.btn_calcular.clicked.connect(self.ejecutar_calculo)
        btn_lay.addWidget(self.btn_calcular)
        btn_lay.addStretch()
        lay.addLayout(btn_lay)

        # Resultados principales (6 campos)
        self.resultado = [ro_input(font_size=14, height=45) for _ in range(6)]
        for row_i in range(2):
            row_lay = QHBoxLayout()
            for col_i in range(3):
                idx = row_i * 3 + col_i
                row_lay.addWidget(lbl(f"Resultado {idx+1}:"))
                row_lay.addWidget(self.resultado[idx])
            lay.addLayout(row_lay)

        # Separador visual
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        lay.addWidget(line)

        # Componentes de incertidumbre
        lay.addWidget(section_title("COMPONENTES DE INCERTIDUMBRE (mg)"))
        self.comp_incertidumbre = []
        comp_labels = ["u_w (proceso)", "u_m_cr (patrón)", "u_deriva_r (deriva)",
                    "u_cb (empuje)", "u_d (division)", "u_E (excentricidad)"]
        # Distribuir en 2 filas de 3 columnas
        for row_i in range(2):
            row_lay = QHBoxLayout()
            for col_i in range(3):
                idx = row_i * 3 + col_i
                lb = lbl(comp_labels[idx])
                lb.setFixedWidth(150)
                row_lay.addWidget(lb)
                entry = ro_input(font_size=12, height=30, bg_color="#edf2f7")
                self.comp_incertidumbre.append(entry)
                row_lay.addWidget(entry)
            lay.addLayout(row_lay)

        return gb

    # ── Lógica: cálculo de Δm ────────────────────────────────────────────────
    def _calc_delta(self):
        """Calcula Δm = ((A1+A2)/2 - (B1+B2)/2) para cada ciclo."""
        for col in range(8):
            try:
                a1 = float(self.mediciones[0][col].text())
                b1 = float(self.mediciones[1][col].text())
                b2 = float(self.mediciones[2][col].text())
                a2 = float(self.mediciones[3][col].text())
                dm = ((b1 + b2) / 2)-((a1 + a2) / 2) 
                self.delta[col].setText(f"{dm:.6g}")
            except ValueError:
                self.delta[col].clear()

    # ── Lógica principal: botón CALCULAR ─────────────────────────────────────
    def ejecutar_calculo(self):
        """
        Calcula:
        1. Densidad del aire por Monte Carlo (media e incertidumbre)
        2. Masa convencional del DUT por Monte Carlo (método ABBA)
        """
        # ---------- 1. Condiciones ambientales promedio ----------
        try:
            t_ini = float(self.ini_temp.text())
            t_fin = float(self.fin_temp.text())
            t_avg = (t_ini + t_fin) / 2.0
        except (ValueError, TypeError):
            t_avg = None
        try:
            h_ini = float(self.ini_hum.text())
            h_fin = float(self.fin_hum.text())
            h_avg = (h_ini + h_fin) / 2.0
        except (ValueError, TypeError):
            h_avg = None
        try:
            p_ini = float(self.ini_pres.text())
            p_fin = float(self.fin_pres.text())
            p_avg = (p_ini + p_fin) / 2.0
        except (ValueError, TypeError):
            p_avg = None

        if None in (t_avg, h_avg, p_avg):
            print("Error: Faltan condiciones ambientales (temp, humedad o presión).")
            return

        # ---------- 2. Incertidumbres del termohigrómetro ----------
        termo = self.sel_termo.currentText()
        if termo not in data_TH.TERMOHIGROMETROS:
            print(f"Termohigrómetro '{termo}' no encontrado.")
            return
        th_data = data_TH.TERMOHIGROMETROS[termo]
        u_t = th_data["u_t"]
        u_h = th_data["u_hr"]
        u_p = th_data["u_p"]

        # ---------- 3. Densidad del aire (Monte Carlo) ----------
        rho_a, u_rho_a = densidad_aire.monte_carlo_density(
            t_avg, h_avg, p_avg, u_t, u_h, u_p, N=10000
        )
        self.resultado[0].setText(f"ρ_aire = {rho_a:.6f} kg/m³")
        self.resultado[1].setText(f"u(ρ_aire) = {u_rho_a:.6f} kg/m³")
        self.resultado[2].setText("N_MC = 100000")

        # ---------- 4. Datos del patrón (misma masa nominal que el DUT) ----------
        patron_cod = self.sel_patron.currentText()
        if patron_cod not in data_patrones.PATRONES:
            print(f"Patrón '{patron_cod}' no encontrado.")
            return
        patron = data_patrones.PATRONES[patron_cod]

        try:
            nominal_val = float(self.sel_nominal_dut.currentText())
        except ValueError:
            print("Valor nominal del DUT no válido.")
            return
        unidad_dut = self.sel_unidades_dut.currentText()

        # Construir clave (ej: "5g", "100mg", "2kg")
        if nominal_val.is_integer():
            nominal_int = int(nominal_val)
        else:
            nominal_int = nominal_val
        key = f"{nominal_int}{unidad_dut}"
        if key not in patron["pesas"]:
            print(f"Patrón {patron_cod} no tiene una pesa de {key}.")
            return
        peso_patron = patron["pesas"][key]
        m_cr = peso_patron["m_cr"]
        u_cr = peso_patron["u_cr"]
        deriva_r = peso_patron["deriva_r"]
        rho_a1 = peso_patron["rho_a1"]
        rho_r = peso_patron["rho_r"]
        u_rho_r = peso_patron["u_rho_r"]


        # ---------- 5. Datos del DUT (densidad) ----------
        try:
            rho_t = float(self.dens_dut.text())
            u_rho_t = float(self.udens_dut.text())
        except (ValueError, TypeError):
            print("Faltan densidad del DUT o su incertidumbre.")
            return

        # ---------- 6. Mediciones (convertir a kg) ----------
        unidad_med = self.med_unidades.currentText()
        if unidad_med == "mg":
            factor = 1e-6
        elif unidad_med == "g":
            factor = 1e-3
        else:
            factor = 1.0

        ciclos = []
        num_cols = self.tabla.columnCount()
        for col in range(num_cols):
            try:
                a1 = float(self.mediciones[0][col].text()) * factor
                b1 = float(self.mediciones[1][col].text()) * factor
                b2 = float(self.mediciones[2][col].text()) * factor
                a2 = float(self.mediciones[3][col].text()) * factor
                ciclos.append([a1, b1, b2, a2])
            except (ValueError, TypeError):
                print(f"Ciclo {col+1} incompleto, se omite.")
                continue

        if len(ciclos) == 0:
            print("No hay ciclos válidos para calcular masa convencional.")
            return
        
        #----Datos del comparador----------------
        # Obtener el código del comparador seleccionado en la interfaz
        comparador_cod = self.sel_comparador.currentText()   # Ajusta el nombre del combo box

        # Verificar que exista en el diccionario de comparadores
        if comparador_cod not in data_comparadores.COMPARADORES:
            print(f"Comparador '{comparador_cod}' no encontrado.")
            return

        # Obtener el diccionario del comparador
        comparador = data_comparadores.COMPARADORES[comparador_cod]

        # Extraer los valores deseados
        d = comparador["d"]
        Ecc = comparador["Ecc"]




        # ---------- 7. Cálculo de masa convencional (Monte Carlo) ----------
        # Usamos N=100000 iteraciones
        m_ct, u_m_ct, u_w, u_m_cr, u_der_cr, u_cb, u_d, u_E = masa_abba.calculo_masa_abba(
            m_cr=m_cr, u_cr=u_cr, deriva_r=deriva_r, rho_a1=rho_a1,
            rho_t=rho_t, u_rho_t=u_rho_t,
            rho_r=rho_r, u_rho_r=u_rho_r,
            rho_a=rho_a, u_rho_a=u_rho_a,
            d=d, Ecc=Ecc,
            mediciones=ciclos,
        )
        
        # Convertir cada componente a mg (multiplicar por 1e6)
        self.comp_incertidumbre[0].setText(f"{u_w*1e6:.6f}")
        self.comp_incertidumbre[1].setText(f"{u_m_cr*1e6:.6f}")
        self.comp_incertidumbre[2].setText(f"{u_der_cr*1e6:.6f}")
        self.comp_incertidumbre[3].setText(f"{u_cb*1e6:.6f}")
        self.comp_incertidumbre[4].setText(f"{u_d*1e6:.6f}")
        self.comp_incertidumbre[5].setText(f"{u_E*1e6:.6f}")

        if m_ct is None:
            print("Error en el cálculo de masa convencional.")
            return

        # Convertir masa convencional a la unidad del DUT
        unidad_dut = self.sel_unidades_dut.currentText()
        if unidad_dut == "mg":
            masa_mostrar = m_ct * 1e6
            unidad_masa = "mg"
        elif unidad_dut == "g":
            masa_mostrar = m_ct * 1e3
            unidad_masa = "g"
        else:   # kg
            masa_mostrar = m_ct
            unidad_masa = "kg"

        # Incertidumbre siempre en mg (1 kg = 1e6 mg)
        u_mg = u_m_ct * 1e6

        self.resultado[3].setText(f"Masa convencional = {masa_mostrar:.6f} {unidad_masa}")
        self.resultado[4].setText(f"u(masa) = {u_mg:.6f} mg")
        self.resultado[5].setText("k = 1")


# ─── Entry point ──────────────────────────────────────────────────────────────

def main():
    print("Iniciando aplicación...")
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE_SHEET)
    app.setFont(QFont("Segoe UI", 10))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    # 1. Crear la aplicación (necesaria para cualquier widget)
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE_SHEET)
    app.setFont(QFont("Segoe UI", 10))

    # 2. Diálogo de contraseña
    from PyQt6.QtWidgets import QInputDialog, QLineEdit
    password, ok = QInputDialog.getText(
        None, "Acceso restringido", "Ingrese la contraseña:",
        QLineEdit.EchoMode.Password
    )
    if not ok or password != "labmasa2026":
        print("Contraseña incorrecta. Acceso denegado.")
        sys.exit(1)  # Sale sin mostrar la ventana principal

    # 3. Si la contraseña es correcta, crear y mostrar la ventana
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
    main()