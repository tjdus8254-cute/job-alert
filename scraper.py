"""
scraper.py — 사람인, 잡코리아, 원티드, 나라일터에서 '환경' 채용 공고 수집
"""

import requests
import feedparser
import urllib.parse
from bs4 import BeautifulSoup
from typing import List, Dict

KEYWORD = "통합환경인허가"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_saramin() -> List[Dict]:
    """사람인 RSS 피드 파싱"""
    try:
        encoded = urllib.parse.quote(KEYWORD)
        url = f"https://www.saramin.co.kr/zf_user/rss/job?keyword={encoded}"
        feed = feedparser.parse(url)
        jobs = []
        for entry in feed.entries:
            link = entry.get("link", "")
            job_id = link.split("rec_idx=")[-1].split("&")[0] if "rec_idx=" in link else link
            jobs.append({
                "id": f"saramin_{job_id}",
                "title": entry.get("title", "").strip(),
                "company": entry.get("author", "").strip(),
                "url": link,
                "source": "사람인",
            })
        print(f"[사람인] {len(jobs)}건 수집")
        return jobs
    except Exception as e:
        print(f"[사람인] 오류: {e}")
        return []


def scrape_wanted() -> List[Dict]:
    """원티드 검색 API"""
    try:
        url = "https://www.wanted.co.kr/api/v4/jobs"
        params = {
            "job_sort": "job.latest_order",
            "locations": "all",
            "years": -1,
            "keyword": KEYWORD,
            "limit": 20,
        }
        resp = requests.get(url, params=params, headers={
            **HEADERS,
            "wanted-user-language": "ko",
            "wanted-user-country": "KR",
        }, timeout=10)
        resp.raise_for_status()
        jobs = []
        for job in resp.json().get("data", []):
            jobs.append({
                "id": f"wanted_{job.get('id')}",
                "title": job.get("title", "").strip(),
                "company": job.get("company", {}).get("name", "").strip(),
                "url": f"https://www.wanted.co.kr/wd/{job.get('id')}",
                "source": "원티드",
            })
        print(f"[원티드] {len(jobs)}건 수집")
        return jobs
    except Exception as e:
        print(f"[원티드] 오류: {e}")
        return []


def scrape_jobkorea() -> List[Dict]:
    """잡코리아 검색 결과 파싱"""
    try:
        encoded = urllib.parse.quote(KEYWORD)
        url = f"https://www.jobkorea.co.kr/Search/?stext={encoded}&tabType=recruit"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        jobs = []

        # 공고 목록 선택자 (잡코리아 구조 기준)
        for item in soup.select(".list-default .list-item, .recruit-info")[:20]:
            title_el = item.select_one(".title a, .tit a")
            company_el = item.select_one(".corp-name a, .name")
            if not title_el:
                continue
            href = title_el.get("href", "")
            full_url = f"https://www.jobkorea.co.kr{href}" if href.startswith("/") else href
            job_id = href.split("GI=")[-1].split("&")[0] if "GI=" in href else href
            jobs.append({
                "id": f"jobkorea_{job_id}",
                "title": title_el.get_text(strip=True),
                "company": company_el.get_text(strip=True) if company_el else "",
                "url": full_url,
                "source": "잡코리아",
            })
        print(f"[잡코리아] {len(jobs)}건 수집")
        return jobs
    except Exception as e:
        print(f"[잡코리아] 오류: {e}")
        return []


def scrape_work_go_kr() -> List[Dict]:
    """나라일터(work.go.kr) 채용 공고 파싱"""
    try:
        encoded = urllib.parse.quote(KEYWORD)
        url = (
            "https://www.work.go.kr/empInfo/empInfoSrch/list/dtlEmpSrchList.do"
            f"?srcKeyword={encoded}&resultCnt=20"
        )
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        jobs = []

        for item in soup.select(".tplList tbody tr, .rlist li")[:20]:
            title_el = item.select_one("td.title a, .title a")
            company_el = item.select_one("td.corp, .corp")
            if not title_el:
                continue
            href = title_el.get("href", "")
            full_url = f"https://www.work.go.kr{href}" if href.startswith("/") else href
            job_id = href.split("recrutNo=")[-1].split("&")[0] if "recrutNo=" in href else href[:50]
            jobs.append({
                "id": f"work_{job_id}",
                "title": title_el.get_text(strip=True),
                "company": company_el.get_text(strip=True) if company_el else "",
                "url": full_url,
                "source": "나라일터",
            })
        print(f"[나라일터] {len(jobs)}건 수집")
        return jobs
    except Exception as e:
        print(f"[나라일터] 오류: {e}")
        return []


def scrape_all() -> List[Dict]:
    """전체 사이트에서 공고 수집"""
    jobs = []
    jobs.extend(scrape_saramin())
    jobs.extend(scrape_wanted())
    jobs.extend(scrape_jobkorea())
    jobs.extend(scrape_work_go_kr())
    return jobs
