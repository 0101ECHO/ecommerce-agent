"""RAG 知识库引擎 - 向量存储、检索、智能问答"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class RAGEngine:
    """RAG 知识库引擎，支持文档存储、语义检索和智能问答"""

    def __init__(self, persist_dir: str = None, embedding_model: str = None):
        self.persist_dir = persist_dir or "./data/chroma_db"
        self.embedding_model = embedding_model or "all-MiniLM-L6-v2"
        self.vectorstore = None
        self._documents = []  # 简化版：用内存存储文档
        self._initialized = False

    def initialize(self) -> bool:
        """初始化知识库引擎"""
        try:
            # 尝试使用 ChromaDB（需要安装）
            try:
                import chromadb
                from langchain_community.vectorstores import Chroma
                from langchain_community.embeddings import SentenceTransformerEmbeddings

                embedding = SentenceTransformerEmbeddings(model_name=self.embedding_model)

                self.vectorstore = Chroma(
                    collection_name="ecommerce_knowledge",
                    embedding_function=embedding,
                    persist_directory=self.persist_dir
                )
                logger.info(f"ChromaDB 初始化成功，路径: {self.persist_dir}")
            except ImportError:
                logger.warning("ChromaDB/LangChain 未安装，使用简化版内存检索")
                self.vectorstore = None

            self._initialized = True
            return True
        except Exception as e:
            logger.error(f"知识库初始化失败: {e}")
            self._initialized = False
            return False

    def add_documents(self, documents: List[Dict[str, Any]]) -> int:
        """添加文档到知识库"""
        count = 0
        for doc in documents:
            self._documents.append(doc)
            count += 1

        # 如果有 ChromaDB，同步写入
        if self.vectorstore is not None:
            try:
                from langchain_core.documents import Document
                texts = [doc.get("content", "") for doc in documents]
                metadatas = [doc.get("metadata", {}) for doc in documents]
                ids = [doc.get("id", f"doc_{i}") for i, doc in enumerate(documents)]
                self.vectorstore.add_texts(texts=texts, metadatas=metadatas, ids=ids)
            except Exception as e:
                logger.error(f"ChromaDB 写入失败: {e}")

        logger.info(f"成功添加 {count} 篇文档到知识库")
        return count

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """语义检索相关文档"""
        if self.vectorstore is not None:
            try:
                results = self.vectorstore.similarity_search_with_score(query, k=top_k)
                return [{"content": doc.page_content, "metadata": doc.metadata,
                          "score": float(score)} for doc, score in results]
            except Exception as e:
                logger.error(f"ChromaDB 检索失败: {e}")

        # 简化版：关键词匹配（支持中文）
        results = []
        query_lower = query.lower()
        # 中文分词：简单逐字+逐2字匹配
        search_terms = query_lower.split()
        # 如果分词结果太少（中文通常无空格），添加子串匹配
        if len(search_terms) <= 1 and len(query_lower) > 1:
            search_terms.append(query_lower)
            # 添加2字子串
            for i in range(len(query_lower) - 1):
                search_terms.append(query_lower[i:i+2])

        for doc in self._documents:
            content = doc.get("content", "").lower()
            score = sum(1 for term in search_terms if term and term in content)
            if score > 0:
                results.append({"content": doc.get("content", ""),
                                "metadata": doc.get("metadata", {}),
                                "score": score})

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def answer_question(self, question: str, top_k: int = 5) -> Dict[str, Any]:
        """基于检索结果生成回答"""
        retrieved_docs = self.search(question, top_k=top_k)

        if not retrieved_docs:
            return {
                "question": question,
                "answer": "知识库中未找到相关内容，建议补充相关知识文档。",
                "sources": [],
                "confidence": 0.0
            }

        # 构建上下文
        context = "\n".join([f"[来源{i+1}]: {doc['content']}"
                             for i, doc in enumerate(retrieved_docs)])

        # 简化版回答生成（实际应使用LLM）
        answer = f"基于知识库检索，关于\"{question}\"的相关信息如下：\n\n{context}\n\n" \
                 f"（注：完整回答需配合LLM生成）"

        return {
            "question": question,
            "answer": answer,
            "sources": [{"content": doc["content"], "score": doc["score"]}
                        for doc in retrieved_docs],
            "confidence": min(retrieved_docs[0]["score"] / 10, 1.0) if retrieved_docs else 0.0
        }

    def get_stats(self) -> Dict[str, Any]:
        """获取知识库统计信息"""
        return {
            "total_documents": len(self._documents),
            "persist_dir": self.persist_dir,
            "embedding_model": self.embedding_model,
            "initialized": self._initialized,
            "has_vectorstore": self.vectorstore is not None,
            "categories": list(set(doc.get("metadata", {}).get("category", "未分类")
                                    for doc in self._documents))
        }
