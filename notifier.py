"""
notifier.py — 카카오톡 REST API를 이용한 메시지 전송

[발송 방식]
  - KAKAO_FRIEND_UUID 환경변수가 있으면: 남편에게 직접 발송
  - 없으면: 나에게 보내기 (테스트용)

[사전 준비] SETUP.md 참고
"""

import json
import os
import requests


def get_access_token(refresh_token: str, rest_api_key: str) -> str:
    """리프레시 토큰으로 액세스 토큰 발급 (매 실행마다 갱신)"""
    resp = requests.post(
        "https://kauth.kakao.com/oauth/token",
        data={
            "grant_type": "refresh_token",
            "client_id": rest_api_key,
            "refresh_token": refresh_token,
        },
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"토큰 갱신 실패: {data}")
    return data["access_token"]


def send_message(access_token: str, text: str, friend_uuid: str | None = None) -> None:
    """
    카카오톡 메시지 발송.
    friend_uuid 있으면 친구에게, 없으면 나에게 보내기.
    """
    template = {
        "object_type": "text",
        "text": text[:200],  # 카카오 텍스트 메시지 200자 제한
        "link": {
            "web_url": "https://www.saramin.co.kr",
            "mobile_web_url": "https://www.saramin.co.kr",
        },
    }

    if friend_uuid:
        url = "https://kapi.kakao.com/v1/api/talk/friends/message/send"
        data = {
            "receiver_uuids": json.dumps([friend_uuid]),
            "template_object": json.dumps(template),
        }
    else:
        url = "https://kapi.kakao.com/v2/api/talk/memo/default/send"
        data = {"template_object": json.dumps(template)}

    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {access_token}"},
        data=data,
        timeout=10,
    )
    result = resp.json()

    if resp.status_code != 200 or result.get("result_code") not in (0, None):
        raise RuntimeError(f"메시지 발송 실패: {result}")
    print(f"카카오톡 발송 완료 ({'남편' if friend_uuid else '나에게'})")


def get_friend_uuid(access_token: str, nickname: str) -> str | None:
    """
    카카오 친구 목록에서 닉네임으로 UUID 조회.
    최초 1회 실행해서 남편 UUID를 확인할 때 사용.
    """
    resp = requests.get(
        "https://kapi.kakao.com/v1/api/talk/friends",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    resp.raise_for_status()
    friends = resp.json().get("elements", [])
    for f in friends:
        if nickname in f.get("profile_nickname", ""):
            return f.get("uuid")
    print(f"'{nickname}' 닉네임의 친구를 찾지 못했습니다.")
    print("친구 목록:", [f.get("profile_nickname") for f in friends])
    return None


if __name__ == "__main__":
    # UUID 조회 헬퍼 — 처음 한 번만 실행
    # 사용법: python notifier.py
    import os
    key = os.environ.get("KAKAO_REST_API_KEY", "")
    refresh = os.environ.get("KAKAO_REFRESH_TOKEN", "")
    if not key or not refresh:
        print("KAKAO_REST_API_KEY, KAKAO_REFRESH_TOKEN 환경변수를 설정하세요.")
    else:
        token = get_access_token(refresh, key)
        name = input("남편 카카오톡 닉네임 입력: ")
        uuid = get_friend_uuid(token, name)
        if uuid:
            print(f"\n✅ KAKAO_FRIEND_UUID = {uuid}")
            print("이 값을 GitHub Secret에 등록하세요.")
