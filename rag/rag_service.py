import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from rag.vector_store import VectorStoreManager
    from model.factory import chat_model
    from utils.prompt_loader import load_rag_prompt
    from utils.logger_handle import logger
    from langchain_core.prompts import PromptTemplate
    from langchain_core.runnables import RunnablePassthrough
    from langchain_core.output_parsers import StrOutputParser
except ImportError:
    from rag.vector_store import VectorStoreManager
    from model.factory import chat_model
    from utils.prompt_loader import load_rag_prompt
    from utils.logger_handle import logger
    from langchain_core.prompts import PromptTemplate
    from langchain_core.runnables import RunnablePassthrough
    from langchain_core.output_parsers import StrOutputParser


class RAGService:
    def __init__(self):
        self.vector_store = VectorStoreManager()
        self.retriever = self.vector_store.get_retriever()
        self.llm = chat_model
        self.rag_prompt = load_rag_prompt()
        self._init_chain()
                
    def _init_chain(self):
        prompt = PromptTemplate(
            template=self.rag_prompt,
            input_variables=["input", "context"]
        )

        def format_docs(docs):
            formatted = []
            for i, doc in enumerate(docs, 1):
                source = doc.metadata.get('source', '未知')
                formatted.append(f"参考资料{i}：{source}\n参考资料{i}内容：{doc.page_content}\n参考资料{i}元数据：source: {source}")
            return "\n\n".join(formatted)

        self.chain = (
            {
                "context": self.retriever | format_docs,
                "input": RunnablePassthrough()
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )

    def answer(self, query):
        logger.info(f"RAG query: {query[:50]}...")
        try:
            response = self.chain.invoke(query)
            logger.info(f"RAG response generated successfully")
            return response
        except Exception as e:
            logger.error(f"RAG service error: {e}")
            raise


if __name__ == '__main__':
    service = RAGService()
    query = "小户型适合什么扫地机器人"

    print("=" * 80)
    print("Phase 1: Original Prompt Template")
    print("=" * 80)
    print(service.rag_prompt)
    print()

    print("=" * 80)
    print("Phase 2: Retrieved Context")
    print("=" * 80)
    docs = service.vector_store.retrieve(query)
    context_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get('source', '未知')
        context_parts.append(f"参考资料{i}\n参考资料{i}内容：{doc.page_content}\n参考资料{i}元数据：source: {source}")
    context = "\n\n".join(context_parts)
    print(context)
    print()

    print("=" * 80)
    print("Phase 3: Final Prompt Input to LLM")
    print("=" * 80)
    from langchain_core.prompts import PromptTemplate
    prompt = PromptTemplate(template=service.rag_prompt, input_variables=["input", "context"])
    final_prompt = prompt.format(input=query, context=context)
    print(final_prompt)
    print()

    print("=" * 80)
    print("Phase 4: LLM Response")
    print("=" * 80)
    answer = service.answer(query)
    print(answer)