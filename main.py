import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QPushButton, QLabel, QLineEdit, QTextEdit, QStackedWidget, 
                            QScrollArea, QFrame, QGridLayout, QComboBox, QSizePolicy, 
                            QStyledItemDelegate, QStyle, QListView, QProgressBar)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QRectF
from PyQt6.QtGui import QCursor, QShortcut, QKeySequence, QPainter, QColor, QPainterPath, QLinearGradient, QIcon, QPixmap
from data_service import DataService
from security_engine import SecurityEngine

# ================= 1. 品牌 Logo 绘图组件 (渐变强化版) =================
class NestLogo(QWidget):
    def __init__(self, parent=None, size=40):
        super().__init__(parent)
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        painter = QPainter(self)
        self.draw_logo(painter, self.width(), self.height())

    @staticmethod
    def draw_logo(painter, w, h):
        """核心绘图逻辑：绘制具有渐变质感的环形图标"""
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 增加微小的内边距，防止贴边被裁剪
        margin = w * 0.05
        rect = QRectF(margin, margin, w - 2*margin, h - 2*margin)
        
        path = QPainterPath()
        # 外层圆角矩形比例：0.25 产生硬朗但不锐利的现代感
        outer_radius = w * 0.25
        path.addRoundedRect(rect, outer_radius, outer_radius)
        
        # 内层镂空孔洞比例
        hole_size = w * 0.42
        hole_rect = QRectF((w-hole_size)/2, (h-hole_size)/2, hole_size, hole_size)
        path.addRoundedRect(hole_rect, hole_size*0.25, hole_size*0.25)
        
        # --- 精修渐变：从左上角到右下角的三色阶线性渐变 ---
        gradient = QLinearGradient(0, 0, w, h)
        gradient.setColorAt(0.0, QColor("#60a5fa"))  # 亮蓝色：顶部受光面
        gradient.setColorAt(0.4, QColor("#3b82f6"))  # 标准蓝色：中间基色
        gradient.setColorAt(1.0, QColor("#1d4ed8"))  # 深蓝色：底部阴影面
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        
        # 使用 simplified 渲染，确保镂空（Hole）逻辑正确
        painter.drawPath(path.simplified())

# ================= 2. 交互代理与通用组件 =================
class NoFocusDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        if option.state & QStyle.StateFlag.State_HasFocus:
            option.state = option.state ^ QStyle.StateFlag.State_HasFocus
        super().paint(painter, option, index)

