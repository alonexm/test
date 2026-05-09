"""图像处理工具模块

提供图像处理相关的功能，包括尺寸调整、格式转换、质量压缩等
"""

from PIL import Image
import io
from typing import Optional, Tuple, Union
import base64


class ImageProcessor:
    """图像处理器类"""

    def __init__(self):
        """初始化图像处理器"""
        pass

    def process_image(
        self,
        image: Image.Image,
        max_size: int = 1024,
        auto_resize: bool = True,
        quality: int = 85,
    ) -> Image.Image:
        """
        处理图像

        Args:
            image: PIL图像对象
            max_size: 最大尺寸
            auto_resize: 是否自动调整大小
            quality: 压缩质量

        Returns:
            处理后的图像
        """
        processed_image = image.copy()

        # 转换为RGB模式（如果需要）
        if processed_image.mode in ("RGBA", "P"):
            processed_image = processed_image.convert("RGB")

        # 自动调整大小
        if auto_resize and max_size > 0:
            processed_image = self.resize_image(processed_image, max_size)

        return processed_image

    def resize_image(self, image: Image.Image, max_size: int) -> Image.Image:
        """
        调整图像大小，保持宽高比

        Args:
            image: PIL图像对象
            max_size: 最大尺寸

        Returns:
            调整后的图像
        """
        width, height = image.size

        # 如果图像已经小于最大尺寸，直接返回
        if width <= max_size and height <= max_size:
            return image

        # 计算新的尺寸，保持宽高比
        if width > height:
            new_width = max_size
            new_height = int((height * max_size) / width)
        else:
            new_height = max_size
            new_width = int((width * max_size) / height)

        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)

    def compress_image(self, image: Image.Image, quality: int = 85) -> bytes:
        """
        压缩图像

        Args:
            image: PIL图像对象
            quality: 压缩质量 (1-100)

        Returns:
            压缩后的图像字节数据
        """
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=quality, optimize=True)
        return buffer.getvalue()

    def image_to_base64(self, image: Image.Image, format: str = "PNG") -> str:
        """
        将图像转换为base64字符串

        Args:
            image: PIL图像对象
            format: 输出格式

        Returns:
            base64字符串
        """
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        img_bytes = buffer.getvalue()
        return base64.b64encode(img_bytes).decode("utf-8")

    def base64_to_image(self, base64_str: str) -> Image.Image:
        """
        将base64字符串转换为图像

        Args:
            base64_str: base64字符串

        Returns:
            PIL图像对象
        """
        img_bytes = base64.b64decode(base64_str)
        return Image.open(io.BytesIO(img_bytes))

    def validate_image_format(self, image_format: str, supported_formats: list) -> bool:
        """
        验证图像格式是否支持

        Args:
            image_format: 图像格式
            supported_formats: 支持的格式列表

        Returns:
            是否支持
        """
        return image_format.lower() in [fmt.lower() for fmt in supported_formats]

    def get_image_info(self, image: Image.Image) -> dict:
        """
        获取图像信息

        Args:
            image: PIL图像对象

        Returns:
            图像信息字典
        """
        return {
            "size": image.size,
            "width": image.size[0],
            "height": image.size[1],
            "mode": image.mode,
            "format": image.format,
            "has_transparency": image.mode in ("RGBA", "P")
            or "transparency" in image.info,
        }

    def create_thumbnail(
        self, image: Image.Image, size: Tuple[int, int] = (128, 128)
    ) -> Image.Image:
        """
        创建缩略图

        Args:
            image: PIL图像对象
            size: 缩略图尺寸

        Returns:
            缩略图
        """
        thumbnail = image.copy()
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
        return thumbnail
