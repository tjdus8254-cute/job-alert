"""
main.py — 채용 공고 알림 메인 실행 파일

실행 흐름:
  1. seen_jobs.json 에서 이미 알린 공고 ID 로드
  2. 4개 사이트 스크래핑
  3. 새 공고 필터링
  4. 새 공고 있으면 카카오톡으로 남편에게 발송
  5. seen_jobs.json 업데이트 (GitHub Actions이 커밋)
"""

import json
import os
import sys
from pathlib import Path

from scraper import scrape_all
from notifier import get_access_token, send_message

SEEN_JOBS_FILE = Path(__file__).parent / "seen_jobs.json"
MAX_JOBS_PER_MESSAGE = 10  # 메시지 하나에 최대 공고 수


def load_seen_jobs() -> set:
    if SEEN_JOBS_FILE.exists():
        return set(json.loads(SEEN_JOBS_FILE.read_text(encoding="utf-8")))
    return set()


def save_seen_jobs(seen: set) -> None:
    SEEN_JOBS_FILE.write_text(
        json.dumps(sorted(seen), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def build_message(jobs: list) -> str:
    lines = [f"🌿 환경 분야 새 채용 공고 {len(jobs)}건\n"]
    for job in jobs[:MAX_JOBS_PER_MESSAGE]:
        company = f"[{job['company']}] " if job["company"] else ""
        lines.append(f"{company}{job['title']}")
        lines.append(f"({job['source']}) {job['url']}")
        lines.append("")
    if len(jobs) > MAX_JOBS_PER_MESSAGE:
        lines.append(f"...외 {len(jobs) - MAX_JOBS_PER_MESSAGE}건")
    return "\n".join(lines)


def main():
    # 환경변수 확인
    rest_api_key = os.environ.get("KAKAO_REST_API_KEY", "")
    refresh_token = os.environ.get("KAKAO_REFRESH_TOKEN", "")
    friend_uuid = os.environ.get("KAKAO_FRIEND_UUID", "")  # 없으면 나에게 보내기

    if not rest_api_key or not refresh_token:
        print("❌ KAKAO_REST_API_KEY, KAKAO_REFRESH_TOKEN 환경변수가 필요합니다.")
        sys.exit(1)

    # 이미 알린 공고 로드
    seen = load_seen_jobs()
    print(f"기존 저장 공고: {len(seen)}건")

    # 스크래핑
    all_jobs = scrape_all()
    print(f"전체 수집: {len(all_jobs)}건")

    # 새 공고 필터
    new_jobs = [j for j in all_jobs if j["id"] not in seen]
    print(f"신규 공고: {len(new_jobs)}건")

    if not new_jobs:
        print("새 공고 없음. 종료.")
        return

    # 카카오톡 발송
    access_token = get_access_token(refresh_token, rest_api_key)
    message = build_message(new_jobs)
    send_message(access_token, message, friend_uuid=friend_uuid or None)

    # seen_jobs 업데이트
    for job in new_jobs:
        seen.add(job["id"])
    save_seen_jobs(seen)
    print(f"seen_jobs.json 업데이트 완료 (총 {len(seen)}건)")


if __name__ == "__main__":
    main()
