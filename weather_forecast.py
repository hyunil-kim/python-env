#!/usr/bin/env python3
"""
간단한 날씨 정보 스크립트

설명:
 - 위치 이름(예: "Seoul")을 사용해 Nominatim으로 좌표를 얻습니다.
 - 얻은 좌표로 Open-Meteo API를 호출하여 현재 날씨와 내일(다음 날짜)의 일간 예보를 출력합니다.
 - API 키 필요 없음.

사용법:
  python weather_forecast.py --location "Seoul"
  python weather_forecast.py --lat 37.5665 --lon 126.9780

"""
from __future__ import annotations
import argparse
import json
import urllib.parse
import urllib.request
import sys
from typing import Optional, Tuple


USER_AGENT = 'weather-forecast-script/1.0 (https://github.com/)'


def geocode_location(location: str) -> Optional[Tuple[float, float, str]]:
    """Nominatim으로 위치 이름을 위도/경도로 변환합니다. 실패 시 None 반환."""
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({
        'q': location,
        'format': 'json',
        'limit': 1,
    })
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.load(resp)
            if not data:
                return None
            item = data[0]
            lat = float(item['lat'])
            lon = float(item['lon'])
            display_name = item.get('display_name', location)
            return lat, lon, display_name
    except Exception as e:
        print('Geocoding error:', e, file=sys.stderr)
        return None


def fetch_weather(lat: float, lon: float) -> Optional[dict]:
    """Open-Meteo에서 현재 날씨와 2일치 일별 예보를 가져옵니다."""
    params = {
        'latitude': lat,
        'longitude': lon,
        'current_weather': 'true',
        'daily': 'temperature_2m_max,temperature_2m_min,weathercode',
        'timezone': 'auto',
        'forecast_days': 2,
    }
    url = 'https://api.open-meteo.com/v1/forecast?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.load(resp)
    except Exception as e:
        print('Weather API error:', e, file=sys.stderr)
        return None


WEATHER_CODE = {
    0: 'Clear sky',
    1: 'Mainly clear',
    2: 'Partly cloudy',
    3: 'Overcast',
    45: 'Fog',
    48: 'Depositing rime fog',
    51: 'Light drizzle',
    53: 'Moderate drizzle',
    55: 'Dense drizzle',
    56: 'Light freezing drizzle',
    57: 'Dense freezing drizzle',
    61: 'Slight rain',
    63: 'Moderate rain',
    65: 'Heavy rain',
    66: 'Light freezing rain',
    67: 'Heavy freezing rain',
    71: 'Slight snow',
    73: 'Moderate snow',
    75: 'Heavy snow',
    77: 'Snow grains',
    80: 'Slight rain showers',
    81: 'Moderate rain showers',
    82: 'Violent rain showers',
    85: 'Slight snow showers',
    86: 'Heavy snow showers',
    95: 'Thunderstorm',
    96: 'Thunderstorm with slight hail',
    99: 'Thunderstorm with heavy hail',
}


def describe_code(code: int) -> str:
    return WEATHER_CODE.get(code, f'Weather code {code}')


def print_forecast(data: dict, display_name: str) -> None:
    # current weather
    cur = data.get('current_weather')
    print(f'Location: {display_name}')
    if cur:
        temp = cur.get('temperature')
        wind = cur.get('windspeed')
        code = cur.get('weathercode')
        print(f'현재: {temp}°C, 풍속 {wind} km/h, 상태: {describe_code(code)}')
    else:
        print('현재 날씨 정보를 가져올 수 없습니다.')

    # daily -> tomorrow index 1 if available
    daily = data.get('daily', {})
    dates = daily.get('time', [])
    tmax = daily.get('temperature_2m_max', [])
    tmin = daily.get('temperature_2m_min', [])
    wcodes = daily.get('weathercode', [])

    if len(dates) >= 2:
        print('\n내일 예보:')
        print(f'날짜: {dates[1]}')
        print(f'최고/최저: {tmax[1]}°C / {tmin[1]}°C')
        print(f'상태: {describe_code(wcodes[1])}')
    else:
        print('\n내일 예보를 가져올 수 없습니다.')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--location', '-l', type=str, default=None, help='지역 이름(예: "Seoul")')
    p.add_argument('--lat', type=float, default=None, help='직접 위도 지정')
    p.add_argument('--lon', type=float, default=None, help='직접 경도 지정')
    args = p.parse_args()

    if args.lat is not None and args.lon is not None:
        lat, lon = args.lat, args.lon
        display_name = f'{lat},{lon}'
    elif args.location:
        geoc = geocode_location(args.location)
        if not geoc:
            print('위치 정보를 찾을 수 없습니다.', file=sys.stderr)
            sys.exit(1)
        lat, lon, display_name = geoc
    else:
        print('사용법: --location "Seoul" 또는 --lat --lon 사용', file=sys.stderr)
        sys.exit(1)

    data = fetch_weather(lat, lon)
    if not data:
        print('날씨 정보를 가져오지 못했습니다.', file=sys.stderr)
        sys.exit(1)

    print_forecast(data, display_name)


if __name__ == '__main__':
    main()
