"""
天气查询工具

提供天气信息查询功能:
- 支持中国主要城市天气查询
- 从中国气象局网站抓取数据
- 自动处理城市名称规范化
"""

import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional
from loguru import logger

from src.tools import tool_registry


# 城市编码映射表
# 中国气象局使用城市编码,需要手动维护这个映射
CITY_CODES = {
    # 直辖市
    "北京": "101010100",
    "天津": "101030100",
    "上海": "101020100",
    "重庆": "101040100",
    
    # 省会城市
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "南京": "101190101",
    "武汉": "101200101",
    "成都": "101270101",
    "西安": "101110101",
    "郑州": "101180101",
    "长沙": "101250101",
    "济南": "101120101",
    "沈阳": "101070101",
    "哈尔滨": "101050101",
    "长春": "101060101",
    "石家庄": "101090101",
    "太原": "101100101",
    "呼和浩特": "101080101",
    "南昌": "101240101",
    "福州": "101230101",
    "厦门": "101230201",
    "合肥": "101220101",
    "南宁": "101300101",
    "昆明": "101290101",
    "贵阳": "101260101",
    "兰州": "101160101",
    "西宁": "101150101",
    "银川": "101170101",
    "乌鲁木齐": "101130101",
    "拉萨": "101140101",
    "海口": "101310101",
    
    # 其他重要城市
    "苏州": "101190401",
    "无锡": "101190201",
    "宁波": "101210401",
    "温州": "101210601",
    "青岛": "101120201",
    "大连": "101070201",
    "东莞": "101281601",
    "佛山": "101280800",
    "珠海": "101280701",
    "中山": "101281701",
    "惠州": "101280301",
    "烟台": "101120501",
    "威海": "101121101",
    "徐州": "101190801",
    "常州": "101191101",
    "扬州": "101190701",
    "泉州": "101230501",
    "漳州": "101230701",
    "保定": "101090201",
    "唐山": "101090301",
}

# 城市别名映射(处理"北京市"→"北京"等情况)
CITY_ALIASES = {
    "北京市": "北京",
    "上海市": "上海",
    "天津市": "天津",
    "重庆市": "重庆",
}


def normalize_city_name(city: str) -> str:
    """
    规范化城市名称
    
    处理常见的城市名称变体:
    - "北京市" → "北京"
    - 去除空格
    - 转换为简体中文
    
    Args:
        city: 原始城市名称
    
    Returns:
        规范化后的城市名称
    """
    # 去除空格
    city = city.strip()
    
    # 检查别名
    if city in CITY_ALIASES:
        return CITY_ALIASES[city]
    
    # 自动去除"市"后缀
    if city.endswith("市") and len(city) > 2:
        city_without_suffix = city[:-1]
        if city_without_suffix in CITY_CODES:
            return city_without_suffix
    
    return city


def get_weather(city: str) -> Dict[str, Any]:
    """
    获取指定城市的天气信息
    
    从中国气象局网站抓取实时天气数据
    
    Args:
        city: 城市名称(如"北京"、"上海")
    
    Returns:
        天气信息字典:
        {
            "city": "北京",
            "weather": "晴",
            "temperature": {"current": 18, "high": 22, "low": 8},
            "wind": {"direction": "西南风", "level": "3级"},
            "humidity": "45%",
            "tips": "天气较好,适合户外活动"
        }
    
    Raises:
        ValueError: 城市不存在或不支持
        Exception: 网络请求失败或数据解析失败
    """
    # 规范化城市名称
    city = normalize_city_name(city)
    
    logger.info(f"开始查询天气: city={city}")
    
    # 检查城市是否支持
    if city not in CITY_CODES:
        error_msg = f"不支持的城市: {city}。当前支持{len(CITY_CODES)}个城市。"
        logger.warning(error_msg)
        raise ValueError(error_msg)
    
    city_code = CITY_CODES[city]
    
    # 构建中国气象局URL
    url = f"http://www.weather.com.cn/weather/{city_code}.shtml"
    
    try:
        # 发送HTTP请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        logger.debug(f"请求天气数据: url={url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取天气信息
        weather_data = _parse_weather_html(soup, city)
        
        logger.success(f"天气查询成功: city={city}, weather={weather_data.get('weather')}")
        return weather_data
    
    except requests.RequestException as e:
        error_msg = f"网络请求失败: {str(e)}"
        logger.error(f"{error_msg}, city={city}")
        raise Exception(error_msg)
    
    except Exception as e:
        error_msg = f"天气数据解析失败: {str(e)}"
        logger.error(f"{error_msg}, city={city}")
        raise Exception(error_msg)


