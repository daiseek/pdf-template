#!/usr/bin/env python3
"""Install or update the bundled pdf-production skill."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "pdf-production"
META = ".pdf-production-install.json"
ORIGIN = "https://github.com/daiseek/pdf-template"


def inventory(directory):
    files = {}
    for path in sorted(directory.rglob("*")):
        rel = path.relative_to(directory).as_posix()
        if rel == META:
            continue
        if path.is_symlink():
            files[rel] = "symlink:" + os.readlink(path)
        elif path.is_file():
            files[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
        elif not path.is_dir():
            files[rel] = "special-file"
    return files


def source_version():
    try:
        result = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def destination(args):
    if args.dest:
        return Path(os.path.abspath(os.path.expanduser(args.dest)))
    if args.target == "codex":
        base = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    else:
        base = Path.home() / ".claude"
    return Path(os.path.abspath(base / "skills" / "pdf-production"))


def check_source():
    subprocess.run([sys.executable, str(ROOT / "scripts/build_skill.py"), "--check"], check=True)
    if any(p.is_symlink() for p in SOURCE.rglob("*")):
        raise ValueError("배포 번들에 심볼릭 링크가 있습니다.")
    if (SOURCE / META).exists():
        raise ValueError("배포 번들에 예약된 메타데이터 파일이 있습니다.")


def read_metadata(dest):
    meta_path = dest / META
    if meta_path.is_symlink() or not meta_path.is_file():
        raise ValueError("설치 메타데이터가 없습니다. 설치 경로를 직접 확인하세요.")
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise ValueError(f"설치 메타데이터를 읽을 수 없습니다: {exc}") from exc
    if data.get("format") != 1 or data.get("origin") != ORIGIN or not isinstance(data.get("files"), dict):
        raise ValueError("알 수 없는 설치 메타데이터입니다. 설치 경로를 직접 확인하세요.")
    return data


def run(args):
    dest = destination(args)
    resolved_dest = dest.resolve()
    resolved_source = SOURCE.resolve()
    if resolved_dest == resolved_source or resolved_dest in resolved_source.parents or resolved_source in resolved_dest.parents:
        raise ValueError("설치 경로가 원본 번들과 겹칩니다.")
    if dest.is_symlink():
        raise ValueError(f"설치 대상이 심볼릭 링크입니다: {dest}")
    check_source()
    exists = dest.exists()
    if args.operation == "install" and exists:
        raise ValueError(f"설치 대상이 이미 있습니다: {dest}")
    if args.operation == "update" and (not exists or not dest.is_dir()):
        raise ValueError(f"설치된 스킬 디렉터리가 없습니다: {dest}")

    changed = []
    if args.operation == "update":
        meta = read_metadata(dest)
        current = inventory(dest)
        expected = meta["files"]
        changed = sorted(k for k in current.keys() | expected.keys() if current.get(k) != expected.get(k))
        if changed and not args.force:
            raise ValueError("설치 파일에 변경이 있습니다. 백업 후 --force로 갱신할 수 있습니다:\n  " + "\n  ".join(changed))
        if not changed and current == inventory(SOURCE):
            print(f"이미 최신 내용입니다: {dest}")
            return

    dest.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".pdf-production-stage-", dir=dest.parent))
    backup = None
    try:
        staged_skill = staging / "pdf-production"
        shutil.copytree(SOURCE, staged_skill)
        files = inventory(staged_skill)
        if files != inventory(SOURCE):
            raise ValueError("복사된 번들이 원본과 다릅니다.")
        metadata = {"format": 1, "origin": ORIGIN, "commit": source_version(),
                    "installed_at": datetime.now(timezone.utc).isoformat(), "files": files}
        (staged_skill / META).write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if exists:
            # Reserve a unique sibling name, then move the old installation there.
            backup = Path(tempfile.mkdtemp(prefix=f".{dest.name}-backup-", dir=dest.parent))
            backup.rmdir()
            os.rename(dest, backup)
        try:
            os.rename(staged_skill, dest)
        except OSError:
            if backup is not None:
                os.rename(backup, dest)
                backup = None
            raise
        if backup is not None:
            if changed:
                print(f"기존 설치 백업: {backup}")
            else:
                shutil.rmtree(backup)
        print(f"{'설치' if args.operation == 'install' else '갱신'} 완료: {dest}")
        print("PDF 생성 의존성은 설치된 각 템플릿의 README와 --check를 확인하세요.")
        print("에이전트가 스킬을 인식하지 못하면 세션을 다시 시작하세요.")
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("install", "update"))
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--target", choices=("codex", "claude"))
    target.add_argument("--dest", help="스킬 디렉터리 전체 경로")
    parser.add_argument("--force", action="store_true", help="로컬 변경을 백업하고 갱신")
    args = parser.parse_args()
    if args.operation == "install" and args.force:
        parser.error("--force는 update에서만 사용할 수 있습니다")
    try:
        run(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
