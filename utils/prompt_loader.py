import os

try:
    from .config_handle import load_prompts_config
except ImportError:
    from utils.config_handle import load_prompts_config

try:
    from .path_tool import get_absolute_path
except ImportError:
    from utils.path_tool import get_absolute_path

try:
    from .logger_handle import logger
except ImportError:
    from utils.logger_handle import logger


def load_system_prompt():
    config = load_prompts_config()
    try:
        prompt_path = config['main_prompt_path'].lstrip('/')
    except KeyError:
        logger.error("Config item 'main_prompt_path' not found in prompts.yml")
        raise
    absolute_path = get_absolute_path(prompt_path)
    with open(absolute_path, 'r', encoding='utf-8') as f:
        return f.read()


def load_rag_prompt():
    config = load_prompts_config()
    try:
        prompt_path = config['rag_summary_prompt_path'].lstrip('/')
    except KeyError:
        logger.error("Config item 'rag_summary_prompt_path' not found in prompts.yml")
        raise
    absolute_path = get_absolute_path(prompt_path)
    with open(absolute_path, 'r', encoding='utf-8') as f:
        return f.read()


def load_report_prompt():
    config = load_prompts_config()
    try:
        prompt_path = config['report_prompt_path'].lstrip('/')
    except KeyError:
        logger.error("Config item 'report_prompt_path' not found in prompts.yml")
        raise
    absolute_path = get_absolute_path(prompt_path)
    with open(absolute_path, 'r', encoding='utf-8') as f:
        return f.read()


if __name__ == '__main__':
    print('=== System Prompt ===')
    print(load_system_prompt())
    print()
    print('=== RAG Prompt ===')
    print(load_rag_prompt())
    print()
    print('=== Report Prompt ===')
    print(load_report_prompt())
