import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from langchain.tools import tool
    from rag.rag_service import RAGService
    from utils.logger_handle import logger
    from utils.config_handle import load_agent_config
    import requests
except ImportError:
    from langchain.tools import tool
    from rag.rag_service import RAGService
    from utils.logger_handle import logger
    from utils.config_handle import load_agent_config
    import requests

rag_service = RAGService()
agent_config = load_agent_config()
AMAP_KEY = agent_config.get('amap_key', '')


@tool(description="查询知识库获取相关信息")
def query_knowledge_base(query: str) -> str:
    """
    查询知识库获取相关信息
    
    Args:
        query: 用户的查询问题
        
    Returns:
        根据知识库内容生成的回答
    """
    logger.info(f"Tool query_knowledge_base called with: {query[:50]}...")
    try:
        answer = rag_service.answer(query)
        return answer
    except Exception as e:
        logger.error(f"query_knowledge_base error: {e}")
        return f"查询知识库失败: {str(e)}"


@tool(description="获取指定城市的当前天气信息")
def get_weather(city: str) -> str:
    """
    获取指定城市的当前天气信息
    
    Args:
        city: 城市名称，如"北京"、"上海"
        
    Returns:
        天气信息的文本描述
    """
    logger.info(f"Tool get_weather called with: {city}")

    if not AMAP_KEY:
        return "高德地图API密钥未配置，请在config/agent.yml中设置amap_key"

    try:
        weather_url = "https://restapi.amap.com/v3/weather/weatherInfo"
        params = {
            'key': AMAP_KEY,
            'city': city,
            'extensions': 'all',
            'output': 'JSON'
        }

        response = requests.get(weather_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != '1':
            return f"获取天气失败: {data.get('info', '未知错误')}"

        forecasts = data.get('forecasts', [])

        if not forecasts:
            return f"未找到城市 {city} 的天气信息"

        forecast = forecasts[0]
        city_name = forecast.get('city', city)
        cast_list = forecast.get('casts', [])

        if not cast_list:
            return f"未找到城市 {city} 的天气预报信息"

        today = cast_list[0]
        weather_desc = today.get('dayweather', '未知')
        daytemp = today.get('daytemp', '未知')
        nighttemp = today.get('nighttemp', '未知')
        wind_direction = today.get('daywind', '未知')
        wind_power = today.get('daypower', '未知')

        result = f"{city_name}今日天气：{weather_desc}，白天温度 {daytemp}°C，夜间温度 {nighttemp}°C，风向 {wind_direction}，风力 {wind_power}级"

        return result

    except requests.exceptions.RequestException as e:
        logger.error(f"get_weather request error: {e}")
        return f"获取天气失败: 网络错误"
    except Exception as e:
        logger.error(f"get_weather error: {e}")
        return f"获取天气失败: {str(e)}"


@tool(description="根据IP地址获取用户所在城市")
def get_user_location(ip: str = None) -> str:
    """
    根据IP地址获取用户所在城市
    
    Args:
        ip: 需要搜索的IP地址（仅支持国内），可选。若不填写，则取客户HTTP请求来源进行定位
        
    Returns:
        用户所在城市名称
    """
    logger.info(f"Tool get_user_location called with: {ip or '自动获取'}")

    if not AMAP_KEY:
        return "高德地图API密钥未配置，请在config/agent.yml中设置amap_key"

    try:
        ip_url = "https://restapi.amap.com/v3/ip"
        params = {
            'key': AMAP_KEY,
            'output': 'JSON'
        }

        if ip:
            params['ip'] = ip

        response = requests.get(ip_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != '1':
            return f"获取位置失败: {data.get('info', '未知错误')}"

        city = data.get('city', '')

        if not city:
            return "未获取到城市信息"

        return city

    except requests.exceptions.RequestException as e:
        logger.error(f"get_user_location request error: {e}")
        return f"获取位置失败: 网络错误"
    except Exception as e:
        logger.error(f"get_user_location error: {e}")
        return f"获取位置失败: {str(e)}"


@tool(description="随机获取一个用户ID")
def get_user_id() -> str:
    """
    随机获取一个用户ID（范围：1001-1010）
    
    Returns:
        用户ID字符串
    """
    import random
    user_id = random.randint(1001, 1010)
    logger.info(f"Tool get_user_id called, returned: {user_id}")
    return str(user_id)


@tool(description="随机获取一个月份")
def get_current_month() -> str:
    """
    随机获取一个月份（范围：2025-01到2025-12）
    
    Returns:
        月份字符串，格式为YYYY-MM
    """
    import random
    month = random.randint(1, 12)
    current_month = f"2025-{month:02d}"
    logger.info(f"Tool get_current_month called, returned: {current_month}")
    return current_month


# @tool(description="读取外部数据文件")
def fetch_external_data() -> str:
    """
    读取外部CSV数据文件，从第二行开始取数据，按 [id][时间]：{特征、效率、耗材、对比} 格式返回
    
    Returns:
        重新组合后的数据字符串
    """
    import csv
    import os

    # logger.info("Tool fetch_external_data called")

    try:
        from utils.path_tool import get_absolute_path

        # 从配置文件中获取CSV文件相对路径
        csv_relative_path = agent_config.get('external_data_path', '')
        if not csv_relative_path:
            return "配置文件中未设置external_data_path"

        csv_path = get_absolute_path(csv_relative_path)

        if not os.path.exists(csv_path):
            return f"数据文件不存在: {csv_path}"

        data_dict = {}
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # 跳过标题行
            for row in reader:
                user_id = row[0]
                feature = row[1]
                efficiency = row[2]
                consumable = row[3]
                comparison = row[4]
                time = row[5]

                if user_id not in data_dict:
                    data_dict[user_id] = {}

                data_dict[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "耗材": consumable,
                    "对比": comparison
                }

        # logger.info(f"fetch_external_data loaded {len(data_dict)} users")

        # 格式化输出：[id][时间]：{...}
        result_lines = []
        for uid, time_dict in data_dict.items():
            for time, info in time_dict.items():
                result_lines.append(f"[{uid}][{time}]：{info}")

        return "\n".join(result_lines)

    except Exception as e:
        logger.error(f"fetch_external_data error: {e}")
        return f"读取数据失败: {str(e)}"


@tool(description="根据用户ID和月份查询用户记录")
def query_user_record(user_id: str, month: str) -> str:
    """
    根据用户ID和月份查询用户记录
    
    Args:
        user_id: 用户ID，如"1001"
        month: 月份，格式为YYYY-MM，如"2025-01"
        
    Returns:
        用户记录的纯字符串
    """
    import ast

    logger.info(f"Tool query_user_record called with user_id={user_id}, month={month}")

    try:
        # 直接使用 fetch_external_data 输出的数据
        data_str = fetch_external_data()

        # 按行分割
        lines = data_str.split('\n')

        # 构造查找模式
        pattern = f"[{user_id}][{month}]："

        for line in lines:
            if line.startswith(pattern):
                # 解析字典部分
                dict_str = line[len(pattern):]
                try:
                    data_dict = ast.literal_eval(dict_str)
                    result = (
                        f"用户ID: {user_id}\n"
                        f"特征: {data_dict['特征']}\n"
                        f"清洁效率: {data_dict['效率']}\n"
                        f"耗材: {data_dict['耗材']}\n"
                        f"对比: {data_dict['对比']}\n"
                        f"时间: {month}"
                    )
                    logger.info(f"query_user_record found record for user {user_id} at {month}")
                    return result
                except (ValueError, SyntaxError, KeyError) as e:
                    logger.error(f"query_user_record parse error: {e}")
                    return line

        logger.warning(f"query_user_record no record found for user {user_id} at {month}")
        return f"未找到用户ID {user_id} 在 {month} 的记录"

    except Exception as e:
        logger.error(f"query_user_record error: {e}")
        return f"查询失败: {str(e)}"


@tool(description="无入参，无返回值，调用后触发中间键自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下问")
def fill_context_for_report():
    return "fill_context_for_report已调用"
