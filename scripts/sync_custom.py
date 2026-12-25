# -*- coding: utf-8 -*-
"""同步上游 FongMi/TV fongmi 分支到 custom 分支，并校验定制项完整。

用法：python scripts/sync_custom.py
前提：当前在 custom 分支且工作区干净；已配置 upstream remote。
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKS = [
    ("app/build.gradle", 'applicationId "com.fm.ys.yszb"'),
    ("app/build.gradle", 'versionName "26.1226"'),
    ("app/src/main/java/com/fongmi/android/tv/bean/Config.java", 'DEFAULT_URL = "https://z-9.cc/app/api.json"'),
    ("app/src/main/java/com/fongmi/android/tv/bean/Live.java", "LiveTimeoutSetting.getTimeout()"),
    ("app/src/main/java/com/fongmi/android/tv/utils/Github.java", 'REPO = "jzx51980/TV-Release"'),
    ("app/src/leanback/java/com/fongmi/android/tv/ui/activity/SettingActivity.java", "刀刀影视 "),
]


def run(*args, check=True):
    p = subprocess.run(args, cwd=ROOT, encoding="utf-8", errors="replace",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.strip()
    if out:
        print(out)
    if check and p.returncode != 0:
        sys.exit(p.returncode)
    return p.returncode


def main():
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
    if branch != "custom":
        print("错误：请先切换到 custom 分支（当前：%s）" % branch)
        sys.exit(1)
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if status:
        print("错误：工作区有未提交改动，请先提交或 stash：\n%s" % status)
        sys.exit(1)

    print("=== 1. 拉取上游 ===")
    run("git", "fetch", "upstream", "fongmi")

    print("=== 2. 更新纯净基线 fongmi ===")
    run("git", "checkout", "fongmi")
    run("git", "reset", "--hard", "upstream/fongmi")

    print("=== 3. 将定制 rebase 到最新上游 ===")
    rc = run("git", "checkout", "custom")
    rc = run("git", "rebase", "fongmi", check=False)
    if rc != 0:
        conflicts = subprocess.check_output(["git", "diff", "--name-only", "--diff-filter=U"],
                                            cwd=ROOT, text=True).strip()
        print("\nrebase 冲突，已回滚。冲突文件：\n%s" % (conflicts or "(未知)"))
        print("请手动执行 git rebase fongmi 解决冲突后，再运行本脚本校验。")
        run("git", "rebase", "--abort", check=False)
        sys.exit(2)

    print("=== 4. 校验 5 项定制 ===")
    failed = []
    for rel, token in CHECKS:
        path = os.path.join(ROOT, rel.replace("/", os.sep))
        ok = os.path.isfile(path) and token in open(path, encoding="utf-8", errors="ignore").read()
        print("  %s %s" % ("OK  " if ok else "FAIL", token))
        if not ok:
            failed.append((rel, token))
    if failed:
        print("\n校验失败：%d 项定制缺失，请检查 rebase 结果。" % len(failed))
        sys.exit(3)

    print("\n同步完成：custom 已基于最新上游，定制完整。")
    print("下一步：补齐 app/libs 两个私有 AAR 后执行编译：")
    print("  gradle.bat :app:assembleLeanbackRelease -Pandroid.overridePathCheck=true --no-daemon")


if __name__ == "__main__":
    main()
