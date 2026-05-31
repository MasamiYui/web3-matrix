# web3-matrix —— 本地 Web 界面（含免费 DuckDB 提取 + 钱包教学工具）
# 用 3.12：原生加密 wheel 支持好（项目在 3.14 上的 coincurve 构建问题不影响这里）
FROM python:3.12-slim

WORKDIR /app

# 先装依赖（利用层缓存）
COPY pyproject.toml README.md /app/
COPY extract /app/extract
COPY web /app/web
COPY edu /app/edu
COPY sql /app/sql

# 核心 + 教学工具（不含 BigQuery，需要时用 .[bigquery] 自行扩展）
RUN pip install --no-cache-dir ".[edu]"

# 结果输出目录（建议挂载卷持久化）
RUN mkdir -p /app/output
VOLUME ["/app/output"]

ENV HOST=0.0.0.0
ENV PORT=8765
EXPOSE 8765

CMD ["web3-matrix"]
