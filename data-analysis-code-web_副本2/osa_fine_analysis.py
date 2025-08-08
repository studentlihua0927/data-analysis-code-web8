import os
import pandas as pd
import re

def run_osa_fine(folder_path):
    results = []

    for file in os.listdir(folder_path):
        if not file.endswith(".csv"):
            continue

        file_path = os.path.join(folder_path, file)
        df = pd.read_csv(file_path, header=None)

        # 取第33行（索引32）之后的第二列（索引1）
        peak_data = pd.to_numeric(df.iloc[32:, 1], errors='coerce').dropna()

        if peak_data.empty:
            continue

        # 第33行后的最大值
        peak_power = peak_data.max()

        # 统计比 (peak - 3) 更大的数量
        count_above = (peak_data > (peak_power - 3)).sum()

        # 解析器件类型
        if "-6-" in file:
            device_type = 6
        elif "-7-" in file:
            device_type = 7
        elif "-8-" in file:
            device_type = 8
        else:
            device_type = "Unknown"

        # 提取条件：电流和电压（格式如 1-6-2664-118-3.15-...）
        match = re.search(r'-(\d+)-([\d.]+)-', file)
        if match:
            current = match.group(1)
            voltage = match.group(2)
            condition = f"{current}mA-{voltage}V"
        else:
            condition = "N/A"

        # 提取 device_id
        match_id = re.search(r'\d-\d-\d{4}', file)
        device_id = match_id.group(0) if match_id else "Unknown"

        # 添加一行结果
        results.append([device_type, round(peak_power, 2), count_above, condition, device_id])

    if not results:
        return "未找到符合条件的 CSV 文件或数据为空"

    # 保存结果到 CSV
    df_result = pd.DataFrame(results, columns=["Device Type", "Peak Power", "Count > (Peak-3)", "Condition", "Device ID"])
    output_path = os.path.join(folder_path, "osa_fine_summary.csv")
    df_result.to_csv(output_path, index=False, encoding="utf-8-sig")

    return "细筛分析完成，结果保存为 osa_fine_summary.csv"