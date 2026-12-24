# -*- coding: utf-8 -*-
"""把 wangyi-site 本地领先远端的提交，通过 GitHub Git Data API 推到 main。

背景：本机 git 直连 / 代理访问 github.com:443 经常不通，但 `gh api` 可用。
做法：逐提交复刻 blob / tree / commit 对象（sha 与本地一致），最后 PATCH refs/heads/main。
前提：本机 `gh auth status` 已登录（wangyi20120327）；远端 main 的提交在本地 git 对象库里。

用法：
    python tools/push_via_api.py            # 推送 远端main..HEAD 之间的提交
    python tools/push_via_api.py --dry-run  # 只列出待推提交，不写远端
"""
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

# 本机正式版 Git（不要用便携版：会写同一份 ~/.gitconfig）
GIT = r"C:\Program Files\Git\bin\git.exe"
if not os.path.exists(GIT):
    GIT = "git"

OWNER = "wangyi20120327"
REPO = "wangyi-site"
REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args, input_bytes=None):
    p = subprocess.run([GIT, "-C", REPO_DIR, *args], input=input_bytes, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 失败：\n{p.stderr.decode('utf-8', 'replace')}")
    return p.stdout


def gh_api(method, endpoint, payload=None):
    cmd = ["gh", "api", "-X", method, f"repos/{OWNER}/{REPO}/{endpoint}"]
    tmp = None
    try:
        if payload is not None:
            fd, tmp = tempfile.mkstemp(suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(payload, f)
            cmd += ["--input", tmp]
        p = subprocess.run(cmd, capture_output=True)
        if p.returncode != 0:
            raise RuntimeError(
                f"gh api {method} {endpoint} 失败：\n{p.stderr.decode('utf-8', 'replace')[:2000]}"
            )
        out = p.stdout.decode("utf-8", "replace").strip()
        return json.loads(out) if out else {}
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


def remote_main_sha():
    return gh_api("GET", "commits/main")["sha"]


def parse_ident(line):
    # "Name <email> 1798117020 +0800"
    m = re.match(r"^(.*?) <(.*?)> (\d+) ([+-]\d{4})$", line)
    if not m:
        raise ValueError(f"无法解析身份行：{line!r}")
    name, email, epoch, tz = m.group(1), m.group(2), int(m.group(3)), m.group(4)
    sign = 1 if tz[0] == "+" else -1
    off = datetime.timedelta(hours=int(tz[1:3]), minutes=int(tz[3:5])) * sign
    dt = datetime.datetime.fromtimestamp(epoch, datetime.timezone(off))
    return {"name": name, "email": email, "date": dt.isoformat()}


def parse_commit(sha):
    raw = git("cat-file", "commit", sha).decode("utf-8", "replace")
    head, _, message = raw.partition("\n\n")
    info = {"tree": None, "parents": [], "author": None, "committer": None, "message": message}
    for line in head.splitlines():
        if line.startswith("tree "):
            info["tree"] = line[5:].strip()
        elif line.startswith("parent "):
            info["parents"].append(line[7:].strip())
        elif line.startswith("author "):
            info["author"] = parse_ident(line[7:])
        elif line.startswith("committer "):
            info["committer"] = parse_ident(line[10:])
    return info


def main():
    dry = "--dry-run" in sys.argv
    local_head = git("rev-parse", "HEAD").decode().strip()
    base = remote_main_sha()
    print(f"远端 main = {base[:12]}   本地 HEAD = {local_head[:12]}")

    if base == local_head:
        print("已同步，无需推送。")
        return

    try:
        git("cat-file", "-e", base + "^{commit}")
    except RuntimeError:
        print(f"本地 git 对象库没有远端提交 {base[:12]}。")
        print("请先 `git fetch origin main`（或换能联网的方式）对齐，再重跑本脚本。")
        sys.exit(2)

    out = git("log", "--reverse", "--format=%H", f"{base}..HEAD").decode().split()
    commits = [c for c in out if c]
    print(f"待推送提交：{len(commits)}")
    for sha in commits:
        print("  ", git("log", "-1", "--format=%h %s", sha).decode().strip())
    if dry:
        return

    prev = base
    uploaded = set()
    for idx, sha in enumerate(commits, 1):
        info = parse_commit(sha)
        if not info["parents"] or info["parents"][0] != prev:
            raise RuntimeError(
                f"提交 {sha[:9]} 的父提交不是 {prev[:9]}（本地历史有合并 / 改写？先对齐再推）"
            )

        # 变更列表（禁用 rename 检测，统一成 A/M/D）
        raw = git("diff-tree", "--no-commit-id", "-r", "--name-status", "--no-renames", "-z", prev, sha)
        parts = raw.decode("utf-8", "replace").split("\0")
        changes = []
        i = 0
        while i + 1 < len(parts):
            if parts[i]:
                changes.append((parts[i][0], parts[i + 1]))
            i += 2

        entries = []
        for status, path in changes:
            if status == "D":
                entries.append({"path": path, "mode": "100644", "type": "blob", "sha": None})
                continue
            ls = git("ls-tree", "-z", sha, "--", path).decode("utf-8", "replace")
            meta, _, _ = ls.partition("\t")
            mode, _typ, blob_sha = meta.split()
            if blob_sha not in uploaded:
                content = git("cat-file", "blob", blob_sha)
                res = gh_api(
                    "POST",
                    "git/blobs",
                    {"content": base64.b64encode(content).decode("ascii"), "encoding": "base64"},
                )
                if res["sha"] != blob_sha:
                    raise RuntimeError(f"blob sha 不一致：{path} {res['sha']} != {blob_sha}")
                uploaded.add(blob_sha)
            entries.append({"path": path, "mode": mode, "type": "blob", "sha": blob_sha})

        base_tree = git("rev-parse", f"{prev}^{{tree}}").decode().strip()
        tree = gh_api("POST", "git/trees", {"base_tree": base_tree, "tree": entries})["sha"]
        if tree != git("rev-parse", f"{sha}^{{tree}}").decode().strip():
            raise RuntimeError(f"tree sha 不一致（{sha[:9]}）")

        new_sha = gh_api(
            "POST",
            "git/commits",
            {
                "message": info["message"],
                "tree": tree,
                "parents": [prev],
                "author": info["author"],
                "committer": info["committer"],
            },
        )["sha"]
        print(f"[{idx}/{len(commits)}] {sha[:9]} -> {new_sha[:9]} sha_match={new_sha == sha} files={len(changes)}")
        prev = new_sha

    res = gh_api("PATCH", "git/refs/heads/main", {"sha": prev, "force": False})
    print("已更新 refs/heads/main ->", res.get("object", {}).get("sha"))
    print("本地 HEAD           =", local_head)
    print("若两者一致：推送完成。Cloudflare Pages 约 20 秒后生效，用 curl 看 Content-Type 确认。")


if __name__ == "__main__":
    main()
