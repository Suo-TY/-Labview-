import serial
import time

class LaserSensor:
    def __init__(self, port='COM8', baudrate=921600, timeout=0.1):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.CRC16_POLYNOMIAL = 0x8005
    
    def calculate_crc16(self, data):
        wCRCin = 0xffff
        wCPoly = self.CRC16_POLYNOMIAL
        
        for wChar in data:
            # 输入反转
            temp_char = wChar
            wChar = 0
            for i in range(8):
                if temp_char & 0x01:
                    wChar |= 0x01 << (7 - i)
                temp_char >>= 1
            
            wCRCin ^= (wChar << 8)
            for i in range(8):
                if wCRCin & 0x8000:
                    wCRCin = (wCRCin << 1) ^ wCPoly
                else:
                    wCRCin = wCRCin << 1
        
        # 输出反转
        temp_short = wCRCin
        wCRCin = 0
        for i in range(16):
            if temp_short & 0x01:
                wCRCin |= 0x01 << (15 - i)
            temp_short >>= 1
        
        return wCRCin
    
    def open(self):
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            if self.ser.is_open:
                return True
            return False
        except Exception as e:
            return False
    
    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
    
    def send_command(self, command):
        if self.ser and self.ser.is_open:
            try:
                self.ser.write(command)
                return True
            except Exception as e:
                return False
        return False
    
    def stop_scan(self):
        send_buf = [0xA5, 0x03, 0x20, 0x02, 0x00, 0x00, 0x00]
        crc_data = self.calculate_crc16(send_buf)
        send_buf.extend([(crc_data & 0xFF00) >> 8, crc_data & 0xFF])
        return self.send_command(bytes(send_buf))
    
    def start_scan(self):
        send_buf = [0xA5, 0x03, 0x20, 0x01, 0x00, 0x00, 0x00, 0x02, 0x6E]
        return self.send_command(bytes(send_buf))
    
    def initialize(self):
        try:
            if not self.open():
                return False
            
            time.sleep(0.2)  # 等待串口初始化完成
            
            # 发送停止扫描命令
            self.stop_scan()
            time.sleep(0.2)  # 发送命令之间要有间隔
            
            # 发送开始扫描命令
            self.start_scan()
            time.sleep(0.1)
            return True
        except Exception as e:
            # 如果发生异常，确保关闭串口
            self.close()
            return False
    
    def read_distance(self):
        if not self.ser or not self.ser.is_open:
            return None
        
        # 尝试读取数据
        buffer = bytearray()
        
        while True:
            try:
                # 读取100字节数据
                data = self.ser.read(100)
                if data:
                    buffer.extend(data)
                
                # 查找0xA5开头的数据包
                start_index = buffer.find(b'\xA5')
                if start_index != -1:
                    # 确保有足够的数据读取长度字段
                    if len(buffer) - start_index >= 7:
                        # 读取数据长度
                        data_length = (buffer[start_index+5] << 8 | buffer[start_index+6])
                        total_packet_length = 7 + data_length + 2  # 7字节头 + 数据长度 + 2字节CRC
                        
                        # 确保有足够的数据
                        if len(buffer) - start_index >= total_packet_length:
                            packet = buffer[start_index:start_index+total_packet_length]
                            
                            # 检查数据包格式
                            if packet[1] == 0x03 and packet[2] == 0x20 and packet[3] == 0x01:
                                # 计算CRC校验
                                crclen = data_length + 7
                                crc_data = self.calculate_crc16(packet[:crclen])
                                CRC_buff = packet[crclen] << 8 | packet[crclen+1]
                                
                                if crc_data == CRC_buff:
                                    # 提取距离数据
                                    if data_length >= 12:  # 确保有足够的数据提取距离
                                        # 与C语言代码保持一致：dis = Rx_buffer_ok[7+7]<<8 | Rx_buffer_ok[7+6]
                                        dis = packet[7 + 7] << 8 | packet[7 + 6]  # 注意字节顺序
                                        return dis
                    
                # 保持buffer长度合理
                if len(buffer) > 1000:
                    buffer = buffer[-500:]
                    
            except Exception as e:
                return None

# 供LabVIEW调用的函数
def get_distance():
    sensor = LaserSensor(port='COM8')
    try:
        if sensor.initialize():
            result = sensor.read_distance()
            if result:
                return result
            else:
                return -1
        else:
            return -1
    finally:
        sensor.close()

# 测试代码
if __name__ == "__main__":
    try:
        while True:
            distance = get_distance()
            if distance != -1:
                print(f"当前距离: {distance}mm")
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n用户中断程序，正在清理资源...")
    except Exception as e:
        print(f"程序发生错误: {e}")