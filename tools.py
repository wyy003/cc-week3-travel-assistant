"""
工具函数定义
这些是 LLM 可以调用的真实工具
"""
import os
import requests
from typing import Dict, Any


def get_weather(city: str) -> Dict[str, Any]:
    """
    获取城市天气（真实 API）

    Args:
        city: 城市名称（中文或英文）

    Returns:
        天气信息字典
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return {"error": "未设置 OPENWEATHER_API_KEY 环境变量"}

    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=zh_cn"
        response = requests.get(url, timeout=10)
        data = response.json()

        if response.status_code == 200:
            return {
                "city": data["name"],
                "temperature": data["main"]["temp"],
                "condition": data["weather"][0]["description"],
                "humidity": data["main"]["humidity"]
            }
        else:
            return {"error": f"查询失败: {data.get('message', '未知错误')}"}
    except Exception as e:
        return {"error": f"请求出错: {str(e)}"}


def search_hotels(city: str, checkin_date: str) -> Dict[str, Any]:
    """
    搜索酒店（Mock 数据）

    Args:
        city: 城市名称
        checkin_date: 入住日期

    Returns:
        酒店列表
    """
    # Mock 数据
    hotels = {
        "东京": [
            {"name": "东京希尔顿酒店", "price": 1200, "rating": 4.5},
            {"name": "新宿王子大饭店", "price": 800, "rating": 4.2},
            {"name": "浅草豪景酒店", "price": 600, "rating": 4.0}
        ],
        "Tokyo": [
            {"name": "Tokyo Hilton", "price": 1200, "rating": 4.5},
            {"name": "Shinjuku Prince Hotel", "price": 800, "rating": 4.2},
            {"name": "Asakusa View Hotel", "price": 600, "rating": 4.0}
        ],
        "北京": [
            {"name": "北京国贸大酒店", "price": 1500, "rating": 4.8},
            {"name": "北京饭店", "price": 1000, "rating": 4.5},
            {"name": "如家快捷酒店", "price": 300, "rating": 3.8}
        ]
    }

    city_hotels = hotels.get(city, [
        {"name": f"{city}中心酒店", "price": 500, "rating": 4.0},
        {"name": f"{city}商务酒店", "price": 300, "rating": 3.5}
    ])

    return {
        "city": city,
        "checkin_date": checkin_date,
        "hotels": city_hotels
    }


def search_flights(origin: str, destination: str, date: str) -> Dict[str, Any]:
    """
    搜索航班（Mock 数据）

    Args:
        origin: 出发城市
        destination: 目的地城市
        date: 出发日期

    Returns:
        航班列表
    """
    # Mock 数据
    return {
        "origin": origin,
        "destination": destination,
        "date": date,
        "flights": [
            {"flight_number": "CA123", "departure": "08:00", "arrival": "12:30", "price": 1500},
            {"flight_number": "MU456", "departure": "14:00", "arrival": "18:30", "price": 1200},
            {"flight_number": "CZ789", "departure": "20:00", "arrival": "00:30+1", "price": 900}
        ]
    }


# 工具定义（给 OpenAI API 用的 schema）
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的实时天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，例如：北京、东京、Tokyo"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_hotels",
            "description": "搜索指定城市的酒店信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    },
                    "checkin_date": {
                        "type": "string",
                        "description": "入住日期，格式：YYYY-MM-DD"
                    }
                },
                "required": ["city", "checkin_date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_flights",
            "description": "搜索航班信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "出发城市"
                    },
                    "destination": {
                        "type": "string",
                        "description": "目的地城市"
                    },
                    "date": {
                        "type": "string",
                        "description": "出发日期，格式：YYYY-MM-DD"
                    }
                },
                "required": ["origin", "destination", "date"]
            }
        }
    }
]


# 工具函数映射
TOOL_FUNCTIONS = {
    "get_weather": get_weather,
    "search_hotels": search_hotels,
    "search_flights": search_flights
}
