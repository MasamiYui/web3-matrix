"""web3-matrix 本地 Web 界面：选链/引擎/日期/格式，一键提取交易过的地址。

启动：
    python -m web.app           # 然后浏览器打开 http://127.0.0.1:8765
"""

from __future__ import annotations

import os
import re
import sys
from datetime import datetime

from flask import Flask, jsonify, request, send_file, send_from_directory

# 让 `python -m web.app` 和直接运行都能 import 到 extract 包
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web.jobs import Job, JobManager  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(ROOT, "output")
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="")
manager = JobManager(persist_path=os.path.join(OUTPUT_DIR, ".jobs.json"))

# 正在运行的 DuckDB 连接（按 job id），用于取消时 interrupt()
RUNNING_CONS: dict = {}


# ----------------------------- 提取逻辑 -----------------------------

def _safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", s)


def _gen_out_path(p: dict, ext: str) -> str:
    parts = [p["chain"], p["engine"], p.get("variant", "default")]
    parts.append(p.get("start_date") or "all")
    parts.append(p.get("end_date") or "all")
    name = _safe_name("_".join(parts)) + f".{ext}"
    return os.path.join(OUTPUT_DIR, name)


def run_duck(job: Job) -> None:
    from extract import duck

    p = job.params
    start = p.get("start_date") or None
    end = p.get("end_date") or None
    query = duck.build_query(p["chain"], p.get("variant", "default"), start, end)

    job.stage = "connecting"
    job.message = "连接 DuckDB / 加载 httpfs ..."
    con = duck.connect(
        threads=p.get("threads"),
        memory_limit=p.get("memory_limit", "4GB"),
        temp_dir=os.path.join(OUTPUT_DIR, "duck_tmp"),
    )
    con.execute("SET enable_progress_bar=false;")
    RUNNING_CONS[job.id] = con
    try:
        if p.get("mode") == "count":
            job.stage = "counting"
            job.message = "扫描远端 Parquet 统计去重地址数 ..."
            n = con.execute(f"SELECT COUNT(*) FROM ({query})").fetchone()[0]
            job.count = int(n)
            job.message = f"去重地址数 {n:,}"
            return

        fmt = p.get("format", "csv")
        out = _gen_out_path(p, "parquet" if fmt == "parquet" else "csv")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        dformat = "PARQUET" if fmt == "parquet" else "CSV"
        header = "" if dformat == "PARQUET" else ", HEADER"
        job.stage = "scanning"
        job.message = "扫描远端 Parquet 并写出结果 ..."
        con.execute(f"COPY ({query}) TO '{out}' (FORMAT {dformat}{header});")

        if dformat == "CSV":
            n = con.execute(f"SELECT COUNT(*) FROM read_csv('{out}')").fetchone()[0]
        else:
            n = con.execute(f"SELECT COUNT(*) FROM read_parquet('{out}')").fetchone()[0]
        job.count = int(n)
        job.out_path = out
        job.out_size = os.path.getsize(out)
        job.message = f"完成，{n:,} 个去重地址"
    finally:
        RUNNING_CONS.pop(job.id, None)


