import yaml
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from .path_tool import get_absolute_path
except ImportError:
    from utils.path_tool import get_absolute_path


def _load_config(filename):
    config_path = get_absolute_path(os.path.join('config', filename))
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Config file not found: {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in {config_path}: {e}")


def load_agent_config():
    config = _load_config('agent.yml')
    if config and isinstance(config, dict):
        for key in ['api_key', 'base_url']:
            if key in config.get('model', {}):
                config['model'][key] = os.path.expandvars(config['model'][key])
    return config


def load_rag_config():
    return _load_config('rag.yml')


def load_chroma_config():
    return _load_config('chroma.yml')


def load_prompts_config():
    return _load_config('prompts.yml')


AGENT_CONFIG = load_agent_config()
RAG_CONFIG = load_rag_config()
CHROMA_CONFIG = load_chroma_config()
PROMPTS_CONFIG = load_prompts_config()

if __name__ == '__main__':
    print('=== AGENT_CONFIG ===')
    print(AGENT_CONFIG["model"]["name"])

