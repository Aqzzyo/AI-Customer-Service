import os
import sys
from typing import Optional
from abc import ABC, abstractmethod

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from utils.config_handle import load_rag_config
except ImportError:
    from utils.config_handle import load_rag_config

from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel


class BaseModelFactory(ABC):
    def __init__(self):
        self.rag_config = load_rag_config()

    @abstractmethod
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        pass


class ChatModelFactory(BaseModelFactory):
    def generator(self):
        model_name = self.rag_config['chat_model_name']
        return ChatTongyi(model=model_name)


class EmbeddingFactory(BaseModelFactory):
    def generator(self):
        model_name = self.rag_config['embedding_model_name']
        return DashScopeEmbeddings(model=model_name)


chat_model = ChatModelFactory().generator()
embed_model = EmbeddingFactory().generator()