def run_bigquery(job: Job) -> None:
    try:
        from extract.extractor import ExtractRequest, Extractor
    except Exception as e:  # 依赖缺失
        raise RuntimeError(
            "BigQuery 引擎需要 `pip install google-cloud-bigquery` 并完成 "
            "`gcloud auth application-default login`。错误：%s" % e
        )

    p = job.params
    req = ExtractRequest(
        chain=p["chain"],
        variant=None if p.get("variant") == "default" else p.get("variant"),
        start_date=p.get("start_date") or None,
        end_date=p.get("end_date") or None,
    )
    ext = Extractor(project=p.get("project") or None)

    job.stage = "bq_estimating"
    job.message = "BigQuery 费用预估（dry-run）..."
    est = ext.estimate(req)
    job.stage = "bq_fetching"
    job.message = f"预估扫描 {est.tib:.4f} TiB ≈ ${est.usd:.4f}；正在拉取结果 ..."

    if p.get("mode") == "count":
        # 估算模式只回显费用，不真正执行
        job.message = f"预估：{est}"
        return

    out = _gen_out_path(p, "csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    n = ext.export_to_local(req, out)
    job.count = int(n)
    job.out_path = out
    job.out_size = os.path.getsize(out)
    job.message = f"完成，{n:,} 行（预估扫描 ${est.usd:.4f}）"


def run_merge(job: Job) -> None:
    """合并多个已完成的结果文件，跨文件去重。复用 extract.merge。"""
    from extract.merge import merge_files

    ids = job.params.get("merge_ids", [])
    fmt = job.params.get("format", "csv")
    ext = "parquet" if fmt == "parquet" else "csv"
    paths: list[str] = []
    for jid in ids:
        j = manager.get(jid)
        if j and j.out_path and os.path.exists(j.out_path):
            paths.append(j.out_path)
    if not paths:
        raise RuntimeError("没有可合并的结果文件（请先成功导出至少一个）")

    import duckdb

    job.stage = "merging"
    job.message = f"合并 {len(paths)} 个文件并去重 ..."

    con = duckdb.connect()
    RUNNING_CONS[job.id] = con
    tmp = os.path.join(OUTPUT_DIR, f"merged_{job.id}.{ext}")
    try:
        stats = merge_files(paths, tmp, fmt, con=con)
    finally:
        RUNNING_CONS.pop(job.id, None)

    # 带地址数 + 时间戳的可读文件名
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    final = os.path.join(OUTPUT_DIR, f"merged_{stats['after']}addr_{ts}.{ext}")
    os.replace(tmp, final)

    job.count = stats["after"]
    job.out_path = final
    job.out_size = os.path.getsize(final)
    job.stats = stats
    job.message = (
        f"合并去重完成：{stats['before']:,} → {stats['after']:,}，"
        f"去掉重复 {stats['overlap']:,}（重叠 {stats['overlap_rate']}%）"
    )


ENGINES = {"duck": run_duck, "bigquery": run_bigquery}


# ----------------------------- 路由 -----------------------------

@app.get("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.get("/favicon.ico")
def favicon():
    # 内联一个简单的 SVG 链条图标，避免 404
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
        "<text y='26' font-size='26'>⛓️</text></svg>"
    )
    return app.response_class(svg, mimetype="image/svg+xml")


@app.post("/api/extract")
def api_extract():
    data = request.get_json(force=True) or {}
    chain = data.get("chain")
    engine = data.get("engine", "duck")
    if chain not in ("eth", "btc"):
        return jsonify(error="chain 必须是 eth 或 btc"), 400
    if engine not in ENGINES:
        return jsonify(error="engine 必须是 duck 或 bigquery"), 400
    variant = data.get("variant", "default")
    if chain == "btc" and variant != "default":
        variant = "default"

    for key in ("start_date", "end_date"):
        v = data.get(key)
        if v and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            return jsonify(error=f"{key} 格式应为 YYYY-MM-DD"), 400

    params = {
        "chain": chain,
        "engine": engine,
        "variant": variant,
        "start_date": data.get("start_date") or "",
        "end_date": data.get("end_date") or "",
        "format": data.get("format", "csv"),
        "mode": data.get("mode", "export"),
        "threads": data.get("threads") or None,
        "memory_limit": data.get("memory_limit") or "4GB",
        "project": data.get("project") or "",
    }
    job = manager.create(params)
    manager.run_async(job, ENGINES[engine])
    return jsonify(job=job.to_dict())


@app.post("/api/merge")
def api_merge():
    data = request.get_json(force=True) or {}
    ids = data.get("merge_ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify(error="请至少选择一个结果文件"), 400
    fmt = "parquet" if data.get("format") == "parquet" else "csv"
    params = {
        "chain": "merge",
        "engine": "merge",
        "variant": "default",
        "start_date": "",
        "end_date": "",
        "format": fmt,
        "merge_ids": ids,
    }
    job = manager.create(params)
    manager.run_async(job, run_merge)
    return jsonify(job=job.to_dict())


@app.get("/api/jobs")
def api_jobs():
    return jsonify(jobs=[j.to_dict() for j in manager.list()[:20]])


@app.get("/api/jobs/<jid>")
def api_job(jid: str):
    job = manager.get(jid)
    if not job:
        return jsonify(error="未找到任务"), 404
    return jsonify(job=job.to_dict())


@app.post("/api/jobs/<jid>/cancel")
def api_cancel(jid: str):
    job = manager.get(jid)
    if not job:
        return jsonify(error="未找到任务"), 404
    if job.status != "running":
        return jsonify(error="任务不在运行中"), 400
    job.cancel_requested = True
    con = RUNNING_CONS.get(jid)
    if con is not None:
        try:
            con.interrupt()  # 中断正在执行的 DuckDB 查询
        except Exception:  # noqa: BLE001
            pass
    return jsonify(ok=True)


@app.get("/api/stats")
def api_stats():
    jobs = manager.list()
    total_addr = sum(j.count or 0 for j in jobs
                     if j.status == "done" and j.params.get("engine") != "merge")
    files, size, seen = 0, 0, set()
    for j in jobs:
        if j.out_path and j.out_path not in seen and os.path.exists(j.out_path):
            seen.add(j.out_path)
            files += 1
            size += os.path.getsize(j.out_path)
    return jsonify(
        jobs=len(jobs),
        done=sum(1 for j in jobs if j.status == "done"),
        total_addresses=total_addr,
        files=files,
        disk_bytes=size,
    )


@app.delete("/api/jobs/<jid>")
def api_delete(jid: str):
    job = manager.delete(jid)
    if not job:
        return jsonify(error="未找到任务"), 404
    # 连带删除磁盘上的结果文件（仅限 output 目录内，防越界）
    if job.out_path:
        ap = os.path.abspath(job.out_path)
        if ap.startswith(os.path.abspath(OUTPUT_DIR) + os.sep) and os.path.exists(ap):
            try:
                os.remove(ap)
            except OSError:
                pass
    return jsonify(ok=True)


# ----------------------------- 教学/钱包工具（与提取/资金数据无关） -----------------------------

@app.post("/api/wallet/gen")
def api_wallet_gen():
    try:
        from edu.wallet_gen import derive_accounts, generate
    except Exception as e:  # noqa: BLE001
        return jsonify(error=f"钱包库未安装：pip install mnemonic ecdsa base58 pycryptodome（{e}）"), 500
    d = request.get_json(force=True) or {}
    words = 24 if d.get("words") == 24 else 12
    count = max(1, min(int(d.get("count") or 1), 20))
    passphrase = d.get("passphrase") or ""
    mnemonic = d.get("mnemonic") or None
    try:
        w = generate(words=words, passphrase=passphrase, mnemonic=mnemonic)
        accounts = derive_accounts(bytes.fromhex(w["seed"]), count)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(wallet=w, accounts=accounts)


@app.post("/api/address/view")
def api_address_view():
    from edu.address_view import view
    d = request.get_json(force=True) or {}
    addr = (d.get("address") or "").strip()
    if not addr:
        return jsonify(error="请输入地址"), 400
    try:
        return jsonify(info=view(addr))
    except Exception as e:  # noqa: BLE001 - 网络/接口错误回显
        return jsonify(error=str(e)), 502


@app.post("/api/keyspace")
def api_keyspace():
    from edu.keyspace_demo import keyspace_facts, scaling_results
    d = request.get_json(force=True) or {}
    funded = max(1, min(int(d.get("funded") or 1000), 100_000))
    max_tries = max(1000, min(int(d.get("max_tries") or 2_000_000), 20_000_000))
    return jsonify(facts=keyspace_facts(), scaling=scaling_results(funded, max_tries, 42))


@app.get("/api/download/<jid>")
def api_download(jid: str):
    job = manager.get(jid)
    if not job or not job.out_path or not os.path.exists(job.out_path):
        return jsonify(error="结果文件不存在"), 404
    return send_file(job.out_path, as_attachment=True,
                     download_name=os.path.basename(job.out_path))


def main() -> None:
    port = int(os.environ.get("PORT", "8765"))
    host = os.environ.get("HOST", "127.0.0.1")  # 容器里可设 0.0.0.0
    print(f"web3-matrix 界面已启动 -> http://{host}:{port}")
    app.run(host=host, port=port, debug=False, threaded=True)


if __name__ == "__main__":
    main()
