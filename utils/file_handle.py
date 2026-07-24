import hashlib
import os

try:
    from .logger_handle import logger
except ImportError:
    from utils.logger_handle import logger

import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning, module='langchain_community')

from langchain_community.document_loaders import PyPDFLoader, TextLoader


def calculate_file_md5(file_path, chunk_size=4096):
    md5_hash = hashlib.md5()
    if os.path.isdir(file_path):
        error_msg = f"Provided path is not a file: {file_path}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    try:
        with open(file_path, 'rb') as f:
            chunk = f.read(chunk_size)
            while chunk:
                md5_hash.update(chunk)
                chunk = f.read(chunk_size)
        return md5_hash.hexdigest()
    except FileNotFoundError as e:
        error_msg = f"File not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg) from e
    except Exception as e:
        error_msg = f"Failed to calculate MD5 for {file_path}: {e}"
        logger.error(error_msg)
        raise RuntimeError(error_msg) from e


def get_files_by_type(folder_path, allowed_extensions):
    if not os.path.isdir(folder_path):
        error_msg = f"Provided path is not a folder: {folder_path}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    normalized_extensions = []
    for ext in allowed_extensions:
        if not ext.startswith('.'):
            ext = '.' + ext
        normalized_extensions.append(ext.lower())
    
    allowed_files = []
    try:
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            if os.path.isfile(file_path):
                _, ext = os.path.splitext(filename)
                if ext.lower() in normalized_extensions:
                    allowed_files.append(os.path.normpath(file_path))
        if not allowed_files:
            logger.warning(f"No allowed files found in {folder_path} for extensions: {allowed_extensions}")
        return tuple(allowed_files)
    except Exception as e:
        error_msg = f"Failed to list files in {folder_path}: {e}"
        logger.error(error_msg)
        raise RuntimeError(error_msg) from e


def load_pdf(file_path):
    return PyPDFLoader(file_path).load()


def load_text(file_path):
    return TextLoader(file_path, encoding='utf-8').load()

