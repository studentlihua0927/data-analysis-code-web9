import os
import pandas as pd
import re
from collections import Counter

def run_liv(folder_path):
    """
    LIV 数据分析函数（2025精简版）
    - 自动读取文件名包含 "OC" 或 "0V" 的 CSV 文件
    - 筛选电压第一行在 -0.5 ~ 0.5 范围内的文件
    - 输出 liv_summary.csv，包含 Device Type、Power@150mA、WPE (%)、Device ID
    """

    try:
        # 1. 读取所有包含 "OC" 或 "0V" 的 CSV 文件
        files = sorted([
            f for f in os.listdir(folder_path)
            if f.endswith('.csv') and ("OC" in f or "0V" in f)
        ])
        if not files:
            return "未找到符合条件的 CSV 文件，请检查文件夹内容。"

        results = []
        device_count = Counter()

        # 2. 遍历文件进行分析
        for file in files:
            file_path = os.path.join(folder_path, file)
            df = pd.read_csv(file_path)

            # 检查第一行电压是否在 ±0.5 范围内
            first_voltage = pd.to_numeric(df.iloc[0, 1], errors='coerce')
            if not (-0.5 <= first_voltage <= 0.5):
                continue

            # 获取数值列
            current = pd.to_numeric(df.iloc[:, 0], errors='coerce')  # mA
            voltage = pd.to_numeric(df.iloc[:, 1], errors='coerce')  # V
            power = pd.to_numeric(df.iloc[:, 2], errors='coerce')    # mW

            # 提取 Device ID
            matches = re.findall(r"\d-\d-\d{4}", file)
            if matches:
                device_id = matches[0]
            else:
                continue

            device_count[device_id] += 1

            # 计算 WPE 序列并取最大值
            wpe_series = power / (current * voltage) * 100
            wpe_series = wpe_series.replace([float("inf"), -float("inf")], pd.NA).dropna()
            wpe_max = round(wpe_series.max(), 2) if not wpe_series.empty else None

            # 取电流为 150 mA 时的功率
            power_150 = power[current == 150].values
            power_150_value = round(power_150[0], 2) if len(power_150) > 0 else None

            # 提取器件类型
            if "-6-" in file:
                device_type = 6
            elif "-7-" in file:
                device_type = 7
            elif "-8-" in file:
                device_type = 8
            else:
                device_type = "Unknown"

            # 添加结果记录（调整顺序：Power → WPE）
            results.append([device_type, power_150_value, wpe_max, device_id])

        # 3. 转换为 DataFrame
        df_result = pd.DataFrame(results, columns=["Device Type", "Power at 150 mA (mW)", "WPE (%)", "Device ID"])

        # 4. 保存到 CSV
        output_path = os.path.join(folder_path, "liv_summary.csv")
        df_result.to_csv(output_path, index=False, encoding="utf-8-sig")

        # 5. 返回文字信息
        total_files = len(files)
        analyzed_count = len(df_result)
        return f"分析完成：共分析 {analyzed_count} 个器件，结果已保存为 liv_summary.csv"

    except Exception as e:
        return f"分析失败: {e}"


# 本地调试入口
if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    print(run_liv(folder))