import os
import pandas as pd
import re
from collections import Counter

def run_osa_fine(folder_path):
    """
    OSA 细筛分析函数：
    - 自动读取 CSV 或 XLSX 文件
    - 提取第二列的最大值（Peak Power）
    - 计算超过 Peak Power - 3 的点数（3dB通道数）
    - 输出列：Device Type, Peak Power (dBm), 3dB通道数, Device ID
    - 输出文件名：osa_fine_summary.csv
    """
    try:
        files = sorted([f for f in os.listdir(folder_path) if f.endswith(('.csv', '.xlsx'))])
        if not files:
            return "未找到 CSV/XLSX 文件，请检查文件夹内容。"

        summary_data = []
        device_counter = Counter()

        for file in files:
            file_path = os.path.join(folder_path, file)

            try:
                if file.endswith('.csv'):
                    df = pd.read_csv(file_path)
                elif file.endswith('.xlsx'):
                    df = pd.read_excel(file_path)
            except Exception as e:
                print(f"文件读取失败：{file}，错误：{e}")
                continue

            # 提取器件编号
            matches = re.findall(r"\d-\d-\d{4}", file)
            if matches:
                device_id = matches[0]
            else:
                continue

            # 提取第二列数据
            y_values = pd.to_numeric(df.iloc[:, 1], errors='coerce').dropna()
            if y_values.empty:
                continue

            # 峰值功率
            peak_power = round(y_values.max(), 2)

            # 计算 3dB 通道数（大于等于 peak_power - 3）
            threshold = peak_power - 3
            count_3db = (y_values >= threshold).sum()

            # 识别器件类型
            if "-6-" in file:
                device_type = 6
            elif "-7-" in file:
                device_type = 7
            elif "-8-" in file:
                device_type = 8
            else:
                device_type = "Unknown"

            # 保存结果
            summary_data.append([device_type, peak_power, count_3db, device_id])
            device_counter[device_id] += 1

        # 创建 DataFrame
        summary_df = pd.DataFrame(
            summary_data,
            columns=["Device Type", "Peak Power (dBm)", "3dB通道数", "Device ID"]
        )

        # 保存 CSV 文件
        output_path = os.path.join(folder_path, "osa_fine_summary.csv")
        summary_df.to_csv(output_path, index=False, encoding="utf-8-sig")

        # 返回消息
        total_files = len(files)
        device_total = len(summary_df)
        duplicates = {k: v for k, v in device_counter.items() if v > 1}

        result_msg = f"分析完成！结果已保存至 osa_fine_summary.csv\n总文件数：{total_files}，器件总数：{device_total}"
        if duplicates:
            result_msg += "\n重复测试的器件：\n"
            for device_id, count in duplicates.items():
                result_msg += f"- {device_id} 测试了 {count} 次\n"
        else:
            result_msg += "\n没有重复测试的器件。"

        return result_msg

    except Exception as e:
        return f"分析失败: {e}"