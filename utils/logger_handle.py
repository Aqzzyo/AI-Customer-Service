import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from .path_tool import get_absolute_path
except ImportError:
    from utils.path_tool import get_absolute_path


formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
)


def setup_logger(name='agent', log_filename='ics.log', console_level=logging.INFO, file_level=logging.DEBUG):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 创建文件处理器
    log_dir = get_absolute_path('logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # 创建文件处理器
    date_str = datetime.now().strftime('%Y%m%d')
    base_name, ext = os.path.splitext(log_filename)
    dated_log_filename = f'{base_name}_{date_str}{ext}'
    log_file_path = os.path.join(log_dir, dated_log_filename)
    file_handler = RotatingFileHandler(
        log_file_path,
        maxBytes=1024 * 1024 * 10,
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(file_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger

logger = setup_logger()

#
# if __name__ == '__main__':
#     logger.debug('This is a DEBUG message')
#     logger.info('This is an INFO message')
#     logger.warning('This is a WARNING message')
#     logger.error('This is an ERROR message')
#     logger.critical('This is a CRITICAL message')
#     print('Logger test completed successfully')
