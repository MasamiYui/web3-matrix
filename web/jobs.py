"""极简后台任务管理：每个提取任务在守护线程里跑，内存里跟踪状态。
可选把已完成任务持久化到 JSON 文件，服务重启后恢复历史与合并候选。"""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from dataclasses import asdict, dataclass, fields


@dataclass
class Job:
    id: str
    params: dict
    status: str = "pending"          # pending / running / done / error
    message: str = ""
    stage: str | None = None         # 阶段 key（供前端按语言翻译运行中文案）
    count: int | None = None
    out_path: str | None = None
    out_size: int | None = None
    started_at: float | None = None
    finished_at: float | None = None
    error: str | None = None
    stats: dict | None = None        # 额外统计（如合并的去重前后对比）
    cancel_requested: bool = False   # 是否被请求取消

    def to_dict(self) -> dict:
        d = asdict(self)
        if self.started_at:
            end = self.finished_at or time.time()
            d["elapsed"] = round(end - self.started_at, 1)
        else:
            d["elapsed"] = 0.0
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Job":
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in known})


class JobManager:
    def __init__(self, persist_path: str | None = None) -> None:
        self._jobs: dict[str, Job] = {}
        self._lock = threading.Lock()
        self.persist_path = persist_path
        if persist_path:
            self._load()

    def _load(self) -> None:
        try:
            with open(self.persist_path, encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, ValueError):
            return
        for d in data:
            try:
                job = Job.from_dict(d)
                self._jobs[job.id] = job
            except Exception:  # noqa: BLE001 - 坏记录直接跳过
                continue

    def _save(self) -> None:
        if not self.persist_path:
            return
        with self._lock:
            terminal = [asdict(j) for j in self._jobs.values() if j.status in ("done", "error")]
        try:
            tmp = self.persist_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(terminal, f, ensure_ascii=False)
            os.replace(tmp, self.persist_path)
        except OSError:
            pass

    def create(self, params: dict) -> Job:
        jid = uuid.uuid4().hex[:12]
        job = Job(id=jid, params=params)
        with self._lock:
            self._jobs[jid] = job
        return job

    def get(self, jid: str) -> Job | None:
        with self._lock:
            return self._jobs.get(jid)

    def delete(self, jid: str) -> Job | None:
        with self._lock:
            job = self._jobs.pop(jid, None)
        if job is not None:
            self._save()
        return job

    def list(self) -> list[Job]:
        with self._lock:
            jobs = list(self._jobs.values())
        return sorted(jobs, key=lambda j: j.started_at or 0, reverse=True)

    def run_async(self, job: Job, target) -> None:
        """在后台线程执行 target(job)，自动维护 status/计时/异常/持久化。"""
        def _wrap() -> None:
            job.status = "running"
            job.started_at = time.time()
            try:
                target(job)
                if job.status == "running":
                    job.status = "done"
            except Exception as e:  # noqa: BLE001 - 把任何错误回显给前端
                if job.cancel_requested:
                    job.status = "cancelled"
                    job.message = "已取消"
                else:
                    job.status = "error"
                    job.error = f"{type(e).__name__}: {e}"
            finally:
                job.finished_at = time.time()
                self._save()

        threading.Thread(target=_wrap, daemon=True).start()