class Toast(QFrame):
    def __init__(self, parent, message, color="#3b82f6"):
        super().__init__(parent)
        self.setFixedWidth(280); self.setFixedHeight(45); self.setObjectName("Toast")
        self.setStyleSheet(f"#Toast {{ background: {color}; border-radius: 12px; color: white; }}")
        layout = QHBoxLayout(self); label = QLabel(message); label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-weight: bold; border: none; background: transparent;")
        layout.addWidget(label); self.move((parent.width() - self.width()) // 2, -50)
        self.anim = QPropertyAnimation(self, b"pos"); self.anim.setDuration(400); self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.setEndValue(QPoint((parent.width() - self.width()) // 2, 30))
        self.show(); self.anim.start()
        QTimer.singleShot(2000, self.fade_out)
    def fade_out(self):
        self.anim_back = QPropertyAnimation(self, b"pos"); self.anim_back.setDuration(400)
        self.anim_back.setEndValue(QPoint(self.x(), -50)); self.anim_back.finished.connect(self.deleteLater); self.anim_back.start()

class CustomConfirmDialog(QWidget):
    def __init__(self, parent, title, message, on_confirm):
        super().__init__(parent)
        self.on_confirm = on_confirm; self.setFixedSize(parent.size())
        mask = QLabel(self); mask.setFixedSize(self.size()); mask.setStyleSheet("background: rgba(0, 0, 0, 0.75);")
        card = QFrame(self); card.setFixedSize(360, 200); card.setObjectName("ConfirmCard")
        card.setStyleSheet("#ConfirmCard { background: #16161a; border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; }")
        card.move((self.width()-360)//2, (self.height()-200)//2)
        layout = QVBoxLayout(self.card); layout.setContentsMargins(25, 25, 25, 25)
        t_lbl = QLabel(title); t_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #fff; border: none; background: transparent;"); layout.addWidget(t_lbl)
        m_lbl = QLabel(message); m_lbl.setStyleSheet("color: #888; border: none; background: transparent;"); m_lbl.setWordWrap(True); layout.addWidget(m_lbl)
        btn_lay = QHBoxLayout(); cancel = QPushButton("取消"); cancel.setStyleSheet("background: #2a2a2e; color: #aaa; border-radius: 10px; height: 38px;")
        cancel.clicked.connect(self.deleteLater); d_btn = QPushButton("确定操作")
        d_btn.setStyleSheet("background: #ef4444; color: white; border-radius: 10px; height: 38px; font-weight: bold;")
        d_btn.clicked.connect(self.do_confirm); btn_lay.addWidget(cancel); btn_lay.addWidget(d_btn); layout.addLayout(btn_lay); self.show()
    def do_confirm(self): self.on_confirm(); self.deleteLater()

# ================= 3. 分类按钮与卡片组件 =================
class CategoryButton(QPushButton):
    def __init__(self, name, color, is_active=False, parent=None):
        super().__init__(parent)
        self.category_name, self.category_color, self.is_active = name, color, is_active
        self.parent_window = parent
        self.setFixedHeight(48); self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        layout = QHBoxLayout(self); layout.setContentsMargins(20, 0, 10, 0)
        self.dot = QLabel("●"); self.dot.setStyleSheet(f"color: {self.category_color}; font-size: 14px; border: none; background: transparent;")
        self.txt = QLabel(self.category_name); self.txt.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(self.dot); layout.addWidget(self.txt); layout.addStretch(); self._update_style()
    def _update_style(self):
        if self.is_active:
            self.setStyleSheet("QPushButton { background: rgba(59, 130, 246, 0.12); border-radius: 12px; border: none; }")
            self.txt.setStyleSheet("color: #3b82f6; font-size: 13px; font-weight: bold; background: transparent; border: none;")
        else:
            self.setStyleSheet("QPushButton { background: transparent; border-radius: 12px; border: none; } QPushButton:hover { background: rgba(255, 255, 255, 0.05); }")
            self.txt.setStyleSheet("color: #525252; font-size: 13px; background: transparent; border: none;")
    def set_active(self, active): self.is_active = active; self._update_style()
    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if self.parent_window: self.parent_window.switch_category(self)

class PasswordCard(QFrame):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.data, self.parent_window = data, parent
        self.setFixedHeight(95); self.setObjectName("PCard")
        self.setStyleSheet("#PCard { background: rgba(255, 255, 255, 8); border: 1px solid rgba(255, 255, 255, 12); border-radius: 24px; } #PCard:hover { background: rgba(255, 255, 255, 18); border-color: rgba(255, 255, 255, 30); }")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        l = QHBoxLayout(self); l.setContentsMargins(24, 0, 24, 0); l.setSpacing(20)
        icon = QLabel(data['site_name'][0].upper()); icon.setFixedSize(52, 52); icon.setStyleSheet('background: rgba(255, 255, 255, 12); border-radius: 16px; font-size: 22px; font-weight: bold; color: #60a5fa; border: none;')
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter); info = QVBoxLayout(); info.setSpacing(2); info.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        site = QLabel(data['site_name']); site.setStyleSheet('font-size: 16px; font-weight: bold; color: #e5e5e5; border: none; background: transparent;')
        user = QLabel(data['username']); user.setStyleSheet('font-size: 12px; color: #525252; border: none; background: transparent;')
        info.addWidget(site); info.addWidget(user); l.addWidget(icon); l.addLayout(info); l.addStretch()
        hint = QLabel('点击查看'); hint.setStyleSheet('font-size: 10px; color: rgba(59, 130, 246, 0.4); text-transform: uppercase; border: none; background: transparent;'); l.addWidget(hint)
    def mousePressEvent(self, event):
        if self.parent_window: self.parent_window.show_detail_page(self.data['id'])

class AddCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(95); self.setObjectName("ACard")
        self.setStyleSheet("#ACard { background: rgba(59, 130, 246, 0.02); border: 1.5px dashed rgba(59, 130, 246, 80); border-radius: 24px; } #ACard:hover { background: rgba(59, 130, 246, 0.08); border-color: rgba(59, 130, 246, 200); }")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        l = QVBoxLayout(self); lbl = QLabel('+ 录入新的安全凭证'); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet('font-size: 14px; font-weight: bold; color: rgba(59, 130, 246, 200); border: none; background: transparent;')
        l.addWidget(lbl); self.parent_window = parent
    def mousePressEvent(self, event):
        if self.parent_window: self.parent_window.show_add_page()

# ================= 4. 主窗口 =================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.security_engine, self.data_service = None, None
        self.current_account_id, self.editing_id = None, None
        self.category_buttons = []
        self.clipboard_timer = QTimer()
        self.clipboard_remaining = 300
        self.init_ui()
        self.show_unlock_dialog()

    def init_ui(self):
        self.setWindowTitle('KeyNest 密钥巢')
        self.setMinimumSize(1100, 720)
        app_icon = self.generate_app_icon(); self.setWindowIcon(app_icon); QApplication.instance().setWindowIcon(app_icon)
        self.central_widget = QWidget(); self.central_widget.setObjectName("CW")
        self.central_widget.setStyleSheet('#CW { background: #0c0c0e; border: none; }')
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget); self.main_layout.setContentsMargins(0, 0, 0, 0); self.main_layout.setSpacing(0)
        self._init_sidebar(); self._init_content()

    def generate_app_icon(self):
        """生成支持渐变的任务栏和窗口图标"""
        size = 256; pix = QPixmap(size, size); pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix); NestLogo.draw_logo(p, size, size); p.end(); return QIcon(pix)

    def _init_sidebar(self):
        self.sidebar = QWidget(); self.sidebar.setFixedWidth(260); self.sidebar.setObjectName("Sidebar")
        self.sidebar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.sidebar.setStyleSheet('#Sidebar { background: #121215; border-right: 1px solid rgba(255,255,255,0.05); }')
        lay = QVBoxLayout(self.sidebar); lay.setContentsMargins(0, 40, 0, 20)
        logo_lay = QHBoxLayout(); logo_lay.setContentsMargins(32, 0, 0, 0)
        self.logo_icon = NestLogo(self, size=32)
        txt = QLabel('密钥巢'); txt.setStyleSheet('font-size: 18px; font-weight: bold; color: #fff; letter-spacing: 0.15em; border: none; background: transparent;')
        logo_lay.addWidget(self.logo_icon); logo_lay.addSpacing(10); logo_lay.addWidget(txt); lay.addLayout(logo_lay); lay.addSpacing(48)
        self.cat_cont = QWidget(); self.cat_lay = QVBoxLayout(self.cat_cont); self.cat_lay.setContentsMargins(12, 0, 12, 0); self.cat_lay.setSpacing(4); lay.addWidget(self.cat_cont); lay.addStretch()
        self.add_cat_btn = QPushButton('+ 新建分类标签'); self.add_cat_btn.setFixedHeight(48); self.add_cat_btn.setStyleSheet('QPushButton { background: transparent; border: 1px dashed rgba(255,255,255,0.05); border-radius: 12px; margin: 0 16px 20px 16px; font-size: 11px; color: #525252; }')
        self.add_cat_btn.clicked.connect(self.toggle_add_category); lay.addWidget(self.add_cat_btn)
        self.add_cat_in = QLineEdit(); self.add_cat_in.setFixedHeight(40); self.add_cat_in.setStyleSheet('background: #000; color: #fff; border: 1px solid #3b82f6; border-radius: 10px; margin: 0 16px 20px 16px; padding: 0 10px;'); self.add_cat_in.hide(); self.add_cat_in.returnPressed.connect(self.save_new_category); lay.addWidget(self.add_cat_in); self.main_layout.addWidget(self.sidebar)

    def _init_content(self):
        self.stacked = QStackedWidget(); self.stacked.setStyleSheet('background: transparent;')
        self.list_view = self._create_list_view(); self.add_view = self._create_add_view(); self.detail_view = self._create_detail_view()
        self.stacked.addWidget(self.list_view); self.stacked.addWidget(self.add_view); self.stacked.addWidget(self.detail_view)
        self.main_layout.addWidget(self.stacked)

    def _create_list_view(self):
        v = QWidget(); l = QVBoxLayout(v); l.setContentsMargins(40, 40, 40, 0)
        sb = QFrame(); sb.setFixedHeight(56); sb.setStyleSheet('background: rgba(255,255,255,0.05); border-radius: 16px;')
        sl = QHBoxLayout(sb); self.search_in = QLineEdit(); self.search_in.setPlaceholderText('搜索凭证...'); self.search_in.setStyleSheet('background: transparent; border: none; color: #fff; font-size: 14px;'); self.search_in.textChanged.connect(self.filter_accounts); sl.addWidget(self.search_in); l.addWidget(sb)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setStyleSheet('border: none; background: transparent;')
        self.acc_cont = QWidget(); self.acc_lay = QVBoxLayout(self.acc_cont); self.acc_lay.setContentsMargins(0, 20, 0, 20); self.acc_lay.setSpacing(20); self.acc_lay.setAlignment(Qt.AlignmentFlag.AlignTop)
        sc.setWidget(self.acc_cont); l.addWidget(sc); return v

    def _create_add_view(self):
        view_widget = QWidget(); layout = QVBoxLayout(view_widget); layout.setContentsMargins(0, 0, 0, 0)
        header = QWidget(); header.setFixedHeight(80); h_lay = QHBoxLayout(header); h_lay.setContentsMargins(40, 30, 40, 0)
        self.add_back_btn = QPushButton("← 取消并返回列表"); self.add_back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_back_btn.setStyleSheet('QPushButton { background: transparent; color: #666; font-size: 11px; font-weight: bold; border: none; text-transform: uppercase; letter-spacing: 1px; } QPushButton:hover { color: #fff; }')
        self.add_back_btn.clicked.connect(lambda: self.switch_view('list')); h_lay.addWidget(self.add_back_btn); h_lay.addStretch(); layout.addWidget(header)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setStyleSheet('border: none; background: transparent;')
        form_cont = QWidget(); form_lay = QVBoxLayout(form_cont); form_lay.setContentsMargins(40, 20, 40, 40); form_lay.setSpacing(32)
        self.atit = QLabel('录入凭证'); self.atit.setStyleSheet('font-size: 32px; font-weight: bold; color: #fff; background: transparent;'); form_lay.addWidget(self.atit)
        g = QGridLayout(); g.setSpacing(24)
        self.asite = QLineEdit(); self.asite.setStyleSheet(self._input_style()); g.addWidget(QLabel('站点名称'), 0, 0); g.addWidget(self.asite, 1, 0)
        self.acat = QComboBox(); self.acat.setStyleSheet(self._combo_style()); self.acat.setView(QListView()); self.acat.setItemDelegate(NoFocusDelegate())
        v_win = self.acat.view().window(); v_win.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        v_win.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground); self.acat.view().setStyleSheet("background: transparent; border: none;")
        g.addWidget(QLabel('所属分类'), 0, 1); g.addWidget(self.acat, 1, 1)
        self.auser = QLineEdit(); self.auser.setStyleSheet(self._input_style()); g.addWidget(QLabel('用户名'), 2, 0); g.addWidget(self.auser, 3, 0)
        self.apwd = QLineEdit(); self.apwd.setEchoMode(QLineEdit.EchoMode.Password); self.apwd.setStyleSheet(self._input_style()); g.addWidget(QLabel('初始密码'), 2, 1); g.addWidget(self.apwd, 3, 1)
        self.anote = QTextEdit(); self.anote.setFixedHeight(120); self.anote.setStyleSheet(self._textarea_style()); g.addWidget(QLabel('备注记录'), 4, 0); g.addWidget(self.anote, 5, 0, 1, 2)
        form_lay.addLayout(g); form_lay.addStretch(); sc.setWidget(form_cont); layout.addWidget(sc)
        foot = QWidget(); foot.setFixedHeight(100); f_lay = QHBoxLayout(foot); f_lay.setContentsMargins(40, 0, 40, 0); f_lay.addStretch()
        self.asave = QPushButton('保存记录信息'); self.asave.setFixedSize(220, 46); self.asave.clicked.connect(self.save_account); self.asave.setStyleSheet('background: #3b82f6; color: #fff; font-weight: bold; border-radius: 14px; font-size: 13px;')
        f_lay.addWidget(self.asave); layout.addWidget(foot); return view_widget

    def _create_detail_view(self):
        v = QWidget(); lay = QVBoxLayout(v); lay.setContentsMargins(0, 0, 0, 0)
        header = QWidget(); header.setFixedHeight(80); h_lay = QHBoxLayout(header); h_lay.setContentsMargins(40, 30, 40, 0)
        back = QPushButton('← 返回凭证列表'); back.clicked.connect(lambda: self.switch_view('list')); back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.setStyleSheet('QPushButton { background: transparent; color: #666; font-size: 11px; font-weight: bold; border: none; text-transform: uppercase; letter-spacing: 1px; } QPushButton:hover { color: #fff; }')
        delete = QPushButton('销毁此加密记录'); delete.clicked.connect(self.confirm_delete); delete.setCursor(Qt.CursorShape.PointingHandCursor)
        delete.setStyleSheet('color: #ef4444; font-size: 10px; font-weight: bold; border: none; background: transparent; text-transform: uppercase; letter-spacing: 1px;')
        h_lay.addWidget(back); h_lay.addStretch(); h_lay.addWidget(delete); lay.addWidget(header)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setStyleSheet('border: none; background: transparent;')
        cont = QWidget(); dl = QVBoxLayout(cont); dl.setContentsMargins(40, 20, 40, 0); dl.setSpacing(24)
        hs = QHBoxLayout(); hs.setSpacing(32); self.dico = QLabel('N'); self.dico.setFixedSize(80, 80)
        self.dico.setStyleSheet('background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.2); border-radius: 28px; font-size: 36px; font-weight: bold; color: #3b82f6; padding: 0px;')
        self.dico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hs.addWidget(self.dico); tl = QVBoxLayout(); self.dsite = QLabel('Site'); self.dsite.setStyleSheet('font-size: 36px; font-weight: bold; color: #fff; text-decoration: underline; text-decoration-color: rgba(59, 130, 246, 0.3); text-underline-offset: 8px; background: transparent;')
        self.dcat = QLabel('CATEGORY'); self.dcat.setStyleSheet('background: rgba(59, 130, 246, 0.1); color: #3b82f6; font-size: 10px; font-weight: bold; padding: 4px 16px; border-radius: 15px;')
        tl.addWidget(self.dsite); tl.addWidget(self.dcat); hs.addLayout(tl); hs.addStretch(); dl.addLayout(hs); dl.addSpacing(40)
        self.duser_c = self._create_info_card('账号标识', ''); dl.addWidget(self.duser_c); self.dpwd_c = self._create_pwd_card(); dl.addWidget(self.dpwd_c)
        self.pwd_progress = QProgressBar(); self.pwd_progress.setFixedHeight(4); self.pwd_progress.setTextVisible(False); self.pwd_progress.hide()
        self.pwd_progress.setStyleSheet('QProgressBar { background: rgba(255,255,255,0.02); border: none; border-radius: 2px; } QProgressBar::chunk { background: #3b82f6; border-radius: 2px; }')
        dl.addWidget(self.pwd_progress); self.dnote_c = self._create_info_card('详细备注', ''); dl.addWidget(self.dnote_c); dl.addStretch(); sc.setWidget(cont); lay.addWidget(sc)
        ef = QWidget(); ef.setFixedHeight(100); efl = QHBoxLayout(ef); efl.setContentsMargins(40,0,40,0); efl.addStretch(); edit = QPushButton('编辑凭证信息'); edit.setFixedSize(180, 46); edit.clicked.connect(self.show_edit_page); edit.setStyleSheet('background: rgba(255,255,255,0.03); color: #ccc; border-radius: 14px; font-weight: bold;')
        efl.addWidget(edit); lay.addWidget(ef); return v

    def _create_info_card(self, l, v):
        f = QFrame(); f.setObjectName("IS"); f.setStyleSheet('#IS { background: rgba(255,255,255,8); border: 1px solid rgba(255,255,255,12); border-radius: 24px; }')
        lay = QVBoxLayout(f); lay.setContentsMargins(24, 24, 24, 24); lbl = QLabel(l); lbl.setStyleSheet('color: #666; font-size: 9px; font-weight: bold; text-transform: uppercase; border: none; background: transparent;'); val = QLabel(v); val.setObjectName("V"); val.setStyleSheet('color: #eee; font-size: 18px; border: none; background: transparent; margin-top: 4px;'); lay.addWidget(lbl); lay.addWidget(val); return f

    def _create_pwd_card(self):
        f = QFrame(); f.setObjectName("PS"); f.setStyleSheet('#PS { background: rgba(255,255,255,8); border: 1px solid rgba(255,255,255,12); border-radius: 24px; }')
        lay = QHBoxLayout(f); lay.setContentsMargins(24, 24, 24, 24); v = QVBoxLayout(); l = QLabel('加密安全密码'); l.setStyleSheet('color: #666; font-size: 9px; font-weight: bold; border: none; background: transparent;')
        self.pdisp = QLabel('••••••••••••'); self.pdisp.setStyleSheet('color: #3b82f6; font-size: 26px; font-weight: bold; letter-spacing: 0.5em; border: none; background: transparent;')
        v.addWidget(l); v.addWidget(self.pdisp); lay.addLayout(v); lay.addStretch(); copy = QPushButton("复制"); copy.setFixedSize(100, 48); copy.clicked.connect(self.copy_pwd); copy.setStyleSheet('background: #3b82f6; color: white; border-radius: 14px; border: none; font-weight: bold;'); lay.addWidget(copy); return f

    def _input_style(self): return 'QLineEdit { background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.05); border-radius: 16px; padding: 16px; color: #fff; }'
    def _combo_style(self): return 'QComboBox { background: rgba(255,255,255,0.05); border-radius: 16px; padding: 12px 20px; color: #fff; border: 1px solid rgba(255,255,255,0.05); } QComboBox QAbstractItemView { background-color: #1a1a1e; border: 1px solid rgba(255,255,255,0.15); border-radius: 18px; outline: none; padding: 10px; margin: 10px; } QComboBox QAbstractItemView::item { height: 48px; padding-left: 15px; color: #a0a0a0; border-radius: 10px; margin: 3px 0px; } QComboBox QAbstractItemView::item:selected { background-color: rgba(59, 130, 246, 0.25); color: #3b82f6; font-weight: bold; }'
    def _textarea_style(self): return 'QTextEdit { background: rgba(255,255,255,0.05); border-radius: 16px; padding: 16px; color: #fff; border: 1px solid rgba(255,255,255,0.05); }'

    def unlock(self, p):
        if not p: return
        ds = DataService()
        if not ds.has_master_password():
            ds.set_master_password(p); self.security_engine = SecurityEngine(p); self.data_service = ds; self.data_service.security_engine = self.security_engine; self.data_service.add_category('游戏平台', '#fb923c'); self.data_service.add_category('社交媒体', '#a855f7'); self.unlock_dialog.hide(); self.load_categories(); self.load_accounts()
        elif ds.verify_master_password(p):
            self.security_engine = SecurityEngine(p); self.data_service = ds; self.data_service.security_engine = self.security_engine; self.unlock_dialog.hide(); self.load_categories(); self.load_accounts()
        else: Toast(self.unlock_dialog, "主密码校验失败", "#ef4444")

    def show_unlock_dialog(self):
        dialog = QWidget(self); dialog.setFixedSize(1100, 720); dialog.setStyleSheet('''QWidget { background: qradialgradient(cx: 0.5, cy: 0.5, radius: 0.8, fx: 0.5, fy: 0.5, stop: 0 #121215, stop: 1 #050506); border: none; }''')
        layout = QVBoxLayout(dialog); layout.setAlignment(Qt.AlignmentFlag.AlignCenter); glass_card = QFrame(); glass_card.setFixedSize(420, 460); glass_card.setObjectName("LoginCard"); glass_card.setStyleSheet("#LoginCard { background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 40px; }")
        card_lay = QVBoxLayout(glass_card); card_lay.setContentsMargins(40, 60, 40, 60); card_lay.setAlignment(Qt.AlignmentFlag.AlignTop); logo_box = QHBoxLayout(); logo_box.setAlignment(Qt.AlignmentFlag.AlignCenter); card_logo = NestLogo(self, size=56); logo_box.addWidget(card_logo); card_lay.addLayout(logo_box)
        title = QLabel("KeyNest"); title.setStyleSheet("font-size: 32px; font-weight: 800; color: #fff; margin-top: 15px; background: transparent; border: none;"); title.setAlignment(Qt.AlignmentFlag.AlignCenter); card_lay.addWidget(title); card_lay.addSpacing(60); self.unlock_input = QLineEdit(); self.unlock_input.setPlaceholderText("••••••••••••"); self.unlock_input.setEchoMode(QLineEdit.EchoMode.Password); self.unlock_input.setFixedHeight(56); self.unlock_input.setStyleSheet("QLineEdit { background: rgba(0,0,0,0.2); border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 0 20px; color: #fff; font-size: 16px; } QLineEdit:focus { border-color: #3b82f6; }")
        card_lay.addWidget(self.unlock_input); self.unlock_btn = QPushButton("解锁加密库"); self.unlock_btn.setFixedHeight(56); self.unlock_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor)); self.unlock_btn.setStyleSheet("QPushButton { background: #3b82f6; color: white; font-weight: bold; border-radius: 16px; border: none; font-size: 15px; } QPushButton:hover { background: #2563eb; }")
        card_lay.addWidget(self.unlock_btn); layout.addWidget(glass_card); self.unlock_dialog = dialog; self.unlock_btn.clicked.connect(lambda: self.unlock(self.unlock_input.text())); self.unlock_input.returnPressed.connect(lambda: self.unlock(self.unlock_input.text())); dialog.show(); self.unlock_input.setFocus()

    def load_categories(self):
        for i in reversed(range(self.cat_lay.count())):
            if self.cat_lay.itemAt(i).widget(): self.cat_lay.itemAt(i).widget().setParent(None)
        self.category_buttons = []
        all_btn = CategoryButton('全部账号', '#3b82f6', is_active=True, parent=self); all_btn.category_id = None; self.cat_lay.addWidget(all_btn); self.category_buttons.append(all_btn)
        for cat in self.data_service.get_categories():
            btn = CategoryButton(cat['name'], cat['color'], parent=self); btn.category_id = cat['id']; self.cat_lay.addWidget(btn); self.category_buttons.append(btn)
        self.acat.clear(); [self.acat.addItem(c['name'], c['id']) for c in self.data_service.get_categories()]

    def load_accounts(self, cid=None, search=''):
        for i in reversed(range(self.acc_lay.count())):
            if self.acc_lay.itemAt(i).widget(): self.acc_lay.itemAt(i).widget().setParent(None)
        self.acc_lay.addWidget(AddCard(parent=self))
        for a in self.data_service.get_accounts(cid, search): self.acc_lay.addWidget(PasswordCard(a, parent=self))

    def show_detail_page(self, aid):
        self.stop_clipboard_progress()
        self.current_account_id = aid; acc = self.data_service.get_account(aid)
        if acc:
            self.dico.setText(acc['site_name'][0].upper()); self.dsite.setText(acc['site_name']); self.dcat.setText(acc['category_name'] or '未分类')
            self.duser_c.findChild(QLabel, "V").setText(acc['username']); self.dnote_c.findChild(QLabel, "V").setText(acc['notes'] or '无详细备注内容'); self.switch_view('detail')

    def switch_view(self, n): v = {'list': self.list_view, 'add': self.add_view, 'detail': self.detail_view}; self.stacked.setCurrentWidget(v[n])
    def show_add_page(self): self.editing_id = None; self.asite.clear(); self.auser.clear(); self.apwd.clear(); self.anote.clear(); self.atit.setText('录入凭证'); self.asave.setText('保存记录信息'); self.switch_view('add')
    def show_edit_page(self):
        acc = self.data_service.get_account(self.current_account_id)
        if acc:
            self.editing_id = self.current_account_id; self.asite.setText(acc['site_name']); self.auser.setText(acc['username']); self.apwd.setText(self.security_engine.decrypt(acc['password'])); self.anote.setText(acc['notes'] or ''); self.acat.setCurrentIndex(self.acat.findData(acc['category_id'])); self.atit.setText('编辑凭证信息'); self.asave.setText('更新记录信息'); self.switch_view('add')

    def save_account(self):
        s, u, p = self.asite.text(), self.auser.text(), self.apwd.text()
        if not s or not u or not p: return Toast(self, "请填写完整信息", "#ef4444")
        if self.editing_id: self.data_service.update_account(self.editing_id, s, u, p, self.anote.toPlainText(), self.acat.currentData()); Toast(self, "记录更新成功")
        else: self.data_service.add_account(s, u, p, self.anote.toPlainText(), self.acat.currentData()); Toast(self, "记录保存成功")
        self.load_accounts(); self.switch_view('list')

    def copy_pwd(self):
        acc = self.data_service.get_account(self.current_account_id)
        QApplication.clipboard().setText(self.security_engine.decrypt(acc['password']))
        Toast(self, "解密并复制")
        self.clipboard_remaining = 300; self.pwd_progress.setValue(100); self.pwd_progress.show()
        if self.clipboard_timer.isActive(): self.clipboard_timer.stop()
        try: self.clipboard_timer.timeout.disconnect()
        except: pass
        self.clipboard_timer.timeout.connect(self.update_clipboard_progress); self.clipboard_timer.start(100)

    def update_clipboard_progress(self):
        self.clipboard_remaining -= 1; self.pwd_progress.setValue(int((self.clipboard_remaining / 300) * 100))
        if self.clipboard_remaining <= 0: self.stop_clipboard_progress(); QApplication.clipboard().clear(); Toast(self, "剪贴板已清空", "#525252")

    def stop_clipboard_progress(self):
        self.clipboard_timer.stop(); self.pwd_progress.hide()

    def confirm_delete(self): CustomConfirmDialog(self, "确认删除", "此操作不可恢复，确定销毁加密记录吗？", self.do_delete)
    def do_delete(self): self.data_service.delete_account(self.current_account_id); self.load_accounts(); self.switch_view('list'); Toast(self, "记录已销毁", "#7f1d1d")
    def filter_by_category(self, cid): [b.set_active(getattr(b, 'category_id', None) == cid) for b in self.category_buttons]; self.load_accounts(cid)
    def filter_accounts(self, t): self.load_accounts(search=t)
    def switch_category(self, b): self.filter_by_category(getattr(b, 'category_id', None))
    def toggle_add_category(self): self.add_cat_btn.hide(); self.add_cat_in.show(); self.add_cat_in.setFocus()
    def save_new_category(self):
        if n := self.add_cat_in.text().strip(): self.data_service.add_category(n); self.load_categories()
        self.add_cat_in.hide(); self.add_cat_btn.show(); self.add_cat_in.clear()
    def _setup_shortcuts(self): pass

if __name__ == '__main__':
    app = QApplication(sys.argv); app.setStyle('Fusion'); w = MainWindow(); w.show(); sys.exit(app.exec())