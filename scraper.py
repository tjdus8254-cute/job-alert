"""
scraper.py — 사람인, 잡코리아, 원티드, 나라일터에서 채용 공고 수집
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
            job_id = link.split("rec_idx=")[-1].split("&")[0] if "rec_idx=" in link else link[-20:]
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
    """원티드 검색 페이지 스크래핑"""
    try:
        encoded = urllib.parse.quote(KEYWORD)
        url = f"https://www.wanted.co.kr/search?query={encoded}&tab=job"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        jobs = []
        for item in soup.select("a[href*='/wd/']")[:20]:
            href = item.get("href", "")
            job_id = href.split("/wd/")[-1].split("?")[0]
            title_el = item.select_one("strong, .job-card-title")
            company_el = item.select_one(".job-card-company, span")
            if job_id and title_el:
                jobs.append({
                    "id": f"wanted_{job_id}",
                    "title": title_el.get_text(strip=True),
                    "company": company_el.get_text(strip=True) if company_el else "",
                    "url": f"https://www.wanted.co.kr/wd/{job_id}",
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
        for item in soup.select("article.list-item, .recruit-info, li.list-item")[:20]:
            title_el = item.select_one("a.title, .tit a, h2 a")
            company_el = item.select_one(".corp-name a, .name a, .corp a")
            if not title_el:
                continue
            href = title_el.get("href", "")
            full_url = f"https://www.jobkorea.co.kr{href}" if href.startswith("/") else href
            job_id = href.split("GI=")[-1].split("&")[0] if "GI=" in href else href[-20:]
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
        url = f"https://www.work.go.kr/empInfo/empInfoSrch/list/dtlEmpSrchList.do?srcKeyword={encoded}&resultCnt=20"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        jobs = []
        for item in soup.select("table.tblList tbody tr, .list-default li")[:20]:
            title_el = item.select_one("td.title a, .title a, a.linkTitle")
            company_el = item.select_one("td:nth-child(2), .corp")
            if not title_el:
                continue
            href = title_el.get("href", "")
            full_url = f"https://www.work.go.kr{href}" if href.startswith("/") else href
            job_id = href.split("recrutNo=")[-1].split("&")[0] if "recrutNo=" in href else href[-20:]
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


def scrape_incruit() -> List[Dict]:
    """인크루트 검색 결과 파싱"""
    try:
        encoded = urllib.parse.quote(KEYWORD)
        url = f"https://search.incruit.com/list/search.asp?col=job&q={encoded}"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        jobs = []
        for item in soup.select(".cell_recruit, .job_list li, .list_job li")[:20]:
            title_el = item.select_one(".job_tit a, .tit a, a.title")
            company_el = item.select_one(".corp_name, .company, .name")
            if not title_el:
                continue
            href = title_el.get("href", "")
            full_url = f"https://www.incruit.com{href}" if href.startswith("/") else href
            job_id = href.split("jobcode=")[-1].split("&")[0] if "jobcode=" in href else href[-20:]
            jobs.append({
                "id": f"incruit_{job_id}",
                "title": title_el.get_text(strip=True),
                "company": company_el.get_text(strip=True) if company_el else "",
                "url": full_url,
                "source": "인크루트",
            })
        print(f"[인크루트] {len(jobs)}건 수집")
        return jobs
    except Exception as e:
        print(f"[인크루트] 오류: {e}")
        return []


def scrape_all() -> List[Dict]:
    """전체 사이트에서 공고 수집"""
    jobs = []
    jobs.extend(scrape_saramin())
    jobs.extend(scrape_wanted())
    jobs.extend(scrape_jobkorea())
    jobs.extend(scrape_work_go_kr())
    jobs.extend(scrape_incruit())
    return jobs
