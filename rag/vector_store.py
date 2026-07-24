import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from utils.file_handle import calculate_file_md5, get_files_by_type, load_pdf, load_text
    from utils.config_handle import load_chroma_config
    from utils.path_tool import get_absolute_path
    from model.factory import embed_model
    from utils.logger_handle import logger
except ImportError:
    from utils.file_handle import calculate_file_md5, get_files_by_type, load_pdf, load_text
    from utils.config_handle import load_chroma_config
    from utils.path_tool import get_absolute_path
    from model.factory import embed_model
    from utils.logger_handle import logger


class VectorStoreManager:
    def __init__(self):
        self.chroma_config = load_chroma_config()
        self.persist_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chroma_db')
        self.collection_name = self.chroma_config['collection_name']
        self.chunk_size = self.chroma_config['chunk_size']
        self.chunk_overlap = self.chroma_config['chunk_overlap']
        self.separators = self.chroma_config['separators']

        os.makedirs(self.persist_dir, exist_ok=True)

        self._init_chroma()
        self._init_splitter()

    def _init_chroma(self):
        try:
            from langchain_chroma import Chroma
            self.chroma_class = Chroma(
                collection_name=self.collection_name,
                persist_directory=self.persist_dir,
                embedding_function=embed_model,
            )
        except ImportError:
            raise ImportError("Please install langchain-chroma: pip install langchain-chroma")

    def _init_splitter(self):
        try:
            from langchain_text_splitters import RecursiveCharacterTextSplitter
            self.splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
                length_function=len,
                separators=self.separators,
            )
        except ImportError:
            raise ImportError("Please install langchain_text_splitters: pip install langchain_text_splitters")

    @property
    # 获取MD5哈希值文件路径
    def md5_file_path(self):
        return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'md5_hashes.txt')
    # 加载已存在的MD5哈希值
    def _load_existing_md5s(self):
        existing_md5s = set()
        if os.path.exists(self.md5_file_path):
            try:
                with open(self.md5_file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        md5 = line.strip()
                        if md5:
                            existing_md5s.add(md5)
            except Exception as e:
                logger.error(f"Failed to load existing MD5 hashes: {e}")
        return existing_md5s
    # 保存MD5哈希值
    def _save_md5(self, md5_hash):
        try:
            with open(self.md5_file_path, 'a', encoding='utf-8') as f:
                f.write(md5_hash + '\n')
        except Exception as e:
            logger.error(f"Failed to save MD5 hash: {e}")
    # 加载文件内容
    def _load_file(self, file_path):
        _, ext = os.path.splitext(file_path)
        if ext.lower() == '.pdf':
            return load_pdf(file_path)
        elif ext.lower() == '.txt':
            return load_text(file_path)
        else:
            logger.warning(f"Unsupported file type: {ext}")
            return []
    # 分割文档为块
    def _split_documents(self, documents):
        return self.splitter.split_documents(documents)
    # 存储块到Chroma数据库
    def _store_to_chroma(self, chunks, embedding):
        self.chroma_class.from_documents(
            documents=chunks,
            embedding=embedding,
            persist_directory=self.persist_dir,
            collection_name=self.collection_name
        )

    # 获取检索器
    def get_retriever(self, k=None, search_type='similarity'):
        if k is None:
            k = self.chroma_config['k']
        return self.chroma_class.as_retriever(
            search_type=search_type,
            search_kwargs={'k': k}
        )

    # 检索相关文档
    def retrieve(self, query, k=None, search_type='similarity'):
        retriever = self.get_retriever(k=k, search_type=search_type)
        logger.info(f"Retrieving documents for query: {query[:50]}...")
        docs = retriever.invoke(query)
        logger.info(f"Found {len(docs)} relevant documents")
        return docs

    # 存储文件内容到Chroma数据库
    def store_files(self, folder_path, allowed_extensions=None):
        if allowed_extensions is None:
            allowed_extensions = ['.pdf', '.txt']

        existing_md5s = self._load_existing_md5s()

        logger.info(f"Loading files from: {folder_path}")
        logger.info(f"Allowed extensions: {allowed_extensions}")
        logger.info(f"Existing MD5 count: {len(existing_md5s)}")

        files = get_files_by_type(folder_path, allowed_extensions)
        logger.info(f"Found {len(files)} files")

        if not files:
            logger.warning("No files found to process")
            return

        embedding = embed_model
        logger.info(f"Using embedding model: {type(embedding).__name__}")

        processed_count = 0
        skipped_count = 0

        for file_path in files:
            file_md5 = calculate_file_md5(file_path)

            if file_md5 in existing_md5s:
                logger.info(f"Skipping duplicate file: {file_path}")
                skipped_count += 1
                continue

            logger.info(f"Processing file: {file_path}")
            docs = self._load_file(file_path)

            if not docs:
                logger.warning(f"No documents loaded from: {file_path}")
                continue

            chunks = self._split_documents(docs)
            logger.info(f"Split into {len(chunks)} chunks")

            self._store_to_chroma(chunks, embedding)
            self._save_md5(file_md5)

            processed_count += 1
            logger.info(f"Successfully stored file: {file_path}")

        logger.info(f"Processing complete. Processed: {processed_count}, Skipped: {skipped_count}")

if __name__ == '__main__':
    manager = VectorStoreManager()
    data_folder = get_absolute_path('data')
    manager.store_files(data_folder, ['.txt', '.pdf'])

    print("\n=== Testing Retriever ===")
    query = "精铁消耗"
    print(f"Query: {query}")
    docs = manager.retrieve(query)
    print(f"Found {len(docs)} documents:")
    for i, doc in enumerate(docs, 1):
        print(f"\nDocument {i}:")
        print(f"Source: {doc.metadata.get('source', 'Unknown')}")
        print(f"Content preview: {doc.page_content[:200]}...")
