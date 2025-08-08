import streamlit as st
import os
from liv_analysis import run_liv
from osa_mapping_analysis import run_osa_mapping
from osa_fine_analysis import run_osa_fine
import tempfile
import shutil

st.set_page_config(page_title="分析工具", layout="wide")
st.title("🔬 LIV / OSA Mapping / OSA Fine 分析器")

st.markdown("请选择分析类型并上传文件夹内容。系统将自动执行分析并保存结果。")

# 选择分析类型
analysis_type = st.selectbox(
    "选择你要执行的分析类型",
    ("请选择", "LIV 分析", "OSA Mapping 分析", "OSA Fine 分析")
)

uploaded_files = st.file_uploader(
    "上传所有相关的文件（多个）",
    type=["csv", "xlsx"],
    accept_multiple_files=True
)

if uploaded_files and analysis_type != "请选择":
    with st.spinner("正在处理文件..."):

        # 在临时目录中创建一个工作目录
        with tempfile.TemporaryDirectory() as tmp_dir:
            for uploaded_file in uploaded_files:
                file_path = os.path.join(tmp_dir, uploaded_file.name)
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

            # 根据选择运行分析
            if analysis_type == "LIV 分析":
                result = run_liv(tmp_dir)
            elif analysis_type == "OSA Mapping 分析":
                result = run_osa_mapping(tmp_dir)
            elif analysis_type == "OSA Fine 分析":
                result = run_osa_fine(tmp_dir)
            else:
                result = "未识别的分析类型"

            st.success("✅ 分析完成！")
            st.code(result)

            # 提供下载链接
            output_file = os.path.join(tmp_dir, "liv_summary.csv") \
                if "LIV" in analysis_type else os.path.join(tmp_dir, "osa_summary.csv")

            if os.path.exists(output_file):
                with open(output_file, "rb") as f:
                    st.download_button(
                        label="📥 下载分析结果",
                        data=f,
                        file_name=os.path.basename(output_file),
                        mime="text/csv"
                    )
            else:
                st.warning("⚠️ 没有生成输出文件，请检查分析函数。")