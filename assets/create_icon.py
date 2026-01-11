from PyQt6.QtGui import QPixmap, QPainter, QColor, QPainterPath, QLinearGradient
from PyQt6.QtCore import Qt, QRectF
import sys
import os


def create_icon():
    """创建 KeyNest 图标"""
    sizes = [16, 32, 48, 64, 128, 256]
    
    for size in sizes:
        pix = QPixmap(size, size)
        pix.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        margin = size * 0.05
        rect = QRectF(margin, margin, size - 2*margin, size - 2*margin)
        
        path = QPainterPath()
        outer_radius = size * 0.25
        path.addRoundedRect(rect, outer_radius, outer_radius)
        
        hole_size = size * 0.42
        hole_rect = QRectF((size-hole_size)/2, (size-hole_size)/2, hole_size, hole_size)
        path.addRoundedRect(hole_rect, hole_size*0.25, hole_size*0.25)
        
        gradient = QLinearGradient(0, 0, size, size)
        gradient.setColorAt(0.0, QColor("#60a5fa"))
        gradient.setColorAt(0.4, QColor("#3b82f6"))
        gradient.setColorAt(1.0, QColor("#1d4ed8"))
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        painter.drawPath(path.simplified())
        painter.end()
        
        pix.save(f'icon_{size}x{size}.png')
    
    print("图标文件已生成！")


if __name__ == '__main__':
    app = None
    if len(sys.argv) == 1:
        from PyQt6.QtWidgets import QApplication
        app = QApplication(sys.argv)
    
    create_icon()
    
    if app:
        app.quit()