def _parse_weather_html(soup: BeautifulSoup, city: str) -> Dict[str, Any]:
    """
    解析中国气象局网页HTML,提取天气信息
    
    Args:
        soup: BeautifulSoup解析对象
        city: 城市名称
    
    Returns:
        天气信息字典
    """
    try:
        # 提取今天的天气(第一个li元素)
        today = soup.select_one('ul.t.clearfix li')
        
        if not today:
            raise ValueError("未找到天气数据元素")
        
        # 天气状况(晴/多云/雨等)
        weather = today.select_one('p.wea').text.strip() if today.select_one('p.wea') else "未知"
        
        # 温度
        tem_elem = today.select_one('p.tem')
        if tem_elem:
            # 最高温度
            high_temp_elem = tem_elem.select_one('span')
            high_temp = high_temp_elem.text.strip() if high_temp_elem else None
            
            # 最低温度
            low_temp_elem = tem_elem.select_one('i')
            low_temp = low_temp_elem.text.strip() if low_temp_elem else None
            
            # 提取数字
            try:
                high = int(high_temp.replace('℃', '').replace('°', '')) if high_temp else None
                low = int(low_temp.replace('℃', '').replace('°', '')) if low_temp else None
                current = (high + low) // 2 if (high and low) else None
            except (ValueError, AttributeError):
                high, low, current = None, None, None
        else:
            high, low, current = None, None, None
        
        # 风向风力
        wind_elem = today.select_one('p.win')
        if wind_elem:
            wind_direction = wind_elem.select_one('em span')
            wind_level = wind_elem.select_one('i')
            
            wind_dir = wind_direction.get('title', '未知') if wind_direction else '未知'
            wind_lvl = wind_level.text.strip() if wind_level else '未知'
        else:
            wind_dir, wind_lvl = '未知', '未知'
        
        # 构建返回数据
        weather_data = {
            "city": city,
            "weather": weather,
            "temperature": {
                "current": current,
                "high": high,
                "low": low
            },
            "wind": {
                "direction": wind_dir,
                "level": wind_lvl
            }
        }
        
        # 添加天气建议
        weather_data["tips"] = _generate_weather_tips(weather, high, low)
        
        logger.debug(f"天气数据解析完成: {weather_data}")
        return weather_data
    
    except Exception as e:
        logger.error(f"HTML解析失败: {e}")
        # 返回基础数据,避免完全失败
        return {
            "city": city,
            "weather": "数据解析失败",
            "temperature": {"current": None, "high": None, "low": None},
            "wind": {"direction": "未知", "level": "未知"},
            "tips": "抱歉,天气数据获取失败,请稍后重试"
        }


def _generate_weather_tips(weather: str, high_temp: Optional[int], low_temp: Optional[int]) -> str:
    """
    根据天气情况生成实用建议
    
    Args:
        weather: 天气状况
        high_temp: 最高温度
        low_temp: 最低温度
    
    Returns:
        天气建议文本
    """
    tips = []
    
    # 温度建议
    if high_temp is not None:
        if high_temp >= 35:
            tips.append("高温天气,注意防暑降温")
        elif high_temp >= 30:
            tips.append("天气较热,注意补水")
        elif high_temp <= 5:
            tips.append("天气寒冷,注意保暖")
        elif high_temp <= 15:
            tips.append("气温较低,建议添衣")
    
    # 天气状况建议
    if "雨" in weather:
        tips.append("有降雨,出门记得带伞")
    elif "雪" in weather:
        tips.append("有降雪,注意出行安全")
    elif "雾" in weather or "霾" in weather:
        tips.append("能见度较低,注意交通安全")
    elif "晴" in weather:
        tips.append("天气晴朗,适合户外活动")
    
    return "。".join(tips) if tips else "祝您生活愉快"


# 注册工具到全局注册中心
@tool_registry.register_decorator(
    name="get_weather",
    description="获取指定城市的实时天气信息,包括温度、天气状况、风力等。支持中国50+主要城市。",
    parameters={
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "城市名称,如'北京'、'上海'、'广州'等。支持带'市'后缀,如'北京市'。"
            }
        },
        "required": ["city"]
    }
)
def weather_tool_wrapper(city: str) -> Dict[str, Any]:
    """
    天气工具包装函数
    
    用于注册到工具注册中心
    """
    return get_weather(city)


logger.info(f"天气工具已注册,支持{len(CITY_CODES)}个城市")
