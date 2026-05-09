"""向量存储模块

基于FAISS的本地向量数据库，支持文档向量化、存储和相似度检索
"""

import os
import json
import pickle
from pathlib import Path
from typing import List, Dict, Optional, Union, Tuple
import numpy as np

# FAISS向量数据库
try:
    import faiss

    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

# Sentence Transformers用于文本向量化
try:
    from sentence_transformers import SentenceTransformer

    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class VectorStore:
    """向量存储器 - 基于FAISS的本地向量数据库"""

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        index_path: str = "./vector_index",
        model_cache_dir: Optional[str] = None,
        dimension: Optional[int] = None,
    ):
        """初始化向量存储器

        Args:
            model_name: 嵌入模型名称
            index_path: 向量索引存储路径
            model_cache_dir: 模型缓存目录，默认为 ./model
            dimension: 向量维度（自动检测）
        """
        if not FAISS_AVAILABLE:
            raise ImportError("请安装faiss: pip install faiss-cpu")

        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError(
                "请安装sentence-transformers: pip install sentence-transformers"
            )

        self.model_name = model_name
        self.index_path = Path(index_path)
        self.index_path.mkdir(exist_ok=True)

        # 设置模型缓存目录
        if model_cache_dir is None:
            model_cache_dir = "./model"
        self.model_cache_dir = Path(model_cache_dir).resolve()
        self.model_cache_dir.mkdir(exist_ok=True)

        # 初始化嵌入模型，指定缓存目录
        print(f"加载嵌入模型: {model_name}")
        print(f"模型缓存目录: {self.model_cache_dir}")

        # 设置环境变量，让HuggingFace使用项目内的缓存目录
        import os

        os.environ["TRANSFORMERS_CACHE"] = str(self.model_cache_dir)
        os.environ["HF_HOME"] = str(self.model_cache_dir)

        self.embedding_model = SentenceTransformer(
            model_name, cache_folder=str(self.model_cache_dir)
        )

        # 获取向量维度
        if dimension is None:
            # 通过测试文本获取维度
            test_vector = self.embedding_model.encode(["test"])
            self.dimension = test_vector.shape[1]
        else:
            self.dimension = dimension

        print(f"向量维度: {self.dimension}")

        # 初始化FAISS索引
        self.index = None
        self.documents = []  # 存储文档元数据
        self.load_index()

    def _get_index_file_path(self) -> Path:
        """获取索引文件路径"""
        return self.index_path / "index.faiss"

    def _get_metadata_file_path(self) -> Path:
        """获取元数据文件路径"""
        return self.index_path / "metadata.json"

    def _get_documents_file_path(self) -> Path:
        """获取文档数据文件路径"""
        return self.index_path / "documents.pkl"

    def load_index(self) -> bool:
        """加载已存在的向量索引

        Returns:
            是否成功加载索引
        """
        index_file = self._get_index_file_path()
        metadata_file = self._get_metadata_file_path()
        documents_file = self._get_documents_file_path()

        if index_file.exists() and metadata_file.exists():
            try:
                # 加载FAISS索引
                self.index = faiss.read_index(str(index_file))

                # 加载元数据
                with open(metadata_file, "r", encoding="utf-8") as f:
                    metadata = json.load(f)
                    if metadata.get("dimension") != self.dimension:
                        print("WARNING: 向量维度不匹配，将创建新索引")
                        return self._create_new_index()

                # 加载文档数据
                if documents_file.exists():
                    with open(documents_file, "rb") as f:
                        self.documents = pickle.load(f)

                print(f"成功加载向量索引，包含 {self.index.ntotal} 个向量")
                return True

            except Exception as e:
                print(f"WARNING: 加载索引失败: {e}，将创建新索引")
                return self._create_new_index()
        else:
            return self._create_new_index()

    def _create_new_index(self) -> bool:
        """创建新的向量索引"""
        try:
            # 创建FAISS索引（使用L2距离）
            self.index = faiss.IndexFlatL2(self.dimension)
            self.documents = []

            print(f"创建新的向量索引，维度: {self.dimension}")
            return True
        except Exception as e:
            print(f"ERROR: 创建索引失败: {e}")
            return False

    def save_index(self) -> bool:
        """保存向量索引到文件

        Returns:
            是否成功保存
        """
        try:
            # 保存FAISS索引
            faiss.write_index(self.index, str(self._get_index_file_path()))

            # 保存元数据
            metadata = {
                "dimension": self.dimension,
                "model_name": self.model_name,
                "total_vectors": self.index.ntotal,
                "created_at": str(Path().resolve()),
            }

            with open(self._get_metadata_file_path(), "w", encoding="utf-8") as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)

            # 保存文档数据
            with open(self._get_documents_file_path(), "wb") as f:
                pickle.dump(self.documents, f)

            print(f"向量索引已保存，共 {self.index.ntotal} 个向量")
            return True

        except Exception as e:
            print(f"ERROR: 保存索引失败: {e}")
            return False

    def add_documents(self, chunks: List[Dict]) -> bool:
        """添加文档块到向量数据库

        Args:
            chunks: 文档块列表，每个块包含 text, source_file 等信息

        Returns:
            是否成功添加
        """
        if not chunks:
            return True

        try:
            # 提取文本内容
            texts = [chunk["text"] for chunk in chunks]

            print(f"正在向量化 {len(texts)} 个文档块...")

            # 生成向量
            vectors = self.embedding_model.encode(texts, show_progress_bar=True)

            # 添加到FAISS索引
            self.index.add(vectors.astype("float32"))

            # 保存文档元数据
            for i, chunk in enumerate(chunks):
                doc_metadata = {
                    "id": len(self.documents),
                    "text": chunk["text"],
                    "source_file": chunk.get("source_file", ""),
                    "chunk_id": chunk.get("chunk_id", i),
                    "start_index": chunk.get("start_index", 0),
                    "end_index": chunk.get("end_index", len(chunk["text"])),
                }
                self.documents.append(doc_metadata)

            print(f"成功添加 {len(chunks)} 个文档块到向量数据库")

            # 自动保存
            self.save_index()
            return True

        except Exception as e:
            print(f"ERROR: 添加文档失败: {e}")
            return False

    def search(
        self, query: str, top_k: int = 5, score_threshold: float = 0.0
    ) -> List[Dict]:
        """搜索相似文档

        Args:
            query: 查询文本
            top_k: 返回最相似的K个结果
            score_threshold: 相似度阈值（L2距离，越小越相似）

        Returns:
            相似文档列表，包含文本内容和相似度分数
        """
        if self.index.ntotal == 0:
            return []

        try:
            # 将查询文本向量化
            query_vector = self.embedding_model.encode([query])

            # 在FAISS中搜索
            distances, indices = self.index.search(
                query_vector.astype("float32"), min(top_k, self.index.ntotal)
            )

            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx >= 0 and idx < len(self.documents):
                    doc = self.documents[idx].copy()
                    doc["distance"] = float(distance)
                    doc["similarity"] = 1.0 / (1.0 + distance)  # 转换为相似度分数
                    doc["rank"] = i + 1

                    # 应用阈值过滤
                    if distance <= score_threshold or score_threshold <= 0:
                        results.append(doc)

            return results

        except Exception as e:
            print(f"ERROR: 搜索失败: {e}")
            return []

    def get_stats(self) -> Dict:
        """获取向量数据库统计信息

        Returns:
            统计信息字典
        """
        stats = {
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "model_name": self.model_name,
            "index_path": str(self.index_path),
            "total_documents": len(self.documents),
        }

        # 统计不同来源文件
        if self.documents:
            source_files = {}
            for doc in self.documents:
                source = doc.get("source_file", "unknown")
                source_files[source] = source_files.get(source, 0) + 1
            stats["source_files"] = source_files

        return stats

    def clear_index(self) -> bool:
        """清空向量索引

        Returns:
            是否成功清空
        """
        try:
            # 重新创建空索引
            self.index = faiss.IndexFlatL2(self.dimension)
            self.documents = []

            # 删除保存的文件
            for file_path in [
                self._get_index_file_path(),
                self._get_metadata_file_path(),
                self._get_documents_file_path(),
            ]:
                if file_path.exists():
                    file_path.unlink()

            print("向量索引已清空")
            return True

        except Exception as e:
            print(f"ERROR: 清空索引失败: {e}")
            return False

    def remove_documents_by_source(self, source_file: str) -> bool:
        """根据来源文件删除文档

        Args:
            source_file: 源文件名

        Returns:
            是否成功删除
        """
        # 注意：FAISS不支持直接删除向量，需要重建索引
        try:
            # 过滤掉指定来源的文档
            remaining_docs = [
                doc
                for doc in self.documents
                if doc.get("source_file", "") != source_file
            ]

            if len(remaining_docs) == len(self.documents):
                print(f"WARNING: 未找到来源为 {source_file} 的文档")
                return False

            # 重建索引
            self.documents = []
            self.index = faiss.IndexFlatL2(self.dimension)

            if remaining_docs:
                # 重新添加剩余文档
                texts = [doc["text"] for doc in remaining_docs]
                vectors = self.embedding_model.encode(texts)
                self.index.add(vectors.astype("float32"))
                self.documents = remaining_docs

                # 重新分配ID
                for i, doc in enumerate(self.documents):
                    doc["id"] = i

            self.save_index()
            print(f"已删除来源为 {source_file} 的文档")
            return True

        except Exception as e:
            print(f"ERROR: 删除文档失败: {e}")
            return False


def create_vector_store_from_config(config_manager) -> VectorStore:
    """基于配置创建向量存储器

    Args:
        config_manager: 配置管理器实例

    Returns:
        向量存储器实例
    """
    vector_config = config_manager.get_vector_config()

    model_name = vector_config.get("embedding_model", "all-MiniLM-L6-v2")
    index_path = vector_config.get("index_path", "./vector_index")
    model_cache_dir = vector_config.get("model_cache_dir", "./model")

    return VectorStore(
        model_name=model_name, index_path=index_path, model_cache_dir=model_cache_dir
    )
