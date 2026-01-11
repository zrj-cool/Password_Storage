from PyQt6.QtGui import QPixmap, QPainter, QColor, QPainterPath, QLinearGradient
from PyQt6.QtCore import Qt, QRectF
import sys
from PyQt6.QtWidgets import QApplication

def create_simple_icon():
    """创建一个简单的单尺寸图标"""
    app = QApplication(sys.argv)
    
    size = 256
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
    
    # 保存为 PNG
    pix.save('icon.png', 'PNG')
    print(f"PNG 文件已生成: icon.png ({size}x{size})")
    
    # 保存为 ICO
    from PIL import Image
    img = Image.open('icon.png')
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    img.save('keynest.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print("ICO 文件已生成: keynest.ico")
    
    import os
    file_size = os.path.getsize('keynest.ico')
    print(f"ICO 文件大小: {file_size} 字节")

if __name__ == '__main__':
    create_simple_icon()
