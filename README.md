# 激光传感器LabVIEW集成项目

这是一个用于LabVIEW集成的激光传感器项目，提供Python接口供LabVIEW调用。

## 项目概述

本项目实现了激光传感器与LabVIEW的集成，通过Python脚本作为中间层，实现传感器数据的读取和处理。

### 系统架构

激光传感器 → STM32开发板 → Python脚本 → LabVIEW (32位)

## 技术栈

- **LabVIEW**: 2024Q1 (32位)
- **Python**: 3.12 (64位)
- **传感器**: 激光测距传感器
- **开发板**: STM32
- **串口**: COM8 (921600波特率)

## 文件结构

```
.
├── README.md              # 项目说明文档
├── get_distance_cli.py    # 单次运行版本（推荐）
├── random_number_cli.py   # 测试用随机数生成器
├── laser_sensor.py        # 激光传感器驱动
└── requirements.txt       # Python依赖
```

## 功能说明

### 1. get_distance_cli.py（推荐使用）

**功能**: 单次运行，读取一次距离值后退出

**特点**:
- 每次调用自动初始化传感器
- 读取一次距离值后关闭串口
- 确保串口资源正确释放
- 输出格式：纯数字（如 "2680"）

**LabVIEW使用方法**:
```
Command Line: "C:\Users\25709\AppData\Local\Programs\Python\Python312\python.exe" "e:\Trae\Trae CN\Profiles\SDM_18\get_distance_cli.py"
Run in Separate Process: True
Wait Until Completion: True
Standard Output: 连接到字符串控件
```

### 2. random_number_cli.py

**功能**: 测试用随机数生成器

**特点**:
- 生成1000-3000之间的随机数
- 用于LabVIEW配置测试
- 无需硬件传感器

### 3. laser_sensor.py

**功能**: 激光传感器驱动

**主要功能**:
- 串口通信
- 传感器初始化
- 距离读取
- CRC校验

## 安装说明

### 1. Python环境配置

```bash
# 安装依赖
pip install pyserial

# 验证安装
python -c "import serial; print('Serial module installed successfully')"
```

### 2. LabVIEW配置

1. **System Exec函数配置**:
   - Command Line: 完整Python路径和脚本路径
   - Run in Separate Process: True
   - Wait Until Completion: True（单次运行版本）
   - Standard Output: 连接到字符串控件

2. **数据处理**:
   - 使用"String to Number"转换输出
   - 处理-1表示错误

### 3. 连线配置
   - SDM18 3V3-> 面包板正极 GND->面包板负极
   - SDM18 TXD -> PA3 RXD -> PA2

## 使用示例

### LabVIEW程序流程

```
1. 调用Python脚本
2. 读取Standard Output
3. 转换为数值
4. 显示或处理距离值
```

### 错误处理

- **-1**: 传感器初始化失败或读取错误
- **空输出**: 检查Python路径和脚本路径
- **串口占用**: 运行cleanup_processes.py清理

## 常见问题

### 1. 串口被占用

**解决方案**:
```bash
python cleanup_processes.py
```

### 2. LabVIEW输出为空

**可能原因**:
- Python路径不正确
- 脚本路径错误
- 串口未连接

**解决方案**:
- 使用完整路径
- 检查串口连接
- 测试random_number_cli.py

### 3. 权限问题

**解决方案**:
- 以管理员身份运行LabVIEW
- 检查串口权限

### 4. Labview弹窗卡死问题
- 请注意get_distance_cli.py为单次运行版本，务必确认System Exec的“等待运行结束”选择为True，防止弹窗卡死

## 版本说明

该版本为Demo版本，仅提供运行验证，后续持续优化

## 联系方式

如有问题，请提交Issue或联系开发者.
