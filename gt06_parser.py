"""
Парсер протокола GT06 (Concox/Sinotrack)

Структура пакета:
┌────────┬────────┬──────────┬─────────┬──────────┬────────┐
│ Start  │ Length │ Protocol │  Data   │ Checksum │  End   │
│ 78 78  │  1byte │  1byte   │ N bytes │  2bytes  │ 0D 0A  │
└────────┴────────┴──────────┴─────────┴──────────┴────────┘

Типы пакетов:
- 0x01: Login
- 0x12: Location
- 0x13: Status (heartbeat)
- 0x16: Alarm
"""

import struct
from datetime import datetime
from typing import Optional, Dict, Any


class GT06Parser:
    # Типы протоколов
    PROTOCOL_LOGIN = 0x01
    PROTOCOL_LOCATION = 0x12
    PROTOCOL_STATUS = 0x13
    PROTOCOL_ALARM = 0x16
    PROTOCOL_HEARTBEAT = 0x23
    
    # Маркеры пакета
    START_MARKER = bytes([0x78, 0x78])
    END_MARKER = bytes([0x0D, 0x0A])
    
    def parse(self, data: bytes) -> Optional[Dict[str, Any]]:
        """Парсит пакет GT06"""
        if len(data) < 5:
            return None
        
        if len(data) < 10 or data[2] + 5 != len(data) or data[-2:] != self.END_MARKER:
            return None
        if data[3] == self.PROTOCOL_LOGIN and len(data) < 18:
            return None
        if data[3] in (self.PROTOCOL_LOCATION, self.PROTOCOL_ALARM) and len(data) < 28:
            return None
        # Проверяем маркер начала GT06
        if data[:2] != self.START_MARKER:
            return None
        
        length = data[2]
        protocol = data[3]
        
        result = {
            'protocol': protocol,

        }
        
        if protocol == self.PROTOCOL_LOGIN:
            result.update(self._parse_login(data))
        elif protocol == self.PROTOCOL_LOCATION:
            result.update(self._parse_location(data))
        elif protocol in (self.PROTOCOL_STATUS, self.PROTOCOL_HEARTBEAT):
            result.update(self._parse_heartbeat(data))
        elif protocol == self.PROTOCOL_ALARM:
            result.update(self._parse_location(data))
            result['alarm'] = True
            
        return result
    
    def _parse_login(self, data: bytes) -> Dict[str, Any]:
        """Парсит пакет логина (IMEI)"""
        # IMEI в BCD формате: байты 4-11
        imei_bytes = data[4:12]
        imei = ''.join(f'{b:02x}' for b in imei_bytes).lstrip('0')
        
        # Серийный номер пакета
        serial = struct.unpack('>H', data[12:14])[0] if len(data) > 13 else 0
        
        return {
            'type': 'login',
            'imei': imei,
            'serial': serial
        }
    
    def _parse_location(self, data: bytes) -> Dict[str, Any]:
        """Парсит пакет местоположения"""
        try:
            # Дата/время: байты 4-9
            year = data[4] + 2000
            month = data[5]
            day = data[6]
            hour = data[7]
            minute = data[8]
            second = data[9]
            
            device_time = datetime(year, month, day, hour, minute, second)
            
            # Количество спутников и статус GPS
            gps_info = data[10]
            satellites = gps_info & 0x0F
            gps_valid = (gps_info & 0x10) != 0
            
            # Широта: байты 11-14 (little endian, в минутах * 30000)
            lat_raw = struct.unpack('>I', data[11:15])[0]
            lat = lat_raw / 1800000.0
            
            # Долгота: байты 15-18
            lng_raw = struct.unpack('>I', data[15:19])[0]
            lng = lng_raw / 1800000.0
            
            # Скорость: байт 19
            speed = data[19]
            
            # Курс и статус: байты 20-21
            course_status = struct.unpack('>H', data[20:22])[0]
            course = course_status & 0x03FF
            
            # Проверяем полушария
            lat_south = (course_status & 0x0400) != 0
            lng_west = (course_status & 0x0800) != 0
            
            if lat_south:
                lat = -lat
            if lng_west:
                lng = -lng
                
            return {
                'type': 'location',
                'device_time': device_time.isoformat(),
                'lat': round(lat, 7),
                'lng': round(lng, 7),
                'speed': speed,
                'course': course,
                'satellites': satellites,
                'gps_valid': gps_valid
            }
        except Exception as e:
            return {
                'type': 'location',
                'error': str(e)
            }
    
    def _parse_heartbeat(self, data: bytes) -> Dict[str, Any]:
        """Парсит heartbeat пакет"""
        return {
            'type': 'heartbeat'
        }
