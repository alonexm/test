#!/usr/bin/env python3
"""文档处理模块

支持处理多种文档格式：PDF、Word、TXT、Markdown
将文档内容分割成适合向量化的文本块
"""

import io
from pathlib import Path
from typing import List, Dict, Any, Union
import re


class DocumentProcessor:
    """文档处理器 - 支持多种文档格式的解析和分块"""

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """初始化文档处理器

        Args:
            chunk_size: 文本块大小（字符数）
            chunk_overlap: 文本块重叠字符数
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.supported_types = [".txt", ".md", ".pdf", ".docx"]

    def process_uploaded_file(
        self, file_content: bytes, filename: str
    ) -> List[Dict[str, Any]]:
        """处理上传的文件

        Args:
            file_content: 文件二进制内容
            filename: 文件名

        Returns:
            文档块列表，每个块包含text、source_file、chunk_id等信息
        """
        try:
            # 根据文件扩展名判断文件类型
            file_ext = Path(filename).suffix.lower()

            if file_ext == ".txt":
                text = self._process_txt(file_content)
            elif file_ext == ".md":
                text = self._process_markdown(file_content)
            elif file_ext == ".pdf":
                text = self._process_pdf(file_content)
            elif file_ext == ".docx":
                text = self._process_docx(file_content)
            else:
                raise ValueError(f"不支持的文件类型: {file_ext}")

            if not text.strip():
                return []

            # 分割文本
            chunks = self._split_text(text)

            # 构建文档块
            document_chunks = []
            for i, chunk_text in enumerate(chunks):
                if chunk_text.strip():  # 跳过空块
                    document_chunks.append(
                        {
                            "text": chunk_text.strip(),
                            "source_file": filename,
                            "chunk_id": i,
                            "start_index": i * (self.chunk_size - self.chunk_overlap),
                            "end_index": i * (self.chunk_size - self.chunk_overlap)
                            + len(chunk_text),
                        }
                    )

            return document_chunks

        except Exception as e:
            print(f"处理文件 {filename} 时出错: {e}")
            return []

    def _process_txt(self, file_content: bytes) -> str:
        """处理TXT文件"""
        try:
            # 尝试不同编码
            for encoding in ["utf-8", "gbk", "gb2312", "latin-1"]:
                try:
                    return file_content.decode(encoding)
                except UnicodeDecodeError:
                    continue
            # 如果都失败，使用utf-8并忽略错误
            return file_content.decode("utf-8", errors="ignore")
        except Exception as e:
            raise ValueError(f"TXT文件解码失败: {e}")

    def _process_markdown(self, file_content: bytes) -> str:
        """处理Markdown文件"""
        text = self._process_txt(file_content)

        # 简单的markdown清理（移除一些标记，保留内容）
        # 移除代码块标记
        text = re.sub(r"```[a-z]*\n", "", text)
        text = re.sub(r"```", "", text)

        # 移除链接但保留文本
        text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)

        # 移除图片标记
        text = re.sub(r"!\[([^\]]*)\]\([^\)]+\)", r"\1", text)

        # 移除标题标记但保留内容
        text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)

        return text

    def _process_pdf(self, file_content: bytes) -> str:
        """处理PDF文件"""
        try:
            import pypdf

            pdf_file = io.BytesIO(file_content)
            pdf_reader = pypdf.PdfReader(pdf_file)

            text_content = []
            for page in pdf_reader.pages:
                text_content.append(page.extract_text())

            return "\n".join(text_content)

        except ImportError:
            raise ValueError("需要安装pypdf: pip install pypdf")
        except Exception as e:
            raise ValueError(f"PDF文件处理失败: {e}")

    def _process_docx(self, file_content: bytes) -> str:
        """处理DOCX文件"""
        try:
            import docx

            docx_file = io.BytesIO(file_content)
            doc = docx.Document(docx_file)

            text_content = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)

            return "\n".join(text_content)

        except ImportError:
            raise ValueError("需要安装python-docx: pip install python-docx")
        except Exception as e:
            raise ValueError(f"DOCX文件处理失败: {e}")

    def _split_text(self, text: str) -> List[str]:
        """将文本分割成块

        Args:
            text: 要分割的文本

        Returns:
            文本块列表
        """
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # 如果不是最后一块，尝试在句号、换行符等处分割
            if end < len(text):
                # 查找最近的句号、问号、感叹号或换行符
                for i in range(end, max(start + self.chunk_size // 2, end - 100), -1):
                    if text[i] in ".!?。！？\n":
                        end = i + 1
                        break

            chunk = text[start:end]
            chunks.append(chunk)

            # 下一块的起始位置，考虑重叠
            start = end - self.chunk_overlap
            if start <= 0:
                start = end

        return chunks

    def process_file_path(self, file_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """处理文件路径

        Args:
            file_path: 文件路径

        Returns:
            文档块列表
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        if file_path.suffix.lower() not in self.supported_types:
            raise ValueError(f"不支持的文件类型: {file_path.suffix}")

        with open(file_path, "rb") as f:
            file_content = f.read()

        return self.process_uploaded_file(file_content, file_path.name)

    def get_supported_types(self) -> List[str]:
        """获取支持的文件类型"""
        return self.supported_types.copy()


if __name__ == "__main__":
    # 测试代码
    processor = DocumentProcessor()

    # 测试文本分割
    test_text = "这是一个测试文本。" * 100
    chunks = processor._split_text(test_text)
    print(f"文本分割测试: 原文长度 {len(test_text)}, 分割成 {len(chunks)} 块")

    # 测试支持的文件类型
    print(f"支持的文件类型: {processor.get_supported_types()}")
