import streamlit as st
import pandas as pd
import tempfile
import os

# 导入你的分析函数（保持不变）
from liv_analysis import run_liv
from osa_mapping_analysis import run_osa_mapping
from osa_fine_analysis import run_osa_fine

st.title("QD 数据分析网页工具")
st.write("请上传 CSV 或 Excel 文件，选择分析类型并点击“开始分析”。系统将生成 summary.csv 文件供下载。")

# 上传文件，支持 csv 和 xlsx
uploaded_files = st.file_uploader(
    "请上传多个 CSV 或 Excel 文件（.csv / .xlsx）",
    type=["csv", "xlsx"],
    accept_multiple_files=True
)

# 分析类型选择（保持你的三种分析）
analysis_type = st.radio(
    "选择分析类型",
    ("LIV 分析", "OSA Mapping 分析", "OSA 细筛分析")
)

# 分析按钮
if st.button("开始分析"):
    if not uploaded_files:
        st.error("请先上传文件！")
    else:
        try:
            with tempfile.TemporaryDirectory() as tmpdirname:
                saved_files = []

                # 将文件保存到临时文件夹
                for uploaded_file in uploaded_files:
                    file_path = os.path.join(tmpdirname, uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    saved_files.append(file_path)

                # 调用对应分析函数
                if analysis_type == "LIV 分析":
                    result_msg = run_liv(tmpdirname)
                    summary_filename = "liv_summary.csv"
                elif analysis_type == "OSA Mapping 分析":
                    result_msg = run_osa_mapping(tmpdirname)
                    summary_filename = "osa_mapping_summary.csv"
                else:
                    result_msg = run_osa_fine(tmpdirname)
                    summary_filename = "osa_fine_summary.csv"

                # 输出结果信息
                st.success(result_msg)

                # 提供 CSV 下载
                summary_path = os.path.join(tmpdirname, summary_filename)
                if os.path.exists(summary_path):
                    with open(summary_path, "rb") as f:
                        st.download_button(
                            label="下载分析结果",
                            data=f,
                            file_name=summary_filename,
                            mime="text/csv"
                        )
                else:
                    st.error("分析函数未正确生成 CSV 文件，请检查分析函数是否写出。")

        except Exception as e:
            st.error(f"运行过程中发生错误：{e}")