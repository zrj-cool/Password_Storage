from PIL import Image

def create_ico():
    """将 PNG 图标转换为高质量的 ICO 文件"""
    icon_sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
    
    images = []
    for size in icon_sizes:
        try:
            img = Image.open(f'icon_{size[0]}x{size[1]}.png')
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            images.append(img)
            print(f"已加载: icon_{size[0]}x{size[1]}.png ({img.size}, {img.mode})")
        except FileNotFoundError as e:
            print(f"未找到: icon_{size[0]}x{size[1]}.png - {e}")
    
    if images:
        # 使用最大的图片作为基础
        base_img = images[0]
        base_img.save('keynest.ico', format='ICO', sizes=icon_sizes)
        print(f"ICO 文件已生成: keynest.ico")
        
        # 检查生成的文件大小
        import os
        file_size = os.path.getsize('keynest.ico')
        print(f"ICO 文件大小: {file_size} 字节")
    else:
        print("没有找到任何 PNG 文件")

if __name__ == '__main__':
    create_ico()
