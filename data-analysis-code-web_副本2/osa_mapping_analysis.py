import os
import pandas as pd
import re

def run_osa_mapping(folder_path):
    """
    OSA Mapping 分析函数：
    - 读取所有 .xlsx 文件
    - 输出三列：Device Type, Peak Number, Device ID
    """

    try:
        results = []

        for file in sorted(os.listdir(folder_path)):
            if not file.endswith('.xlsx'):
                continue  # 跳过非xlsx文件

            # 文件路径
            file_path = os.path.join(folder_path, file)

            try:
                # 读取 Excel 文件
                df = pd.read_excel(file_path, header=None)

                # 第二列是我们关注的数值列（假设为 df.iloc[:, 1]）
                values = pd.to_numeric(df.iloc[:, 1], errors='coerce').dropna()
                if values.empty:
                    print(f"警告：{file} 中数值列为空，跳过")
                    continue

                # 提取最大值
                peak_number = round(values.max(), 2)

                # 提取器件类型（6, 7, 8）
                if "-6-" in file:
                    device_type = 6
                elif "-7-" in file:
                    device_type = 7
                elif "-8-" in file:
                    device_type = 8
                else:
                    device_type = "Unknown"

                # 提取器件编号 例如 1-6-2664
                match = re.search(r"\d-\d-\d{4}", file)
                device_id = match.group(0) if match else "Unknown"

                # 保存一行结果
                results.append([device_type, peak_number, device_id])

            except Exception as fe:
                print(f"处理文件 {file} 出错：{fe}")
                continue

        # 保存结果
        if not results:
            return "未找到有效数据，可能格式不符合要求。"

        result_df = pd.DataFrame(results, columns=["Device Type", "Peak Number", "Device ID"])
        output_path = os.path.join(folder_path, "osa_mapping_summary.csv")
        result_df.to_csv(output_path, index=False, encoding='utf-8-sig')

        return f"分析完成！共处理文件数：{len(results)}，结果已保存至 osa_mapping_summary.csv"

    except Exception as e:
        return f"程序运行失败：{e}"

# 调试用
if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    print(run_osa_mapping(folder))